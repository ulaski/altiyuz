#!/usr/bin/env python3
"""Yerel seçim MECLİS oyu, iki genel seçim arasındaki bölge coğrafyası değişimini öngörmeye yarar mı?

Test A (ana): 2018 genel (ilçe → 87 bölge) + 31 Mart 2019 meclis oyu (ilçe → 87 bölge) + 2023 ulusal → 2023 bölge.
Test B (ikinci örnek, 81 il): 2011 genel (il) + 30 Mart 2014 meclis oyu (ilçe → il) + 2015 Haziran ulusal → 2015H il.

Bugünkü yöntem geri_test.py'deki gibidir (yapısal eşleme + akış + liste koordinasyonu); yalnız TABAN değişir:
  V1  şekil eğimi:  logit q'_ik = logit q_ik + β·[(logit y_ik − logit q_ik) − m_k]
      y: yerel meclis payı, q: taban genel seçim payı, m_k: o farkın oy ağırlıklı ulusal ortalaması
      (yalnız y>0 ve q>0 olan birimlerde; diğer birimlerde taban aynen kalır).
      'eslesik' sürümü: fark, partinin 2019'da meclis listesi verdiği ilçelerden oluşan alt kümede, 2018 payı da
      aynı alt kümeden hesaplanarak bulunur (stratejik aday çıkarmamayı ayıklar); kapsama < esik ise eğim yok.
  V2  parti başına β (diğerleri 0).
  V3  oran karışımı: q' = (1−λ)·q + λ·ρ_k·y,  ρ_k = Σw q / Σw y (yalnız y>0 birimlerde).
  YP  2023'te "yeni" sayılan BBP için profil olarak 2019 BBP meclis coğrafyası.
Tanı: bugünkü yöntemin artığı (gerçek − tahmin) ile (yerel − genel) sapmasının ilişkisi.

Kullanım (repo kökünden):
  python3 -I docs/arastirma/scripts-model/yerel_geri_test.py data/raw/yerel2019 data/raw/yerel2014 \
      [--json docs/arastirma/scripts-model/cikti/yerel_geri_test.json]
Saf standart kütüphane; girdiler yalnız sayıya çevrilir.
"""
import argparse
import copy
import csv
import json
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import motor as M  # noqa: E402
import veri as V  # noqa: E402
import geri_test as G  # noqa: E402

BETA = [0.0, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0]
LAMBDA = [0.0, 0.1, 0.2, 0.3, 0.5]
EGIM18 = ['akp', 'mhp', 'chp', 'iyi', 'sp', 'hdp']          # eğim uygulanan 2018 kolonları
Y19 = {'akp': ['akp'], 'mhp': ['mhp'], 'chp': ['chp'], 'iyi': ['iyi'], 'sp': ['saadet'], 'hdp': ['hdp'],
       'vp': ['vatan'], 'hudapar': [], 'diger18': ['bbp', 'dp', 'dsp', 'tkp', 'btp', 'bagimsiz', 'diger']}
ETIKET = {'akp': 'AKP', 'mhp': 'MHP', 'chp': 'CHP', 'iyi': 'İYİ', 'sp': 'SP', 'hdp': 'HDP→YSP'}
E = 1e-4


def lg(p):
    return M.logit(p, E)


def f(x, n=2):
    if isinstance(x, float):
        return f'{x:.{n}f}'.replace('.', ',') if math.isfinite(x) else '–'
    return str(x)


def tablo(baslik, satirlar, kolonlar, out):
    out.append(f'\n#### {baslik}\n')
    out.append('| ' + ' | '.join(kolonlar) + ' |')
    out.append('|' + '---|' * len(kolonlar))
    for s in satirlar:
        out.append('| ' + ' | '.join(f(x) for x in s) + ' |')


def pearson(xs, ys, ws=None):
    ws = ws or [1.0] * len(xs)
    W = sum(ws)
    mx = sum(w * x for w, x in zip(ws, xs)) / W
    my = sum(w * y for w, y in zip(ws, ys)) / W
    sxy = sum(w * (x - mx) * (y - my) for w, x, y in zip(ws, xs, ys))
    sxx = sum(w * (x - mx) ** 2 for w, x in zip(ws, xs))
    syy = sum(w * (y - my) ** 2 for w, y in zip(ws, ys))
    if sxx <= 0 or syy <= 0:
        return float('nan'), float('nan')
    return sxy / math.sqrt(sxx * syy), sxy / sxx


# ======================================================================== veri: yerel meclis oyu
def oku_ilce(dizin, tur='meclis'):
    """{(il, norm ilçe): {'bolge', 'gecerli', 'oy': {parti: oy}}}"""
    out = {}
    for r in csv.DictReader(open(pathlib.Path(dizin) / 'ilce.csv', encoding='utf-8')):
        if r['tur'] != tur:
            continue
        k = (r['il'], V.norm(r['ilce']))
        d = out.setdefault(k, {'bolge': r['bolge_id'], 'gecerli': int(r['gecerli']), 'oy': {}})
        d['oy'][r['parti']] = int(r['oy'])
    return out


def bolge_topla(ilce, anahtar):
    """ilçe → bölge (ya da il) payları {birim: {parti: pay}}"""
    oy, g = {}, {}
    for k, d in ilce.items():
        b = anahtar(k, d)
        g[b] = g.get(b, 0) + d['gecerli']
        t = oy.setdefault(b, {})
        for p, v in d['oy'].items():
            t[p] = t.get(p, 0) + v
    return {b: {p: v / g[b] for p, v in t.items()} for b, t in oy.items()}


