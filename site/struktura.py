"""Structure of www.evolako.rs since 01.12.2026.

Owner's word (01.12.2026 21:10): the shop must be far more visible than the guides; the guides, the FAQ and the contact
link leave the header bar; the home page is rebuilt around the ways to buy, for conversion. Before it the header had
seven items (Usluga, Vodiči, Cene, Mapa punjača, FAQ, Kontakt + the shop link of the same day) and the home page
mentioned the shop in one small band.

What this module does to the pages of the Webflow snapshot and to the pages built on them (build.py calls apply() as
the first step of build_page, so everything after it — links, translations, CSP — sees the new markup):

  every page with the mega nav
    * the bar: Prodavnica (shop.evolako.rs, with a «Novo» tag) · Ugradnja ▾ · Za firme i zgrade ▾ · Pomoć ▾;
    * three panels: «Ugradnja» (packages and prices, how it works, installation only, cities, car models, calculator,
      subscription + the «Proveri svoju garažu» card), «Za firme i zgrade» (the B2B pages by segment), «Pomoć» (FAQ,
      contact, charger map, four guides for choosing a charger, all guides, news);
    * the footer column «Podrška» gets Vodiči and Novosti (the header no longer lists them in the bar).

  the home page
    * hero: one line that names both ways (with installation / the charger alone), the second button opens the shop,
      the map link leaves the hero (the map is in «Pomoć» and in the footer);
    * new «ways» cards right under the hero: the charger alone (shop), a charger with installation (packages),
      installation only — each with its lowest price — and a line for buildings and companies;
    * new shop showcase: three chargers of the shop with photo, facts, price and delivery line (site/data/shop-izlog.json,
      kept in step with the shop by hand in the same release) and the shop's categories;
    * order: hero · ways · shop · prices · how it works · what you get · subscription (short; the full text is on
      /paketi-i-cene#pretplata) · numbers · why · calculator · who it is for · why Evolako · FAQ · final call;
    * the photo strip is dropped, the final call gets a second button (the shop).

The Serbian texts are here; their EN/RU are in site/i18n/en.json and ru.json (the build reports a text left without a
translation). Prices never differ by language (39.000 RSD on every language of the site).
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
IZLOG = os.path.join(HERE, 'data', 'shop-izlog.json')
SHOP = 'https://shop.evolako.rs/'


class StrukturaError(ValueError):
    pass


# ------------------------------------------------------------------------------------------------ helpers
_TOK = {}


def _end(text, start, tag):
    """Index right after the element whose start tag begins at `start` (balanced; scripts, styles and comments are
    skipped as a whole)."""
    tok = _TOK.get(tag)
    if tok is None:
        tok = _TOK[tag] = re.compile(r'<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<(/?)%s\b[^>]*>' % tag,
                                     re.S)
    depth = 0
    for m in tok.finditer(text, start):
        if m.group(1) is None:                    # a script, a style or a comment
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    raise StrukturaError('unbalanced <%s> from %r' % (tag, text[start:start + 60]))


def _block(text, marker, tag='div', page='?'):
    """(start, end) of the one element that starts with `marker`."""
    if text.count(marker) != 1:
        raise StrukturaError('%s: expected one %r, found %d' % (page, marker, text.count(marker)))
    a = text.index(marker)
    return a, _end(text, a, tag)


def _sub_once(text, old, new, page, what):
    if text.count(old) != 1:
        raise StrukturaError('%s: %s — expected once, found %d' % (page, what, text.count(old)))
    return text.replace(old, new, 1)


def _cur(href, page):
    """Markup of Webflow's «current page» link."""
    slug = '' if page == 'index' else page
    return ' aria-current="page"' if href == '/' + slug and slug else ''


# ------------------------------------------------------------------------------------------------ header
def _plink(href, title, desc, page):
    return ('<li data-menu-fade=""><a href="%s"%s class="mega-nav__panel-link"><span class="mega-nav__panel-link-text">'
            '%s</span><span class="mega-nav__panel-link-desc">%s</span></a></li>' % (href, _cur(href, page), title, desc))


def _pcol(label, links, page, colored=False):
    return ('<div data-menu-fade="" class="mega-nav__panel-col%s"><span data-menu-fade="" class="mega-nav__panel-label">'
            '%s</span><ul role="list" class="mega-nav__panel-list">%s</ul></div>'
            % (' is--colored' if colored else '', label, ''.join(_plink(h, t, d, page) for h, t, d in links)))


