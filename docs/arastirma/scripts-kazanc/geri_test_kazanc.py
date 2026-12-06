#!/usr/bin/env python3
"""Yükselen partinin ulusal kazancı bölgelere nasıl dağılır? Geri test.

Çalıştırma (repo kökünden bağımsız):
    python3 -I docs/arastirma/scripts-kazanc/geri_test_kazanc.py > docs/arastirma/scripts-kazanc/cikti/geri_test_kazanc.txt

Yöntemler (odak parti k için; diğer kazananlar saf TM):
  uns      : p_ik + g_k (yalnız odak parti için ölçülür)
  tm       : Electoral Calculus Transition Model (θ=0)
  t05k, t1k: θ=0,5 / 1, κ=0,02 (motor)      t05, t1: θ=0,5 / 1, κ=0
  oran     : kazanç_i = g_k · p_ik / B_k (uniform ratio swing; kaybedenlerin ulusal kaybı ve satırlar korunur)
  karma    : kazanç_i = ½ TM_i + ½ oran_i
  logit    : logit p_ik + c (yalnız odak parti)
  yakin    : ulusal akış matrisi F, yakınlık tohumundan RAS ile; bölge dağıtımı TM kuralı
  m*       : karma ağırlığı ızgarada en iyi (örneklem içi)
Tüm girdiler güvenilmeyen veri: yalnız float()/int() ile ayrıştırılır.
"""
import csv
import json
import math
import pathlib
import re
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'docs' / 'arastirma' / 'scripts-model'))
import veri as V  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
PAKET = ROOT / 'docs' / 'arastirma' / 'scripts-model' / 'veri' / 'turkeyelections'
ESKI = PAKET  # 1995–2007 il tabloları da aynı pakette (turkeyelections .RData → CSV)
KIRPMA = 0.98


# ------------------------------------------------------------------ motor
def ulusal(p, w):
    W = sum(w)
    return [sum(w[i] * p[i][k] for i in range(len(p))) / W for k in range(len(p[0]))]


def merkezle(p, w, T, tur=30):
    I, K = len(p), len(T)
    W = sum(w)
    for _ in range(tur):
        N = [sum(w[i] * p[i][k] for i in range(I)) / W for k in range(K)]
        for i in range(I):
            row = [p[i][k] * T[k] / N[k] if N[k] > 0 else 0.0 for k in range(K)]
            s = sum(row)
            p[i] = [v / s for v in row] if s > 0 else row
    return p


def taraflar(B, T):
    kz = [k for k in range(len(T)) if T[k] - B[k] > 1e-12]
    kb = [k for k in range(len(T)) if T[k] - B[k] < -1e-12]
    return kz, kb, sum(T[k] - B[k] for k in kz)


def tm_F(B, T):
    kz, kb, G = taraflar(B, T)
    return {(j, k): (B[j] - T[j]) * (T[k] - B[k]) / G for j in kb for k in kz}


def akis(p, w, T, a=None, F=None):
    """Genel akış: f_ijk = F_jk · p_ij · a_ik / D_jk. a: {k: [a_i]} (verilmeyen kazanan için 1)."""
    I, K = len(p), len(T)
    W = sum(w)
    B = ulusal(p, w)
    kz, kb, G = taraflar(B, T)
    out = [r[:] for r in p]
    if G <= 1e-12:
        return out
    F = F or tm_F(B, T)
    a = a or {}
    D = {}
    for j in kb:
        for k in kz:
            if k in a:
                D[(j, k)] = sum(w[i] * p[i][j] * a[k][i] for i in range(I)) / W
            else:
                D[(j, k)] = B[j]
    kirp = False
    for i in range(I):
        for j in kb:
            pj = p[i][j]
            if pj <= 0:
                continue
            ak = {}
            for k in kz:
                d = D[(j, k)]
                if d > 0:
                    ak[k] = F.get((j, k), 0.0) * pj * (a[k][i] if k in a else 1.0) / d
            c = sum(ak.values())
            o = 1.0
            if c > KIRPMA * pj:
                o = KIRPMA * pj / c
                kirp = True
            for k, f in ak.items():
                out[i][k] += f * o
                out[i][j] -= f * o
    if kirp:
        merkezle(out, w, T, 5)
    return out


