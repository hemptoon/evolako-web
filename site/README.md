# www.evolako.rs — own static site (live since 28.10.2026)

Decision 27.10.2026: www.evolako.rs moves off Webflow to an own static build, like blokvolt.rs (GitHub → Cloudflare
Pages). **Switched on 28.10.2026 (15:36–15:45):** the custom domains www.evolako.rs and evolako.rs point at the
Cloudflare Pages project `evolako-site`, which this folder builds (branch `site-migration`). The app (app.evolako.rs,
the rest of this repository) is not affected. Rollback to Webflow is possible only until ≈ 20.11.2026 (its plan is not
renewed): DNS `www` → CNAME `cdn.webflow.com` (DNS only), apex → A `198.202.211.1`, then remove the custom domains in
Pages; after that, a rollback is an earlier deployment of `evolako-site` (Pages → Deployments → Rollback).

How the site is made (details below):

1. **Snapshot** — `snapshot/` is the copy of the published Webflow site of 28.10.2026 13:22 UTC (static crawl + runtime
   capture). **Frozen since the switch**: a new crawl would copy this build itself, so the workflow
   `.github/workflows/site-snapshot.yml` runs only by hand and stops while www.evolako.rs is the own build.
2. **Content** — guides, news and B2B guides published after the switch are JSON in `content/` (format and the
   publishing steps: `content/README.md`; code: `content.py`, rules: the kits in `kits/`). The scheduled tasks publish
   by committing there. Since 28.10.2026 also the city pages (`content/gradovi/gradovi.json`, texts in `gradovi.py`,
   facts by `tools/gradovi_data.py`): `/ugradnja-punjaca` and `/ugradnja-punjaca-<grad>` for every city of Serbia.
   Since 17.11.2026 three more page families, each with its facts in `content/<family>/*.json` and its texts in a
   module (shared builder, markup with a visible FAQ and copy check: `klasteri.py`): resorts for hotels and vacation
   rentals `/punjaci-za-hotele-<mesto>` (`hoteli.py`, facts by `tools/hoteli_data.py`), a home charger by car
   `/kucni-punjac-za-<auto>` with the hub `/kucni-punjac-po-modelu` (`modeli.py`) and installing a charger the
   customer already has `/ugradnja-<punjač>` with the hub `/samo-ugradnja-punjaca` (`marke.py`). Details:
   `content/README.md`.
3. **Build** — `build.py` turns snapshot + content into `dist/`: own copies of every file, no Webflow or Google at
   runtime, own form endpoint, CSP, real `/en/` and `/ru/` pages prerendered from the dictionaries, sitemap with
   hreflang.
4. **Deploy** — the workflow `.github/workflows/site-preview.yml` ("Site preview", the name of the preview phase) builds,
   runs the offline checks, uploads to `evolako-site` (production) and smoke-tests www.evolako.rs. It runs on a push to
   `site-migration` that changes `content/**` (a publication — allowed to the scheduled tasks after their checks),
   `deploy.request` (code or snapshot changes — only on the founders' word, one line per deploy) or `preview.request`
   (the file of the preview phase). Everything committed to `site-migration` must be ready for production: the next
   content commit deploys it too.

## Publishing guides, news and B2B guides (since 28.10.2026)

The Webflow pipelines (pages duplicated in the Designer, footer dictionaries, publish) are gone. A scheduled task
writes the item's JSON into `content/` (same schema and copy rules as before — the kits `kits/evc.py` and
`kits/evb_vodic.py` are the code those pipelines used, now in the repository), checks it (`python3 site/content.py
check <item>`), builds, runs the offline QA on the new and changed pages and commits; the push deploys. Step by step:
`content/README.md`.

What `content.py` does with an item (checked by `tools/content_selftest.py`: the guides and news items Webflow
published are read back from the snapshot, rendered again and must come out identical — 8 guides and 2 news items):

- a guide becomes a copy of the newest published guide of its kind (`komsija-puni-iz-zajednicke-uticnice` for
  residents, `garaza-za-izdavanje-sa-punjacem` for B2B) with its own head (title, description, og/twitter texts,
  canonical, og:url, JSON-LD Article), hero, cover photo and sections — the kits' markup written the way Webflow
  publishes it. Navigation, footer, scripts and styles stay those of the published page;
- its card goes first into `/vodici` (B2B: last on `/punjaci-za-firme`, first on the segment page of its CTA) and into
  the hub's JSON-LD ItemList; a news item goes on top of `/novosti` and into its ItemList (the 30 newest);
- the EN/RU texts of the item go into the build-time dictionaries of the pages that show them, so the `/en/` and `/ru/`
  versions are complete (the build stops on a missing head/JSON-LD translation, QA on Serbian text left);
- new pages carry no dictionary script of their own, so their inline scripts are those every guide has: they are
  served with the policy of `/*` (the 404 policy plus those script hashes) and need no `_headers` rule (Pages allows
  100; the build reports which pages share it);
