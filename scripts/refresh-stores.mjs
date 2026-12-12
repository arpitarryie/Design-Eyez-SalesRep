#!/usr/bin/env node
/**
 * Refresh the India store list in data/stores.json from the brands' official store locators.
 *
 *   Garrett Leight (g) — Storemapper feed behind garrettleight.com/pages/store-locator
 *   VAVA Eyewear   (v) — India section of vavaeyewear.com/stores/
 *   MYKITA         (m) — NOT fetched: mykita.com blocks automated requests, so MYKITA
 *                        entries in data/stores.json are maintained by hand and left untouched.
 *
 * Each store remembers which source record it came from (`src`), so hand-polished names,
 * addresses and map positions survive refreshes. New stores are added with text as the brand
 * lists it and a map position from OpenStreetMap; stores a brand no longer lists lose that
 * brand's tag (and are removed when no brand is left).
 *
 * Usage:  node scripts/refresh-stores.mjs [--dry-run] [--force]
 *   --dry-run  print the changes without writing the file
 *   --force    write even if a brand's store count dropped by more than half
 */
import { readFile, writeFile, appendFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const DATA_FILE = path.join(ROOT, 'data', 'stores.json');
const DRY = process.argv.includes('--dry-run');
const FORCE = process.argv.includes('--force');
const UA = 'store-locator-refresh/1.0';

const GL_FEED = 'https://www.storemapper.co/api/users/5805/stores.js?callback=SMcallback2';
const VAVA_PAGE = 'https://vavaeyewear.com/stores/';
const NOMINATIM = 'https://nominatim.openstreetmap.org/search';

const BRAND_NAMES = { m: 'MYKITA', v: 'VAVA Eyewear', g: 'Garrett Leight' };
const CITY_ALIASES = {
  bangalore: 'Bengaluru', bengaluru: 'Bengaluru', gurgaon: 'Gurugram', gurugam: 'Gurugram', gurugram: 'Gurugram',
  bombay: 'Mumbai', mumbai: 'Mumbai', cochin: 'Kochi', kochi: 'Kochi', ernakulam: 'Kochi', calcutta: 'Kolkata',
  kolkata: 'Kolkata', madras: 'Chennai', chennai: 'Chennai', delhi: 'New Delhi', 'new delhi': 'New Delhi',
  'chhatrapati sambhajinagar': 'Aurangabad', aurangabad: 'Aurangabad', noida: 'Noida', pune: 'Pune',
  hyderabad: 'Hyderabad', ahmedabad: 'Ahmedabad', surat: 'Surat', rajkot: 'Rajkot', chandigarh: 'Chandigarh',
  udaipur: 'Udaipur', mussoorie: 'Mussoorie', jaipur: 'Jaipur', lucknow: 'Lucknow', ludhiana: 'Ludhiana',
  indore: 'Indore', goa: 'Goa', vadodara: 'Vadodara', nagpur: 'Nagpur', coimbatore: 'Coimbatore',
};
const NOT_INDIA = /\b(nepal|sri lanka|bangladesh|pakistan|bhutan|maldives|myanmar|china|tibet)\b/i;

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const log = (...a) => console.log(...a);

// ───────────────────────── text helpers ─────────────────────────
const decode = (s) => s
  .replace(/&amp;/g, '&').replace(/&#0?39;|&rsquo;|&#8217;/g, "'").replace(/&quot;/g, '"')
  .replace(/&nbsp;/g, ' ').replace(/&#8211;|&ndash;/g, '–').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
const clean = (s) => decode(String(s || '')).replace(/\s+/g, ' ').replace(/\s+,/g, ',').trim();
const norm = (s) => clean(s).toLowerCase().normalize('NFKD').replace(/[^a-z0-9 ]+/g, ' ').replace(/\s+/g, ' ').trim();
const STOP = new Set(['pvt', 'ltd', 'private', 'limited', 'co', 'the', 'and', 'india', 'shop', 'no', 'road', 'rd', 'floor', 'ground', 'first', 'second']);
const tokens = (s) => new Set(norm(s).split(' ').filter((t) => t && !STOP.has(t)));
function jaccard(a, b) {
  const A = tokens(a), B = tokens(b);
  if (!A.size || !B.size) return 0;
  let n = 0; for (const t of A) if (B.has(t)) n++;
  return n / (A.size + B.size - n);
}
function titleCase(s) {
  return clean(s).toLowerCase().replace(/[a-z0-9.&'’]+/g, (w) => {
    if (/^[bcdfghjklmnpqrstvwxyz]{2,4}$/.test(w)) return w.toUpperCase();   // DGT, GKB, SR
    if (/^[a-z]\.?$/.test(w)) return w.toUpperCase();                        // R.
    return w.charAt(0).toUpperCase() + w.slice(1);
  });
}
function km(a, b) {
  if (!a || !b) return Infinity;
  const R = 6371, rad = Math.PI / 180;
  const dLat = (b[0] - a[0]) * rad, dLng = (b[1] - a[1]) * rad;
  const h = Math.sin(dLat / 2) ** 2 + Math.cos(a[0] * rad) * Math.cos(b[0] * rad) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
}
function cityFromText(text) {
  const t = ' ' + norm(text) + ' ';
  let best = null;
  for (const [alias, city] of Object.entries(CITY_ALIASES)) {
    const i = t.lastIndexOf(' ' + alias + ' ');
    if (i !== -1 && (!best || i > best.i)) best = { i, city };
  }
  return best ? best.city : null;
}

async function get(url, label) {
  const r = await fetch(url, { headers: { 'User-Agent': UA, Accept: '*/*' } });
  if (!r.ok) throw new Error(`${label}: HTTP ${r.status} from ${url}`);
  return r.text();
}

// ───────────────────────── sources ─────────────────────────
async function fetchGarrettLeight() {
  const txt = await get(GL_FEED, 'Garrett Leight');
  const json = JSON.parse(txt.slice(txt.indexOf('(') + 1, txt.lastIndexOf(')')));
  const out = [];
  for (const s of json.stores || []) {
    const lat = +s.latitude, lng = +s.longitude;
    if (!(lat > 6 && lat < 37 && lng > 68 && lng < 98)) continue;
    if (NOT_INDIA.test(s.address || '')) continue;
    out.push({
      key: 'g:' + s.id, brand: 'g',
      n: clean(s.name), a: clean(s.address).replace(/,?\s*India$/i, ''),
      p: clean(s.phone) || undefined, w: clean(s.url) || undefined,
      ll: [+lat.toFixed(5), +lng.toFixed(5)],
    });
  }
  return out;
}

async function fetchVava() {
  const html = await get(VAVA_PAGE, 'VAVA');
  // The page has one accordion per country: <a class="elementor-accordion-title">India</a>
  // followed by its <div class="elementor-tab-content"> with one <p> per store.
  const i = html.search(/<a class="elementor-accordion-title"[^>]*>\s*India\s*<\/a>/);
  if (i === -1) throw new Error('VAVA: India section not found on the stores page');
  const start = html.indexOf('>', html.indexOf('elementor-tab-content', i)) + 1;
  const block = html.slice(start, html.indexOf('</div>', start));
  const text = block
    .replace(/<br\s*\/?>/gi, '\n').replace(/<\/p>/gi, '\n\n')
    .replace(/<a [^>]*href="([^"]+)"[^>]*>[\s\S]*?<\/a>/gi, '\n@@URL $1\n')
    .replace(/<[^>]+>/g, '');
  const out = [];
  for (const para of decode(text).split(/\n\s*\n/)) {
    let cur = null;
    const lines = para.split('\n').map((l) => l.replace(/\s+/g, ' ').trim()).filter(Boolean);
    const flush = () => { if (cur && cur.lines.length) out.push(cur); cur = null; };
    for (const line of lines) {
      if (line.startsWith('@@URL ')) { if (cur) { cur.w = line.slice(6).trim(); flush(); } continue; }
      if (/^(https?:\/\/|www\.|instagram\.com|facebook\.com)/i.test(line)) { if (cur) { cur.w = cur.w || ('https://' + line.replace(/^https?:\/\//, '')); flush(); } continue; }
      if (!cur) cur = { name: line, lines: [] }; else cur.lines.push(line);
    }
    flush();
  }
  const seen = new Set(), recs = [];
  for (const r of out) {
    const a = r.lines.join(', ');
    const key = 'v:' + norm(r.name).replace(/ /g, '-') + '|' + norm(a).replace(/ /g, '-');
    if (seen.has(key)) continue;
    // the page sometimes lists the same shop twice with small spelling differences
    if (recs.some((x) => norm(x.n) === norm(r.name.replace(/\.$/, '')) && jaccard(x.a, a) >= 0.5)) continue;
    seen.add(key);
    recs.push({ key, brand: 'v', n: titleCase(r.name.replace(/\.$/, '')), a, w: r.w, city: cityFromText(a) });
  }
  return recs;
}

// ───────────────────────── geocoding ─────────────────────────
let lastGeo = 0;
async function geocode(q) {
  const wait = 1100 - (Date.now() - lastGeo); if (wait > 0) await sleep(wait);
  lastGeo = Date.now();
  const url = NOMINATIM + '?' + new URLSearchParams({ q, format: 'json', limit: '1', countrycodes: 'in', addressdetails: '1' });
  const r = await fetch(url, { headers: { 'User-Agent': UA } });
  if (!r.ok) return null;
  const j = await r.json();
  if (!j.length) return null;
  const ad = j[0].address || {};
  return { ll: [+(+j[0].lat).toFixed(5), +(+j[0].lon).toFixed(5)], city: ad.city || ad.town || ad.county || ad.state_district || null };
}
async function locate(rec) {
  const parts = rec.a.split(',').map((s) => s.trim()).filter(Boolean);
  const tries = [];
  for (let i = 0; i < parts.length; i++) tries.push(parts.slice(i).join(', ') + ', India');
  for (const q of tries) {
    const g = await geocode(q);
    if (g) return g;
  }
  return null;
}

// ───────────────────────── merge ─────────────────────────
function cityCentres(stores) {
  const acc = {};
  for (const s of stores) {
    if (!s.ll) continue;
    (acc[s.c] ||= { lat: 0, lng: 0, n: 0 });
    acc[s.c].lat += s.ll[0]; acc[s.c].lng += s.ll[1]; acc[s.c].n++;
  }
  return Object.entries(acc).map(([c, v]) => ({ c, ll: [v.lat / v.n, v.lng / v.n] }));
}
function nearestCity(ll, centres) {
  let best = null;
  for (const x of centres) { const d = km(ll, x.ll); if (!best || d < best.d) best = { c: x.c, d }; }
  return best && best.d < 40 ? best.c : null;
}
function matchScore(store, rec) {
  let s = jaccard(store.n, rec.n) * 2 + jaccard(store.a, rec.a);
  if (rec.ll && store.ll) { const d = km(store.ll, rec.ll); s += d < 0.5 ? 1 : d < 2 ? 0.5 : d > 25 ? -2 : 0; }
  if (rec.city && store.c && rec.city !== store.c) s -= 2;
  return s;
}

function applyBrand(stores, brand, recs, changes, centres) {
  const byKey = new Map(recs.map((r) => [r.key, r]));
  const used = new Set();
  // 1. stores already linked to a source record
  for (const s of stores) {
    const k = s.src && s.src[brand];
    if (k && byKey.has(k)) used.add(k);
  }
  // 2. link stores that carry this brand but have no source key yet (first run / renamed records)
  const unlinked = stores.filter((s) => s.b.includes(brand) && !(s.src && s.src[brand] && byKey.has(s.src[brand])));
  const free = recs.filter((r) => !used.has(r.key));
  const pairs = [];
  for (const s of unlinked) for (const r of free) pairs.push({ s, r, score: matchScore(s, r) });
  pairs.sort((x, y) => y.score - x.score);
  const linkedStores = new Set();
  for (const { s, r, score } of pairs) {
    if (score < 1.2 || used.has(r.key) || linkedStores.has(s)) continue;
    (s.src ||= {})[brand] = r.key; used.add(r.key); linkedStores.add(s);
  }
  // 3. stores whose record disappeared lose this brand
  for (const s of stores) {
    if (!s.b.includes(brand)) continue;
    if (s.src && s.src[brand] && byKey.has(s.src[brand])) continue;
    s.b = s.b.filter((x) => x !== brand);
    if (s.src) delete s.src[brand];
    changes.push(`− ${BRAND_NAMES[brand]}: ${s.n}, ${s.c} no longer listed`);
  }
  // 4. new records: attach to the same shop under another brand, or add a new store
  const fresh = recs.filter((r) => !used.has(r.key));
  return { fresh, attach: (rec) => {
    // same shop already listed under another brand: similar name AND (similar address or < 1 km apart)
    let best = null;
    for (const s of stores) {
      if (s.b.includes(brand)) continue;
      const sameShop = jaccard(s.n, rec.n) >= 0.5 && (jaccard(s.a, rec.a) >= 0.3 || km(s.ll, rec.ll) < 1);
      const sc = matchScore(s, rec);
      if (sameShop && sc >= 2 && (!best || sc > best.sc)) best = { s, sc };
    }
    if (best) {
      best.s.b.push(brand); (best.s.src ||= {})[brand] = rec.key;
      changes.push(`+ ${BRAND_NAMES[brand]} now also at ${best.s.n}, ${best.s.c}`);
      return true;
    }
    const c = rec.city || nearestCity(rec.ll, centres) || 'Other';
    const st = { n: rec.n, c, a: rec.a, b: [brand], ll: rec.ll, src: { [brand]: rec.key } };
    if (rec.p) st.p = rec.p;
    if (rec.w) st.w = rec.w;
    stores.push(st);
    changes.push(`+ ${BRAND_NAMES[brand]}: new store ${st.n}, ${st.c}`);
    return true;
  } };
}

// ───────────────────────── main ─────────────────────────
async function main() {
  const data = JSON.parse(await readFile(DATA_FILE, 'utf8'));
  const before = JSON.stringify(data.stores);
  const stores = data.stores.map((s) => ({ ...s, b: [...s.b], src: s.src ? { ...s.src } : undefined }));
  const centres = cityCentres(stores);
  const prevCount = (b) => stores.filter((s) => s.b.includes(b)).length;

  log('Fetching Garrett Leight…');
  const gl = await fetchGarrettLeight();
  log(`  ${gl.length} stores in India`);
  log('Fetching VAVA…');
  const vava = await fetchVava();
  log(`  ${vava.length} stores in India`);

  for (const [b, recs] of [['g', gl], ['v', vava]]) {
    const was = prevCount(b);
    if (!recs.length) throw new Error(`${BRAND_NAMES[b]} returned no Indian stores — the site may have changed. Nothing was written.`);
    if (!FORCE && was >= 4 && recs.length < was / 2) {
      throw new Error(`${BRAND_NAMES[b]} dropped from ${was} to ${recs.length} stores — looks like a site change. Re-run with --force if this is real.`);
    }
  }

  for (const r of vava) if (r.city === null) r.city = undefined;
  const changes = [];
  for (const [brand, recs] of [['g', gl], ['v', vava]]) {
    const { fresh, attach } = applyBrand(stores, brand, recs, changes, centres);
    for (const rec of fresh) {
      if (!rec.ll) {
        const g = await locate(rec);
        if (g) { rec.ll = g.ll; rec.city = rec.city || CITY_ALIASES[norm(g.city || '')] || nearestCity(g.ll, centres) || clean(g.city) || undefined; }
      }
      if (!rec.ll) { changes.push(`! ${BRAND_NAMES[brand]}: could not place "${rec.n}" (${rec.a}) on the map — skipped`); continue; }
      attach(rec);
    }
  }

  const kept = stores.filter((s) => s.b.length).map((s) => {
    const o = {};
    for (const k of ['n', 'c', 'a', 'p', 'p2', 'w', 'b', 'll', 'src']) if (s[k] !== undefined && !(k === 'src' && !Object.keys(s.src).length)) o[k] = s[k];
    o.b.sort((x, y) => 'mvg'.indexOf(x) - 'mvg'.indexOf(y));
    return o;
  });

  const after = JSON.stringify(kept);
  const linkOnly = changes.length === 0 && after !== before;
  if (after === before) { log('\nNo changes — store list is up to date.'); await summary(['No changes — store list is up to date.']); return; }

  data.stores = kept;
  if (!linkOnly) data.updated = new Date().toLocaleDateString('en-CA', { timeZone: 'Asia/Kolkata' });   // YYYY-MM-DD, India time
  const counts = ['m', 'v', 'g'].map((b) => `${BRAND_NAMES[b]} ${kept.filter((s) => s.b.includes(b)).length}`).join(' · ');
  const lines = [...(changes.length ? changes : ['(source links recorded — no visible changes)']), '', `Totals: ${kept.length} stores · ${counts}`];
  log('\n' + lines.join('\n'));
  await summary(lines);
  if (DRY) { log('\n--dry-run: file not written.'); return; }
  await writeFile(DATA_FILE, JSON.stringify(data, null, 1)
    .replace(/\[\n\s+(-?[\d.]+),\n\s+(-?[\d.]+)\n\s+\]/g, '[$1, $2]')
    .replace(/\[\n\s+("[mvg]")(?:,\n\s+("[mvg]"))?(?:,\n\s+("[mvg]"))?\n\s+\]/g, (m, a, b, c) => '[' + [a, b, c].filter(Boolean).join(', ') + ']') + '\n');
  log(`\nWrote ${path.relative(ROOT, DATA_FILE)}`);
}

async function summary(lines) {
  if (!process.env.GITHUB_STEP_SUMMARY) return;
  await appendFile(process.env.GITHUB_STEP_SUMMARY, '### Store refresh\n\n```\n' + lines.join('\n') + '\n```\n');
}

main().catch(async (e) => {
  console.error('\nRefresh failed: ' + e.message);
  await summary(['Refresh failed: ' + e.message]).catch(() => {});
  process.exit(1);
});
