#!/usr/bin/env python3
"""Drop dead EN/RU dictionary entries that still carry old package prices from the snapshot (deploy 15, 04.12.2026).

The Webflow-era dictionaries (strings "key§text§key§text…" pushed to BVQ) in inline scripts of the snapshot
pages and in the runtime script files) keep entries whose Serbian source text is long gone: START 59.000, WALLBOX
125.000, assessment 3.500 RSD. No page shows them (their keys are hashes of Serbian texts that no longer exist), but
crawlers and AI readers read them as page text. An entry is dropped only if its text has one of the old amounts AND
no Serbian text in the snapshot carries that amount (checked first: the script stops otherwise).

It also updates the manifest sha256/bytes of the changed files and drops the same entries from i18n/harvest.json (a
fresh harvest would also pick up unrelated snapshot edits made since the last one). Then build and compare the /en/ and
/ru/ pages with the previous build: their visible text must not change.
Usage: python3 site/tools/i18n_prune_stale.py [--dry-run]
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SNAP = os.path.join(os.path.dirname(HERE), 'snapshot')
OLD = re.compile(r'(?<![\d.,])(59[.,\u00a0\u202f ]000|125[.,\u00a0\u202f ]000|3[.,\u00a0\u202f ]500)(?!\d)')
# every dictionary string: a JS string literal "key§text§key§text…" (BVQ.push([...]), var s="…", F.ru2="…")
PUSH = re.compile(r'''()()(["'])([0-9a-z]{3,8}§(?:\\.|(?!\3).)*)\3''', re.S)
# Serbian text with an old amount anywhere outside the dictionaries would mean a live key may still point at it
SR_OLD = re.compile(r'(?<![\d.,])(59\.000|125\.000|3\.500)(?!\d)\s*(RSD|din)', re.I)


def prune_string(s):
    parts = s.split('§')
    if len(parts) < 2 or len(parts) % 2:
        return s, []
    keep, dropped = [], []
    for k, v in zip(parts[0::2], parts[1::2]):
        if OLD.search(v):
            dropped.append((k, v))
        else:
            keep += [k, v]
    return '§'.join(keep), dropped


def main():
    dry = '--dry-run' in sys.argv
    files = []
    for root, _, names in os.walk(SNAP):
        for n in names:
            if n.endswith(('.html', '.js')):
                files.append(os.path.join(root, n))
    # 1) safety: no Serbian source text with an old amount outside the dictionary pushes
    for p in files:
        t = open(p, encoding='utf-8', errors='ignore').read()
        rest = PUSH.sub('', t)
        rest = re.sub(r'/\*.*?\*/|//[^\n]*', '', rest, flags=re.S)   # code comments (evo-fx examples)
        for m in SR_OLD.finditer(rest):
            ctx = rest[max(0, m.start() - 80):m.end() + 20]
            if re.search(r'[čćšžđČĆŠŽĐ]|sa PDV|cena|paket|procena', ctx, re.I):
                sys.exit('Serbian text with an old amount still in %s: %r' % (p, ctx))
    # 2) prune
    changed, total = {}, 0
    for p in files:
        t = open(p, encoding='utf-8').read()
        drops = []

        def rep(m):
            new, d = prune_string(m.group(4))
            drops.extend(d)
            return m.group(1) + m.group(3) + new + m.group(3)
        nt = PUSH.sub(rep, t)
        if drops:
            changed[p] = nt
            total += len(drops)
            print('%-70s %3d entries' % (os.path.relpath(p, SNAP), len(drops)))
    print('%d entries in %d files' % (total, len(changed)))
    if dry or not changed:
        return
    for p, nt in changed.items():
        with open(p, 'w', encoding='utf-8') as f:
            f.write(nt)
    # 3) manifest: sha256 and bytes of the changed files
    mp = os.path.join(SNAP, 'manifest.json')
    man = json.load(open(mp, encoding='utf-8'))
    by_file = {os.path.join(SNAP, e['file']): e for e in man['pages'] + man['assets'] if e.get('file')}
    for p in changed:
        e = by_file.get(p)
        if not e:
            sys.exit('changed file not in the manifest: ' + p)
        data = open(p, 'rb').read()
        e['sha256'] = hashlib.sha256(data).hexdigest()
        e['bytes'] = len(data)
    raw = open(mp, encoding='utf-8').read()
    indent = 1 if raw.startswith('{\n ') and not raw.startswith('{\n  ') else 2
    with open(mp, 'w', encoding='utf-8') as f:
        json.dump(man, f, ensure_ascii=False, indent=indent)
        if raw.endswith('\n'):
            f.write('\n')
    print('manifest updated')
    prune_harvest(hashlib.sha256(open(mp, 'rb').read()).hexdigest())


def prune_harvest(manifest_sha):
    """The same entries out of i18n/harvest.json (per page and language), pointed at the new manifest. Only entries
    whose text has an old amount go; every other entry of the harvest stays exactly as it was."""
    hp = os.path.join(os.path.dirname(HERE), 'i18n', 'harvest.json')
    h = json.load(open(hp, encoding='utf-8'))
    gone, used = 0, set()
    for slug, langs in h['pages'].items():
        for lang, v in langs.items():
            own = v.get('own') or {}
            for name, ks in v['keys'].items():
                keep = []
                for k in ks.split():
                    val = own.get(name, {}).get(k, h['values'][lang][name].get(k))
                    if isinstance(val, str) and OLD.search(val):
                        gone += 1
                        own.get(name, {}).pop(k, None)
                    else:
                        keep.append(k)
                        if k not in own.get(name, {}):
                            used.add((lang, name, k))
                v['keys'][name] = ' '.join(keep)
            for name in [n for n, d in own.items() if not d]:
                del own[name]
    for lang, names in h['values'].items():
        for name, d in names.items():
            for k in [k for k, val in d.items() if isinstance(val, str) and OLD.search(val) and (lang, name, k) not in used]:
                del d[k]
    h['snapshot_manifest_sha256'] = manifest_sha
    with open(hp, 'w', encoding='utf-8') as f:
        json.dump(h, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write('\n')
    print('harvest: %d page entries dropped' % gone)


if __name__ == '__main__':
    main()