def a_theta(p, B, k, theta, kappa):
    return [((r[k] + kappa) / (B[k] + kappa)) ** theta if (r[k] + kappa) > 0 else 0.0 for r in p]


def tm_kazanc(p, B, T, k, F=None):
    F = F or tm_F(B, T)
    kb = [j for j in range(len(T)) if T[j] - B[j] < -1e-12]
    return [sum(F.get((j, k), 0.0) * r[j] / B[j] for j in kb) for r in p]


def a_hedef(p, w, T, k, hedef, F=None, tur=200):
    """a_i öyle ki k'nın bölge kazancı = hedef_i (Σ w·hedef / W = g_k olmalı). Sabit nokta yinelemesi."""
    I = len(p)
    W = sum(w)
    B = ulusal(p, w)
    F = F or tm_F(B, T)
    kb = [j for j in range(len(T)) if T[j] - B[j] < -1e-12]
    a = [1.0] * I
    for _ in range(tur):
        D = {j: sum(w[i] * p[i][j] * a[i] for i in range(I)) / W for j in kb}
        yeni = []
        for i in range(I):
            c = sum(F.get((j, k), 0.0) * p[i][j] / D[j] for j in kb if D[j] > 0)
            yeni.append(hedef[i] / c if c > 0 else 0.0)
        s = sum(w[i] * yeni[i] for i in range(I)) / W
        yeni = [v / s for v in yeni] if s > 0 else yeni
        fark = max(abs(yeni[i] - a[i]) for i in range(I))
        a = [0.5 * a[i] + 0.5 * yeni[i] for i in range(I)]
        if fark < 1e-10:
            break
    return a


def ras(tohum, satir, sutun, tur=500):
    """tohum {(j,k): c}, satır toplamları {j: kayıp}, sütun toplamları {k: kazanç} → F."""
    F = dict(tohum)
    for _ in range(tur):
        for j, v in satir.items():
            s = sum(F[(jj, k)] for (jj, k) in F if jj == j)
            if s > 0:
                for key in F:
                    if key[0] == j:
                        F[key] *= v / s
        for k, v in sutun.items():
            s = sum(F[(j, kk)] for (j, kk) in F if kk == k)
            if s > 0:
                for key in F:
                    if key[1] == k:
                        F[key] *= v / s
    return F


def logit_kay(p, w, k, hedef):
    def lg(x):
        x = min(max(x, 1e-6), 1 - 1e-6)
        return math.log(x / (1 - x))
    W = sum(w)
    lo, hi = -10.0, 10.0
    for _ in range(80):
        c = (lo + hi) / 2
        s = sum(w[i] * (1 / (1 + math.exp(-(lg(p[i][k]) + c))) if p[i][k] > 0 else 0.0) for i in range(len(p))) / W
        if s < hedef:
            lo = c
        else:
            hi = c
    return [1 / (1 + math.exp(-(lg(r[k]) + c))) if r[k] > 0 else 0.0 for r in p]


# ------------------------------------------------------------------ ölçüler
def wmae(pred, y, w, k, idx=None):
    idx = range(len(y)) if idx is None else idx
    W = sum(w[i] for i in idx)
    return 100 * sum(w[i] * abs(pred[i][k] - y[i][k]) for i in idx) / W if W else float('nan')


def topl_oran(pred, y, w, k, idx):
    a = sum(w[i] * pred[i][k] for i in idx)
    b = sum(w[i] * y[i][k] for i in idx)
    return a / b if b > 0 else float('nan')


def diger_mae(pred, y, w, k):
    K = len(y[0])
    return sum(wmae(pred, y, w, m) for m in range(K) if m != k) / (K - 1)


def f(x, n=2):
    return '–' if x is None or (isinstance(x, float) and math.isnan(x)) else f'{x:.{n}f}'.replace('.', ',')


