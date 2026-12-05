"""Parse tr.wikipedia 'Bir sonraki Türkiye genel seçimleri için yapılan anketler' wikitext
into a clean CSV. Usage: python3 -I parse_next.py <in.wiki> <out.csv>"""
import csv, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wikitable as W

LEAN = {'FFF1C4': 'AKP', 'FFC2C2': 'CHP', 'D0EBFF': 'İYİ', 'E2D3EE': 'DEM'}
CANON = {'AKP': 'AKP', 'CHP': 'CHP', 'MHP': 'MHP', 'İYİ': 'IYI', 'DEM': 'DEM', 'YRP': 'YRP',
         'ZP': 'ZP', 'TİP': 'TIP', 'A': 'ANAHTAR', 'YEP': 'YEP', 'Diğer': 'OTHER', 'Fark': 'LEAD'}
PARTIES = ['AKP', 'CHP', 'MHP', 'IYI', 'DEM', 'YRP', 'ZP', 'TIP', 'ANAHTAR', 'YEP', 'OTHER']


def main(inp, outp):
    wt = open(inp, encoding='utf-8').read()
    # map line -> section year
    lines = wt.split('\n')
    year_at = {}
    cur = None
    for i, ln in enumerate(lines, 1):
        m = re.match(r'^===\s*(20\d\d)\s*===', ln)
        if m:
            cur = int(m.group(1))
        if ln.startswith('== ') and 'Ülke geneli' not in ln and cur:
            if 'ortalama' in ln.lower() or 'projeksiyon' in ln.lower() or 'senaryo' in ln.lower():
                cur = None
        year_at[i] = cur
    out = []
    for start, tt in W.tables(wt):
        year = year_at.get(start)
        if not year:
            continue
        rows = W.table_rows(tt)
        if not rows:
            continue
        hdr_texts = [c['text'] for c in rows[0]['cells']]
        if not hdr_texts or hdr_texts[0] != 'Tarih':
            continue  # summary (min/max) tables
        cols = [CANON.get(h, h) for h in hdr_texts]
        g = W.grid(rows)
        for r in g:
            cells = r['cells']
            if not cells or any(c['header'] for c in cells[:3]) and not cells[0]['text'][:1].isdigit():
                continue
            if any(c['colspan'] > 3 for c in cells):
                continue  # event rows
            if len(cells) < len(cols) - 1:
                continue
            datestr = cells[0]['text']
            und_flag = '(*)' in datestr
            s, e, prec = W.parse_date(datestr, year)
            if e is None:
                continue
            pc = cells[1]
            pollster = re.sub(r'\s+', ' ', pc['text']).strip()
            if pollster in ('Genel seçimler', 'Yerel seçimler'):
                continue  # election-result reference rows
            lean = ''
            m = re.search(r'#([0-9A-Fa-f]{6})', pc['attrs'])
            if m:
                lean = LEAN.get(m.group(1).upper(), '')
            rec = {
                'fieldwork_start': s.isoformat(), 'fieldwork_end': e.isoformat(),
                'date_precision': prec, 'pollster': pollster, 'pollster_lean_wiki': lean,
                'sample_size': W.sample(cells[2]['text']) or '',
                'undecided_redistributed_by_wiki': int(und_flag), 'table_year': year,
                'raw_date': datestr,
            }
            for k, col in enumerate(cols[3:], 3):
                if col in PARTIES:
                    v = W.num(cells[k]['text']) if k < len(cells) else None
                    rec[col] = '' if v is None else v
            vals = [rec.get(p) for p in PARTIES if rec.get(p) not in ('', None)]
            rec['sum'] = round(sum(vals), 1)
            out.append(rec)
    fields = ['fieldwork_start', 'fieldwork_end', 'date_precision', 'pollster', 'pollster_lean_wiki',
              'sample_size'] + PARTIES + ['sum', 'undecided_redistributed_by_wiki', 'table_year', 'raw_date']
    out.sort(key=lambda r: (r['fieldwork_end'], r['pollster']), reverse=True)
    with open(outp, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        w.writeheader()
        for r in out:
            w.writerow({k: r.get(k, '') for k in fields})
    print(len(out), 'polls written')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