def _panel(name, label, cols):
    return ('<div data-panel-state="" aria-label="%s" role="region" data-nav-content="%s" class="mega-nav__dropdown-panel">'
            '<div class="mega-nav__dropdown-inner">%s</div></div>' % (label, name, ''.join(cols)))


def _drop(name, label, chevron):
    return ('<li data-nav-list-item=""><button type="button" data-dropdown-toggle="%s" aria-expanded="false" '
            'aria-haspopup="true" class="mega-nav__bar-link is--dropdown"><span class="mega-nav__bar-link-label">%s</span>'
            '%s</button></li>' % (name, label, chevron))


UGRADNJA_1 = ('Punjač sa ugradnjom', [
    ('/paketi-i-cene', 'Paketi i cene', 'Start, Wallbox 11 kW i Zgrada — konačne cene'),
    ('/#kako', 'Kako radi', 'Tri koraka, manje od 7 dana'),
    ('/#komplet', 'Šta dobijaš', 'Punjač i osnovna ugradnja, MID brojilo po izboru, besplatni šabloni papira'),
    ('/samo-ugradnja-punjaca', 'Samo ugradnja', 'Imaš punjač? Ugradnja od 24.000 RSD'),
    ('/ugradnja-punjaca', 'Ugradnja po gradovima', 'Beograd, Novi Sad, Niš i cela Srbija'),
])
UGRADNJA_2 = ('Cene i ušteda', [
    ('/#kalkulator', 'Kalkulator uštede', 'Koliko štediš kad puniš kod kuće'),
    ('/kucni-punjac-po-modelu', 'Punjač po modelu auta', 'Tesla, BYD, VW, Renault i drugi modeli'),
    ('/paketi-i-cene#pretplata', 'Pretplata', 'Obračun, nadzor i prioritetni servis'),
])
FIRME_1 = ('Stambene zgrade', [
    ('/punjaci-za-stambene-zgrade', 'Stambene zgrade i upravnici', 'Šabloni za skupštinu i obračun po MID brojilu'),
    ('/punjaci-za-novogradnju', 'Novogradnja i investitori', 'Trasa i kutija kod svakog mesta dok se zgrada gradi'),
    ('/prijavi-zgradu', 'Prijavi zgradu', 'Kad se prijavi pet stanara — procena garaže'),
    ('/sabloni-za-skupstinu', 'Šabloni za skupštinu', 'Pet besplatnih šablona papira'),
])
FIRME_2 = ('Firme i objekti', [
    ('/punjaci-za-hotele', 'Hoteli i apartmani', 'Gosti pune preko noći, trošak po mestu'),
    ('/punjaci-za-parking-garaze', 'Garaže i parkinzi', 'Svaki korisnik plaća struju po svom brojilu'),
    ('/punjaci-za-sluzbena-vozila', 'Firme i službena vozila', 'Punjenje kod kuće zaposlenog ili na parkingu firme'),
    ('/punjaci-za-auto-salone', 'Auto saloni', 'Kućno punjenje za kupce električnih automobila'),
])
FIRME_3 = ('Sve za firme i zgrade', [
    ('/punjaci-za-firme', 'Za firme i zgrade', 'Hoteli, garaže, novogradnja i stambene zgrade'),
    ('/kalkulator-cene-punjaca', 'Kalkulator cene po mestu', 'Za zgradu, hotel ili firmu'),
    (SHOP + 'za-firme/', 'Prodavnica za firme', 'DC punjači i veće količine'),
])
POMOC_1 = ('Podrška', [
    ('/cesta-pitanja', 'Česta pitanja', 'Cene, zgrada, struja i bezbednost'),
    ('/kontakt', 'Kontakt', 'Piši nam — javljamo se u roku od 48 h'),
    ('/mapa-punjaca', 'Mapa punjača', 'Javni punjači u Srbiji, sa cenama'),
])
POMOC_2 = ('Vodiči', [
    ('/punjenje-elektricnog-automobila-kod-kuce', 'Punjenje električnog auta kod kuće', 'Šta ti treba i koliko košta'),
    ('/punjac-11-ili-22-kw', 'Punjač od 11 ili 22 kW kod kuće', 'Koliko snage ti zaista treba'),
    ('/wallbox-sa-kablom-ili-uticnicom', 'Wallbox sa kablom ili sa utičnicom',
     'Po čemu se razlikuju i koji je za tvoju garažu'),
    ('/mid-brojilo-za-punjac', 'MID brojilo za punjač', 'Kako se struja obračunava sa zgradom'),
])
POMOC_3 = ('Svi vodiči', [
    ('/vodici', 'Otvori sve vodiče', 'Punjenje kod kuće i u zgradi'),
    ('/novosti', 'Novosti', 'Cene struje, propisi i novo u Evolako'),
])