def ilce_2018():
    """2018 genel seçim ilçe oyları {(il, norm ilçe): {kolon: oy, '_g': geçerli}} (veri.yukle_2018_bolge ile aynı ayıklama)."""
    out = {}
    for r in csv.DictReader(open(V.ILCE_CSV, encoding='utf-8')):
        il, ilce = r['sehir'].strip(), V.norm(r['ilce'])
        if ilce == 'eyup':
            ilce = 'eyupsultan'
        if ilce == 'merkez':  # 2018 CSV 'MERKEZ', YSK 2019 '<İL> MERKEZ'
            ilce = il + 'merkez'
        v = V.fnum(r['gecerli_oy_sayisi_2018'])
        if not v or V.fnum(r['akp_2018']) is None or v > 5e6:
            continue
        d = {'_g': v}
        s = 0.0
        for k, c in V._C18.items():
            x = V.fnum(r[c]) or 0.0
            d[k] = x / 100 * v
            s += x
        d['diger18'] = max(0.0, 100 - s) / 100 * v
        out[(il, ilce)] = d
    return out


# ======================================================================== Test A: 2018 → 2023 (+2019 meclis)
class TestA:
    def __init__(self, y19_dizin, esik=0.5):
        self.c, self.atilan = G.baglam_2018_2023()
        c = self.c
        self.ilce19 = oku_ilce(y19_dizin)
        self.y19 = bolge_topla(self.ilce19, lambda k, d: d['bolge'])
        assert set(self.y19) == set(c.bolgeler), set(self.y19) ^ set(c.bolgeler)
        self.metro = {b: None for b in c.bolgeler}
        bm = oku_ilce(y19_dizin, 'bm')
        igm_il = {k[0] for k in oku_ilce(y19_dizin, 'igm')}
        self.metro = [V.bolge_il(b) not in igm_il for b in c.bolgeler]
        self.i18 = ilce_2018()
        self.esik = esik
        # ilçe eşleşmesi
        self.eslesmeyen19 = sorted(k for k in self.ilce19 if k not in self.i18)
        self.eslesmeyen18 = sorted(k for k in self.i18 if k not in self.ilce19)
        self.kol = {k: n for n, k in enumerate(c.kolonlar)}
        self.q0 = [row[:] for row in c.q]
        self._sapma()

    def yerel_pay(self, i, kol18):
        y = self.y19[self.c.bolgeler[i]]
        return sum(y.get(p, 0.0) for p in Y19[kol18])

    def _sapma(self):
        """d[kip][kol][i] = (logit y − logit q, kapsama) ya da None; kip: 'basit', 'eslesik'."""
        c = self.c
        self.d = {'basit': {}, 'eslesik': {}}
        for kol in Y19:
            if kol == 'hudapar':
                continue
            j = self.kol[kol]
            self.d['basit'][kol] = []
            self.d['eslesik'][kol] = []
            for i, b in enumerate(c.bolgeler):
                q = self.q0[i][j]
                y = self.yerel_pay(i, kol)
                self.d['basit'][kol].append((lg(y) - lg(q), 1.0, y / q) if y > 0 and q > 0 else None)
                # eşleşik: partinin listesi olan ilçeler
                oy19 = g19 = oy18 = g18 = gtum = 0.0
                for k, dd in self.ilce19.items():
                    if dd['bolge'] != b or k not in self.i18:
                        continue
                    r18 = self.i18[k]
                    gtum += r18['_g']
                    v = sum(dd['oy'].get(p, 0) for p in Y19[kol])
                    if v > 0:
                        oy19 += v
                        g19 += dd['gecerli']
                        oy18 += r18[kol]
                        g18 += r18['_g']
                kap = g18 / gtum if gtum else 0.0
                if g19 > 0 and oy18 > 0 and kap >= self.esik:
                    self.d['eslesik'][kol].append((lg(oy19 / g19) - lg(oy18 / g18), kap, (oy19 / g19) / (oy18 / g18)))
                else:
                    self.d['eslesik'][kol].append(None)

    def merkez(self, kip, kol, tur_ayri=False):
        """Oy ağırlıklı ulusal ortalama farkı (tür_ayri: büyükşehir/diğer ayrı)."""
        c = self.c
        out = []
        for grup in ((True, False) if tur_ayri else (None,)):
            idx = [i for i in range(c.I) if self.d[kip][kol][i] is not None and (grup is None or self.metro[i] == grup)]
            W = sum(c.w[i] for i in idx)
            m = sum(c.w[i] * self.d[kip][kol][i][0] for i in idx) / W if W else 0.0
            out.append((grup, m))
        return lambda i: next(m for g, m in out if g is None or g == self.metro[i])

    def taban_egim(self, beta, kip='basit', tur_ayri=False):
        """beta: {kol18: β}. Döner yeni q (I × TABAN_KOLON)."""
        c = self.c
        q = [row[:len(V.K18)] for row in self.q0]
        for kol, b in beta.items():
            if not b:
                continue
            j = self.kol[kol]
            m = self.merkez(kip, kol, tur_ayri)
            for i in range(c.I):
                dd = self.d[kip][kol][i]
                if dd is None:
                    continue
                q[i][j] = M.expit(lg(q[i][j]) + b * (dd[0] - m(i)))
        return self._tamamla(q)

    def taban_oran(self, lam, kip='basit'):
        """lam: {kol18: λ}; q' = (1−λ)q + λ·ρ·y*, y* = q·oran (basit: oran = y/q, yani y* = y; eşleşik: oran listeli
        ilçe alt kümesinden). ρ = Σw q / Σw y* (yalnız oranı tanımlı birimlerde) düzey farkını siler."""
        c = self.c
        q = [row[:len(V.K18)] for row in self.q0]
        for kol, l in lam.items():
            if not l:
                continue
            j = self.kol[kol]
            idx = [i for i in range(c.I) if self.d[kip][kol][i] is not None]
            ys = {i: self.q0[i][j] * self.d[kip][kol][i][2] for i in idx}
            rho = sum(c.w[i] * self.q0[i][j] for i in idx) / sum(c.w[i] * ys[i] for i in idx)
            for i in idx:
                q[i][j] = (1 - l) * self.q0[i][j] + l * rho * ys[i]
        return self._tamamla(q)

    def _tamamla(self, q):
        out = []
        for row in q:
            s = sum(row)
            row = [v / s for v in row]
            d = dict(zip(V.K18, row))
            out.append(row + [d['chp'] + d['sp'], d['akp'] + d['hudapar']])
        return out

    def calistir(self, q=None, kurallar=None, ek_kolon=None):
        c = copy.copy(self.c)
        c.q = q if q is not None else self.q0
        if ek_kolon:  # yalnız donör olarak kullanılan ek kolonlar (ör. bbp19)
            c.kolonlar = list(c.kolonlar) + list(ek_kolon)
            c.q = [row + [ek_kolon[k][i] for k in ek_kolon] for i, row in enumerate(c.q)]
        return c, G.gecmis_yontem(c, kurallar or G.kurallar_23('yarim'))


