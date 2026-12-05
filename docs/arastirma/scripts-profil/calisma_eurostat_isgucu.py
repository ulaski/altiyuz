"""Eurostat JSON-stat (TUIK HIA kaynakli) NUTS-2 isgucu verilerini il duzeyine (NUTS-2 degeri tekrarlanarak) yazar.

Indirme (ayri dizine, curl ile), sonra:
  python3 -I calisma_eurostat_isgucu.py INDIRME_DIZINI CIKTI_DIZINI
Beklenen dosyalar: lfu3rt.json lfe2emprt.json lfp2actrt.json lfe2en2.json
API: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/<dataset>?format=JSON&lang=EN&geo=TR10...
"""
import sys, os, json, csv, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calisma_ortak import PLAKA

NUTS2 = {
 'TR10': ('İstanbul', ['istanbul']),
 'TR21': ('Tekirdağ, Edirne, Kırklareli', ['tekirdag', 'edirne', 'kirklareli']),
 'TR22': ('Balıkesir, Çanakkale', ['balikesir', 'canakkale']),
 'TR31': ('İzmir', ['izmir']),
 'TR32': ('Aydın, Denizli, Muğla', ['aydin', 'denizli', 'mugla']),
 'TR33': ('Manisa, Afyonkarahisar, Kütahya, Uşak', ['manisa', 'afyonkarahisar', 'kutahya', 'usak']),
 'TR41': ('Bursa, Eskişehir, Bilecik', ['bursa', 'eskisehir', 'bilecik']),
 'TR42': ('Kocaeli, Sakarya, Düzce, Bolu, Yalova', ['kocaeli', 'sakarya', 'duzce', 'bolu', 'yalova']),
 'TR51': ('Ankara', ['ankara']),
 'TR52': ('Konya, Karaman', ['konya', 'karaman']),
 'TR61': ('Antalya, Isparta, Burdur', ['antalya', 'isparta', 'burdur']),
 'TR62': ('Adana, Mersin', ['adana', 'mersin']),
 'TR63': ('Hatay, Kahramanmaraş, Osmaniye', ['hatay', 'kahramanmaras', 'osmaniye']),
 'TR71': ('Kırıkkale, Aksaray, Niğde, Nevşehir, Kırşehir', ['kirikkale', 'aksaray', 'nigde', 'nevsehir', 'kirsehir']),
 'TR72': ('Kayseri, Sivas, Yozgat', ['kayseri', 'sivas', 'yozgat']),
 'TR81': ('Zonguldak, Karabük, Bartın', ['zonguldak', 'karabuk', 'bartin']),
 'TR82': ('Kastamonu, Çankırı, Sinop', ['kastamonu', 'cankiri', 'sinop']),
 'TR83': ('Samsun, Tokat, Çorum, Amasya', ['samsun', 'tokat', 'corum', 'amasya']),
 'TR90': ('Trabzon, Ordu, Giresun, Rize, Artvin, Gümüşhane', ['trabzon', 'ordu', 'giresun', 'rize', 'artvin', 'gumushane']),
 'TRA1': ('Erzurum, Erzincan, Bayburt', ['erzurum', 'erzincan', 'bayburt']),
 'TRA2': ('Ağrı, Kars, Iğdır, Ardahan', ['agri', 'kars', 'igdir', 'ardahan']),
 'TRB1': ('Malatya, Elazığ, Bingöl, Tunceli', ['malatya', 'elazig', 'bingol', 'tunceli']),
 'TRB2': ('Van, Muş, Bitlis, Hakkari', ['van', 'mus', 'bitlis', 'hakkari']),
 'TRC1': ('Gaziantep, Adıyaman, Kilis', ['gaziantep', 'adiyaman', 'kilis']),
 'TRC2': ('Şanlıurfa, Diyarbakır', ['sanliurfa', 'diyarbakir']),
 'TRC3': ('Mardin, Batman, Şırnak, Siirt', ['mardin', 'batman', 'sirnak', 'siirt']),
}

def load(path):
    d = json.load(open(path, encoding='utf-8'))
    ids, size = d['id'], d['size']
    cats = [sorted(d['dimension'][k]['category']['index'].items(), key=lambda x: x[1]) for k in ids]
    out = {}
    for combo in itertools.product(*[range(s) for s in size]):
        idx = 0
        for c, s in zip(combo, size): idx = idx * s + c
        v = d['value'].get(str(idx)); st = d.get('status', {}).get(str(idx), '')
        if v is None: continue
        key = tuple(cats[i][combo[i]][0] for i in range(len(ids)))
        out[dict(zip(ids, key)).__repr__()] = (dict(zip(ids, key)), v, st)
    return list(out.values())