NAV_CSS = (
    '<style id="ev2-nav">'
    '.ev2-new{display:inline-flex;align-items:center;margin-left:.6em;padding:.2em .6em;border-radius:999px;'
    'background:#2E6BFF;color:#fff;font-size:.6875em;font-weight:700;letter-spacing:.04em;line-height:1.4;'
    'text-transform:uppercase;white-space:nowrap}'
    # 992–1099 px: the bar is the narrowest there (RU is the longest) — no tag, tighter items
    '@media (min-width:992px) and (max-width:1099px){.ev2-new{display:none}'
    '.mega-nav__bar-list:not(.is--actions){gap:4px}'
    '.mega-nav__bar-list:not(.is--actions) .mega-nav__bar-link{padding-left:.45em;padding-right:.45em}}'
    '</style>'
)


def header(page, text, counts):
    """The bar and the panels of the mega nav; pages without it (the 404 template has its own) are left."""
    bar = '<ul role="list" class="mega-nav__bar-list">'
    if bar not in text:
        return text
    if 'data-dropdown-toggle="firme"' in text:
        raise StrukturaError('%s: the header is already rebuilt' % page)
    m = re.search(r'<button type="button" data-dropdown-toggle="usluga"[^>]*>.*?(<svg\b.*?</svg>)\s*</button>', text,
                  re.S)
    if not m:
        raise StrukturaError('%s: the chevron of the «Usluga» button is not found' % page)
    chev = m.group(1)
    a, b = _block(text, bar, 'ul', page)
    new_bar = (bar
               + '<li data-nav-list-item=""><a href="%s" class="mega-nav__bar-link">'
                 '<span class="mega-nav__bar-link-label">Prodavnica</span><span class="ev2-new">Novo</span></a></li>' % SHOP
               + _drop('usluga', 'Ugradnja', chev) + _drop('firme', 'Za firme i zgrade', chev)
               + _drop('vodici', 'Pomoć', chev) + '</ul>')
    text = text[:a] + new_bar + text[b:]
    # panels: «usluga» keeps its card column (photo + «Proveri svoju garažu»)
    ua, ub = _block(text, '<div data-panel-state="" aria-label="Usluga" role="region" data-nav-content="usluga" '
                          'class="mega-nav__dropdown-panel">', 'div', page)
    old = text[ua:ub]
    ca = old.find('<div data-menu-fade="" class="mega-nav__panel-col is--colored has--card">')
    if ca < 0:
        raise StrukturaError('%s: the card column of the «Usluga» panel is not found' % page)
    card = old[ca:_end(old, ca, 'div')]
    usluga = _panel('usluga', 'Ugradnja', [_pcol(*UGRADNJA_1, page=page), _pcol(*UGRADNJA_2, page=page), card])
    firme = _panel('firme', 'Za firme i zgrade', [_pcol(*FIRME_1, page=page), _pcol(*FIRME_2, page=page),
                                                  _pcol(*FIRME_3, page=page, colored=True)])
    text = text[:ua] + usluga + firme + text[ub:]
    va, vb = _block(text, '<div data-panel-state="" aria-label="Vodiči" role="region" data-nav-content="vodici" '
                          'class="mega-nav__dropdown-panel">', 'div', page)
    pomoc = _panel('vodici', 'Pomoć', [_pcol(*POMOC_1, page=page), _pcol(*POMOC_2, page=page),
                                       _pcol(*POMOC_3, page=page, colored=True)])
    text = text[:va] + pomoc + text[vb:]
    text = _sub_once(text, '</head>', NAV_CSS + '</head>', page, '</head>')
    counts['header'] = counts.get('header', 0) + 1
    return text


def footer(page, text, counts):
    """Vodiči and Novosti in the footer column «Podrška» (after the FAQ link)."""
    m = re.search(r'<div class="v3-fcol"><div>Podrška</div>.*?</div>', text, re.S)
    if not m or '<a href="/vodici"' in m.group(0):
        return text
    # on /cesta-pitanja the link carries Webflow's «current page» attributes
    faq = re.search(r'<a href="/cesta-pitanja"[^>]*>Česta pitanja</a>', m.group(0))
    if not faq:
        raise StrukturaError('%s: the footer column «Podrška» has no FAQ link' % page)
    col = (m.group(0)[:faq.end()] + '<a href="/vodici"%s>Vodiči</a><a href="/novosti"%s>Novosti</a>'
           % (_cur('/vodici', page), _cur('/novosti', page)) + m.group(0)[faq.end():])
    counts['footer'] = counts.get('footer', 0) + 1
    return text[:m.start()] + col + text[m.end():]