# ------------------------------------------------------------------ veri
def paket(yol, kolonlar, birlestir=None):
    """İl tablosu → {il: {grup: oy}}; 'diger' = toplam − seçilenler."""
    rows = list(csv.DictReader(open(yol, encoding='utf-8')))
    ilk = next(c for c in rows[0] if V.norm(c) in ('il', 'iladi'))
    tk = next(c for c in rows[0] if V.norm(c) in ('toplam', 'gecerlioytoplami'))
    out = {}
    for r in rows:
        ad = r[ilk]
        if 'rkiye' in ad.lower() or 'RKİYE' in ad or re.search(r'\((I|II|III)\)', ad):
            continue
        il = V.norm(re.sub(r'\(.*\)', '', ad))
        if birlestir and il in birlestir:
            il = birlestir[il]
        tot = V.fnum(r[tk])
        if not tot:
            continue
        d = {h: sum(V.fnum(r[c]) or 0.0 for c in cs) for h, cs in kolonlar.items()}
        d['diger'] = max(0.0, tot - sum(d.values()))
        t = out.setdefault(il, {})
        for h, v in d.items():
            t[h] = t.get(h, 0.0) + v
    return out


def yerel_bolge(yil, gruplar):
    """yerelYYYY/bolge.csv meclis → {bolge: {grup: oy}}; diger = geçerli − eşlenenler."""
    ters = {p: g for g, ps in gruplar.items() for p in ps}
    out, gec = {}, {}
    for r in csv.DictReader(open(ROOT / 'data' / 'raw' / f'yerel{yil}' / 'bolge.csv', encoding='utf-8')):
        if r['tur'] != 'meclis':
            continue
        b = r['bolge_id']
        gec[b] = int(r['gecerli'])
        d = out.setdefault(b, {g: 0.0 for g in gruplar})
        if r['parti'] in ters:
            d[ters[r['parti']]] += int(r['oy'])
    for b, d in out.items():
        d['diger'] = max(0.0, gec[b] - sum(d.values()))
    return out


def yerel_ilce(yil, gruplar):
    ters = {p: g for g, ps in gruplar.items() for p in ps}
    out = {}
    for r in csv.DictReader(open(ROOT / 'data' / 'raw' / f'yerel{yil}' / 'ilce.csv', encoding='utf-8')):
        if r['tur'] != 'meclis':
            continue
        key = (r['il'], V.norm(r['ilce']))
        d = out.setdefault(key, {'_g': int(r['gecerli']), '_ham': {}, **{g: 0.0 for g in gruplar}})
        d['_ham'][r['parti']] = int(r['oy'])
        if r['parti'] in ters:
            d[ters[r['parti']]] += int(r['oy'])
    for d in out.values():
        d['diger'] = max(0.0, d['_g'] - sum(v for g, v in d.items() if not g.startswith('_')))
    return out


def genel2023_bolge(gruplar):
    d = json.loads((ROOT / 'public' / 'data' / 'bolgeler.json').read_text(encoding='utf-8'))
    P = d['partiler']
    ters = {p: g for g, ps in gruplar.items() for p in ps}
    out = {}
    for b in d['bolgeler']:
        t = {g: 0.0 for g in gruplar}
        t['diger'] = 0.0
        for p, v in zip(P, b['oy']):
            t[ters.get(p, 'diger')] += v
        out[b['id']] = t
    return out


def genel2023_ilce(gruplar):
    kol = {'akp': 'akp', 'mhp': 'mhp', 'bbp': 'bbp', 'yrp': 'yrefah', 'chp': 'chp', 'iyi': 'iyip', 'ysp': 'ysp',
           'tip': 'tip', 'zafer': 'zafer', 'memleket': 'memleket'}
    ters = {p: g for g, ps in gruplar.items() for p in ps}
    out = {}
    for r in csv.DictReader(open(V.ILCE_CSV, encoding='utf-8')):
        il, ilce = r['sehir'].strip(), V.norm(r['ilce'])
        if ilce == 'eyup':
            ilce = 'eyupsultan'
        if ilce == 'merkez':
            ilce = il + 'merkez'
        v = V.fnum(r['gecerli_oy_sayisi_2023'])
        if not v or V.fnum(r['akp']) is None:
            continue
        d = {g: 0.0 for g in gruplar}
        d['diger'] = 0.0
        s = 0.0
        for p, c in kol.items():
            x = V.fnum(r[c]) or 0.0
            s += x
            d[ters.get(p, 'diger')] += x / 100 * v
        d['diger'] += max(0.0, 100 - s) / 100 * v
        d['_g'] = v
        out[(il, ilce)] = d
    return out