def olc(c, p):
    """Parti başına MAE (geri_test.hata), oy ağırlıklı MAE, ortalamalar, yanlış sandalye, hata vektörleri."""
    d = G.degerlendir(c, p)
    agir = {}
    vek = {}
    for pt in c.partiler:
        k = c.partiler.index(pt)
        idx = G.maske(c, pt)
        e = {i: 100 * (p[i][k] - c.gercek[i][k]) for i in idx}
        vek[pt] = e
        agir[pt] = sum(c.w[i] * abs(v) for i, v in e.items()) / sum(c.w[i] for i in idx)
    d['agir'] = agir
    d['agir_ort'] = sum(agir.values()) / len(agir)
    d['vek'] = vek
    return d


def bootstrap(vek0, vek1, partiler, n=2000, tohum=7):
    """Bölge yeniden örnekleme: Δ = MAE(varyant) − MAE(taban), partiler üzerinden ortalama; %90 aralık ve P(Δ<0)."""
    idx = sorted(set().union(*[set(vek0[p]) for p in partiler]))
    rnd = random.Random(tohum)
    ds = []
    for _ in range(n):
        s = [rnd.choice(idx) for _ in idx]
        tot = 0.0
        for p in partiler:
            ss = [i for i in s if i in vek0[p]]
            if not ss:
                continue
            tot += sum(abs(vek1[p][i]) - abs(vek0[p][i]) for i in ss) / len(ss)
        ds.append(tot / len(partiler))
    ds.sort()
    return ds[int(0.05 * n)], ds[int(0.95 * n)], sum(1 for x in ds if x < 0) / n


# ======================================================================== Test B: 2011 → 2015H (+2014 meclis), 81 il
class TestB:
    KK = ['akp', 'chp', 'mhp', 'hdp', 'diger']

    def __init__(self, y14_dizin):
        g11 = V.yukle_paket('genel_secim_2011_il', {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['Bagimsiz']})
        h15 = V.yukle_paket('genel_secim_haziran_2015_il', {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['HDP']})
        self.c = G.baglam_il('2011→2015H', g11, h15, self.KK, self.KK)
        ilce = oku_ilce(y14_dizin)
        y = bolge_topla(ilce, lambda k, d: k[0])
        self.y = {il: {'akp': d.get('akp', 0), 'chp': d.get('chp', 0), 'mhp': d.get('mhp', 0),
                       'hdp': d.get('hdp', 0) + d.get('bdp', 0)} for il, d in y.items()}
        for il, d in self.y.items():
            d['diger'] = 1 - sum(d.values())
        assert set(self.y) == set(self.c.bolgeler), set(self.y) ^ set(self.c.bolgeler)
        self.q0 = [row[:] for row in self.c.q]
        self.rules = [{'tur': 'mevcut', 'kolon': [k]} for k in self.KK]

    def taban_egim(self, beta):
        c = self.c
        q = [row[:] for row in self.q0]
        for kol, b in beta.items():
            if not b:
                continue
            j = self.KK.index(kol)
            dd = [(lg(self.y[il][kol]) - lg(self.q0[i][j])) if self.y[il][kol] > 0 and self.q0[i][j] > 0 else None
                  for i, il in enumerate(c.bolgeler)]
            idx = [i for i in range(c.I) if dd[i] is not None]
            m = sum(c.w[i] * dd[i] for i in idx) / sum(c.w[i] for i in idx)
            for i in idx:
                q[i][j] = M.expit(lg(q[i][j]) + b * (dd[i] - m))
        return [[v / sum(r) for v in r] for r in q]

    def taban_oran(self, lam):
        c = self.c
        q = [row[:] for row in self.q0]
        for kol, l in lam.items():
            j = self.KK.index(kol)
            idx = [i for i, il in enumerate(c.bolgeler) if self.y[il][kol] > 0]
            rho = sum(c.w[i] * self.q0[i][j] for i in idx) / sum(c.w[i] * self.y[c.bolgeler[i]][kol] for i in idx)
            for i in idx:
                q[i][j] = (1 - l) * self.q0[i][j] + l * rho * self.y[c.bolgeler[i]][kol]
        return [[v / sum(r) for v in r] for r in q]

    def calistir(self, q=None):
        q = q if q is not None else self.q0
        return self.c, M.akis(M.yapisal(q, self.KK, self.c.w, self.rules, self.c.T), self.c.w, self.c.T)