# ------------------------------------------------------------------------------------------------ home page
def izlog():
    with open(IZLOG, encoding='utf-8') as f:
        d = json.load(f)
    for it in d['items']:
        for k in ('id', 'img', 'brand', 'name', 'facts', 'price', 'lead'):
            if not it.get(k):
                raise StrukturaError('%s: item %r has no %s' % (IZLOG, it.get('id'), k))
        if not os.path.isfile(os.path.join(HERE, 'public', it['img'])):
            raise StrukturaError('%s: the photo site/public/%s is missing' % (IZLOG, it['img']))
    if not re.fullmatch(r'\d{1,3}(\.\d{3})*', d.get('from_price', '')):
        raise StrukturaError('%s: from_price is not a price like 69.900' % IZLOG)
    return d


HOME_CSS = (
    '<style id="ev2-home">'
    # hero: room for the cards that overlap its lower edge
    'html body .v2-page.ev2 .v3-hero{padding-bottom:176px}'
    '.ev2-ways{position:relative;z-index:3;margin-top:-112px}'
    '.ev2-sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);'
    'white-space:nowrap;border:0}'
    '.ev2-wgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}'
    '.ev2-w{display:flex;flex-direction:column;gap:10px;min-width:0;padding:30px 30px 26px;border-radius:24px;'
    'background:#fff;border:1px solid var(--line);color:var(--ink);text-decoration:none;'
    'box-shadow:0 34px 60px -38px rgba(11,18,32,.5);transition:transform .15s,box-shadow .15s}'
    '.ev2-w:first-child{border-radius:56px 24px 24px 24px}.ev2-w:last-child{border-radius:24px 24px 56px 24px}'
    '.ev2-w:hover{transform:translateY(-3px);box-shadow:0 40px 64px -36px rgba(11,18,32,.55)}'
    '.ev2-wl{font-size:12.5px;font-weight:800;letter-spacing:.15em;text-transform:uppercase;color:#1D4FD0}'
    '.ev2-wt{font-size:26px;font-weight:800;letter-spacing:-.02em;line-height:1.1}'
    '.ev2-wd{font-size:15px;line-height:1.5;color:var(--mut)}'
    '.ev2-wf{display:flex;flex-direction:column;align-items:flex-start;gap:14px;margin-top:auto;padding-top:14px}'
    '.ev2-wp{font-size:21px;font-weight:800;letter-spacing:-.02em;white-space:nowrap}'
    '.ev2-wa{display:inline-flex;align-items:center;gap:7px;min-height:44px;padding:0 20px;border-radius:999px;'
    'border:1px solid rgba(13,17,26,.22);font-size:14.5px;font-weight:700;white-space:nowrap}'
    '.ev2-w.is-shop .ev2-wa{background:#2E6BFF;border-color:#2E6BFF;color:#fff}'
    '.ev2-b2b{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:4px 12px;margin-top:26px;'
    'font-size:15.5px;color:var(--mut)}'
    '.ev2-b2b a{font-weight:700;color:#1D4FD0;text-decoration:none}.ev2-b2b a:hover{text-decoration:underline}'
    # shop showcase
    '.ev2-shop{padding:clamp(72px,9vw,120px) 0 clamp(88px,11vw,148px)}'
    '.ev2-sh{display:flex;align-items:flex-end;justify-content:space-between;gap:20px 32px;flex-wrap:wrap}'
    '.ev2-sh p{color:var(--mut);font-size:16.5px;line-height:1.55;margin:20px 0 0;max-width:58ch}'
    '.ev2-sall{display:inline-flex;align-items:center;min-height:50px;padding:0 26px;border-radius:999px;'
    'background:var(--ink);color:#fff;font-size:14.5px;font-weight:700;text-decoration:none;white-space:nowrap;'
    'transition:transform .15s}.ev2-sall:hover{transform:translateY(-2px)}'
    '.ev2-sgrid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px;margin-top:52px}'
    '.ev2-p{display:flex;flex-direction:column;min-width:0;background:#fff;border:1px solid var(--line);'
    'border-radius:24px;overflow:hidden;color:var(--ink);text-decoration:none;transition:transform .15s}'
    '.ev2-p:first-child{border-radius:56px 24px 24px 24px}.ev2-p:hover{transform:translateY(-3px)}'
    '.ev2-pi{display:block;aspect-ratio:1/1;background:linear-gradient(180deg,#F3F6FB 0%,#E4EAF4 100%)}'
    '.ev2-pi img{display:block;width:100%;height:100%;object-fit:contain;padding:8%}'
    '.ev2-pb{display:flex;flex-direction:column;gap:6px;flex:1;padding:20px 22px 22px}'
    '.ev2-pbr{font-size:12px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}'
    '.ev2-pn{font-size:17px;font-weight:700;line-height:1.28;letter-spacing:-.01em}'
    '.ev2-pf{display:flex;flex-wrap:wrap;gap:6px;margin-top:4px}'
    '.ev2-pf span{padding:4px 10px;border-radius:999px;background:var(--paper);font-size:12.5px;font-weight:600;'
    'color:#3F4552;white-space:nowrap}'
    '.ev2-pr{display:flex;align-items:flex-end;justify-content:space-between;gap:12px;margin-top:auto;padding-top:16px}'
    '.ev2-pr>span:first-child{display:flex;flex-direction:column;gap:4px;min-width:0}'
    '.ev2-pp{font-size:23px;font-weight:800;letter-spacing:-.02em;white-space:nowrap}'
    '.ev2-pld{font-size:13px;color:var(--mut)}'
    '.ev2-pgo{flex:none;width:42px;height:42px;border-radius:50%;border:1px solid rgba(13,17,26,.2);display:grid;'
    'place-items:center;font-size:17px;font-weight:700;transition:background .15s,color .15s,border-color .15s}'
    '.ev2-p:hover .ev2-pgo{background:#2E6BFF;border-color:#2E6BFF;color:#fff}'
    '.ev2-cats{display:flex;flex-direction:column;min-width:0;padding:30px 26px 24px;border-radius:24px 24px 56px 24px;'
    'background:var(--night);color:#fff}'
    '.ev2-cats>div{font-size:21px;font-weight:800;letter-spacing:-.02em;margin-bottom:10px}'
    '.ev2-cats a{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:14px 0;'
    'border-bottom:1px solid var(--lined);color:#fff;font-size:15.5px;font-weight:600;text-decoration:none}'
    '.ev2-cats a::after{content:"\\2192";color:#8FB0FF;transition:transform .15s}'
    '.ev2-cats a:hover::after{transform:translateX(3px)}'
    '.ev2-cats a.ev2-help{margin-top:auto;padding:18px 0 0;border:0;color:#8FB0FF;font-size:14.5px}'
    # subscription, short
    '.ev2-sub{padding:0}'
    '.ev2-subbox{display:grid;grid-template-columns:minmax(0,5fr) minmax(0,6fr);gap:28px 56px;align-items:center;'
    'padding:40px 44px;border-radius:24px;background:var(--paper2)}'
    '.v2-page .ev2-subh{font-size:clamp(24px,2.5vw,32px);line-height:1.15;letter-spacing:-.02em;margin:14px 0 0}'
    '.ev2-subbox p{color:var(--mut);font-size:15.5px;line-height:1.55;margin:14px 0 0}'
    '.ev2-sublink{display:inline-block;margin-top:18px;font-size:15px;font-weight:700;color:#1D4FD0;'
    'text-decoration:none}.ev2-sublink:hover{text-decoration:underline}'
    '.ev2-sublist{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:14px 26px}'
    '.ev2-sublist li{position:relative;padding-left:30px;font-size:15.5px;font-weight:600;line-height:1.35}'
    '.ev2-sublist li::before{content:"\\2713";position:absolute;left:0;top:1px;width:20px;height:20px;border-radius:50%;'
    'background:#2E6BFF;color:#fff;font-size:11.5px;font-weight:800;line-height:20px;text-align:center}'
    # final call: two buttons
    '.ev2 .v3-ctab{display:flex;flex-wrap:wrap;justify-content:center;gap:14px}'
    'html body .ev2 .v3-ctab a.ev2-cta2{background:transparent;color:#fff;border:1px solid rgba(255,255,255,.34);'
    'box-shadow:none}'
    '@media (max-width:1099px){.ev2-sgrid{grid-template-columns:repeat(2,minmax(0,1fr))}'
    '.ev2-wt{font-size:23px}.ev2-w{padding:26px 24px 22px}}'
    '@media (max-width:991px){.ev2-subbox{grid-template-columns:1fr;padding:32px 28px}}'
    '@media (max-width:899px){html body .v2-page.ev2 .v3-hero{padding-bottom:104px}.ev2-ways{margin-top:-72px}'
    '.ev2-wgrid{grid-template-columns:1fr;gap:12px}'
    '.ev2-w,.ev2-w:first-child,.ev2-w:last-child{padding:22px 22px 20px;border-radius:22px;gap:8px}'
    '.ev2-w:first-child{border-radius:40px 22px 22px 22px}.ev2-w:last-child{border-radius:22px 22px 40px 22px}'
    '.ev2-wf{padding-top:8px;gap:12px}.ev2-b2b{margin-top:20px;font-size:15px;text-align:center}}'
    '@media (max-width:767px){'
    '.ev2-sh{align-items:flex-start}.ev2-sall{display:none}'
    '.ev2-sgrid{display:flex;gap:12px;margin:32px -18px 0;padding:0 18px 4px;overflow-x:auto;'
    'scroll-snap-type:x mandatory;scroll-padding-left:18px;-webkit-overflow-scrolling:touch;scrollbar-width:none}'
    '.ev2-sgrid::-webkit-scrollbar{display:none}'
    '.ev2-p,.ev2-cats{flex:0 0 74%;scroll-snap-align:start}'
    '.ev2-p:first-child{border-radius:40px 22px 22px 22px}.ev2-cats{border-radius:22px 22px 40px 22px}'
    '.ev2-sublist{grid-template-columns:1fr}.ev2-subbox{padding:28px 22px}}'
    '</style>'
)