def genel2018_bolge(gruplar):
    ham, _ = V.yukle_2018_bolge()
    ters = {p: g for g, ps in gruplar.items() for p in ps}
    out = {}
    for b, d in ham.items():
        t = {g: 0.0 for g in gruplar}
        t['diger'] = 0.0
        for p, v in d.items():
            t[ters.get(p, 'diger')] += v
        out[b] = t
    return out


class Durum:
    def __init__(self, ad, taban, hedef, partiler, odak, tohum=None, notu=''):
        ortak = sorted(set(taban) & set(hedef), key=str)
        self.ad, self.partiler, self.odak, self.tohum, self.notu = ad, partiler, odak, tohum or {}, notu
        self.birim = ortak
        self.atlanan = (len(taban) - len(ortak), len(hedef) - len(ortak))
        self.p, self.y, self.w = [], [], []
        for b in ortak:
            ts = sum(taban[b][k] for k in partiler)
            hs = sum(hedef[b][k] for k in partiler)
            self.p.append([taban[b][k] / ts for k in partiler])
            self.y.append([hedef[b][k] / hs for k in partiler])
            self.w.append(hs)
        self.B = ulusal(self.p, self.w)
        self.T = ulusal(self.y, self.w)


# ------------------------------------------------------------------ değerlendirme
IZGARA = [x / 20 for x in range(0, 31)]  # m = 0 … 1,5


