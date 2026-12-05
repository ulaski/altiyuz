"""YOK 'Ogrenim gordugu il ve ilcelere gore ogrenci sayilari' (Tablo 102) xls dosyalarindan il ve ilce toplamlari.

  python -I calisma_yok.py CIKTI_DIZINI 2023-2024:dosya.xls [2018-2019:dosya.xls ...]   (xlrd gerekir)
Il, universitenin satirindaki IL sutunundan; ilce, alt satirlardan gelir (birimin bulundugu ilce).
Acikogretim ogrencileri universitenin merkezine yazildigi icin (Anadolu/Istanbul/Ataturk) il analizinde
'ogrenci_acik_haric' veya 'ogrenci_yuzyuze' kullanin.
"""
import sys, os, csv, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xlrd
from calisma_ortak import slug_from_name, PLAKA

C = {'onlisans_orgun': 5, 'onlisans_ikinci': 8, 'onlisans_uzaktan': 11, 'onlisans_acik': 14,
     'lisans_orgun': 18, 'lisans_ikinci': 21, 'lisans_uzaktan': 24, 'lisans_acik': 27,
     'yl_orgun': 31, 'yl_ikinci': 34, 'yl_uzaktan': 37, 'dr_orgun': 41, 'toplam': 45}
KADIN_TOPLAM = 44

def num(v):
    if v in ('', None): return 0
    if isinstance(v, str):
        v = v.strip().replace('.', '')
        return int(v) if v.isdigit() else 0
    return int(round(v))

def tr_title(s):
    s = re.sub(r'\s+', ' ', str(s)).strip()
    low = s.replace('I', 'ı').replace('İ', 'i').lower()
    def cap(w):
        if not w: return w
        f = {'i': 'İ', 'ı': 'I'}.get(w[0], w[0].upper())
        return f + w[1:]
    return re.sub(r"[^\s\-()/.]+", lambda m: cap(m.group(0)), low)

def derive(v):
    o = {}
    o['ogrenci_toplam'] = v['toplam']
    o['ogrenci_acikogretim'] = v['onlisans_acik'] + v['lisans_acik']
    o['ogrenci_acik_haric'] = v['toplam'] - o['ogrenci_acikogretim']
    o['ogrenci_uzaktan'] = v['onlisans_uzaktan'] + v['lisans_uzaktan'] + v['yl_uzaktan']
    o['ogrenci_yuzyuze'] = sum(v[k] for k in C if k.endswith('_orgun') or k.endswith('_ikinci'))
    o['ogrenci_onlisans_yuzyuze'] = v['onlisans_orgun'] + v['onlisans_ikinci']
    o['ogrenci_lisans_yuzyuze'] = v['lisans_orgun'] + v['lisans_ikinci']
    o['ogrenci_lisansustu'] = v['yl_orgun'] + v['yl_ikinci'] + v['yl_uzaktan'] + v['dr_orgun']
    o['ogrenci_kadin_toplam'] = v['kadin']
    return o

def parse(path):
    sh = xlrd.open_workbook(path).sheet_by_index(0)
    il_t, ilce_t, uni_t = {}, {}, {}
    toplam = None; yabanci = {}; checks = []
    cur = None; cur_sum = None
    def vals(r):
        d = {k: num(r[i]) for k, i in C.items()}; d['kadin'] = num(r[KADIN_TOPLAM]); return d
    def close():
        if cur is not None:
            checks.append((cur[0], cur[2]['toplam'], cur_sum))
    for i in range(4, sh.nrows):
        r = sh.row_values(i)
        a, b, c = str(r[0]).strip(), str(r[1]).strip(), str(r[2]).strip()
        if a.upper().startswith('TOPLAM'):
            toplam = vals(r); continue
        if not c:
            # 2024-25 ve sonrasinda bazi universitelerde ilce adi bos alt satirlar var -> '(Belirtilmemiş)'
            if a or b or cur is None or num(r[C['toplam']]) == 0: continue
            c = '(BELİRTİLMEMİŞ)'
        if a:  # universite satiri
            close()
            slug = slug_from_name(c)
            v = vals(r)
            cur = (a, slug, v); cur_sum = 0
            if slug is None:
                yabanci[f'{a} [{c}]'] = v['toplam']; continue
            acc = il_t.setdefault(slug, {k: 0 for k in list(C) + ['kadin']})
            for k in acc: acc[k] += v[k]
        else:  # ilce satiri
            v = vals(r); cur_sum += v['toplam']
            if cur is None or cur[1] is None: continue
            key = (cur[1], tr_title(c))
            acc = ilce_t.setdefault(key, {k: 0 for k in list(C) + ['kadin']})
            for k in acc: acc[k] += v[k]
    close()
    return il_t, ilce_t, toplam, yabanci, checks

COLS = ['ogrenci_toplam', 'ogrenci_acikogretim', 'ogrenci_acik_haric', 'ogrenci_uzaktan', 'ogrenci_yuzyuze',
        'ogrenci_onlisans_yuzyuze', 'ogrenci_lisans_yuzyuze', 'ogrenci_lisansustu', 'ogrenci_kadin_toplam']

if __name__ == '__main__':
    outdir = sys.argv[1]; il_rows = []; ilce_rows = []
    for spec in sys.argv[2:]:
        yil, path = spec.split(':', 1)
        il_t, ilce_t, top, yab, checks = parse(path)
        bad = [c for c in checks if c[1] != c[2]]
        s_il = sum(v['toplam'] for v in il_t.values()); s_ilce = sum(v['toplam'] for v in ilce_t.values())
        print(f'{yil}: il={len(il_t)} ilce={len(ilce_t)} il_toplami={s_il} ilce_toplami={s_ilce} '
              f'yurtdisi/eslesmeyen={sum(yab.values())} TOPLAM_satiri={top["toplam"]} '
              f'fark={top["toplam"] - s_il - sum(yab.values())} univ_ilce_uyumsuz={len(bad)}')
        for k, v in yab.items(): print('   eslesmeyen il:', k, v)
        for c in bad[:5]: print('   uyumsuz:', c)
        missing = sorted(set(PLAKA.values()) - set(il_t))
        if missing: print('   universitesi olmayan il:', missing)
        for s in sorted(PLAKA.values()):
            v = il_t.get(s)
            d = derive(v) if v else {k: 0 for k in COLS}
            il_rows.append({'il': s, 'ogretim_yili': yil, 'yil': int(yil[:4]), **d})
        for (s, ilce), v in sorted(ilce_t.items()):
            ilce_rows.append({'il': s, 'ilce': ilce, 'ogretim_yili': yil, 'yil': int(yil[:4]), **derive(v)})
    with open(os.path.join(outdir, 'calisma_yok_il.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['il', 'ogretim_yili', 'yil'] + COLS); w.writeheader(); w.writerows(il_rows)
    with open(os.path.join(outdir, 'calisma_yok_ilce.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['il', 'ilce', 'ogretim_yili', 'yil'] + COLS); w.writeheader(); w.writerows(ilce_rows)
