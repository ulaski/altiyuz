"""SGK Istatistik Yilligi (Bolum 1 ve 2) xlsx dosyalarindan il bazinda aktif sigortali ve aylik alan sayilarini cikarir.

Kullanim (openpyxl gerekir):
  python -I calisma_sgk.py CIKTI.csv YIL:BOLUM1.xlsx:BOLUM2.xlsx [YIL:...]
Kaynak: https://www.sgk.gov.tr/Istatistik/Yillik/fcd5e59b-6af9-4d90-a451-ee7500eb1cb4/
Tablolar: Bolum 1 Tablo 1.7 (aktif sigortali, il x 4a/4b/4c; yil sonu/Aralik)
          Bolum 2 2019+ duzeni: 2.5 (4a aylik), 2.19 (4b aylik, tarim haric/tarim), 2.32 (4c aylik)
          Bolum 2 2018 duzeni: 2.5 (4a), 2.20 (4b 1479), 2.34 (4b 2926 tarim), 2.46 (4c)
"""
import sys, os, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl
from calisma_ortak import PLAKA, slug_from_name

def sheet(wb, name):
    key = name.replace(' ', '').upper()
    for ws in wb.worksheets:
        if ws.title.replace(' ', '').upper() == key:
            return ws
    raise KeyError(name)

def il_rows(ws):
    """Il kodu 01-81 olan satirlari dondur: {slug: row}. Ad ile plaka uyumunu kontrol eder."""
    out = {}
    for row in ws.iter_rows(values_only=True):
        if not row or row[0] is None: continue
        k = str(row[0]).strip()
        if not (k.isdigit() and 1 <= int(k) <= 81): continue
        slug = PLAKA[int(k)]
        nm = slug_from_name(row[1])
        if nm != slug:
            raise ValueError(f'{ws.title}: kod {k} ad {row[1]!r} -> {nm} != {slug}')
        if slug in out:
            if list(out[slug]) != list(row):
                raise ValueError(f'{ws.title}: {slug} iki kez ve farkli')
            continue
        out[slug] = row
    if len(out) != 81:
        raise ValueError(f'{ws.title}: {len(out)} il')
    return out

def total_row(ws):
    for row in ws.iter_rows(values_only=True):
        for c in row[:2]:
            if isinstance(c, str) and c.strip().lower().startswith('toplam'):
                return row
    return None

def abroad_row(ws):
    for row in ws.iter_rows(values_only=True):
        for c in row[:2]:
            if isinstance(c, str) and ('yurtd' in c.lower() or 'kıbrıs' in c.lower() or 'kibris' in c.lower()):
                return row
    return None

def n(v):
    if v is None or v == '' or v == '-': return 0
    return int(round(float(v)))