def main(src, outdir):
    il_set = [s for v in NUTS2.values() for s in v[1]]
    assert sorted(il_set) == sorted(PLAKA.values()), 'esleme 81 il degil'
    with open(os.path.join(outdir, 'calisma_nuts2_il_esleme.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(['il', 'nuts2', 'nuts1', 'nuts2_ad'])
        for k, (ad, iller) in NUTS2.items():
            for il in iller: w.writerow([il, k, k[:3], ad])
    data = {}  # (geo, year) -> {var: (val, flag)}
    def put(geo, t, var, v, st):
        data.setdefault((geo, int(t)), {})[var] = (v, st)
    for r, v, st in load(os.path.join(src, 'lfu3rt.json')):
        name = {'Y_GE15': 'issizlik_15plus', 'Y15-74': 'issizlik_15_74', 'Y15-24': 'issizlik_15_24'}[r['age']]
        put(r['geo'], r['time'], name, v, st)
    for r, v, st in load(os.path.join(src, 'lfe2emprt.json')):
        put(r['geo'], r['time'], {'Y_GE15': 'istihdam_orani_15plus', 'Y15-64': 'istihdam_orani_15_64'}[r['age']], v, st)
    for r, v, st in load(os.path.join(src, 'lfp2actrt.json')):
        name = {'Y_GE15': 'katilim_15plus', 'Y15-64': 'katilim_15_64'}[r['age']] + ('_kadin' if r['sex'] == 'F' else '')
        put(r['geo'], r['time'], name, v, st)
    for r, v, st in load(os.path.join(src, 'lfe2en2.json')):
        put(r['geo'], r['time'], 'istihdam_bin_' + r['nace_r2'].replace('-', '_'), v, st)
    cols = ['issizlik_15plus', 'issizlik_15_74', 'issizlik_15_24', 'istihdam_orani_15plus', 'istihdam_orani_15_64',
            'katilim_15plus', 'katilim_15_64', 'katilim_15plus_kadin', 'katilim_15_64_kadin',
            'istihdam_bin_TOTAL', 'pay_tarim', 'pay_sanayi', 'pay_insaat', 'pay_hizmet']
    rows = []; checks = []
    for (geo, t), m in sorted(data.items()):
        if t < 2008: continue
        rec = {'yil': t}
        flags = sorted({st for (_, st) in m.values() if st})
        for c in cols[:10]:
            rec[c] = m[c][0] if c in m else ''
        tot = m.get('istihdam_bin_TOTAL', (None,))[0]
        def g(k): return m.get('istihdam_bin_' + k, (None,))[0]
        hiz = ['G_I', 'J', 'K', 'L', 'M_N', 'O_Q', 'R_U']
        if tot and all(g(k) is not None for k in ['A', 'B_E', 'F']):
            rec['pay_tarim'] = round(100 * g('A') / tot, 2)
            rec['pay_sanayi'] = round(100 * g('B_E') / tot, 2)
            rec['pay_insaat'] = round(100 * g('F') / tot, 2)
            h = tot - g('A') - g('B_E') - g('F') - (g('NRP') or 0)
            rec['pay_hizmet'] = round(100 * h / tot, 2)
            hs = [g(k) for k in hiz]
            if all(x is not None for x in hs):
                checks.append((geo, t, 'hizmet alt-kalem toplami - kalan', round(sum(hs) - h, 1)))
        else:
            for c in ['pay_tarim', 'pay_sanayi', 'pay_insaat', 'pay_hizmet']: rec[c] = ''
        rec['eurostat_bayrak'] = ''.join(flags)
        rows.append((geo, rec))
    # TR toplam istihdami = NUTS2 toplami kontrolu
    for t in sorted({t for (_, t) in data}):
        if t < 2008: continue
        trv = data.get(('TR', t), {}).get('istihdam_bin_TOTAL')
        s = [data.get((g, t), {}).get('istihdam_bin_TOTAL') for g in NUTS2]
        if trv and all(s):
            checks.append(('TR', t, 'NUTS2 istihdam toplami - TR', round(sum(x[0] for x in s) - trv[0], 1)))
    with open(os.path.join(outdir, 'calisma_isgucu_nuts2.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['il', 'nuts2', 'yil'] + cols + ['eurostat_bayrak'])
        for geo, rec in rows:
            if geo not in NUTS2: continue
            for il in NUTS2[geo][1]:
                w.writerow([il, geo, rec['yil']] + [rec[c] for c in cols] + [rec['eurostat_bayrak']])
    with open(os.path.join(outdir, 'calisma_isgucu_tr.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['il', 'yil'] + cols + ['eurostat_bayrak'])
        for geo, rec in rows:
            if geo == 'TR':
                w.writerow(['TR_toplam', rec['yil']] + [rec[c] for c in cols] + [rec['eurostat_bayrak']])
    for c in checks:
        if c[2].startswith('NUTS2') or abs(c[3]) > 1: print(c)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
