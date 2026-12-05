"""Parse historical (2023, 2018) en.wikipedia poll tables into CSVs.
Usage: python3 -I parse_hist.py <data_dir>"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wikitable as W

# column index -> party, by table (verified manually against rows)
SPEC = {
    '2023': {'file': 'p2023_en.wiki', 'year': 2023,
             'parties': ['AKP', 'MHP', 'BBP', 'YRP', 'CHP', 'IYI', 'YSP', 'TIP', 'ZP', 'MP', 'OTHER'],
             'tables': {22: {3: 'AKP', 4: 'MHP', 5: 'BBP', 6: 'YRP', 8: 'CHP', 9: 'IYI', 11: 'YSP', 12: 'TIP',
                             14: 'ZP', 15: 'MP', 16: 'OTHER'},
                        # pre-list table: SP/DEVA/GP/DP/TDP ran on CHP lists -> summed into CHP
                        1138: {3: 'AKP', 4: 'MHP', 5: 'BBP', 6: 'YRP', 8: 'CHP', 9: 'IYI', 10: 'CHP', 11: 'CHP',
                               12: 'CHP', 13: 'CHP', 15: 'YSP', 16: 'TIP', 18: 'ZP', 19: 'MP', 20: 'CHP',
                               21: 'OTHER', 22: 'OTHER'}}},
    '2018': {'file': 'p2018_en.wiki', 'year': 2018,
             'parties': ['AKP', 'CHP', 'MHP', 'HDP', 'IYI', 'SP', 'OTHER'],
             'tables': {605: {3: 'AKP', 4: 'CHP', 5: 'MHP', 6: 'HDP', 7: 'IYI', 8: 'SP', 9: 'OTHER'}}},
}


def run(ddir):
    for key, sp in SPEC.items():
        wt = open(os.path.join(ddir, sp['file']), encoding='utf-8').read()
        out = []
        for start, tt in W.tables(wt):
            if start not in sp['tables']:
                continue
            cmap = sp['tables'][start]
            g = W.grid(W.table_rows(tt))
            for r in g:
                cells = r['cells']
                if len(cells) < max(cmap) + 1:
                    continue
                if cells[1]['header'] or cells[3]['header']:
                    continue
                if any(c['colspan'] > 3 for c in cells):
                    continue
                s, e, prec = W.parse_date(cells[0]['text'], sp['year'])
                if e is None:
                    continue
                firm = re.sub(r'\s+', ' ', cells[1]['text']).strip()
                rec = {'fieldwork_start': s, 'fieldwork_end': e, 'date_precision': prec, 'pollster': firm,
                       'sample_size': W.sample(cells[2]['text']) or '',
                       'banned_period_flag': int('FFEEEE' in r['attrs'].upper() or 'FFEEEE' in cells[0]['attrs'].upper())}
                for k, p in cmap.items():
                    v = W.num(cells[k]['text'])
                    if v is None:
                        rec.setdefault(p, '')
                    else:
                        rec[p] = round((rec.get(p) or 0) + v, 2)
                out.append(rec)
        parties = sp['parties']
        fn = os.path.join(ddir, f'polls_{key}.csv')
        with open(fn, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=['fieldwork_start', 'fieldwork_end', 'date_precision', 'pollster',
                                              'sample_size'] + parties + ['banned_period_flag'])
            w.writeheader()
            for r in out:
                w.writerow(r)
        print(key, len(out), 'rows ->', fn)


if __name__ == '__main__':
    run(sys.argv[1])