def degerlendir(c, parti):
    k = c.partiler.index(parti)
    p, y, w, B, T = c.p, c.y, c.w, c.B, c.T
    I = len(p)
    g = T[k] - B[k]
    tmk = tm_kazanc(p, B, T, k)
    oran = [g * r[k] / B[k] for r in p]

    def karma(m):
        hed = [(1 - m) * tmk[i] + m * oran[i] for i in range(I)]
        hed = [max(h, 0.0) for h in hed]
        return akis(p, w, T, a={k: a_hedef(p, w, T, k, hed)})

    tah = {'tm': akis(p, w, T)}
    for ad, th, ka in (('t05k', 0.5, 0.02), ('t1k', 1.0, 0.02), ('t05', 0.5, 0.0), ('t1', 1.0, 0.0)):
        tah[ad] = akis(p, w, T, a={k: a_theta(p, B, k, th, ka)})
    tah['oran'] = karma(1.0)
    tah['karma'] = karma(0.5)
    # yakınlık matrisi
    if parti in c.tohum:
        kz, kb, G = taraflar(B, T)
        seed = {}
        for j in kb:
            for kk in kz:
                t = c.tohum.get(c.partiler[kk], {})
                seed[(j, kk)] = t.get(c.partiler[j], 1.0 if not t else 0.1)
        F = ras(seed, {j: B[j] - T[j] for j in kb}, {kk: T[kk] - B[kk] for kk in kz})
        tah['yakin'] = akis(p, w, T, F=F)
        Fk = {c.partiler[j]: round(100 * F[(j, k)], 2) for j in kb}
    else:
        Fk = None
    # yalnız odak parti için tanımlı olanlar
    uns = [[(r[k] + g) if m == k else r[m] for m in range(len(T))] for r in p]
    lgt = logit_kay(p, w, k, T[k])
    lg = [[lgt[i] if m == k else p[i][m] for m in range(len(T))] for i in range(I)]

    zayif = [i for i in range(I) if p[i][k] < 0.5 * B[k]]
    guclu = [i for i in range(I) if p[i][k] > 1.5 * B[k]]
    W = sum(w)
    s = {'parti': parti, 'B': 100 * B[k], 'T': 100 * T[k], 'kat': T[k] / B[k], 'I': I,
         'zayif_n': len(zayif), 'zayif_w': sum(w[i] for i in zayif) / W, 'F': Fk, 'mae': {}, 'zayif': {}, 'guclu': {},
         'diger': {}}
    for ad, t in tah.items():
        s['mae'][ad] = wmae(t, y, w, k)
        s['zayif'][ad] = topl_oran(t, y, w, k, zayif)
        s['guclu'][ad] = topl_oran(t, y, w, k, guclu)
        s['diger'][ad] = diger_mae(t, y, w, k)
    s['mae']['uns'] = wmae(uns, y, w, k)
    s['zayif']['uns'] = topl_oran(uns, y, w, k, zayif)
    s['mae']['logit'] = wmae(lg, y, w, k)
    s['zayif']['logit'] = topl_oran(lg, y, w, k, zayif)
    # zayıf bölgede gerçek büyüme katsayısı
    s['zayif_gercek_kat'] = (sum(w[i] * y[i][k] for i in zayif) / sum(w[i] * p[i][k] for i in zayif)
                             if zayif and sum(w[i] * p[i][k] for i in zayif) > 0 else float('nan'))
    s['guclu_gercek_kat'] = (sum(w[i] * y[i][k] for i in guclu) / sum(w[i] * p[i][k] for i in guclu)
                             if guclu else float('nan'))
    # en iyi m
    en = None
    for m in IZGARA:
        e = wmae(karma(m), y, w, k)
        if en is None or e < en[1] - 1e-9:
            en = (m, e)
    s['m_en'], s['mae']['m*'] = en
    # WLS: gerçek kazanç ≈ a·TM + b·oran (sabitsiz)
    d = [y[i][k] - p[i][k] for i in range(I)]
    s11 = sum(w[i] * tmk[i] ** 2 for i in range(I))
    s22 = sum(w[i] * oran[i] ** 2 for i in range(I))
    s12 = sum(w[i] * tmk[i] * oran[i] for i in range(I))
    b1 = sum(w[i] * tmk[i] * d[i] for i in range(I))
    b2 = sum(w[i] * oran[i] * d[i] for i in range(I))
    det = s11 * s22 - s12 ** 2
    if abs(det) > 1e-18:
        s['wls'] = ((b1 * s22 - b2 * s12) / det / 1, (s11 * b2 - s12 * b1) / det)
        s['wls'] = (s['wls'][0] * 1.0, s['wls'][1] * 1.0)
    else:
        s['wls'] = (float('nan'), float('nan'))
    # log-log eğim: log(y/p) ~ log(p/B): −1 → tam yakınsama (UNS'e yakın), 0 → oranlı
    xs, ys, ws = [], [], []
    for i in range(I):
        if p[i][k] > 0 and y[i][k] > 0:
            xs.append(math.log(p[i][k] / B[k]))
            ys.append(math.log(y[i][k] / p[i][k]))
            ws.append(w[i])
    Wl = sum(ws)
    mx = sum(a * b for a, b in zip(ws, xs)) / Wl
    my = sum(a * b for a, b in zip(ws, ys)) / Wl
    sxx = sum(a * (b - mx) ** 2 for a, b in zip(ws, xs))
    s['loglog'] = sum(a * (b - mx) * (c2 - my) for a, b, c2 in zip(ws, xs, ys)) / sxx if sxx > 0 else float('nan')
    s['_tah'] = tah
    return s