def _ways(d):
    return (
        '<div class="ev2-ways"><div class="w3"><h2 class="ev2-sr">Šta ti treba?</h2><div class="ev2-wgrid">'
        '<a class="ev2-w is-shop" href="%(shop)s"><span class="ev2-wl">Prodavnica</span>'
        '<span class="ev2-wt">Samo punjač</span>'
        '<span class="ev2-wd">Biraš model, a kurir ga donosi na tvoju adresu. Dostava po Srbiji je besplatna.</span>'
        '<span class="ev2-wf"><span class="ev2-wp">od %(from)s RSD</span><span class="ev2-wa">Otvori prodavnicu</span>'
        '</span></a>'
        '<a class="ev2-w" href="#cene"><span class="ev2-wl">Najtraženije</span>'
        '<span class="ev2-wt">Punjač sa ugradnjom</span>'
        '<span class="ev2-wd">Pojačana utičnica ili wallbox 11 kW sa osnovnom ugradnjom pored razvodne table. '
        'Cena je konačna.</span>'
        '<span class="ev2-wf"><span class="ev2-wp">od 39.000 RSD</span><span class="ev2-wa">Pogledaj pakete</span></span></a>'
        '<a class="ev2-w" href="/samo-ugradnja-punjaca"><span class="ev2-wl">Imaš punjač?</span>'
        '<span class="ev2-wt">Samo ugradnja</span>'
        '<span class="ev2-wd">Ugrađujemo wallbox koji već imaš: pored razvodne table, do 2 m kabla, sa FID zaštitom i '
        'automatskim osiguračem.</span>'
        '<span class="ev2-wf"><span class="ev2-wp">od 24.000 RSD</span><span class="ev2-wa">Kako ide ugradnja</span></span></a>'
        '</div><div class="ev2-b2b"><span>Zgrada, hotel, garaža ili firma?</span>'
        '<a href="/punjaci-za-firme">Rešenja za firme i zgrade →</a></div></div></div>'
    ) % {'shop': SHOP, 'from': d['from_price']}


