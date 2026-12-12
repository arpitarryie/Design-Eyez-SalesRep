# Store list

`stores.json` feeds the Store Locator section and map on the home page.

## Refreshing

- **Automatic:** every Monday at 06:00 IST, GitHub re-reads the India store lists from
  vavaeyewear.com and garrettleight.com. If anything changed, it commits the new list to `main`
  and the site redeploys.
- **On demand:** on GitHub, open **Actions → Refresh store list → Run workflow**.
- **Locally:** `node scripts/refresh-stores.mjs --dry-run` shows what would change without saving.

If a brand's count suddenly drops by more than half (usually a site redesign), the refresh stops
and saves nothing. GitHub emails you about the failed run. If the drop is real, run the workflow
with **force** ticked.

## MYKITA stores are edited by hand

mykita.com blocks automated requests, so MYKITA entries are never fetched. Check
<https://mykita.com/en/stores> (search "India") from time to time, and edit this file:

- **New MYKITA store:** add an entry with `"b": ["m"]`, including `ll` (latitude, longitude), which
  you can copy from Google Maps by right-clicking the shop.
- **Store also carries MYKITA:** add `"m"` to its `b` list.
- **Store stopped carrying MYKITA:** remove `"m"`. Delete the entry if `b` becomes empty.

## Fields

| key | meaning |
|-----|---------|
| `n` | store name |
| `c` | city (used for the city filter) |
| `a` | address |
| `p`, `p2` | phone numbers |
| `w` | website or social link |
| `b` | brands: `m` MYKITA, `v` VAVA, `g` Garrett Leight |
| `ll` | map position `[latitude, longitude]` |
| `src` | which brand listing the store came from. Leave as is; the refresh uses it to keep your edits |

You can freely tidy names and addresses of VAVA and Garrett Leight stores. The refresh keeps your
wording, and only adds, removes or re-tags stores when the brands' own lists change.