- photos: only those of the kits' table that the snapshot holds (`FULL_FALLBACK` replaces the five full-size photos it
  lacks); sitemap.xml gets the new pages and the new lastmod of the changed hubs.

## Accessibility (since 09.11.2026)

`a11y.py` runs in `build.py` after the language pages and before the CSP: on every page and language it adds a «Preskoči
na sadržaj» link, `role="main"` on `div.v2-page`, names on the two `<nav>`, a visible focus ring, colour fixes for the
texts under 4.5:1 and a link «Pristupačnost» in the footer's legal line; it names the language button by what it shows.
The statement `/pristupacnost` (`pristupacnost.py`, rendered by `content.py` on the guide template) lists what is done,
what is not and how to report — keep it true when a page changes. Check before a deploy that touches layout or colours:
serve `dist/` (e.g. `tools/qa_dist.py`'s server) and run `scripts/qa/a11y_check.py --site evolako --base <url>` from
hemptoon/blokvolt-rs; the nightly «Accessibility» workflow there checks www.evolako.rs (RUNBOOK 3.41). New snapshot CSS
or a kit style with light grey text on white: use `#5A6478` (5.6:1), not `#8A8F9B` / `#8A93A6`.

## Structure: header, footer and home page (since 01.12.2026)

`struktura.py` is the first step of `build_page` (owner's word 01.12.2026: the shop first; guides, FAQ and contact leave
the header bar; the home page is built around the ways to buy). It rewrites the snapshot's markup, so the snapshot stays
as Webflow published it:

- **every page**: the bar of the mega nav is Prodavnica (shop.evolako.rs, tag «Novo») · Ugradnja ▾ · Za firme i zgrade ▾ ·
  Pomoć ▾, with three panels (the lists are at the top of `struktura.py`; a panel link needs its EN/RU in
  `i18n/en.json` / `ru.json` — the nav is on every page, so a page's own dictionary is not enough); the footer column
  «Podrška» gets Vodiči and Novosti. `prerender.localize_href` sends shop links of `/en/` and `/ru/` pages to the
  shop's `/en/…` and `/ru/…`;
- **home page**: hero (second button = the shop, no map link), the «ways» cards under it (charger alone / with
  installation / installation only + a line for buildings and companies), the shop showcase, then the snapshot's
  sections in a new order (prices · how it works · what you get · short subscription · numbers · why · calculator ·
  who it is for · why Evolako · FAQ · final call); the long subscription block lives on `/paketi-i-cene#pretplata`, the
  photo strip is gone. The build stops if a section of the snapshot is missing or something stands between them;
- **`/paketi-i-cene`**: a band about the shop after the packages.

**Shop showcase** — `data/shop-izlog.json`: the three chargers (name, facts, price, delivery line as the shop shows
them), the lowest price of a home charger (`from_price`, used in the cards and the band) and the date they were checked.
The site is built offline, so nothing reads the shop: **when a price, a name or the delivery line changes in the shop,
change the file in the same release** (and the EN/RU of a changed text in `i18n/*.json`; a price inside a text is part
of its key, e.g. «od 69.900 RSD»). Photos: the shop's `img/p/<id>/1-720.webp`, copied to `public/shop-<…>.webp`.
`llms.txt` names the shop too (its amounts must be on the built home page). Check after a build, and whenever the shop
changes: `python3 site/tools/shop_izlog.py` compares the file with the live shop (price list, the cheapest home charger)
and every link to the shop in `dist/` with the shop's sitemap; `--shop <folder>` reads a build of the shop instead.
In the shop the section pages are named in English under `/en/` and `/ru/` (`/en/home-chargers/`), the products keep
their address — `prerender.SHOP_SECTIONS` holds the names; a new section of the shop needs a line there.

QA: the reference comparison of `tools/qa_dist.py` no longer fits the header and the home page (they differ from the
Webflow original on purpose) — run it with `--no-reference` and look at the pages yourself: header at 992–1440 px in
SR/EN/RU (RU is the longest; at 992–1099 px the tag «Novo» is hidden), the three panels, the phone menu, the home page
at 1440 / 768 / 390, the Cyrillic mode. The tag «Novo» is temporary — remove `ev2-new` from `struktura.py` when the shop
is no longer new.

## Changing a published page (code or snapshot)

Pages of the Webflow era live in `snapshot/pages/<slug>.html`; the build makes `/en/` and `/ru/` from them. A change
there (a text, a script tag) is a production deploy: `python3 site/build.py` (no `BUILD ERROR`), `python3
site/tools/qa_dist.py --shots /tmp/evo-shots --pages <slug> --no-reference` (0 issues), a line in `deploy.request`, push
to `site-migration` — only on the founders' word. New Serbian text needs its EN/RU pairs in `i18n/en.json` and
`i18n/ru.json`: the build stops on text it cannot translate. A new `<title>` also needs the page in `RETITLED`
(`build.py`) with the old title: the build otherwise compares the `/en/` and `/ru/` title with what the Webflow engine
showed (the i18n harvest) and stops. Pages with a quiz (`/proveri-svoju-garazu`, `/preporuka`) show only the first
step, so `qa_dist.py --no-reference` reports their text as low: run those two without `--no-reference`.

**«Cela Srbija» (28.10.2026):** Evolako works in the whole country (decision 27.10). The coverage texts (footer of every
page, `/kontakt`, the home page, the B2B pages and their FAQ, the careers pages for electricians, the media kit),
JSON-LD `areaServed` (one Country, Srbija — also in the kits), the quiz (other cities get a package, not a waiting
list) and the social image (`og/evolako-og-sr.png`, now also on the Serbian pages) were changed in the snapshot pages;
their EN/RU pairs are in `i18n/en.json` / `ru.json`.

**Deploy 4 (29.10.2026, the owner's word 28.10.2026 23:27):** the preduzetnik is not in the VAT system, so every
Evolako price reads «konačna cena» / «cene su konačne» (EN «final price», RU «итоговая цена») instead of «sa PDV-om»;
the B2B pages say «Cene su konačne, bez PDV-a: preduzetnik nije u sistemu PDV-a.» PDV stays only where it is about the
EPS bill, the electricity tariff or a landlord's / a company's own taxes. The B2B calculator (`/kalkulator-cene-punjaca`)
adds no VAT any more (`vat:0`, no «Bez PDV-a» line) and its examples were recomputed. The on-site assessment: «72 h u
Beogradu, Novom Sadu i Vojvodini, a u ostalim mestima termin dogovaramo u poruci» — the city pages promise 72 h only in
Belgrade and Vojvodina (`gradovi.py`: `ZONE_72H`, the city check stops on 72 h elsewhere). New page
`/sabloni-za-skupstinu` (`sabloni.py`): five templates for the residents' assembly, free for everyone, each with «Kopiraj
tekst» and print; the template texts are Serbian on `/en/` and `/ru/` too (`lang="sr" translate="no"`, QA lists them
apart). Whoever ties the templates to a package or an offer now says they are free for everyone and links the page.

**Deploy 11 (17.11.2026, the owner's standing word of 28.10.2026 23:27 for SEO pages after full checks):** 21 new
pages of the three families above (3 resorts, the car hub and 12 cars, the installation-only hub and 4 charger brands;
`/en/` and `/ru/` of each). Links to them — the only changes to pages that existed: two footer links on every snapshot
page («Punjač po modelu auta», «Samo ugradnja punjača», after «Ugradnja po gradovima»; pairs in `i18n/en.json` /
`ru.json`), two links at the end of «Bez sitnih slova» on `/paketi-i-cene`, a paragraph with both hubs on every city
page (`gradovi.py`: `MORE_LINKS`), a card for each resort last in «Vodiči i srodne stranice» of `/punjaci-za-hotele`,
one sentence with a link in the guides `/punjenje-elektricnog-automobila-kod-kuce` and
`/wallbox-sa-kablom-ili-uticnicom`, and the new sections of `llms.txt`. No price, promise, legal text or shared block
was changed. Names that are the same in every language (car versions, charger codes, place names, titles of foreign
sources) are in `i18n/keep.json`, added by `tools/klasteri_keep.py`.

**Deploy 5 (29.10.2026):** the quiz (`/proveri-svoju-garazu`, `/preporuka`) asks «Gde je parking?» — one field for
the place, town or village, instead of four regions. `tools/naselja_kviz.py` turns `data/naselja-srbija.json` (the
4709 naselja of the Republički zavod za statistiku, census 2022; no coordinates) and `data/naselja-sinonimi.json`
(city districts and quarters, city municipalities, spelling variants; names from sr.wikipedia city-quarter lists)
into `public/kviz-naselja.json` (~89 KB, ~31 KB gzip), which the quiz loads only when the field gets focus; typing is
matched without diacritics, in Serbian or Russian Cyrillic (j folded: «Крагуевац», «Кралево»), suggestions read
«naselje — opština», a district «Zemun → Beograd» (ranked with its city, so before a village of the same name). How
the data was made, sources and terms: `tools/naselja/README.txt`. The
zone the bot gets in «Kviz grad» (beograd / novisad / vojvodina / ostatak) is computed from the place, the place
itself goes in «Adresa» (after the street when the street flow asks for it), and the result says 72 h inside the zone,
«termin dogovaramo u poruci» elsewhere. The media kit PDFs are made from the page by `tools/mediakit_pdf.py` and served
at `/evolako-medija-kit-sr.pdf` / `-en.pdf` (`public/`); the Webflow PDFs are retired (`RETIRED` in `build.py`). The
B2B calculator's on-site assessment is 2.990 RSD (it still said 3.500 in its note).

**Deploy 6 (29.10.2026): the legal entity and the shop.** The data of the APR decision (26.10.2026) — ANDREI SMEKHOV PR NOVI SAD, Kopernikova 56, 21000 Novi Sad (street and number only, as on www.blokvolt.rs), MB 68853834, PIB 116047038 — is the second line of the footer legal block on every page (`<br/>` inside `.v3-legal`, its own i18n entry), the filled /kontakt line (the script that hides «[PRAVNI-PODACI…]» lines finds nothing now), the controller and the operator in the privacy policy and the terms (in force from 29.10.2026), the registry line of the media kit (and so of its PDFs) and `legalName`/`taxID`/`address` of the Organization JSON-LD of the home page (`prerender.py` keeps these keys as they are on /en/ and /ru/). The policy now also covers the charger shop shop.evolako.rs (Cloudflare Pages project `evolako-shop`: its forms reach the bot through this site's form endpoint as «Kontakt», Paket «prodavnica» / «prodavnica-firma»; Cloudflare keeps a copy of each shop enquiry for 90 days), says that the site and its forms run on Cloudflare since 28.10.2026 and that forms are checked without Turnstile. The footer column «Ponuda» links «Prodavnica punjača». **Deploy 7 (09.11.2026): the new seat.** APR registered the move of the seat to the coworking address Katolička porta 6/3, 21000 Novi Sad (Andrei 09.11.2026); every «Kopernikova 56» in site/ became «Katolička porta 6/3» (the footer line of the 39 snapshot pages, /kontakt, the policy and terms, the media kit, the JSON-LD, the EN/RU entries — their keys recomputed with `key_of`), and the media kit PDFs were rebuilt (`mediakit_pdf.py`). A later change of the seat: the same `sed` over site/ (not README/deploy.request), recompute the i18n keys, build, PDFs, build.

**B2B calculator, variant A (decision of the founders, 10.11.2026 01:45).** The preduzetnik is outside VAT and cannot reclaim the VAT on materials, so the margin 1,25 is applied to the net cost and the unrecoverable input VAT on the material share is added: `inputVat: .2`, `matShare: .6` in the calculator's config (`v: "b2b-2026-11-10"`, page `kalkulator-cene-punjaca`), shared infrastructure = net × 1,25 × (1 + 0,2 × 0,6) — +12 % against `vat: 0` of deploy 4 (29.10). The price of a spot (39.000 / 104.000, ZGRADA floor 96.000) does not change; «Cene su konačne, bez PDV-a» stays true. Every example sum of the segment pages, the calculator page and the B2B guides was recomputed with the same code (inputs and old → new: `FIX2` in `~/dev/evdb/work/FIX2/` on Andrei's Mac) and their EN/RU entries rekeyed with `key_of`; `KNOWN_NUMBERS` of the kits holds the new sums. When the preduzetnik enters VAT: `inputVat: 0` and companies get 20 % VAT on top (they deduct it) — recompute the examples the same way. **No surcharge sums (11.11.2026, release REL2).** The fixed rule is that surcharge amounts are not published, so the calculator no longer shows the separate line «Kabl od table do mesta, preko 2 m» (spots next to the board, `std`): its cost stays inside the «okvirno» total and the per-spot line, the strings `r_cable` are gone from the SR/EN/RU dictionaries, and `11.000–34.000` (the only cable-only sum) left `KNOWN_NUMBERS`, so a text that publishes it fails the kit check.

**IndexNow (since 29.10.2026, `tools/indexnow.py`):** `public/<key>.txt` is the key file (the build copies `public/*` to
the root; never over a built file). The build writes `dist/indexnow-pages.json`: every sitemap URL with a fingerprint
of its content (text, head, JSON-LD, links, images — not scripts, styles or asset names). The deploy workflow keeps the
live manifest before the upload and, after a green production smoke test, submits every URL that is new, changed or
gone to api.indexnow.org (Bing, Yandex, Seznam, Naver…; Google reads sitemap.xml). A failure is a workflow warning,
never a failed deploy. `python3 site/tools/indexnow.py diff --old <manifest>` shows what a deploy would submit;
`selftest` runs offline. Independent of the IndexNow of www.blokvolt.rs (its own key). A submission refused as a whole
(the first one, deploy 4, got 403 «SiteVerificationNotCompleted» while the new key was being verified) is not retried by
itself, because the live manifest already counts those pages: raise `VERSION` in `indexnow.py` and the next deploy
submits every URL once more (done in deploy 5).

**The BlokVolt map embed on `/mapa-punjaca`** (the "evomap" of github.com/hemptoon/blokvolt-rs, its RUNBOOK 3.25): the
tag is near the end of `snapshot/pages/mapa-punjaca.html` —
`<script src="https://www.blokvolt.rs/assets/embed/evomap-<10 hex>.js" integrity="sha384-…" crossorigin="anonymous">`.
A new build of the map: blokvolt.rs is deployed first (the new file next to the old ones), then only `src` and
`integrity` change here (the head `<style>` block "Mapa punjača — izgled (evomap)" only if `evomap.css` changed),
build + QA, a `deploy.request` line, push on the founders' word, then check the live tag and its SRI. The CSP allows
`https://www.blokvolt.rs` as a host, so a new file name needs no CSP change.

## Snapshot (what the workflow copies)

Only the GitHub runner reaches the live site, so the copy is made there and committed back to `site-migration`.

- `tools/snapshot.py` — static crawl: every page of `sitemap.xml` (+ the 404), every stylesheet, script, image, font
  and file the HTML and CSS name, robots.txt, sitemap.xml. Google Fonts is asked with a Chrome User-Agent, so the copy
  holds the variable woff2 files visitors get (they are byte-identical to `@fontsource-variable/onest` 5.3.1).
- `tools/snapshot_runtime.py` — runtime capture (Playwright 1.63.0 + its Chromium, pinned by version and sha256 in
  `tools/requirements-snapshot.txt`): every page and the 404 in the four language modes (Serbian, `?lang=en`,
  `?lang=ru`, `?lang=sr-cyrl`) at 1440 and 390 px, each load in a fresh browser; it scrolls, loads lazy images and
  saves everything the browser loads — about 180 scripts whose URLs scripts build at runtime (EN/RU dictionaries of the
  i18n engine and its loader, the cookie-consent pack, the i18n fixes) — as manifest entries `"runtime": true` with
  the pages, modes and the script that started them (`initiators`). Live services (evo-fx, the exchange-rate file,
  the BlokVolt map embed with its data and tiles) are saved as `"live": true`: QA replays them, the build never copies
  them. **Nothing is sent or counted during the capture**: non-GET requests, the visit counter, Cloudflare Web
  Analytics, Turnstile, webflow.com endpoints and analytics hosts are aborted, no form is submitted and the cookie
  banner is never answered.
- `snapshot/manifest.json` — source URL → local file, status, bytes, type, sha256, pages; `runtime` = summary of the
  capture (loads, modes, what was aborted, errors).

**Taking the final snapshot (right before the switch):** change `snapshot.request` (e.g. the date) and push to
`site-migration`, or Actions → "Site snapshot" → Run workflow. About 10 minutes. The job fails if a mode never
switched the language, if Google Fonts came without woff2, or if fewer than 50 runtime files were saved. Then
`git pull --rebase`, `python3 site/build.py`, and the three checks below. No manual fetches: the snapshot is always
the workflow's output. (`snapshot-fill/` held three GSAP files an old `.gitignore` rule had dropped; the snapshot has
them itself now, so the build no longer takes anything from there.)

## Build

`python3 site/build.py` — snapshot → `site/dist/` (never committed; standard library only; the same snapshot gives a
byte-identical dist):

- every page at its current URL (`kontakt.html` serves `/kontakt`), `<html lang="sr">` static (Cyrillic stays a
  browser mode of the Serbian page), plus `en/<slug>.html` and `ru/<slug>.html` (see "Languages"), every file under
  `/_a/<host>/<path>` with every reference rewritten
- **names of changed files**: `/_a/*` is cached as immutable for a year, so a path must never serve other bytes.
  Every copied file whose bytes the build changes (the Webflow CSS after its `url()` rewrite, `webflow.js`, the
  scripts with a rewritten CDN base or a path patch, the Google Fonts CSS — 13 files now) gets the sha256 of its new
  content in its name: `<name>.h<10 hex><ext>`, or `<name>.h<10 hex>-1.0.0.js` for the scripts that runtime URL maps
  load as `'<assetId>/<name>' + '-1.0.0.js'` (the map entries are rewritten to the new names). Unchanged copies keep
  their names — the same bytes as on the original CDN. Names and contents depend on each other (a file names the files
  it loads), so the rewrite repeats until no name moves (3 passes now); the build stops if a changed runtime file is
  loaded some other way (e.g. the engine's dictionary files, which it names by pieces — if one of them ever needs a
  patch, the engine's map has to learn the new name first)
- **runtime URLs**: scripts that build Webflow CDN URLs from a base + `<assetId>%2F<name>-1.0.0.js` get the local base
  `/_a/cdn.prod.website-files.com/<site>/<folder>/` and real slashes (no local path depends on an encoded `%2F`);
  the runtime files a built page or a copied file starts are copied; the build checks every `<assetId>/<name>` entry
  of those maps against `dist`
- **fonts**: the WebFont loader is replaced by the local Google Fonts CSS (Onest, variable woff2, one face per subset
  over weights 300–900: Latin, Latin Extended, Cyrillic, Cyrillic Extended, …), the OFL licence
  (`licenses/Onest-OFL.txt`, the licence file of `@fontsource-variable/onest` 5.3.1, whose woff2 files are the same
  bytes) next to the font files; resource hints to Webflow/Google/jsDelivr dropped
- **forms**: see below
- **`_headers`**: security headers, cache rules and a **Content-Security-Policy per page** — sha256 of each inline
  script after all rewrites, `'self'`, the live hosts the page really uses (from the runtime capture), the endpoints
  only an interaction reaches (map search/routes), `'unsafe-inline'` for styles only. `/*` (also unknown paths, which
  get `404.html`) carries the 404's policy; every page rule removes it (`! Content-Security-Policy`) and sets its own.
  Pages allows 100 rules and 2,000 characters per line; the build stops if either is exceeded (the longest policy is
  ~1,860 characters — if a page grows past the limit, move its inline scripts to files or its policy to the
  middleware)
- `_routes.json`: Functions run for pages and `/f/*`, not for `/_a/*`

Hosts the built site still uses at runtime, on purpose: `app.evolako.rs` (evo-fx, the visit counter `/s/p`,
`/zgrada/broj`, the career forms `/kr`), the Supabase public file evo-fx reads rates from, `www.blokvolt.rs` (map
embed on `/mapa-punjaca`, which itself loads MapLibre 5.24.0 from cdn.jsdelivr.net and tiles from
tiles.openfreemap.org — only the BlokVolt embed could change that, in its own repository), Cloudflare Web Analytics
(`static.cloudflareinsights.com`, loaded by the consent loader on every page), and — **only after a visitor clicks
"Dozvoli"** in the cookie banner — Google Analytics 4 and the Meta pixel, as on the Webflow site (decision
11.10.2026). The CSP allows exactly those (`CSP_CONSENT_ANALYTICS` in `build.py`, from Google's and Meta's
published lists; empty it to run with no Google/Meta at all). If Google Signals or Ads features are switched on in the
GA4 property, their hosts (`https://*.g.doubleclick.net`, `https://*.google.com`, `https://*.google.rs`) have to be
added too — mind the 2,000-character line limit. The Webflow editor and badge code inside `webflow.js` is still in the file but never runs here
(it needs `?edit` / a `*.webflow.io` domain) and the CSP blocks it.

## Languages (step 3)

On the Webflow site every page has one URL and the i18n engine (an inline script in the head) swaps Serbian text for
English or Russian in the browser, so search engines only ever see Serbian. The build now writes each page three
times: `/<slug>` (Serbian, as before), `/en/<slug>` and `/ru/<slug>` (home: `/`, `/en/`, `/ru/`), same slugs.

- **Text** — `prerender.py` applies, at build time, the dictionaries the live page really has in that language:
  `i18n/harvest.json`, the engine's final dictionaries per page and language, captured by `tools/i18n_harvest.py`
  from the snapshot replay (fixed load order, two delays; a key whose value depends on timing stops the build if a
  page uses it). Lookup, normalization and skip rules are the engine's own (`tools/i18n_selftest.py` runs the engine's
  functions in node against the Python copy). What the live site never translated (titles, meta descriptions,
  JSON-LD, a few texts) comes from `i18n/en.json` and `i18n/ru.json` — keyed by the engine's hash of the Serbian
  text, each entry with its Serbian source (the build checks the key) — and is used only where the live dictionaries
  have nothing. `i18n/keep.json` lists texts that stay as they are (brands, package names, language names, titles of
  Serbian sources …) with the reason. **The build stops** if a static text of an `/en/` or `/ru/` page has no
  translation and is not in `keep.json` (it writes `site/i18n-missing.json`, not committed; `--allow-missing` only
  for development), if an own translation uses a word the copy rules ban (atest, discount/скидка, 24/7, Plug&Charge,
  "immediately"/«сразу», "we handle the paperwork"-type phrases) or drops a number of the Serbian text.
- **Head** — static `<html lang="en|ru">`, translated `<title>`, meta description, og/twitter texts, `og:locale`
  (sr_RS / en_US / ru_RU), canonical to itself, `hreflang` sr/en/ru + `x-default` (Serbian) on all three versions,
  `og:url` of the page. JSON-LD in the page language: strings translated, page URLs and `@id`s moved to the
  language's URLs (`/#org`, `/#organization`, `/#website` and the organization's own url stay shared),
  `inLanguage` = the page language; the social image (og:image and the JSON-LD `image`) of the pages that use the
  default Webflow picture is the same design drawn with code — `og/evolako-og-<sr|en|ru>.png` (since 28.10.2026 the
  Serbian pages too: the Webflow picture names three cities, Evolako works in the whole country), by
  `tools/og_images.py` (fonts and logo from `dist`, no model; `--check` compares a rendering of the original Serbian
  text with the original), copied to `/_a/evo-og/` with the content hash in the name; the FAQPage of
  `/cesta-pitanja`, `/en/` and `/ru/cesta-pitanja` is generated
  from the questions and answers the page shows (each structured question of the Webflow embed takes the text of the
  visible `<details>` block it stands for; on the live site 5 of the 8 were worded differently). `sitemap.xml`: every page in sr, en, ru with `xhtml:link` alternates; `robots.txt`
  unchanged; the 404 stays Serbian-only. `llms.txt` (llmstxt.org, 28.10.2026) — `site/llms.txt`, written by hand in
  English and checked by the build against the built pages (links, RSD amounts, words the copy never uses); edit it
  together with the prices and pages it names.
- **Engine on `/en/`, `/ru/`** — still runs (widgets write Serbian text at runtime) but locked to the page language;
  it also consults the own translations last (`_a/evo-i18n/<lang>.<sha>.js`). Scripts that read the page path see
  the Serbian one (`window.EVO_PATH`), so the bot (`Stranica`), the visit counter, GA page paths and the career
  backend get the same values as today; `Jezik` in the forms is the page language. Internal links on `/en/` and
  `/ru/` pages point to the same language (static and at runtime).
- **Switching = navigation** — the language menu (header and footer chips) links to the same page in the other
  language; Cyrillic stays a mode of the Serbian page (`?lang=sr-cyrl`). Old links `?lang=en|ru` on a Serbian path
  get a **301** to `/en/…` or `/ru/…` from `functions/_middleware.js`, other parameters kept (`?paket=wallbox`,
  `?ref=…`); `?lang=sr-cyrl` passes. No Accept-Language or IP redirect. **A remembered choice** (`localStorage bvl`
  = en/ru, set by an earlier visit) moves a visitor who arrives on a Serbian page from outside (another site, a
  bookmark, typed) to the matching `/en/` or `/ru/` URL; clicking "Srpski" on an English or Russian page counts as
  choosing Serbian, and reload/back/forward never redirect. Reason: the URL always tells the language (shareable
  links, no Serbian URL showing English), and there is one English and one Russian rendering to maintain and test.
  Crawlers have no remembered choice, so they always get the page of the URL.
- **Updating translations** — when the live texts change: new snapshot (workflow), `python3 site/tools/i18n_harvest.py`
  (~4 min), `python3 site/build.py`; add what the build reports as missing to `i18n/en.json` / `i18n/ru.json`
  (key = `prerender.key_of(serbian text)`), build again, run the checks below.
- Scripts the build patches for this (exact strings, each applied exactly as often as expected or the build stops):
  `ENGINE_PATCHES`, `INLINE_PATCHES`, `FILE_PATCHES` in `prerender.py`. The patched copied files get a content hash
  in their names (see "Build"), so a later change to a patch reaches returning visitors.

## Forms

- `webflow.js` (local copy) posts to `/f/6ab19bf9a3bb86f8fb7bba00` instead of `https://webflow.com/api/v1/form/…`,
  so everything it did stays: field collection incl. the hidden fields the widgets add, the 5-second rule of the
  validation script, success/failure blocks (`.w-form-done` / `.w-form-fail`). Webflow's Turnstile sitekey is
  removed (it kept the real submit disabled until a Turnstile token came; the Turnstile box is gone from the forms).
- `functions/f/[site].js` (Pages Function) turns the post into exactly what Webflow's `form_submission` webhook gave
  the CRM bot and hands it over through the service binding `BOT`:
  `POST https://evolako-bot.internal/wf/<HOOK>` with
  `{"triggerType":"form_submission","payload":{"siteId":"6ab19bf9a3bb86f8fb7bba00","id":"<24 hex>","name":"<data-name>","data":{…},"submittedAt":"<ISO>","source":"evolako.rs"}}`.
  The bot does not change (it dedupes by `id`, routes by `Tip` / form name). The answer `{"code":200}` shows the
  success block; any refusal or bot error shows the failure block.
- Accepted forms: `Kontakt`, `Kviz prijava`, `Preporuka prijava`, `Prijava zgrade`, `B2B upit` (9 pages, each also
  at `/en/` and `/ru/`: same form names and fields, `Jezik` = the page language; the `Kontakt` form, which never had
  `Jezik`, gets it as a hidden field set at build time — `sr`, `en`, `ru` — so the CRM card shows in which language to
  answer); the build stops if a page has another sendable Webflow form. The home calculator ("Html Form") can never be sent. The four
  career forms keep posting to `app.evolako.rs/kr` (not Webflow forms).
- Anti-spam without secrets: Origin must be `https://www.evolako.rs` or `https://evolako.rs` (and `Sec-Fetch-Site:
  same-origin` when sent); body ≤ 32 KB, ≤ 40 fields, names ≤ 80 and values ≤ 5,000 characters; a hidden honeypot
  field `website` in every form (filled → normal-looking success, nothing forwarded); **per-IP limit, best effort: 8
  forms per 10 minutes per client IP, counted in the memory of the Cloudflare isolate** — each data center and isolate
  counts separately and forgets on restart, so it only slows a flood from one address. For a hard limit add a
  rate-limiting rule for `/f/*` in the zone (Security → WAF → Rate limiting rules, e.g. 10 requests / 10 minutes per
  IP; optional). The function never logs field values or the HOOK.
- **Source of a lead** (IZVOR, 25.12.2026): the function adds the campaign tag of the form's page (`utm_*` → fields `Izvor`,
  `Izvor tip`, `Izvor kampanja`) and hands the bot the sender's address and browser in `x-evo-visitor-ip` /
  `x-evo-visitor-ua`. The bot turns them into the visit counter's fingerprint of the day, finds today's page views and
  writes only the source and the landing page into the lead. The policy says so (section 1, «Odakle dolaze upiti»).

**What the founder sets in the Pages project (Settings → Variables and Secrets / Bindings), Production:**

| name | kind | value |
|---|---|---|
| `BOT` | service binding | the CRM bot worker (the one Webflow's webhook reached) |
| `HOOK` | secret (encrypted) | the bot's own `HOOK` value, the part after `/wf/` in the webhook URL (≥ 16 characters) |
| `FORMS_ALLOW_PREVIEW` | variable, optional | `1` only for a deliberate end-to-end test on a `*.pages.dev` preview — those forms then reach the real bot; remove afterwards |

Without `BOT` or `HOOK` every form shows the failure block (nothing is lost silently).

## Checks (all local, nothing leaves the machine)

- `node site/tools/forms_unit.mjs` — the endpoint with a fake bot: payload format, decoding, origin rules, limits,
  honeypot, missing configuration, bot answers, per-IP limit, no HOOK or field value in logs.
- `python3 site/tools/forms_e2e.py` — every sendable form in Chromium on `wrangler pages dev` (real Functions
  runtime, `_headers` with the CSP) with `tools/fake_bot/worker.js` as `BOT` and a fake HOOK; the same steps on the
  original page with the Webflow POST caught in the browser; asserts the exact JSON the bot gets equals what Webflow
  got (plus `Paket`, referral code, quiz, B2B `Segment`/`Kalk`, building fields), the success blocks, that the home
  calculator never sends, that an invalid referral code blocks, the honeypot, and the refused origin. Needs wrangler
  (`WRANGLER=<binary>` or `npx --yes wrangler@4.151.0`).
- `python3 site/tools/qa_dist.py --shots <folder outside the repo> [--shard 1/2]` — every page + 404 × 1440/390 ×
  4 versions (Serbian, Serbian Cyrillic, `/en/`, `/ru/`): status, `<html lang>`, console errors, failed local
  requests, CSP violations (the `_headers` rules applied as Pages applies them), requests to forbidden hosts (Webflow,
  its CDNs, Google Fonts/ajax, jsDelivr; the BlokVolt embed's own requests are listed apart), links incl. canonical
  and hreflang, app links with the page's `?lang=`, fonts, JSON-LD (parses; FAQPage = visible FAQ), Serbian left on
  `/en/` and `/ru/` (texts the BlokVolt map embed renders from its own data — station names, addresses — and texts
  inside an element marked `lang="sr"` — the assembly templates — are listed apart), and text + pixels against the original page replayed from the snapshot in the same language
  (`?lang=`); a text difference counts as explained only where an own translation, a load-timing variant or the
  hidden legal-data placeholder turns the original's words into exactly the built ones. Then interactions: language switching by both menus on five pages, the `?lang=` redirects, the
  remembered choice, back/forward, Cyrillic (also when chosen on an /en/ or /ru/ page and reloaded), cookie banner, A4
  notice, map search, the map's station card (its network logo from www.blokvolt.rs must pass the CSP).
  `--merge part*.json` joins shards.
- `python3 site/tools/compare_builds.py --old <dist built from the previous commit>` — the Serbian pages and every
  other file equal the earlier build except for exactly the step-3 changes (engine/script patches, language menu as
  links, hreflang, `_headers`, `sitemap.xml`, new `en/`, `ru/`, `_a/evo-i18n/`).
- `python3 site/tools/i18n_selftest.py` — the prerender's copy of the engine's text functions equals the engine.
- `python3 site/tools/indexnow.py selftest` — IndexNow offline: the fingerprint ignores renamed assets and sees text,
  JSON-LD, canonical and image changes; the diff (new, changed, gone), the payload, batches of 10.000, the key file in
  `public/` and `dist/`, the manifest = the sitemap URLs with the fingerprints of the built pages.
- `node site/tools/middleware_unit.mjs` — the `?lang=` redirects (parameters kept, `sr-cyrl` untouched, GET/HEAD only),
  the bare domain → www and the noindex header.
- `python3 site/tools/diff_builds.py --old <earlier dist> --expect <pattern> …` — for every later change: what the new
  build changes against an earlier one, with the content hash taken out of names and contents (a file that only moved
  because a file it names moved does not count); exit code 1 if a file outside the `--expect` patterns differs.
- `site/functions/_middleware.js` — 301 for old `?lang=en|ru` links (see "Languages"); 301 from the bare domain
  evolako.rs to the same path on https://www.evolako.rs (GET/HEAD; one step with the `?lang=` target);
  `X-Robots-Tag: noindex, nofollow` on every host except www.evolako.rs and evolako.rs. Pages project: root directory `site`, output `dist` (`wrangler pages deploy dist` must run from `site/`,
  so that `functions/` is picked up). Rocket Loader must stay off for evolako.rs: it rewrites the script tags and the
  CSP hashes would no longer match.