def _shop(d):
    cards = []
    for it in d['items']:
        cards.append(
            '<a class="ev2-p" href="%s%s/"><span class="ev2-pi"><img src="/%s" alt="" width="720" height="720" '
            'loading="lazy" decoding="async"/></span><span class="ev2-pb"><span class="ev2-pbr">%s</span>'
            '<span class="ev2-pn">%s</span><span class="ev2-pf">%s</span><span class="ev2-pr"><span>'
            '<span class="ev2-pp">%s RSD</span><span class="ev2-pld">%s</span></span>'
            '<span class="ev2-pgo" aria-hidden="true">\u2192</span></span></span></a>'
            % (SHOP, it['id'], it['img'], it['brand'], it['name'],
               ''.join('<span>%s</span>' % f for f in it['facts']), it['price'], it['lead']))
    cats = ('<div class="ev2-cats"><div>Cela ponuda</div>'
            '<a href="%(s)skucni-punjaci/">Kućni punjači</a><a href="%(s)sprenosni-punjaci/">Prenosni punjači</a>'
            '<a href="%(s)skablovi-i-oprema/">Kablovi i oprema</a><a href="%(s)sdc-punjaci/">DC punjači za firme</a>'
            '<a class="ev2-help" href="%(s)sizbor-punjaca/">Pomoć pri izboru punjača</a></div>' % {'s': SHOP})
    return (
        '<div id="prodavnica" class="ev2-shop"><div class="w3"><div class="ev2-sh"><div>'
        '<div class="v3-kick">Prodavnica</div><h2>Punjači sa besplatnom dostavom</h2>'
        '<p>Kućni i prenosni punjači, kablovi i oprema. Ugradnju možeš dodati uz porudžbinu — od 24.000 RSD.</p></div>'
        '<a class="ev2-sall" href="%s">Svi punjači i oprema</a></div>'
        '<div class="ev2-sgrid">%s%s</div></div></div>' % (SHOP, ''.join(cards), cats))


