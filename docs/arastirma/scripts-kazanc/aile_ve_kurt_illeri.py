#!/usr/bin/env python3
"""(1) Parametre ailesi: karma(m) ve göreli-κ'lı θ; havuz ve birini-dışarıda-bırak.
(2) Milliyetçi partilerin kazancı DEM/HDP-yoğun illerde: gerçek ve yöntem tahminleri.
    python3 -I aile_ve_kurt_illeri.py > cikti/aile_ve_kurt_illeri.txt
"""
import importlib.util
import math
import pathlib
import sys

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location('g', HERE / 'geri_test_kazanc.py')
g = importlib.util.module_from_spec(sp)
sp.loader.exec_module(g)
f = g.f


def tahmin(c, k, ad):
    p, w, B, T = c.p, c.w, c.B, c.T
    I = len(p)
    if ad == 'tm':
        return g.akis(p, w, T)
    tur, *par = ad.split(':')
    if tur == 'karma':
        m = float(par[0])
        tmk = g.tm_kazanc(p, B, T, k)
        gk = T[k] - B[k]
        hed = [max((1 - m) * tmk[i] + m * gk * p[i][k] / B[k], 0.0) for i in range(I)]
        return g.akis(p, w, T, a={k: g.a_hedef(p, w, T, k, hed)})
    if tur == 'tek':  # tek geçişli yaklaşık karma (motor için): a = (1−m) + m·(p/B)/(L_i/Γ)
        m = float(par[0])
        kz, kb, G = g.taraflar(B, T)
        L = [sum(p[i][j] * (B[j] - T[j]) / B[j] for j in kb) / G for i in range(I)]
        a = [(1 - m) + m * (p[i][k] / B[k]) / L[i] if L[i] > 0 else 0.0 for i in range(I)]
        return g.akis(p, w, T, a={k: a})
    if tur == 'th':   # θ, göreli κ: a = ((p + κr·B)/(B(1+κr)))^θ
        th, kr = float(par[0]), float(par[1])
        return g.akis(p, w, T, a={k: g.a_theta(p, B, k, th, kr * B[k])})
    if tur == 'thk':  # θ, mutlak κ
        th, ka = float(par[0]), float(par[1])
        return g.akis(p, w, T, a={k: g.a_theta(p, B, k, th, ka)})
    raise ValueError(ad)


AILE = (['tm'] + [f'karma:{m}' for m in (0.25, 0.5, 0.75, 1.0)] + [f'tek:{m}' for m in (0.5, 0.75, 1.0)]
        + [f'th:{t}:{k}' for t in (0.5, 1.0) for k in (0.0, 0.5, 1.0, 2.0)] + ['thk:0.5:0.02', 'thk:1.0:0.02'])


