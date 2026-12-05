#!/usr/bin/env python3
"""GEÇİCİ bölge profili: asıl profil (docs/arastirma/scripts-profil/cikti/bolge_profili.csv) hazır olana kadar
E5'in altyapısını sınamak için. Yalnız gelişmişlik değişkenleri içerir (kimlik/yaş/eğitim yok).

  sege22   SEGE-2022 ilçe endeksi, 2023 geçerli oyla ağırlıklı bölge ortalaması (büyükşehir bölgeleri ayrışır)
  sege17_* SEGE-2017 il alt endeks sıraları (dem, ist, egt, sag, ryk, mal, eri, ykl); büyükşehir bölgelerine aynen

Kullanım: python3 -I docs/arastirma/scripts-model/gecici_profil.py  → cikti/gecici_profil.csv
"""
import csv
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import veri as V  # noqa: E402

PROFIL = V.ROOT / 'docs' / 'arastirma' / 'scripts-profil' / 'cikti'


def main():
    sege22 = {}
    for r in csv.DictReader(open(PROFIL / 'sege2022_ilce.csv', encoding='utf-8')):
        sege22[(r['il'], V.norm(r['ilce']))] = V.fnum(r['endeks'])
    s17 = {r['il']: r for r in csv.DictReader(open(PROFIL / 'sege2017_il.csv', encoding='utf-8'))}
    alt = ['dem_sira', 'ist_sira', 'egt_sira', 'sag_sira', 'ryk_sira', 'mal_sira', 'eri_sira', 'ykl_sira']
    top, eksik = {}, []
    for r in csv.DictReader(open(V.ILCE_CSV, encoding='utf-8')):
        il, ilce = r['sehir'].strip(), V.norm(r['ilce'])
        if ilce == 'eyup':
            continue
        v = V.fnum(r['gecerli_oy_sayisi_2023'])
        e = sege22.get((il, ilce))
        if not v:
            continue
        if e is None:
            eksik.append((il, r['ilce']))
            continue
        b = V.BOLUNMUS.get((il, ilce), il)
        t = top.setdefault(b, [0.0, 0.0])
        t[0] += v * e
        t[1] += v
    out = V.HERE / 'cikti' / 'gecici_profil.csv'
    out.parent.mkdir(exist_ok=True)
    with open(out, 'w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['bolge', 'sege22'] + ['sege17_' + a.replace('_sira', '') for a in alt])
        for b in sorted(top):
            il = V.bolge_il(b)
            w.writerow([b, round(top[b][0] / top[b][1], 4)] + [s17[il][a] for a in alt])
    print(f'{len(top)} bölge → {out}; SEGE-2022\'de eşleşmeyen ilçe: {len(eksik)} {eksik[:10]}')


if __name__ == '__main__':
    main()