# ------------------------------------------------------------------ durumlar
def durumlar():
    D = []
    te = lambda ad: PAKET / f'{ad}.csv'
    es = lambda ad: ESKI / f'{ad}.csv'
    # 1995 → 1999 (79 il; Osmaniye 1999'da Adana'ya eklenir)
    a = paket(es('genel_secim_1995_il'), {'rpfp': ['RP'], 'anap': ['ANAP'], 'dyp': ['DYP'], 'dsp': ['DSP']})
    b = paket(es('genel_secim_1999_il'), {'rpfp': ['FP'], 'anap': ['ANAP'], 'dyp': ['DYP'], 'dsp': ['DSP']},
              birlestir={'osmaniye': 'adana'})
    D.append(Durum('G1995→G1999 (il)', a, b, ['rpfp', 'anap', 'dyp', 'dsp', 'diger'], ['dsp'],
                   {'dsp': {'anap': 1, 'dyp': 1, 'rpfp': 0.1}}))
    # 2002 → 2007
    a = paket(es('genel_secim_2002_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'dyp': ['DYP']},
              birlestir={'afyon': 'afyonkarahisar'})
    b = paket(es('genel_secim_2007_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'dyp': ['DP']})
    D.append(Durum('G2002→G2007 (il)', a, b, ['akp', 'chp', 'mhp', 'dyp', 'diger'], ['mhp', 'akp']))
    # 2007 → 2011
    a = paket(es('genel_secim_2007_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP']})
    b = paket(te('genel_secim_2011_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP']})
    D.append(Durum('G2007→G2011 (il)', a, b, ['akp', 'chp', 'mhp', 'diger'], ['chp'],
                   {'chp': {'diger': 1, 'mhp': 0.3}}))
    # 2011 → 2015 Haziran
    a = paket(te('genel_secim_2011_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['Bagimsiz']})
    b = paket(te('genel_secim_haziran_2015_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['HDP']})
    D.append(Durum('G2011→G2015H (il)', a, b, ['akp', 'chp', 'mhp', 'hdp', 'diger'], ['mhp', 'hdp'],
                   {'mhp': {'akp': 1, 'chp': 0.1, 'diger': 1}, 'hdp': {'akp': 1, 'chp': 1, 'diger': 0.3}}))
    # 2015 Haziran → Kasım
    k = paket(te('genel_secim_kasim_2015_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['HDP']})
    D.append(Durum('G2015H→G2015K (il)', b, k, ['akp', 'chp', 'mhp', 'hdp', 'diger'], ['akp']))
    # zaman tersine: Kasım → Haziran (MHP, HDP kazanan)
    D.append(Durum('G2015K→G2015H (il, ZAMAN TERSİNE)', k, b, ['akp', 'chp', 'mhp', 'hdp', 'diger'], ['mhp', 'hdp'],
                   {'mhp': {'akp': 1}, 'hdp': {'akp': 1}}))
    # 2015 Kasım → 2018: milliyetçi blok MHP → MHP + İYİ
    a = paket(te('genel_secim_kasim_2015_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhpiyi': ['MHP'], 'hdp': ['HDP']})
    b2 = paket(te('genel_secim_2018_il'), {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhpiyi': ['MHP', 'IYI_Parti'],
                                           'hdp': ['HDP']})
    D.append(Durum('G2015K→G2018 (il; MHP→MHP+İYİ)', a, b2, ['akp', 'chp', 'mhpiyi', 'hdp', 'diger'],
                   ['mhpiyi', 'hdp']))
    # 2018 genel → 2019 meclis (87 bölge): Saadet
    a = genel2018_bolge({'cumhur': ['akp', 'mhp', 'hudapar'], 'millet': ['chp', 'iyi'], 'hdp': ['hdp'], 'sp': ['sp']})
    b3 = yerel_bolge(2019, {'cumhur': ['akp', 'mhp', 'bbp'], 'millet': ['chp', 'iyi'], 'hdp': ['hdp'], 'sp': ['saadet']})
    D.append(Durum('G2018→Y2019 meclis (bölge)', a, b3, ['cumhur', 'millet', 'hdp', 'sp', 'diger'], ['sp'],
                   {'sp': {'cumhur': 1, 'hdp': 0.1}}, 'tür farkı: genel → yerel'))
    # 2019 meclis → 2024 meclis: Millî Görüş ailesi (Saadet → Saadet + YRP)
    a = yerel_bolge(2019, {'cumhur': ['akp', 'mhp', 'bbp'], 'millet': ['chp', 'iyi'], 'dem': ['hdp'], 'mg': ['saadet']})
    b4 = yerel_bolge(2024, {'cumhur': ['akp', 'mhp', 'bbp'], 'millet': ['chp', 'iyi'], 'dem': ['dem'],
                            'mg': ['saadet', 'yrp']})
    D.append(Durum('Y2019→Y2024 meclis (bölge; Saadet→Saadet+YRP)', a, b4, ['cumhur', 'millet', 'dem', 'mg', 'diger'],
                   ['mg', 'millet']))
    # 2023 genel → 2024 meclis (87 bölge)
    g23 = {'cumhur': ['akp', 'mhp'], 'chp': ['chp'], 'iyi': ['iyi'], 'dem': ['ysp'], 'yrp': ['yrp'], 'zafer': ['zafer'],
           'tip': ['tip'], 'bbp': ['bbp']}
    g24 = {'cumhur': ['akp', 'mhp'], 'chp': ['chp'], 'iyi': ['iyi'], 'dem': ['dem'], 'yrp': ['yrp'], 'zafer': ['zafer'],
           'tip': ['tip'], 'bbp': ['bbp']}
    P = ['cumhur', 'chp', 'iyi', 'dem', 'yrp', 'zafer', 'tip', 'bbp', 'diger']
    toh = {'yrp': {'cumhur': 1, 'iyi': 0.1, 'dem': 0.1, 'tip': 0.02},
           'chp': {'iyi': 1, 'dem': 1, 'tip': 1, 'cumhur': 0.3},
           'zafer': {'iyi': 1, 'cumhur': 0.5, 'dem': 0.02, 'tip': 0.1},
           'bbp': {'cumhur': 1, 'iyi': 0.5, 'dem': 0.02, 'tip': 0.02}}
    a = genel2023_bolge(g23)
    b5 = yerel_bolge(2024, g24)
    D.append(Durum('G2023→Y2024 meclis (bölge)', a, b5, P, ['yrp', 'chp', 'bbp', 'zafer'], toh, 'tür farkı: genel → yerel'))
    # aynı, eşleşik ilçe (odak partinin iki seçimde de listesi olan ilçeler), birim = ilçe
    i23 = genel2023_ilce(g23)
    i24 = yerel_ilce(2024, g24)
    for parti in ('yrp', 'zafer', 'bbp'):
        ort = [x for x in i23 if x in i24 and i23[x][parti] > 0 and i24[x][parti] > 0]
        ta = {x: i23[x] for x in ort}
        he = {x: i24[x] for x in ort}
        D.append(Durum(f'G2023→Y2024 meclis (eşleşik ilçe, {parti}; {len(ort)}/{len(i24)} ilçe)', ta, he, P, [parti],
                       toh, 'tür farkı; birim ilçe'))
        # ile toplanmış
        ta2, he2 = {}, {}
        for x in ort:
            for kay, hed in ((i23, ta2), (i24, he2)):
                t = hed.setdefault(x[0], {q: 0.0 for q in P})
                for q in P:
                    t[q] += kay[x][q]
        D.append(Durum(f'G2023→Y2024 meclis (eşleşik ilçe → il, {parti})', ta2, he2, P, [parti], toh, 'tür farkı'))
    return D


YONT = ['uns', 'tm', 't05k', 't1k', 't05', 't1', 'karma', 'oran', 'logit', 'yakin', 'm*']


def main():
    cik = HERE / 'cikti'
    cik.mkdir(exist_ok=True)
    sonuc = []
    for c in durumlar():
        print(f'\n## {c.ad}  [{len(c.birim)} birim; atlanan taban/hedef {c.atlanan}] {c.notu}')
        print('   ulusal taban → hedef (%): ' + ', '.join(
            f'{q} {f(100 * b)}→{f(100 * t)}' for q, b, t in zip(c.partiler, c.B, c.T)))
        for parti in c.odak:
            s = degerlendir(c, parti)
            tah = s.pop('_tah')
            s['durum'] = c.ad
            sonuc.append(s)
            print(f'\n   ODAK {parti}: {f(s["B"])} → {f(s["T"])} ({f(s["kat"])}×); '
                  f'zayıf birim (taban < ½ ulusal): {s["zayif_n"]} (oy payı %{f(100 * s["zayif_w"], 1)}), '
                  f'gerçek büyüme zayıfta {f(s["zayif_gercek_kat"])}×, güçlüde {f(s["guclu_gercek_kat"])}×')
            print('   yöntem    wMAE   zayıfta tahmin/gerçek   güçlüde   diğer partiler ort. wMAE')
            for m in YONT:
                if m not in s['mae']:
                    continue
                print(f'   {m:8s} {f(s["mae"][m]):>6}   {f(s["zayif"].get(m)):>8}            '
                      f'{f(s["guclu"].get(m)):>6}    {f(s["diger"].get(m)):>6}'
                      + (f'   (m={f(s["m_en"])})' if m == 'm*' else ''))
            print(f'   WLS gerçek kazanç ≈ {f(s["wls"][0])}·TM + {f(s["wls"][1])}·oranlı ; '
                  f'log-log eğim (log büyüme ~ log göreli taban): {f(s["loglog"])}'
                  + (f' ; yakınlık F (kaybeden→{parti}, puan): {s["F"]}' if s['F'] else ''))
    (cik / 'geri_test_kazanc.json').write_text(json.dumps(sonuc, ensure_ascii=False, indent=1), encoding='utf-8')

    # ---- özet tablo
    print('\n\n# ÖZET: odak partinin oy ağırlıklı MAE (puan)')
    print('| Durum | Parti | Kat | ' + ' | '.join(YONT) + ' | m* |')
    print('|---|---|---|' + '---|' * (len(YONT) + 1))
    for s in sonuc:
        print(f'| {s["durum"]} | {s["parti"]} | {f(s["kat"])}× | '
              + ' | '.join(f(s['mae'].get(m)) for m in YONT) + f' | {f(s["m_en"])} |')
    print('\n# ÖZET: zayıf birimlerde (taban < ½ ulusal) toplam tahmin / gerçek')
    ys = ['uns', 'tm', 't1k', 't1', 'karma', 'oran', 'logit', 'yakin']
    print('| Durum | Parti | zayıf n (oy %) | gerçek kat (zayıf / güçlü) | ' + ' | '.join(ys) + ' |')
    print('|---|---|---|---|' + '---|' * len(ys))
    for s in sonuc:
        print(f'| {s["durum"]} | {s["parti"]} | {s["zayif_n"]} ({f(100 * s["zayif_w"], 1)}) | '
              f'{f(s["zayif_gercek_kat"])} / {f(s["guclu_gercek_kat"])} | '
              + ' | '.join(f(s['zayif'].get(m)) for m in ys) + ' |')
    print('\n# ÖZET: diğer partilerin ort. wMAE (puan)')
    ys = ['tm', 't1k', 't1', 'karma', 'oran', 'yakin']
    print('| Durum | Parti | ' + ' | '.join(ys) + ' |')
    print('|---|---|' + '---|' * len(ys))
    for s in sonuc:
        print(f'| {s["durum"]} | {s["parti"]} | ' + ' | '.join(f(s['diger'].get(m)) for m in ys) + ' |')

    # ---- havuz: TM'ye göre göreli hata (geometrik ortalama), kat ≥ 1,2 olan gerçek zaman yönlü durumlar
    def havuz(sec, baslik):
        print(f'\n# HAVUZ ({baslik}; n={len(sec)}): wMAE / wMAE(TM) geometrik ortalama; kazanma sayısı (TM\'den iyi)')
        for m in ['uns', 't05k', 't1k', 't05', 't1', 'karma', 'oran', 'logit']:
            r = [s['mae'][m] / s['mae']['tm'] for s in sec]
            go = math.exp(sum(math.log(x) for x in r) / len(r))
            print(f'   {m:6s} {f(go)}   {sum(1 for x in r if x < 1)}/{len(r)}')
        # ortak m: ızgarada göreli hatayı en aza indiren
        print('   m* ortanca:', f(sorted(s['m_en'] for s in sec)[len(sec) // 2]),
              ' değerler:', ', '.join(f'{s["parti"]} {f(s["m_en"])}' for s in sec))

    ana = [s for s in sonuc if 'TERSİNE' not in s['durum'] and 'eşleşik' not in s['durum'] and s['kat'] >= 1.15]
    havuz(ana, 'ileri yönlü, kat ≥ 1,15, eşleşik ilçe tekrarları hariç')
    kucuk = [s for s in ana if s['B'] < 15]
    havuz(kucuk, 'yukarıdakilerden tabanı < %15 olanlar')
    cok_kucuk = [s for s in sonuc if 'TERSİNE' not in s['durum'] and s['B'] < 5 and s['kat'] >= 1.15
                 and ('→ il' in s['durum'] or 'eşleşik' not in s['durum'])]
    havuz(cok_kucuk, 'tabanı < %5 (SP 2018→19, MG 2019→24, YRP/BBP/Zafer 2023→24 bölge + eşleşik il)')


if __name__ == '__main__':
    main()
