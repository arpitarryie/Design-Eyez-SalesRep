// Makes one page per Journal note, plus the site map, from data/journal.json.
// Vercel runs this on every deploy (vercel.json "buildCommand"), so a new note gets its page
// by itself. The pages are not kept in git. To look at them on this Mac:
//   node scripts/build-journal.mjs /tmp/site     (writes there instead of into the project)
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const out = path.resolve(process.argv[2] || root);
const SITE = 'https://www.designeyez.in';
const MONTHS = 'January February March April May June July August September October November December'.split(' ');

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const key = p => String(p.id || p.date.slice(0, 10));                       // same rule as journal.html
const fmt = d => `${+d.slice(8, 10)} ${MONTHS[+d.slice(5, 7) - 1]} ${d.slice(0, 4)}`;
const clean = t => String(t).replace(/\p{Extended_Pictographic}|\uFE0F/gu, '').replace(/\s+/g, ' ').trim().replace(/…$/, '').replace(/\.$/, '');
const short = (t, n) => t.length <= n ? t : t.slice(0, n - 1).replace(/\s+\S*$/, '').replace(/[,;:.]$/, '') + '…';
const img = p => (p.image && fs.existsSync(path.join(root, p.image)) ? p.image : '');

// Optional "pages": 2 to 10 pictures to swipe through. The single "image" stays the preview picture.
const pages = p => {
  const list = (Array.isArray(p.pages) ? p.pages : []).filter(f => /^images\/journal\/[\w-]+\.jpg$/.test(f) && fs.existsSync(path.join(root, f))).slice(0, 10);
  return list.length > 1 ? list : [];
};

const journal = JSON.parse(fs.readFileSync(path.join(root, 'data/journal.json'), 'utf8'));
const seen = new Set();
const posts = (journal.posts || [])
  .filter(p => p && p.title && /^\d{4}-\d{2}-\d{2}/.test(p.date || '') && !isNaN(Date.parse(String(p.date).slice(0, 10))) && /^[\w-]+$/.test(key(p)) && !seen.has(key(p)) && seen.add(key(p)))
  .sort((a, b) => b.date.localeCompare(a.date) || String(b.id || '').localeCompare(String(a.id || '')));
const url = p => `/journal/${key(p)}.html`;