def main():
    D = g.durumlar()
    kay = []  # (durum, parti, kat, B, {ad: (mae, zayif, diger)})
    for c in D:
        for parti in c.odak:
            k = c.partiler.index(parti)
            zayif = [i for i in range(len(c.p)) if c.p[i][k] < 0.5 * c.B[k]]
            r = {}
            for ad in AILE:
                t = tahmin(c, k, ad)
                r[ad] = (g.wmae(t, c.y, c.w, k), g.topl_oran(t, c.y, c.w, k, zayif), g.diger_mae(t, c.y, c.w, k))
            kay.append((c.ad, parti, c.T[k] / c.B[k], 100 * c.B[k], r))

    def go(xs):
        return math.exp(sum(math.log(x) for x in xs) / len(xs))

    ileri = [x for x in kay if 'TERSİNE' not in x[0] and 'eşleşik' not in x[0] and x[2] >= 1.15]
    gruplar = {
        'tüm ileri (n=%d)': ileri,
        'aynı tür seçim (genel→genel, yerel→yerel) (n=%d)': [x for x in ileri if 'G2018→Y' not in x[0] and 'G2023→Y' not in x[0]],
        'tür değişen (genel→yerel) (n=%d)': [x for x in ileri if 'G2018→Y' in x[0] or 'G2023→Y' in x[0]],
        'taban < %%15 (n=%d)': [x for x in ileri if x[3] < 15],
        'taban < %%5 (n=%d)': [x for x in ileri if x[3] < 5],
        'milliyetçi (MHP 02→07, MHP 11→15H, MHP+İYİ 15K→18) (n=%d)': [x for x in ileri if x[1] in ('mhp', 'mhpiyi')],
    }
    print('# Aile: odak wMAE / wMAE(TM) geometrik ort. | zayıf birimde tahmin/gerçek geometrik ort. | diğer partiler wMAE / TM')
    for ad_, sec in gruplar.items():
        print(f'\n## {ad_ % len(sec)}: ' + ', '.join(f'{x[1]}@{x[0][:11]}' for x in sec))
        print('| yöntem | odak wMAE/TM | TM\'den iyi | zayıfta tahmin/gerçek (geo) | zayıfta |log| ort. | diğer/TM |')
        print('|---|---|---|---|---|---|')
        for ad in AILE:
            r = [x[4][ad][0] / x[4]['tm'][0] for x in sec]
            z = [x[4][ad][1] for x in sec if x[4][ad][1] == x[4][ad][1] and x[4][ad][1] > 0]
            dg = [x[4][ad][2] / x[4]['tm'][2] for x in sec]
            print(f'| {ad} | {f(go(r), 3)} | {sum(1 for v in r if v < 0.999)}/{len(r)} | {f(go(z))} | '
                  f'{f(sum(abs(math.log(v)) for v in z) / len(z))} | {f(go(dg), 3)} |')

    # birini dışarıda bırak: karma m ızgarası
    print('\n# Birini dışarıda bırak (tüm ileri): m, diğer durumların havuz göreli hatasına göre seçilir')
    ms = [a for a in AILE if a.startswith('karma')] + ['tm']
    loo = []
    for x in ileri:
        diger = [y for y in ileri if y is not x]
        en = min(ms, key=lambda a: go([y[4][a][0] / y[4]['tm'][0] for y in diger]))
        loo.append(x[4][en][0] / x[4]['tm'][0])
        print(f'   {x[0][:28]:28s} {x[1]:7s} seçilen {en:10s} göreli hata {f(loo[-1], 3)}')
    print(f'   LOO geometrik ort.: {f(go(loo), 3)}; TM\'den iyi {sum(1 for v in loo if v < 0.999)}/{len(loo)}')
    ths = [a for a in AILE if a.startswith('th')] + ['tm']
    loo = []
    for x in ileri:
        diger = [y for y in ileri if y is not x]
        en = min(ths, key=lambda a: go([y[4][a][0] / y[4]['tm'][0] for y in diger]))
        loo.append(x[4][en][0] / x[4]['tm'][0])
    print(f'   θ ailesi LOO geometrik ort.: {f(go(loo), 3)}; TM\'den iyi {sum(1 for v in loo if v < 0.999)}/{len(loo)}')

    # ---------------------------------------------------------------- HDP/DEM-yoğun iller
    print('\n\n# Milliyetçi partinin kazancı HDP/DEM-yoğun illerde (2015 Haziran HDP ≥ %35 olan iller)')
    h15 = g.paket(g.PAKET / 'genel_secim_haziran_2015_il.csv', {'hdp': ['HDP']})
    yogun = sorted(il for il, d in h15.items() if d['hdp'] / (d['hdp'] + d['diger']) >= 0.35)
    print('   iller (%d): %s' % (len(yogun), ', '.join(yogun)))
    ys = ['tm', 'thk:1.0:0.02', 'th:1.0:0.0', 'karma:0.5', 'karma:0.75', 'karma:1.0']
    print('| Durum | Parti | ulusal taban→hedef | yoğun illerde taban | gerçek | ' + ' | '.join(ys) + ' |')
    print('|---|---|---|---|---|' + '---|' * len(ys))
    for c in D:
        for parti in c.odak:
            if parti not in ('mhp', 'mhpiyi', 'zafer', 'bbp', 'yrp', 'sp', 'mg') or 'eşleşik ilçe,' in c.ad:
                continue
            k = c.partiler.index(parti)
            idx = [i for i, b in enumerate(c.birim) if (b if isinstance(b, str) else b[0]) in yogun]
            if not idx:
                continue
            W = sum(c.w[i] for i in idx)
            tb = 100 * sum(c.w[i] * c.p[i][k] for i in idx) / W
            gr = 100 * sum(c.w[i] * c.y[i][k] for i in idx) / W
            hs = []
            for ad in ys:
                t = tahmin(c, k, ad)
                hs.append(100 * sum(c.w[i] * t[i][k] for i in idx) / W)
            print(f'| {c.ad} | {parti} | {f(100 * c.B[k])}→{f(100 * c.T[k])} | {f(tb)} | {f(gr)} | '
                  + ' | '.join(f(h) for h in hs) + f' |  (n={len(idx)})')


if __name__ == '__main__':
    main()
