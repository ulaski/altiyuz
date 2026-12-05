"""Merge Wikipedia polls_next.csv with siyasetmarkt /api/polls JSON (de-duplicated).
Usage: python3 -I merge_sources.py <polls_next.csv> <sm_api_polls.json> <out.csv>"""
import csv, datetime as dt, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pollsters import key

PARTIES = ['AKP', 'YEP', 'CHP', 'DEM', 'MHP', 'IYI', 'ZP', 'ANAHTAR', 'YRP', 'TIP', 'OTHER']
SM_MAP = {'akp': 'AKP', 'yeni-parti': 'YEP', 'chp': 'CHP', 'dem-parti': 'DEM', 'mhp': 'MHP', 'iyip': 'IYI',
          'zp': 'ZP', 'a-parti': 'ANAHTAR', 'yye': 'YRP', 'tip': 'TIP'}  # others -> OTHER
DUP_DAYS = 10


def main(wiki_csv, sm_json, outp):
    rows = []
    for r in csv.DictReader(open(wiki_csv, encoding='utf-8')):
        if r['pollster'] in ('Genel seçimler', 'Yerel seçimler'):
            continue
        rec = {'source': 'wikipedia_tr', 'pollster': r['pollster'], 'firm': key(r['pollster']),
               'fieldwork_start': r['fieldwork_start'], 'fieldwork_end': r['fieldwork_end'],
               'date_precision': r['date_precision'], 'sample_size': r['sample_size'],
               'lean_wiki': r['pollster_lean_wiki'], 'undecided_redistributed': r['undecided_redistributed_by_wiki'],
               'url': ''}
        for p in PARTIES:
            rec[p] = r.get(p, '')
        rows.append(rec)
    sm = json.load(open(sm_json, encoding='utf-8'))['data']
    added, dups, diffs = 0, 0, []
    for x in sm:
        d = dt.date.fromisoformat(x['pollDate'][:10])
        fk = key(x['source'])
        shares = {p: '' for p in PARTIES}
        other = 0.0
        for pp in x['parties']:
            tgt = SM_MAP.get(pp['partyId'])
            if tgt:
                shares[tgt] = pp['percentage']
            else:
                other += pp['percentage']
        tot = sum(v for v in shares.values() if v != '') + other
        shares['OTHER'] = round(max(0.0, 100 - tot) + other, 1)
        # duplicate?
        match = None
        for r in rows:
            if r['source'] != 'wikipedia_tr' or r['firm'] != fk:
                continue
            e = dt.date.fromisoformat(r['fieldwork_end'])
            if -3 <= (d - e).days <= DUP_DAYS or (r['date_precision'] == 'month' and r['fieldwork_end'][:7] == x['pollDate'][:7]):
                match = r
                break
        if match:
            dups += 1
            if match['AKP'] not in ('', None) and abs(float(match['AKP']) - float(shares['AKP'] or 0)) > 0.25:
                diffs.append((fk, match['fieldwork_end'], x['pollDate'], match['AKP'], shares['AKP']))
            if not match['url']:
                match['url'] = x.get('sourceUrl') or ''
            continue
        rec = {'source': 'siyasetmarkt_api', 'pollster': x['source'], 'firm': fk,
               'fieldwork_start': '', 'fieldwork_end': d.isoformat(), 'date_precision': 'publication',
               'sample_size': x.get('sampleSize') or '', 'lean_wiki': '', 'undecided_redistributed': '',
               'url': x.get('sourceUrl') or ''}
        rec.update(shares)
        rows.append(rec)
        added += 1
    rows.sort(key=lambda r: r['fieldwork_end'], reverse=True)
    cols = ['source', 'firm', 'pollster', 'fieldwork_start', 'fieldwork_end', 'date_precision', 'sample_size',
            'lean_wiki', 'undecided_redistributed'] + PARTIES + ['url']
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})
    print(f'wiki rows {sum(1 for r in rows if r["source"]=="wikipedia_tr")}, sm added {added}, sm dup {dups}')
    print('AKP value disagreements (firm, wiki_end, sm_date, wiki, sm):')
    for d_ in diffs:
        print('  ', d_)


if __name__ == '__main__':
    main(*sys.argv[1:4])