def olc_b(c, p):
    d = G.degerlendir(c, p)
    d['agir'] = {}
    d['vek'] = {}
    for k, pt in enumerate(c.partiler):
        e = {i: 100 * (p[i][k] - c.gercek[i][k]) for i in range(c.I)}
        d['vek'][pt] = e
        d['agir'][pt] = sum(c.w[i] * abs(v) for i, v in e.items()) / sum(c.w)
    d['agir_ort'] = sum(d['agir'].values()) / len(d['agir'])
    return d


# ======================================================================== ana
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('yerel2019')
    ap.add_argument('yerel2014', nargs='?')
    ap.add_argument('--esik', type=float, default=0.5, help='eşleşik kipte asgari kapsama (2018 oy payı)')
    ap.add_argument('--json', default=str(V.HERE / 'cikti' / 'yerel_geri_test.json'))
    a = ap.parse_args()
    out = ['# Yerel meclis oyu geri testi (yerel_geri_test.py)\n']
    J = {}
    A = TestA(a.yerel2019, a.esik)
    c = A.c
    H = c.partiler
    out.append(f'Atılan 2018 ilçe satırları: {A.atilan}')
    out.append(f'2019 meclis ilçeleri 2018 ilçeleriyle eşleşmeyen: {A.eslesmeyen19}; ters yönde: {A.eslesmeyen18}')

    # ---- kapsama tablosu
    sat = []
    for kol in EGIM18 + ['vp']:
        nb = sum(1 for x in A.d['basit'][kol] if x is not None)
        ne = sum(1 for x in A.d['eslesik'][kol] if x is not None)
        ny = sum(1 for k, d in A.ilce19.items() if sum(d['oy'].get(p, 0) for p in Y19[kol]) > 0)
        q18 = sum(c.w[i] * A.q0[i][A.kol[kol]] for i in range(c.I)) / sum(c.w)
        y19 = sum(c.w[i] * A.yerel_pay(i, kol) for i in range(c.I)) / sum(c.w)
        sat.append([kol, ny, len(A.ilce19), nb, ne, 100 * q18, 100 * y19])
    tablo('A0. 2019 meclis listesi kapsaması ve ulusal düzey (bölge ortalaması, 2023 oy ağırlıklı)', sat,
          ['2018 kolonu', 'Listeli ilçe (2019)', 'İlçe', 'Bölge: basit (y>0)', f'Bölge: eşleşik (kapsama ≥ {a.esik})',
           '2018 genel %', '2019 meclis %'], out)

    taban = olc(*A.calistir())
    J['A_taban'] = {k: v for k, v in taban.items() if k != 'vek'}
    out.append(f"\nTaban (bugünkü yöntem): Ort. MAE {f(taban['ort_mae'])}, yanlış sandalye {taban['sandalye']['yanlis']}")

    def satir(ad, d, ana=None):
        return [ad] + [d['parti'][p]['mae'] for p in H] + [d['ort_mae'], d['agir_ort'], d['sandalye']['yanlis']]

    kol_bas = ['Varyant'] + H + ['Ort. MAE', 'Ağırlıklı ort. MAE', 'Yanlış sandalye']

    # ---- Tanı
    for kip in ('basit', 'eslesik'):
        sat = []
        ptab = olc(*A.calistir())  # noqa
        p0 = A.calistir()[1]
        for kol, h23 in (('akp', ['akp']), ('mhp', ['mhp']), ('chp', ['chp']), ('iyi', ['iyi']), ('hdp', ['ysp']),
                         ('sp', ['chp'])):
            ks = [H.index(x) for x in h23]
            m = A.merkez(kip, kol)
            idx = [i for i in G.maske(c, h23[0]) if A.d[kip][kol][i] is not None]
            art_p = [100 * sum(c.gercek[i][k] - p0[i][k] for k in ks) for i in idx]
            sap_p = [100 * (A.yerel_pay(i, kol) - A.q0[i][A.kol[kol]]) for i in idx]
            art_l = [lg(sum(c.gercek[i][k] for k in ks)) - lg(sum(p0[i][k] for k in ks)) for i in idx]
            sap_l = [A.d[kip][kol][i][0] - m(i) for i in idx]
            r1, e1 = pearson(sap_p, art_p)
            r2, e2 = pearson(sap_l, art_l)
            r3, e3 = pearson(sap_l, art_l, [c.w[i] for i in idx])
            sat.append([f'{kol}18 → {"+".join(h23)}23', len(idx), r1, e1, r2, e2, r3, e3])
            J.setdefault('A_tani', {})[f'{kip}|{kol}'] = {'n': len(idx), 'r_puan': r1, 'egim_puan': e1,
                                                         'r_logit': r2, 'egim_logit': e2, 'r_logit_w': r3, 'egim_logit_w': e3}
        tablo(f'A1-tanı ({kip}). Bugünkü yöntemin 2023 artığı ile 2019 meclis − 2018 genel sapması, bölge düzeyi', sat,
              ['Parti', 'Bölge', 'r (puan)', 'Eğim (puan)', 'r (logit, merkezli)', 'Eğim (logit) ≈ en iyi β',
               'r (logit, oy ağırlıklı)', 'Eğim (logit, ağırlıklı)'], out)

    # ---- V1: ortak β
    sat = [satir('Taban (β=0)', taban)]
    for kip in ('basit', 'eslesik'):
        for tur_ayri in (False, True):
            for b in BETA[1:]:
                d = olc(*A.calistir(A.taban_egim({k: b for k in EGIM18}, kip, tur_ayri)))
                ad = f'V1 {kip}{" tür-merkezli" if tur_ayri else ""} β={f(b)}'
                J.setdefault('A_V1', {})[ad] = {k: v for k, v in d.items() if k != 'vek'}
                sat.append(satir(ad, d))
    tablo('A2. V1 — tüm ana partilere (AKP, MHP, CHP, İYİ, SP, HDP) ortak β ile şekil eğimi', sat, kol_bas, out)

    # ---- V2: parti başına β
    sat = []
    en_iyi = {}
    for kip in ('basit', 'eslesik'):
        for kol in EGIM18:
            hedef = {'akp': 'akp', 'mhp': 'mhp', 'chp': 'chp', 'iyi': 'iyi', 'sp': 'chp', 'hdp': 'ysp'}[kol]
            best = (taban['parti'][hedef]['mae'], 0.0)
            for b in BETA[1:]:
                d = olc(*A.calistir(A.taban_egim({kol: b}, kip)))
                J.setdefault('A_V2', {})[f'{kip}|{kol}|{b}'] = {k: v for k, v in d.items() if k != 'vek'}
                sat.append([kip, kol, hedef, b, d['parti'][hedef]['mae'], d['parti'][hedef]['mae'] - taban['parti'][hedef]['mae'],
                            d['agir'][hedef] - taban['agir'][hedef], d['ort_mae'], d['sandalye']['yanlis']])
                if d['parti'][hedef]['mae'] < best[0] - 1e-9:
                    best = (d['parti'][hedef]['mae'], b)
            en_iyi[(kip, kol)] = best[1]
    tablo('A3. V2 — tek partiye β (diğerleri 0). Hedef 2023 partisinin MAE değişimi', sat,
          ['Kip', '2018 kolonu', '2023 hedef', 'β', 'Hedef MAE', 'Δ MAE', 'Δ ağırlıklı MAE', 'Ort. MAE (11)',
           'Yanlış sandalye'], out)
    out.append('\nParti başına en iyi β (örneklem içi, hedef parti MAE\'sine göre): ' +
               ', '.join(f'{k[0]}/{k[1]} {f(v)}' for k, v in en_iyi.items()))
    J['A_V2_en_iyi'] = {f'{k[0]}|{k[1]}': v for k, v in en_iyi.items()}
    sat = [satir('Taban', taban)]
    for kip in ('basit', 'eslesik'):
        bb = {kol: en_iyi[(kip, kol)] for kol in EGIM18}
        d = olc(*A.calistir(A.taban_egim(bb, kip)))
        J.setdefault('A_V2_birlesik', {})[kip] = {k: v for k, v in d.items() if k != 'vek'}
        sat.append(satir(f'V2 {kip}, parti başına en iyi β birlikte', d))
        lo, hi, pr = bootstrap(taban['vek'], d['vek'], ['akp', 'mhp', 'chp', 'iyi', 'ysp'])
        out.append(f'- V2 {kip} birleşik: ana 5 parti ort. ΔMAE bootstrap %90 [{f(lo)}, {f(hi)}], P(Δ<0)={f(pr)}')
    tablo('A4. V2 — parti başına en iyi β birlikte (örneklem içi seçim: iyimser)', sat, kol_bas, out)

    # ---- V3: oran karışımı
    sat = [satir('Taban', taban)]
    for lam in LAMBDA[1:]:
        d = olc(*A.calistir(A.taban_oran({k: lam for k in EGIM18})))
        J.setdefault('A_V3', {})[str(lam)] = {k: v for k, v in d.items() if k != 'vek'}
        sat.append(satir(f'V3 λ={f(lam)} (6 parti)', d))
    for lam in (0.1, 0.2, 0.3):
        d = olc(*A.calistir(A.taban_oran({k: lam for k in EGIM18}, 'eslesik')))
        J.setdefault('A_V3e', {})[str(lam)] = {k: v for k, v in d.items() if k != 'vek'}
        sat.append(satir(f'V3 eşleşik λ={f(lam)} (6 parti)', d))
    tablo('A5. V3 — oran karışımı q\' = (1−λ)q18 + λρ·q19, tüm ana partilere ortak λ', sat, kol_bas, out)
    sat = []
    hedefler = {'akp': 'akp', 'mhp': 'mhp', 'chp': 'chp', 'iyi': 'iyi', 'sp': 'chp', 'hdp': 'ysp'}
    for kip in ('basit', 'eslesik'):
        for kol in EGIM18:
            hd = hedefler[kol]
            for lam in (0.1, 0.2, 0.3, 0.5, 0.75, 1.0):
                d = olc(*A.calistir(A.taban_oran({kol: lam}, kip)))
                J.setdefault('A_V3_parti', {})[f'{kip}|{kol}|{lam}'] = {k: v for k, v in d.items() if k != 'vek'}
                sat.append([kip, kol, hd, lam, d['parti'][hd]['mae'], d['parti'][hd]['mae'] - taban['parti'][hd]['mae'],
                            d['agir'][hd] - taban['agir'][hd], d['ort_mae'], d['sandalye']['yanlis']])
    tablo('A5b. V3 — tek partiye λ (diğerleri 0)', sat,
          ['Kip', '2018 kolonu', '2023 hedef', 'λ', 'Hedef MAE', 'Δ MAE', 'Δ ağırlıklı MAE', 'Ort. MAE (11)',
           'Yanlış sandalye'], out)

    # ---- seçili varyantlar: hedef parti için bölge bootstrap
    sat = []
    secili = [('AKP V1 eşleşik β=0,3', 'akp', lambda: A.taban_egim({'akp': 0.3}, 'eslesik')),
              ('AKP V1 basit β=0,2', 'akp', lambda: A.taban_egim({'akp': 0.2}, 'basit')),
              ('MHP V1 basit β=0,1', 'mhp', lambda: A.taban_egim({'mhp': 0.1}, 'basit')),
              ('MHP V1 eşleşik β=0,1', 'mhp', lambda: A.taban_egim({'mhp': 0.1}, 'eslesik')),
              ('CHP V1 basit β=0,2', 'chp', lambda: A.taban_egim({'chp': 0.2}, 'basit')),
              ('İYİ V1 basit β=0,2', 'iyi', lambda: A.taban_egim({'iyi': 0.2}, 'basit')),
              ('HDP V1 basit β=0,3', 'ysp', lambda: A.taban_egim({'hdp': 0.3}, 'basit')),
              ('HDP V1 eşleşik β=0,5', 'ysp', lambda: A.taban_egim({'hdp': 0.5}, 'eslesik')),
              ('HDP V3 basit λ=0,5', 'ysp', lambda: A.taban_oran({'hdp': 0.5}, 'basit')),
              ('HDP V3 eşleşik λ=0,5', 'ysp', lambda: A.taban_oran({'hdp': 0.5}, 'eslesik'))]
    for ad, hd, fn in secili:
        d = olc(*A.calistir(fn()))
        lo, hi, pr = bootstrap(taban['vek'], d['vek'], [hd])
        sat.append([ad, hd, taban['parti'][hd]['mae'], d['parti'][hd]['mae'], lo, hi, pr, d['ort_mae'],
                    d['sandalye']['yanlis']])
        J.setdefault('A_secili', {})[ad] = {'mae0': taban['parti'][hd]['mae'], 'mae': d['parti'][hd]['mae'],
                                            'boot90': [lo, hi], 'p_iyi': pr, 'ort': d['ort_mae'],
                                            'yanlis': d['sandalye']['yanlis']}
    tablo('A7. Seçili varyantlar: hedef parti MAE farkı için bölge bootstrap (2000 tekrar; β/λ aynı veride seçildi)', sat,
          ['Varyant', 'Hedef', 'Taban MAE', 'Varyant MAE', 'Δ %5', 'Δ %95', 'P(Δ<0)', 'Ort. MAE (11)', 'Yanlış sandalye'], out)

    # ---- YP: BBP profili
    bbp19 = [A.y19[b].get('bbp', 0.0) for b in c.bolgeler]
    vp19 = [A.y19[b].get('saadet', 0.0) for b in c.bolgeler]
    ek = {'bbp19': bbp19, 'sp19': vp19}
    sat = []
    for ad, kural in (('½ düz + ½ MHP18 (bugünkü)', None),
                      ('düz', {'tur': 'yeni', 'duz': 1.0, 'donorler': {}}),
                      ('½ düz + ½ BBP19 meclis', {'tur': 'yeni', 'duz': 0.5, 'donorler': {'bbp19': 0.5}}),
                      ('yalnız BBP19 meclis', {'tur': 'yeni', 'duz': 0.0, 'donorler': {'bbp19': 1.0}}),
                      ('¼ düz + ¼ MHP18 + ½ BBP19', {'tur': 'yeni', 'duz': 0.25, 'donorler': {'mhp': 0.25, 'bbp19': 0.5}})):
        kur = G.kurallar_23('yarim', {'bbp': kural} if kural else None)
        cc, p = A.calistir(kurallar=kur, ek_kolon=ek)
        h = G.hata(cc, p, 'bbp')
        d = olc(cc, p)
        sat.append([ad, h['mae'], h['rmse'], h['r'], d['ort_mae'], d['sandalye']['yanlis']])
        J.setdefault('A_BBP', {})[ad] = h
    for ad, kural in (('YRP: ½ düz + ½ önsel donör (bugünkü)', None),
                      ('YRP: ½ düz + ½ SP19 meclis', {'tur': 'yeni', 'duz': 0.5, 'donorler': {'sp19': 0.5}})):
        kur = G.kurallar_23('yarim', {'yrp': kural} if kural else None)
        cc, p = A.calistir(kurallar=kur, ek_kolon=ek)
        h = G.hata(cc, p, 'yrp')
        d = olc(cc, p)
        sat.append([ad, h['mae'], h['rmse'], h['r'], d['ort_mae'], d['sandalye']['yanlis']])
        J.setdefault('A_BBP', {})[ad] = h
    tablo('A6. 2018 genelde olmayan parti için profil: BBP (ve YRP için SP19 meclis)', sat,
          ['Profil', 'MAE', 'RMSE', 'r', 'Ort. MAE (11)', 'Yanlış sandalye'], out)

    # ---- A9: YSP kazancı nereden geliyor? (HDP 2018 payına göre iki grup)
    k = H.index('ysp')
    jh = A.kol['hdp']
    pv = {'Taban': A.calistir()[1], 'V3 eşleşik λ=0,5': A.calistir(A.taban_oran({'hdp': 0.5}, 'eslesik'))[1],
          'V1 eşleşik β=0,5': A.calistir(A.taban_egim({'hdp': 0.5}, 'eslesik'))[1]}
    sat = []
    for gad, kosul in (('HDP 2018 ≥ %25', lambda i: A.q0[i][jh] >= 0.25), ('HDP 2018 < %25', lambda i: A.q0[i][jh] < 0.25)):
        idx = [i for i in range(c.I) if kosul(i)]
        oran = [A.d['eslesik']['hdp'][i][2] for i in idx if A.d['eslesik']['hdp'][i] is not None]
        row = [gad, len(idx), sum(oran) / len(oran) if oran else float('nan')]
        for ad, p in pv.items():
            e = [100 * (p[i][k] - c.gercek[i][k]) for i in idx]
            row += [sum(map(abs, e)) / len(e), sum(e) / len(e)]
        sat.append(row)
    tablo('A9. YSP hatası iki bölge grubunda (eşleşik oran = 2019 meclis / 2018 genel, listeli ilçelerde)', sat,
          ['Grup', 'Bölge', 'Ort. eşleşik oran'] + [f'{a} {b}' for a in pv for b in ('MAE', 'ort. hata')], out)

    # ---- A8: ortak adaylık / aday çıkarmama etkisi (ilçe düzeyi)
    bb19 = oku_ilce(a.yerel2019, 'bb')
    sat = []
    for kol in ('akp', 'mhp', 'chp', 'iyi', 'hdp'):
        grup = {True: [0.0, 0.0, 0], False: [0.0, 0.0, 0]}
        for k, dd in A.ilce19.items():
            if k not in A.i18 or k not in bb19:
                continue
            v = sum(dd['oy'].get(p, 0) for p in Y19[kol])
            r18 = A.i18[k]
            if v <= 0 or r18[kol] <= 0:
                continue
            aday = sum(bb19[k]['oy'].get(p, 0) for p in Y19[kol]) > 0
            x = lg(v / dd['gecerli']) - lg(r18[kol] / r18['_g'])
            grup[aday][0] += r18['_g'] * x
            grup[aday][1] += r18['_g']
            grup[aday][2] += 1
        m1 = grup[True][0] / grup[True][1] if grup[True][1] else float('nan')
        m0 = grup[False][0] / grup[False][1] if grup[False][1] else float('nan')
        sat.append([kol, grup[True][2], m1, grup[False][2], m0, m0 - m1])
        J.setdefault('A_ortak_aday', {})[kol] = {'n_aday': grup[True][2], 'm_aday': m1, 'n_adaysiz': grup[False][2], 'm_adaysiz': m0}
    tablo('A8. Başkan adayı çıkarmamanın meclis oyuna etkisi: ilçe düzeyi logit(2019 meclis) − logit(2018 genel), '
          '2018 oy ağırlıklı ortalama (yalnız meclis listesi olan ilçeler)', sat,
          ['Parti', 'İlçe: başkan adayı var', 'Ort. sapma', 'İlçe: hiçbir belediyede başkan adayı yok', 'Ort. sapma',
           'Fark (adaysız − adaylı)'], out)

    # ---- Test B
    if a.yerel2014:
        B = TestB(a.yerel2014)
        cb = B.c
        KK = B.KK
        tb = olc_b(*B.calistir())
        out.append('\n### Test B — 2011 genel + 2014 meclis → 2015 Haziran (81 il)\n')
        out.append('2011 ulusal (il toplamı): ' + ', '.join(f'{k} {f(100 * v)}' for k, v in zip(KK, M.ulusal(cb.q, cb.w))))
        out.append('2015H ulusal: ' + ', '.join(f'{k} {f(100 * v)}' for k, v in zip(KK, cb.T)))
        out.append('2014 meclis ulusal (il toplamı, 2015H oy ağırlıklı): ' + ', '.join(
            f'{k} {f(100 * sum(cb.w[i] * B.y[il][k] for i, il in enumerate(cb.bolgeler)) / sum(cb.w))}' for k in KK))
        out.append('Liste verilmeyen (y=0) il sayısı: ' + ', '.join(
            f'{k} {sum(1 for il in cb.bolgeler if B.y[il][k] == 0)}' for k in KK[:4]) +
            '; 2011 tabanında 0 olan il: ' + ', '.join(f'{k} {sum(1 for r in B.q0 if r[KK.index(k)] == 0)}' for k in KK[:4]))
        kb = ['Varyant'] + KK + ['Ort. MAE', 'Ağırlıklı ort. MAE']
        sb = lambda ad, d: [ad] + [d['parti'][k]['mae'] for k in KK] + [d['ort_mae'], d['agir_ort']]
        sat = [sb('Taban (β=0)', tb)]
        J['B_taban'] = {k: v for k, v in tb.items() if k != 'vek'}
        for b in BETA[1:]:
            d = olc_b(*B.calistir(B.taban_egim({k: b for k in KK[:4]})))
            J.setdefault('B_V1', {})[str(b)] = {k: v for k, v in d.items() if k != 'vek'}
            sat.append(sb(f'V1 β={f(b)} (4 parti)', d))
        for lam in LAMBDA[1:]:
            d = olc_b(*B.calistir(B.taban_oran({k: lam for k in KK[:4]})))
            J.setdefault('B_V3', {})[str(lam)] = {k: v for k, v in d.items() if k != 'vek'}
            sat.append(sb(f'V3 λ={f(lam)} (4 parti)', d))
        tablo('B1. V1/V3 ortak parametre', sat, kb, out)
        sat = []
        en_iyi_b = {}
        for kol in KK[:4]:
            best = (tb['parti'][kol]['mae'], 0.0)
            for b in BETA[1:]:
                d = olc_b(*B.calistir(B.taban_egim({kol: b})))
                sat.append([kol, b, d['parti'][kol]['mae'], d['parti'][kol]['mae'] - tb['parti'][kol]['mae'],
                            d['agir'][kol] - tb['agir'][kol], d['ort_mae']])
                J.setdefault('B_V2', {})[f'{kol}|{b}'] = {k: v for k, v in d.items() if k != 'vek'}
                if d['parti'][kol]['mae'] < best[0] - 1e-9:
                    best = (d['parti'][kol]['mae'], b)
            en_iyi_b[kol] = best[1]
        tablo('B2. V2 — tek partiye β', sat, ['Parti', 'β', 'MAE', 'Δ MAE', 'Δ ağırlıklı MAE', 'Ort. MAE'], out)
        sat = []
        for kol in KK[:4]:
            for lam in (0.1, 0.2, 0.3, 0.5, 0.75, 1.0):
                d = olc_b(*B.calistir(B.taban_oran({kol: lam})))
                J.setdefault('B_V3_parti', {})[f'{kol}|{lam}'] = {k: v for k, v in d.items() if k != 'vek'}
                lo, hi, pr = bootstrap(tb['vek'], d['vek'], [kol])
                sat.append([kol, lam, d['parti'][kol]['mae'], d['parti'][kol]['mae'] - tb['parti'][kol]['mae'], lo, hi, pr,
                            d['ort_mae']])
        tablo('B2b. V3 — tek partiye λ (bootstrap: 81 il, 2000 tekrar)', sat,
              ['Parti', 'λ', 'MAE', 'Δ MAE', 'Δ %5', 'Δ %95', 'P(Δ<0)', 'Ort. MAE'], out)
        # tanı B
        p0 = B.calistir()[1]
        sat = []
        for kol in KK[:4]:
            j = KK.index(kol)
            idx = [i for i, il in enumerate(cb.bolgeler) if B.y[il][kol] > 0 and B.q0[i][j] > 0]
            dd = {i: lg(B.y[cb.bolgeler[i]][kol]) - lg(B.q0[i][j]) for i in idx}
            m = sum(cb.w[i] * dd[i] for i in idx) / sum(cb.w[i] for i in idx)
            r1, e1 = pearson([100 * (B.y[cb.bolgeler[i]][kol] - B.q0[i][j]) for i in idx],
                             [100 * (cb.gercek[i][j] - p0[i][j]) for i in idx])
            r2, e2 = pearson([dd[i] - m for i in idx], [lg(cb.gercek[i][j]) - lg(p0[i][j]) for i in idx])
            sat.append([kol, len(idx), r1, e1, r2, e2])
            J.setdefault('B_tani', {})[kol] = {'n': len(idx), 'r_puan': r1, 'egim_puan': e1, 'r_logit': r2, 'egim_logit': e2}
        tablo('B3-tanı. 2015H artığı ile 2014 meclis − 2011 genel sapması (il)', sat,
              ['Parti', 'İl', 'r (puan)', 'Eğim (puan)', 'r (logit, merkezli)', 'Eğim (logit)'], out)

        # ---- çapraz: β bir testte seçilir, öbüründe değerlendirilir (ortak partiler: akp, chp, mhp, hdp→ysp)
        ortak = {'akp': 'akp', 'chp': 'chp', 'mhp': 'mhp', 'hdp': 'hdp'}
        h23 = {'akp': 'akp', 'chp': 'chp', 'mhp': 'mhp', 'hdp': 'ysp'}
        sat = []
        for kip in ('basit', 'eslesik'):
            secA = {k: en_iyi[(kip, k)] for k in ortak}
            dB = olc_b(*B.calistir(B.taban_egim(secA)))
            for k in ortak:
                sat.append([f'A ({kip}) → B', k, secA[k], tb['parti'][k]['mae'], dB['parti'][k]['mae'],
                            dB['parti'][k]['mae'] - tb['parti'][k]['mae']])
            J.setdefault('capraz', {})[f'A{kip}->B'] = {'beta': secA, 'mae': {k: dB['parti'][k]['mae'] for k in ortak},
                                                       'taban': {k: tb['parti'][k]['mae'] for k in ortak}}
        for kip in ('basit', 'eslesik'):
            secB = {k: en_iyi_b[k] for k in ortak}
            dA = olc(*A.calistir(A.taban_egim(secB, kip)))
            for k in ortak:
                sat.append([f'B → A ({kip})', k, secB[k], taban['parti'][h23[k]]['mae'], dA['parti'][h23[k]]['mae'],
                            dA['parti'][h23[k]]['mae'] - taban['parti'][h23[k]]['mae']])
            sat.append([f'B → A ({kip})', 'Ort. MAE (11) / yanlış sandalye', '', taban['ort_mae'], dA['ort_mae'],
                        f"{dA['sandalye']['yanlis']} (taban {taban['sandalye']['yanlis']})"])
            J.setdefault('capraz', {})[f'B->A{kip}'] = {'beta': secB, 'mae': {k: dA['parti'][h23[k]]['mae'] for k in ortak},
                                                       'ort': dA['ort_mae'], 'yanlis': dA['sandalye']['yanlis']}
        tablo('C. Örneklem dışı: β bir testte (hedef parti MAE\'si en düşük) seçilir, öbür testte değerlendirilir', sat,
              ['Yön', 'Parti', 'Seçilen β', 'Taban MAE', 'Varyant MAE', 'Δ'], out)

    print('\n'.join(out))
    pathlib.Path(a.json).parent.mkdir(exist_ok=True)
    pathlib.Path(a.json).write_text(json.dumps(J, ensure_ascii=False, indent=1, default=str), encoding='utf-8')


if __name__ == '__main__':
    main()