def parse(yil, b1, b2):
    w1 = openpyxl.load_workbook(b1, read_only=True, data_only=True)
    w2 = openpyxl.load_workbook(b2, read_only=True, data_only=True)
    rec = {s: {'il': s, 'yil': yil} for s in PLAKA.values()}
    checks = []
    ws = sheet(w1, 'TABLO-1.7')
    rows = il_rows(ws); tot = total_row(ws)
    if yil >= 2019:
        # 2:4a toplam 3:4a zorunlu 8:4a tarim(2925 sk, tarimda sureksiz isci) 11:4b toplam 12:4b zorunlu 13:tarim haric zorunlu 14:tarim zorunlu 15:muhtar 16:isteğe 17:4c toplam 20:genel toplam
        m = {'sgk_4a': 2, 'sgk_4a_zorunlu': 3, 'sgk_4a_tarim_2925': 8, 'sgk_4b': 11, 'sgk_4b_tarim': 14, 'sgk_4c': 17, 'sgk_toplam': 20}
    else:
        # 2018: 2:4a toplam 3:4a zorunlu 11:4b kendi nam toplam 15:4b tarim 16:4b toplam 17:4c 18:genel toplam
        m = {'sgk_4a': 2, 'sgk_4a_zorunlu': 3, 'sgk_4a_tarim_2925': 8, 'sgk_4b': 16, 'sgk_4b_tarim': 15, 'sgk_4c': 17, 'sgk_toplam': 18}
    for s, r in rows.items():
        for k, i in m.items(): rec[s][k] = n(r[i])
        rec[s]['sgk_4b_tarim_haric'] = rec[s]['sgk_4b'] - rec[s]['sgk_4b_tarim']
        assert rec[s]['sgk_4a'] + rec[s]['sgk_4b'] + rec[s]['sgk_4c'] == rec[s]['sgk_toplam'], (yil, s)
    if tot:
        for k, i in m.items():
            checks.append((yil, 'T1.7 ' + k, sum(rec[s][k] for s in rec), n(tot[i])))
    # aylik alanlar
    def take(tab, cols):
        ws = sheet(w2, tab); rows = il_rows(ws); tot = total_row(ws); ab = abroad_row(ws)
        for s, r in rows.items():
            for k, f in cols.items(): rec[s][k] = f(r)
        if tot:
            for k, f in cols.items():
                # il toplami + (varsa) Yurtdisi satiri == Toplam satiri
                checks.append((yil, tab + ' ' + k + (' (+yurtdisi)' if ab else ''),
                               sum(rec[s][k] for s in rec) + (f(ab) if ab else 0), f(tot)))
    take('TABLO-2.5', {'emekli_4a': lambda r: n(r[7]), 'aylik_4a_kisi': lambda r: n(r[17])})
    if yil >= 2019:
        take('TABLO-2.19', {
            'emekli_4b_tarim_haric': lambda r: n(r[7]),
            'emekli_4b_tarim': lambda r: n(r[21]),
            'aylik_4b_kisi': lambda r: n(r[31]),
            'aylik_4b_tarim_kisi': lambda r: n(r[18]) + n(r[21]) + n(r[29])})
        c4 = 'TABLO-2.32'
    else:
        take('TABLO-2.20', {'emekli_4b_tarim_haric': lambda r: n(r[7]), 'aylik_4b_1479_kisi': lambda r: n(r[17])})
        take('TABLO-2.34', {'emekli_4b_tarim': lambda r: n(r[7]), 'aylik_4b_tarim_kisi': lambda r: n(r[17])})
        for s in rec:
            rec[s]['aylik_4b_kisi'] = rec[s].pop('aylik_4b_1479_kisi') + rec[s]['aylik_4b_tarim_kisi']
        c4 = 'TABLO-2.46'
    take(c4, {'emekli_4c': lambda r: n(r[10]), 'aylik_4c_kisi': lambda r: n(r[20])})
    for s in rec:
        r = rec[s]
        r['emekli_4b'] = r['emekli_4b_tarim_haric'] + r['emekli_4b_tarim']
        r['emekli_toplam'] = r['emekli_4a'] + r['emekli_4b'] + r['emekli_4c']
        r['aylik_toplam_kisi'] = r['aylik_4a_kisi'] + r['aylik_4b_kisi'] + r['aylik_4c_kisi']
    return list(rec.values()), checks

COLS = ['il', 'yil', 'sgk_4a', 'sgk_4a_zorunlu', 'sgk_4a_tarim_2925', 'sgk_4b', 'sgk_4b_tarim_haric', 'sgk_4b_tarim', 'sgk_4c', 'sgk_toplam',
        'emekli_4a', 'emekli_4b', 'emekli_4b_tarim_haric', 'emekli_4b_tarim', 'emekli_4c', 'emekli_toplam',
        'aylik_4a_kisi', 'aylik_4b_kisi', 'aylik_4b_tarim_kisi', 'aylik_4c_kisi', 'aylik_toplam_kisi']

if __name__ == '__main__':
    out = sys.argv[1]; allrows = []; allchecks = []
    for spec in sys.argv[2:]:
        y, b1, b2 = spec.split(':')
        rows, ch = parse(int(y), b1, b2)
        allrows += rows; allchecks += ch
    allrows.sort(key=lambda r: (r['yil'], r['il']))
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(allrows)
    bad = 0
    for y, k, s, t in allchecks:
        flag = 'OK' if s == t else 'FARK'
        if s != t: bad += 1
        print(f'{y} {k:40s} il_toplami={s:>10d} tablo_toplami={t:>10d} {flag}')
    print('satir', len(allrows), 'fark', bad)