SUB = (
    '<div id="pretplata" class="ev2-sub"><div class="w3"><div class="ev2-subbox"><div>'
    '<div class="v3-kick">Pretplata po izboru</div>'
    '<h2 class="ev2-subh">990 RSD mesečno, prva 2 meseca 0 RSD</h2>'
    '<p>Komplet radi i bez pretplate, a ugovorne obaveze nema. Sa pretplatom dobijaš:</p>'
    '<a class="ev2-sublink" href="/paketi-i-cene#pretplata">Šta pokriva pretplata →</a></div>'
    '<ul class="ev2-sublist"><li>Mesečni obračun + izveštaj</li><li>Nadzor sa alarmima</li><li>Prioritetni servis</li>'
    '<li>Zimska provera</li><li>Produžena garancija</li><li>Prenos i primopredaja</li></ul>'
    '</div></div></div>'
)

HERO_P_OLD = ('<p>Pojačana utičnica sa MID brojilom ili wallbox 11 kW (MID po izboru) i mesečni obračun do dinara — '
              'legalno i do 10× jeftinije od javnog punjenja.</p>')
HERO_P_NEW = ('<p>Kućni punjač sa ugradnjom ili samo punjač iz prodavnice. MID brojilo i mesečni obračun do dinara — '
              'legalno i do 10× jeftinije od javnog punjenja.</p>')
HERO_CTA_OLD = '<a href="#kalkulator">Izračunaj uštedu</a>'
HERO_CTA_NEW = '<a href="%s">Otvori prodavnicu</a>' % SHOP
HERO_TRUST_OLD = ('<div class="v3-htrust"><div>MID brojilo</div><div>Šabloni za skupštinu i vlasnika</div>'
                  '<div>Od 39.000 RSD, konačna cena</div></div>')
HERO_TRUST_NEW = ('<div class="v3-htrust"><div>Od 39.000 RSD, konačna cena</div><div>Besplatna dostava</div>'
                  '<div>MID brojilo</div></div>')
CTA_OLD = '<div class="v3-ctab"><a href="/proveri-svoju-garazu">Proveri svoju garažu</a></div>'
CTA_NEW = ('<div class="v3-ctab"><a href="/proveri-svoju-garazu">Proveri svoju garažu</a>'
           '<a class="ev2-cta2" href="%s">Otvori prodavnicu</a></div>' % SHOP)

FAQ_SHOP = ('<details><summary>Mogu li da kupim samo punjač, bez ugradnje?</summary><p>Možeš. U prodavnici su kućni i '
            'prenosni punjači, kablovi i oprema, a dostava po Srbiji je besplatna. Ugradnju možeš dodati uz porudžbinu — '
            'od 24.000 RSD.</p></details>')

# the sections of the home page as the snapshot has them, in its order
SECTIONS = [
    ('hero', '<div class="v3-hero">'), ('stats', '<div class="v3-stats">'), ('prob', '<div class="v3-prob">'),
    ('kako', '<div id="kako" class="v3-kako">'), ('komp', '<div id="komplet" class="v3-komp">'),
    ('cene', '<div id="cene" class="v3-cene">'), ('sub', '<div id="pretplata" class="bv-sub">'),
    ('kalk', '<div id="kalkulator" class="v3-kalk">'), ('zk', '<div id="za-koga" class="v3-zk">'),
    ('zb', '<div class="v3-zb">'), ('strip', '<div class="v3-strip">'), ('faq', '<div id="faq" class="v3-faq">'),
    ('cta', '<div class="v3-cta">'),
]
ORDER = ['hero', 'ways', 'shop', 'cene', 'kako', 'komp', 'sub', 'stats', 'prob', 'kalk', 'zk', 'zb', 'faq', 'cta']