// Text: blank lines part paragraphs; a short line on its own above other text is a heading.
function body(text) {
  const html = [];
  for (const block of String(text || '').split(/\n\s*\n/).map(b => b.trim()).filter(Boolean)) {
    if (/^#/.test(block)) continue;                                          // hashtags belong on social posts
    const lines = block.split('\n').map(l => l.trim()).filter(l => l && !/^#\w/.test(l));
    const list = [];
    const flush = () => { if (list.length) html.push(`<ul>${list.splice(0).map(l => `<li>${esc(l)}</li>`).join('')}</ul>`); };
    lines.forEach((l, i) => {
      const li = /^(?:•|🔹|▪️?|-)\s+(.*)/u.exec(l);
      if (li) { list.push(li[1]); return; }
      flush();
      const heading = l.length < 80 && i < lines.length - 1 && (!/[.?!:,;]$/.test(l) || (i > 0 && l.length < 45 && /\?$/.test(l)));
      html.push(heading ? `<h2>${esc(l)}</h2>` : `<p>${esc(l)}</p>`);
    });
    flush();
  }
  return html.join('\n');
}

// Only the first page loads with the note; each next one is fetched just before it is needed.
const BLANK = 'data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%221080%22 height=%221350%22/%3E';
const gallery = (list, title) => `<div class="art gal" role="group" aria-roledescription="carousel" aria-label="${esc(title)}, ${list.length} pages">
      <div class="track" tabindex="0" aria-label="Pages">${list.map((f, n) => `<img ${n ? `src="${BLANK}" data-src` : 'src'}="/${esc(f)}" alt="${esc(title)}, page ${n + 1} of ${list.length}" width="1080" height="1350">`).join('')}</div>
      <div class="ctl"><button type="button" class="go" data-go="-1" aria-label="Previous page" disabled>←</button>
        <div class="dots">${list.map((f, n) => `<button type="button" data-to="${n}" aria-label="Page ${n + 1} of ${list.length}"${n ? '' : ' aria-current="true"'}></button>`).join('')}</div>
        <button type="button" class="go" data-go="1" aria-label="Next page">→</button></div>
    </div>`;
const galCss = `
.track{display:flex;gap:8px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;overscroll-behavior-x:contain}
.track::-webkit-scrollbar{display:none}
.note .track img{flex:0 0 100%;width:100%;aspect-ratio:4/5;object-fit:cover;scroll-snap-align:start;scroll-snap-stop:always}
.ctl{display:flex;align-items:center;justify-content:space-between;margin-top:8px}
.go{width:44px;height:44px;font-size:20px;color:var(--tort)}.go:disabled{opacity:.3;cursor:default}
.dots{display:flex}.dots button{width:24px;height:44px;display:grid;place-items:center}
.dots button::before{content:"";width:7px;height:7px;border-radius:50%;border:1px solid var(--tort)}
.dots [aria-current]::before{background:var(--tort)}
.track:focus-visible,.ctl button:focus-visible{outline:2px solid var(--green);outline-offset:2px}
@media (max-width:760px){.dots button{width:22px}}`;
const galJs = `<script>
(function () {
  var g = document.querySelector('.gal'), t = g.querySelector('.track'), im = [].slice.call(t.children), at = 0, ready = false;
  var dots = g.querySelectorAll('[data-to]'), go = g.querySelectorAll('[data-go]');
  function step() { return t.clientWidth + 8; }                               // 8 = the gap between pages
  function load(i) { var m = im[i]; if (m && m.dataset.src) { m.src = m.dataset.src; m.removeAttribute('data-src'); } }
  function show(i) {
    at = i; load(i); if (ready) load(i + 1);
    dots.forEach(function (d, k) { if (k === i) d.setAttribute('aria-current', 'true'); else d.removeAttribute('aria-current'); });
    go[0].disabled = i === 0; go[1].disabled = i === im.length - 1;
  }
  function to(i) {
    i = Math.max(0, Math.min(im.length - 1, i)); load(i);
    t.scrollTo({ left: i * step(), behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
  }
  t.addEventListener('scroll', function () { var i = Math.round(t.scrollLeft / step()); if (i !== at) show(i); }, { passive: true });
  g.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    to(b.dataset.to !== undefined ? +b.dataset.to : at + +b.dataset.go);
  });
  document.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (e.key === 'ArrowLeft') { e.preventDefault(); to(at - 1); }
    if (e.key === 'ArrowRight') { e.preventDefault(); to(at + 1); }
  });
  addEventListener('resize', function () { t.scrollLeft = at * step(); });
  addEventListener('load', function () { ready = true; load(at + 1); });   // the next page only, once the note is on screen
})();
</script>
`;

const css = fs.readFileSync(path.join(root, 'journal.html'), 'utf8').match(/<style>([\s\S]*?)<\/style>/)[1].split('/* masthead */')[0];

function page(p, i) {
  const title = clean(p.title), pic = img(p), swipe = pages(p), link = SITE + url(p);
  const first = String(p.text || '').split('\n').map(s => s.trim()).find(s => s.length > 60 && !/^#/.test(s)) || title;
  const desc = short(first, 158), newer = posts[i - 1], older = posts[i + 1];
  const share = pic ? `${SITE}/${pic}` : `${SITE}/images/ChatGPT%20Image%20May%2022%2C%202026%20at%2012_28_53%20AM.png`;
  const org = { '@type': 'Organization', name: 'design.eyez', url: `${SITE}/` };
  const ld = JSON.stringify({ '@context': 'https://schema.org', '@type': 'BlogPosting', headline: short(title, 110), description: desc,
    datePublished: p.date.slice(0, 10), image: share, mainEntityOfPage: link, author: org, publisher: org }).replace(/</g, '\\u003c');
  const more = posts.filter(o => o !== p).sort((a, b) => Math.abs(posts.indexOf(a) - i) - Math.abs(posts.indexOf(b) - i)).slice(0, 3);
  return `<!DOCTYPE html>
<html lang="en"><head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-T7NG6D5GN6"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-T7NG6D5GN6');</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>${esc(short(title, 90))} | design.eyez</title>
<meta name="description" content="${esc(desc)}">
<link rel="canonical" href="${link}">
<meta property="og:title" content="${esc(title)}">
<meta property="og:description" content="${esc(desc)}">
<meta property="og:url" content="${link}">
<meta property="og:type" content="article">
<meta property="og:image" content="${share}">
<meta property="article:published_time" content="${p.date.slice(0, 10)}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">${ld}</script>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@200;300;400&display=swap" rel="stylesheet">
<style>${css}
.wrap{max-width:var(--max);margin:0 auto;padding:0 var(--gutter)}
.nav .links{display:flex;gap:26px}
.note{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,7fr);gap:64px;padding-top:124px;align-items:start}
.note.noart{grid-template-columns:minmax(0,760px);justify-content:center}
.note .art{position:sticky;top:88px}
.note .art img{width:100%;height:auto;background:var(--ivory-2)}
time{font-size:12px;font-weight:400;letter-spacing:.22em;text-transform:uppercase;color:var(--tort)}
h1{font-weight:200;font-size:clamp(30px,3.6vw,46px);line-height:1.15;margin:12px 0 28px}
.txt{max-width:680px;font-size:17px;color:rgba(22,22,22,.82)}
.txt h2{font-weight:400;font-size:21px;line-height:1.3;color:var(--ink);margin:1.7em 0 .5em}
.txt p{margin-bottom:1.05em}.txt ul{margin:0 0 1.05em 1.2em}.txt li{margin-bottom:.45em}
.cta{max-width:680px;margin-top:44px;padding:28px 30px;background:var(--green);color:var(--ivory)}
.cta p{margin-bottom:14px}.cta a{border-bottom:1px solid rgba(243,238,228,.6);padding-bottom:2px;margin-right:26px}
.step{display:flex;justify-content:space-between;gap:28px;margin-top:72px;padding-top:26px;border-top:1px solid var(--rule)}
.step a{max-width:44%;line-height:1.4}.step a:last-child{margin-left:auto;text-align:right}
.step span,.also h2{display:block;font-size:12px;font-weight:400;letter-spacing:.2em;text-transform:uppercase;color:var(--tort);margin-bottom:6px}
.also{margin-top:56px}.also ul{list-style:none;display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:14px}
.also a{display:block;font-size:17px;line-height:1.4}.also a:hover,.step a:hover{color:var(--tort)}
.also time{display:block;margin-bottom:4px}
footer{margin-top:80px;background:var(--ink);color:rgba(243,238,228,.7);padding:34px 40px;display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap;font-size:11px;letter-spacing:.2em;text-transform:uppercase}
@media (max-width:760px){:root{--gutter:20px}.nav{padding:0 20px}.nav .links{gap:18px}.nav a.back{letter-spacing:.12em}
.note{grid-template-columns:1fr;gap:28px;padding-top:88px}.note .art{position:static}.also ul{grid-template-columns:1fr;gap:20px}footer{padding:28px 20px}}${swipe.length ? galCss : ''}
</style>
</head>
<body>
<nav class="nav">
  <a class="brand" href="/" aria-label="design.eyez home"><img src="/images/brand/mark-ivory.svg" alt=""><span>design.eyez</span></a>
  <div class="links"><a class="back" href="/journal.html">Journal</a><a class="back" href="/">Main site</a></div>
</nav>
<main class="wrap">
  <article class="note${pic || swipe.length ? '' : ' noart'}">
    ${swipe.length ? gallery(swipe, title) : pic ? `<div class="art"><img src="/${esc(pic)}" alt="${esc(title)}" width="1080" height="1350"></div>` : ''}
    <div>
      <time datetime="${p.date.slice(0, 10)}">${fmt(p.date)}</time>
      <h1>${esc(title)}</h1>
      <div class="txt">
${body(p.text)}
      </div>
      <aside class="cta">
        <p>design.eyez represents independent luxury eyewear houses in India: MYKITA, VAVA and Garrett Leight.</p>
        <a href="/luxury-india.html">Luxury in India</a><a href="/#contact">Contact</a>
      </aside>
    </div>
  </article>
  <nav class="step" aria-label="More notes">
    ${newer ? `<a href="${url(newer)}"><span>← Newer</span>${esc(clean(newer.title))}</a>` : ''}
    ${older ? `<a href="${url(older)}"><span>Older →</span>${esc(clean(older.title))}</a>` : ''}
  </nav>
  ${more.length ? `<section class="also"><h2>More from the Journal</h2><ul>${more.map(o => `<li><a href="${url(o)}"><time>${fmt(o.date)}</time>${esc(clean(o.title))}</a></li>`).join('')}</ul></section>` : ''}
</main>
<footer><a href="/">design.eyez · Independent luxury eyewear representation, India</a><a href="/journal.html">All notes</a></footer>
${swipe.length ? galJs : ''}</body></html>
`;
}

fs.mkdirSync(path.join(out, 'journal'), { recursive: true });
const made = posts.filter((p, i) => {                                         // one faulty note must never stop the site
  try { fs.writeFileSync(path.join(out, 'journal', `${key(p)}.html`), page(p, i)); return true; }
  catch (e) { console.error(`skipped ${key(p)}: ${e.message}`); return false; }
});

// Site map: the hand-kept pages plus every note
const base = fs.readFileSync(path.join(root, 'sitemap.xml'), 'utf8').replace(/\s*<url>\s*<loc>[^<]*\/journal\/[\s\S]*?<\/url>/g, '');
fs.writeFileSync(path.join(out, 'sitemap.xml'), base.replace('</urlset>', made.map(p =>
  `  <url>\n    <loc>${SITE}${url(p)}</loc>\n    <lastmod>${p.date.slice(0, 10)}</lastmod>\n  </url>\n`).join('') + '</urlset>'));
console.log(`${made.length} journal pages`);
