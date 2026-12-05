"""Il bazinda tarim gostergeleri:
 (1) Eurostat nama_10r_3gva (TUIK il GSYH kaynakli, NUTS-3 = il): sektorel brut katma deger paylari, cari TL (CP_MNAC).
 (2) SGK yilligi (calisma_sgk_il.csv): 4/b tarim (2926 sk) + 4/a tarim (2925 sk) aktif sigortali.

  python3 -I calisma_tarim.py GVA3_JSON CALISMA_SGK_IL_CSV CIKTI_CSV
GVA3_JSON: .../nama_10r_3gva?format=JSON&lang=EN&geoLevel=nuts3&unit=CP_MNAC&nace_r2=TOTAL&nace_r2=A&nace_r2=B-E&nace_r2=C&nace_r2=F&nace_r2=G-J&nace_r2=K-N&nace_r2=O-U&sinceTimePeriod=2015
"""
import sys, os, json, csv, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calisma_ortak import slug_from_name, PLAKA

def main(gva_path, sgk_path, out):
    d = json.load(open(gva_path, encoding='utf-8'))
    ids, size = d['id'], d['size']
    cats = [sorted(d['dimension'][k]['category']['index'].items(), key=lambda x: x[1]) for k in ids]
    lab = d['dimension']['geo']['category']['label']
    nuts3 = {}
    for code, _ in cats[ids.index('geo')]:
        if code.startswith('TR'):
            s = slug_from_name(lab[code])
            assert s, (code, lab[code]); nuts3[code] = s
    assert sorted(nuts3.values()) == sorted(PLAKA.values()), 'NUTS3 81 il degil'
    g = {}
    for combo in itertools.product(*[range(n) for n in size]):
        idx = 0
        for c, n in zip(combo, size): idx = idx * n + c
        v = d['value'].get(str(idx))
        if v is None: continue
        k = {ids[i]: cats[i][combo[i]][0] for i in range(len(ids))}
        if k['geo'] not in nuts3: continue
        g.setdefault((nuts3[k['geo']], int(k['time'])), {})[k['nace_r2']] = v
    sgk = {}
    for r in csv.DictReader(open(sgk_path, encoding='utf-8')):
        sgk[(r['il'], int(r['yil']))] = r
    keys = sorted(set(g) | set(sgk), key=lambda x: (x[1], x[0]))
    cols = ['il', 'nuts3', 'yil', 'gsyh_bkd_toplam_milyon_tl', 'bkd_pay_tarim', 'bkd_pay_sanayi', 'bkd_pay_imalat',
            'bkd_pay_insaat', 'bkd_pay_hizmet', 'sgk_tarim_4b', 'sgk_tarim_4a_2925', 'sgk_tarim_toplam',
            'sgk_tarim_payi_aktif', 'emekli_4b_tarim']
    inv = {v: k for k, v in nuts3.items()}
    checks = []
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(cols)
        for il, y in keys:
            m = g.get((il, y), {}); s = sgk.get((il, y))
            row = [il, inv[il], y]
            tot = m.get('TOTAL')
            if tot:
                def p(k): return round(100 * m[k] / tot, 2) if k in m else ''
                hiz = sum(m.get(k, 0) for k in ['G-J', 'K-N', 'O-U'])
                row += [round(tot, 1), p('A'), p('B-E'), p('C'), p('F'), round(100 * hiz / tot, 2)]
                checks.append(round(m.get('A', 0) + m.get('B-E', 0) + m.get('F', 0) + hiz - tot, 1))
            else:
                row += [''] * 6
            if s:
                t4b = int(s['sgk_4b_tarim']); t4a = int(s['sgk_4a_tarim_2925']); tt = t4b + t4a
                row += [t4b, t4a, tt, round(100 * tt / int(s['sgk_toplam']), 3), s['emekli_4b_tarim']]
            else:
                row += [''] * 5
            w.writerow(row)
    print('sektor toplami - TOTAL farki (milyon TL) min/max:', min(checks), max(checks), 'n=', len(checks))

if __name__ == '__main__':
    main(*sys.argv[1:4])