def home(page, text, counts):
    d = izlog()
    # the sections must be there, one after another, exactly as the snapshot has them
    spans = {}
    for name, marker in SECTIONS:
        spans[name] = _block(text, marker, 'div', page)
    names = [n for n, _ in SECTIONS]
    for prev, nxt in zip(names, names[1:]):
        if spans[prev][1] != spans[nxt][0]:
            raise StrukturaError('home: something stands between the sections %s and %s' % (prev, nxt))
    part = {n: text[a:b] for n, (a, b) in spans.items()}
    hero = part['hero']
    hero = _sub_once(hero, HERO_P_OLD, HERO_P_NEW, page, 'the hero paragraph')
    hero = _sub_once(hero, HERO_CTA_OLD, HERO_CTA_NEW, page, 'the second hero button')
    hero = _sub_once(hero, HERO_TRUST_OLD, HERO_TRUST_NEW, page, 'the hero check marks')
    ma, mb = _block(hero, '<a href="/mapa-punjaca" class="v3-hmap">', 'a', page)
    part['hero'] = hero[:ma] + hero[mb:]
    part['ways'], part['shop'], part['sub'] = _ways(d), _shop(d), SUB
    part['cta'] = _sub_once(part['cta'], CTA_OLD, CTA_NEW, page, 'the final call button')
    # the price cards are the packages with installation: say so above them (the shop's prices stand right before)
    part['cene'] = _sub_once(part['cene'], '<div class="v3-kick">Cenovnik</div>',
                             '<div class="v3-kick">Punjač sa ugradnjom</div>', page, 'the label of the price cards')
    part['faq'] = _sub_once(part['faq'], '</details></div><div class="v3-fcta">',
                            '</details>' + FAQ_SHOP + '</div><div class="v3-fcta">', page, 'the end of the FAQ list')
    a, b = spans['hero'][0], spans['cta'][1]
    text = text[:a] + ''.join(part[n] for n in ORDER) + text[b:]
    text = _sub_once(text, '<div class="v2-page">', '<div class="v2-page ev2">', page, 'the page wrapper')
    text = _sub_once(text, '</head>', HOME_CSS + '</head>', page, '</head>')
    counts['home'] = counts.get('home', 0) + 1
    return text


BAND_CSS = (
    '<style id="ev2-band">'
    '.ev2-band{padding:clamp(40px,5vw,64px) 0 0}'
    '.ev2-bandbox{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px 32px;'
    'padding:28px 32px;border-radius:24px;background:#fff;border:1px solid var(--line)}'
    '.ev2-bandt{flex:1 1 380px;min-width:0}'
    '.ev2-bandh{font-size:21px;font-weight:800;letter-spacing:-.02em;line-height:1.2}'
    '.ev2-bandp{margin-top:8px;font-size:15.5px;line-height:1.5;color:var(--mut)}'
    '.ev2-banda{display:inline-flex;align-items:center;min-height:48px;padding:0 24px;border-radius:999px;'
    'background:#2E6BFF;color:#fff;font-size:14.5px;font-weight:700;text-decoration:none;white-space:nowrap;'
    'transition:transform .15s}.ev2-banda:hover{transform:translateY(-2px)}'
    '@media (max-width:767px){.ev2-bandbox{padding:22px 20px}}'
    '</style>'
)


def paketi(page, text, counts):
    """/paketi-i-cene: a band about the shop after the packages («Još opcija» is the second and last .v3-zk before
    the «Kako počinje» section)."""
    d = izlog()
    nxt = '<div class="v3-komp">'
    if text.count(nxt) != 1:
        raise StrukturaError('%s: expected one %r' % (page, nxt))
    band = ('<div class="ev2-band"><div class="w3"><div class="ev2-bandbox"><div class="ev2-bandt">'
            '<div class="ev2-bandh">Treba ti samo punjač?</div>'
            '<div class="ev2-bandp">U prodavnici su kućni punjači od %s RSD, prenosni punjači i kablovi. Dostava po Srbiji '
            'je besplatna, a ugradnju možeš dodati uz porudžbinu.</div></div>'
            '<a class="ev2-banda" href="%s">Otvori prodavnicu</a></div></div></div>' % (d['from_price'], SHOP))
    text = text.replace(nxt, band + nxt, 1)
    text = _sub_once(text, '</head>', BAND_CSS + '</head>', page, '</head>')
    counts['paketi'] = counts.get('paketi', 0) + 1
    return text


def apply(page, text, counts):
    """Called for every page before anything else of build_page. counts: {'header': n, 'footer': n, 'home': n}."""
    text = header(page, text, counts)
    text = footer(page, text, counts)
    if page == 'index':
        text = home(page, text, counts)
    elif page == 'paketi-i-cene':
        text = paketi(page, text, counts)
    return text
