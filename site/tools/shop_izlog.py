#!/usr/bin/env python3
"""Is the shop showcase of www.evolako.rs still true? (site/data/shop-izlog.json, site/struktura.py — 01.12.2026)

The site is built offline, so the three chargers of the home page, their prices and the «od … RSD» of the cards are a
copy of what shop.evolako.rs shows. This tool compares the copy with the shop itself and checks every link to the shop:

  * every item of shop-izlog.json is in the shop's price list (cenovnik.csv) with the same price;
  * from_price is the lowest price on the shop's «Kućni punjači» page (data-price of its cards);
  * every link to shop.evolako.rs in the built pages (site/dist, all languages) is a URL of the shop's sitemap.

Sources are read from the live shop, or from files / a folder with the shop's build (for a check before the shop is
deployed): --shop https://shop.evolako.rs (default) or --shop /path/to/shop/dist.
Exit code 1 = something differs (the lines say what to change), 0 = the showcase and the links are right.

Usage: python3 site/tools/shop_izlog.py [--shop <url or folder>] [--dist site/dist]
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = os.path.dirname(HERE)
SHOP = 'https://shop.evolako.rs'


def read(shop, path):
    """Text of <shop>/<path>: a URL of the live shop or a file of its build (folders hold index.html)."""
    if re.match(r'https?://', shop):
        req = urllib.request.Request(shop.rstrip('/') + '/' + path, headers={'User-Agent': 'evolako-site-check'})
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.read().decode('utf-8')
    p = os.path.join(shop, path)
    if os.path.isdir(p):
        p = os.path.join(p, 'index.html')
    with open(p, encoding='utf-8') as f:
        return f.read()


def rsd(n):
    return '{:,}'.format(int(n)).replace(',', '.')


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--shop', default=SHOP)
    ap.add_argument('--dist', default=os.path.join(SITE_DIR, 'dist'))
    args = ap.parse_args()
    with open(os.path.join(SITE_DIR, 'data', 'shop-izlog.json'), encoding='utf-8') as f:
        izlog = json.load(f)
    problems = []

    prices = {r['sifra']: r for r in csv.DictReader(io.StringIO(read(args.shop, 'cenovnik.csv')))}
    for it in izlog['items']:
        row = prices.get(it['id'])
        if not row:
            problems.append('%s is not in the shop\'s price list — take it out of shop-izlog.json or fix its id' % it['id'])
        elif rsd(row['cena_rsd']) != it['price']:
            problems.append('%s: the shop sells it for %s RSD, shop-izlog.json says %s'
                            % (it['id'], rsd(row['cena_rsd']), it['price']))
    home = [int(p) for p in re.findall(r'<article\b[^>]*\bdata-price="(\d+)"', read(args.shop, 'kucni-punjaci/')) if int(p)]
    if not home:
        problems.append('no priced cards on the shop\'s «Kućni punjači» page — has its markup changed?')
    elif rsd(min(home)) != izlog['from_price']:
        problems.append('the cheapest home charger of the shop costs %s RSD, from_price says %s (it is also inside '
                        'texts of site/i18n/en.json and ru.json)' % (rsd(min(home)), izlog['from_price']))

    urls = set(re.findall(r'<loc>([^<]+)</loc>', read(args.shop, 'sitemap.xml')))
    urls |= set(re.findall(r'<xhtml:link\b[^>]*\bhref="([^"]+)"', read(args.shop, 'sitemap.xml')))
    links = {}
    for root, _, files in os.walk(args.dist):
        for name in files:
            if not name.endswith('.html'):
                continue
            with open(os.path.join(root, name), encoding='utf-8', errors='replace') as f:
                for u in set(re.findall(r'href="(https://shop\.evolako\.rs/[^"#?]*)', f.read())):
                    links.setdefault(u, os.path.relpath(os.path.join(root, name), args.dist))
    for u in sorted(links):
        if u not in urls and u.rstrip('/') + '/' not in urls:
            problems.append('%s (e.g. on %s) is not a page of the shop' % (u, links[u]))

    print('shop showcase: %d items, from %s RSD, checked %s; %d distinct links to the shop in %s; shop: %s'
          % (len(izlog['items']), izlog['from_price'], izlog['checked'], len(links), args.dist, args.shop))
    for p in problems:
        print('  DIFFERS: ' + p)
    print('OK' if not problems else '%d problem(s)' % len(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
