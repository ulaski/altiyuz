#!/usr/bin/env python3
"""Bölge tahmin yöntemi geri testi: "2018 bölge sonuçları + 2023 ulusal sonuç (+ profil) → 2023 bölge sonuçları".

Kullanım (repo kökünden):
    python3 -I docs/arastirma/scripts-model/geri_test.py                 # E1–E4
    python3 -I docs/arastirma/scripts-model/geri_test.py --profil P.csv  # + E5 demografik bileşen
    python3 -I docs/arastirma/scripts-model/geri_test.py --deney E1,E2

Deneyler (rapor: docs/arastirma/demografik-model-raporu.md):
  E1  Ana geri test (87 bölge, 11 parti): bugünkü yöntem (yapısal + akış) ve varyantları; pay ve sandalye hatası.
  E2  Yeni partiler (YRP, Zafer, TİP, BBP, Memleket): profil seçeneklerinin hatası; bölünme eğimi η taraması.
  E3  2015 Kasım → 2018 (81 il): İYİ, MHP'den kopan yeni parti. YENİ/CHP bölünmesinin en yakın analoğu.
  E4  Yerel seçimin bilgi değeri: 2018 genel + 2019 yerel → 2023 (87 bölge) ve 2011 genel + 2014 yerel → 2015 Haziran (81 il).
  E5  Demografik bileşen (yalnızca --profil verilirse): ridge-logit, tarihsel × demografik karışım ağırlığı λ taraması.

Yeni bir yöntem eklemek: `hesapla_*` gibi (bağlam → I×K pay matrisi) dönen bir fonksiyon yazıp E1/E5 listesine koyun;
`degerlendir()` aynı ölçüleri (parti başına MAE/RMSE, sandalye hatası) üretir.

Saf standart kütüphane; tüm girdiler güvenilmeyen veri gibi yalnızca sayıya çevrilir.
"""
import argparse
import csv
import json
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # -I modunda betik dizini sys.path'te değil
import motor as M  # noqa: E402
import veri as V  # noqa: E402

CIKTI = V.HERE / 'cikti'

# ======================================================================== E1/E2 bağlamı: 2018 → 2023, 87 bölge
H = ['akp', 'mhp', 'chp', 'iyi', 'ysp', 'tip', 'yrp', 'zafer', 'bbp', 'memleket', 'diger']
YENI23 = ['tip', 'yrp', 'zafer', 'bbp', 'memleket']
ANA = ['akp', 'mhp', 'chp', 'iyi', 'ysp']
# 2023 eşiği: ittifak toplamı %7 (yurt içi + yurt dışı). Cumhur, Millet, Emek geçti; ATA (Zafer) ve Memleket geçemedi.
UYGUN23 = {'akp', 'mhp', 'yrp', 'bbp', 'chp', 'iyi', 'ysp', 'tip'}
# Liste koordinasyonu (seçimden önce bilinir): partinin aday göstermediği bölgede payı müttefikine gider.
MUTTEFIK = {'iyi': 'chp', 'chp': 'iyi', 'tip': 'ysp'}
TABAN_KOLON = V.K18 + ['chpsp', 'akphuda']

# Eşleme kararları (rapor §3.2):
#   AKP ← AKP18 + HÜDA PAR18 (HÜDA PAR 2023'te AKP listesinde)
#   CHP ← CHP18 + SP18 (Saadet, DEVA, Gelecek 2023'te CHP listesinde; SP 2018'de ayrı girmişti)
#   YSP ← HDP18 ; MHP, İYİ ← aynı adlı 2018 partisi
#   Diğer ← Vatan18 + kalan küçük partiler/bağımsızlar
#   TİP, YRP, Zafer, BBP, Memleket: 2018'de yoktu (BBP 2018'de milletvekili seçimine girmedi) → "yeni"
DONOR_ONSEL = {  # 2023 öncesi bir modelcinin makul seçimi; sonuca bakılarak seçilmedi
    'tip': {'hdp': 0.25, 'chpsp': 0.25},
    'yrp': {'akphuda': 0.25, 'sp': 0.25},
    'zafer': {'iyi': 0.25, 'mhp': 0.25},
    'bbp': {'mhp': 0.5},
    'memleket': {'chpsp': 0.5},
}


def kurallar_23(yeni='yarim', ozel=None):
    """yeni: 'yarim' (½ düz + ½ önsel donör; uygulama varsayılanı), 'duz', 'donor', 'sifir' (taban 0, akış büyütür)."""
    r = [
        {'tur': 'mevcut', 'kolon': ['akphuda']},
        {'tur': 'mevcut', 'kolon': ['mhp']},
        {'tur': 'mevcut', 'kolon': ['chpsp']},
        {'tur': 'mevcut', 'kolon': ['iyi']},
        {'tur': 'mevcut', 'kolon': ['hdp']},
    ]
    for p in YENI23:
        d = DONOR_ONSEL[p]
        s = sum(d.values())
        if yeni == 'yarim':
            r.append({'tur': 'yeni', 'duz': 0.5, 'donorler': {k: 0.5 * v / s for k, v in d.items()}})
        elif yeni == 'duz':
            r.append({'tur': 'yeni', 'duz': 1.0, 'donorler': {}})
        elif yeni == 'donor':
            r.append({'tur': 'yeni', 'duz': 0.0, 'donorler': d})
        else:
            r.append({'tur': 'sifir'})
    r.append({'tur': 'mevcut', 'kolon': ['vp', 'diger18']})  # 'kalan' değil: chpsp/akphuda bileşenleri atanmış sayılmaz
    for p, kural in (ozel or {}).items():
        r[H.index(p)] = kural
    return r


class Baglam:
    """Bir geri test örneği: taban payları, ağırlıklar, hedefler, gerçek sonuç, sandalye kuralları."""

    def __init__(self, ad, bolgeler, kolonlar, q, partiler, gercek, w, T, mv=None, gecerli=None, yd=None,
                 uygun=None, yok=None, nuts=None):
        self.__dict__.update(locals())
        del self.__dict__['self']
        self.I, self.K = len(bolgeler), len(partiler)


def baglam_2018_2023():
    b18, atilan = V.yukle_2018_bolge()
    b23, yd = V.yukle_2023()
    bolgeler = sorted(b23)
    assert set(bolgeler) == set(b18), set(bolgeler) ^ set(b18)
    q = []
    for b in bolgeler:
        d = dict(b18[b])
        d['chpsp'] = d['chp'] + d['sp']
        d['akphuda'] = d['akp'] + d['hudapar']
        t = sum(d[k] for k in V.K18)
        q.append([d[k] / t for k in TABAN_KOLON])
    gercek, gecerli, mv, yok = [], [], [], []
    for b in bolgeler:
        oy = b23[b]['oy']
        g = sum(oy.values())
        row = [oy.get(p, 0) / g for p in H[:-1]]
        row.append(1 - sum(row))
        gercek.append(row)
        gecerli.append(g)
        mv.append(b23[b]['mv'])
        yok.append({p for p in H[:-1] if oy.get(p, 0) == 0})
    ydk = [yd.get(p, 0) for p in H[:-1]] + [sum(v for p, v in yd.items() if p not in H)]
    T = M.ulusal(gercek, gecerli)
    return Baglam('2018→2023', bolgeler, TABAN_KOLON, q, H, gercek, gecerli, T, mv, gecerli, ydk,
                  [p in UYGUN23 for p in H], yok, [V.IL_NUTS[V.bolge_il(b)] for b in bolgeler]), atilan


def liste_duzelt(c, p):
    """Partinin aday göstermediği bölgede payını müttefikine (yoksa orantılı olarak diğerlerine) aktar,
    sonra ulusal hedefe yeniden merkezle (çarpımsal: sıfırlar korunur)."""
    if not c.yok:
        return p
    p = [row[:] for row in p]
    for i, yok in enumerate(c.yok):
        for parti in yok:
            k = c.partiler.index(parti)
            v, p[i][k] = p[i][k], 0.0
            m = MUTTEFIK.get(parti)
            if m and m not in yok:
                p[i][c.partiler.index(m)] += v
            else:
                s = sum(p[i])
                p[i] = [x / s for x in p[i]]
    return M.yeniden_merkezle(p, c.w, c.T)


def gecmis_yontem(c, kurallar, theta=None, egim=None):
    """Bugünkü uygulama yöntemi: yapısal adım + akış (θ) + liste koordinasyonu."""
    p0 = M.yapisal(c.q, c.kolonlar, c.w, kurallar, c.T, egim)
    p = M.akis(p0, c.w, c.T, theta)
    return liste_duzelt(c, p)


# ======================================================================== ölçüler
def maske(c, parti):
    """Partinin hata ölçüsüne giren bölgeler: parti ve (varsa) müttefiki o bölgede aday göstermiş olmalı."""
    out = []
    for i in range(c.I):
        yok = c.yok[i] if c.yok else set()
        m = MUTTEFIK.get(parti)
        if parti in yok or (m in yok and parti in ('chp', 'iyi')):
            continue
        out.append(i)
    return out


def hata(c, p, parti, idx=None):
    k = c.partiler.index(parti)
    idx = maske(c, parti) if idx is None else idx
    e = [100 * (p[i][k] - c.gercek[i][k]) for i in idx]
    mae = sum(abs(x) for x in e) / len(e)
    rmse = math.sqrt(sum(x * x for x in e) / len(e))
    x = [p[i][k] for i in idx]
    y = [c.gercek[i][k] for i in idx]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    r = sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float('nan')
    return {'mae': mae, 'rmse': rmse, 'goreli': mae / (100 * c.T[k]) if c.T[k] > 0 else float('nan'), 'r': r,
            'n': len(idx)}


def sandalye_hatasi(c, p):
    if c.mv is None:
        return None
    sp = M.sandalyeler(p, c.gecerli, c.yd, c.mv, c.uygun)
    sg = M.sandalyeler(c.gercek, c.gecerli, c.yd, c.mv, c.uygun)
    yanlis = sum(abs(a - b) for rp, rg in zip(sp, sg) for a, b in zip(rp, rg)) // 2
    ulusal = {c.partiler[k]: sum(r[k] for r in sp) - sum(r[k] for r in sg) for k in range(c.K)}
    return {'yanlis': yanlis, 'ulusal': {k: v for k, v in ulusal.items() if v}}


def degerlendir(c, p, partiler=None):
    partiler = partiler or c.partiler
    h = {pt: hata(c, p, pt) for pt in partiler}
    return {'parti': h, 'ort_mae': sum(v['mae'] for v in h.values()) / len(h),
            'ort_rmse': sum(v['rmse'] for v in h.values()) / len(h), 'sandalye': sandalye_hatasi(c, p)}


def sabit(c, kurallar):
    """Salınım yok: 2018 yapısal eşleme aynen (yeni partiler sıfır)."""
    return liste_duzelt(c, M.yapisal(c.q, c.kolonlar, c.w, [k if k['tur'] != 'yeni' else {'tur': 'sifir'}
                                                             for k in kurallar], c.T))


def duz(c):
    return liste_duzelt(c, [list(c.T) for _ in range(c.I)])


def f(x, n=2):
    return f'{x:.{n}f}'.replace('.', ',') if isinstance(x, float) and math.isfinite(x) else str(x)


def tablo(baslik, satirlar, kolonlar):
    print(f'\n#### {baslik}\n')
    print('| ' + ' | '.join(kolonlar) + ' |')
    print('|' + '---|' * len(kolonlar))
    for s in satirlar:
        print('| ' + ' | '.join(f(x) for x in s) + ' |')


# ======================================================================== E1
def e1(c, sonuc):
    T = {p: 100 * t for p, t in zip(c.partiler, c.T)}
    print('\n### E1 — 2018 → 2023, 87 bölge (gerçek 2023 yurt içi ulusal payları girdi)\n')
    print('Ulusal hedef (yurt içi, %): ' + ', '.join(f'{p} {f(v)}' for p, v in T.items()))
    sg = M.sandalyeler(c.gercek, c.gecerli, c.yd, c.mv, c.uygun)
    print('\nGerçek paylardan sandalye (kontrol; resmî: AKP 268, CHP 169, YSP 61, MHP 50, İYİ 43, YRP 5, TİP 4): '
          + ', '.join(f'{p} {sum(r[k] for r in sg)}' for k, p in enumerate(c.partiler) if sum(r[k] for r in sg)))
    th = [0.5 if p in ('ysp', 'tip') else 0.0 for p in H]
    yontemler = [
        ('Sabit (2018 aynen, yeni=0)', lambda: sabit(c, kurallar_23())),
        ('Düz (her bölgeye ulusal pay)', lambda: duz(c)),
        ('Akış θ=0, yeni = ½ düz + ½ donör (bugünkü yöntem)', lambda: gecmis_yontem(c, kurallar_23('yarim'))),
        ('Akış θ=0,5 (YSP, TİP), yeni = ½+½ (uygulama ayarı)', lambda: gecmis_yontem(c, kurallar_23('yarim'), th)),
        ('Akış θ=0, yeni = düz', lambda: gecmis_yontem(c, kurallar_23('duz'))),
        ('Akış θ=0, yeni = yalnız donör', lambda: gecmis_yontem(c, kurallar_23('donor'))),
        ('Akış θ=0, yeni = 0 tabandan akışla', lambda: gecmis_yontem(c, kurallar_23('sifir'))),
    ]
    satir = []
    for ad, fn in yontemler:
        d = degerlendir(c, fn())
        sonuc.setdefault('E1', {})[ad] = d
        h = d['parti']
        satir.append([ad] + [h[p]['mae'] for p in H] + [d['ort_mae'], d['ort_rmse'], d['sandalye']['yanlis'],
                                                        ' '.join(f'{k}{v:+d}' for k, v in d['sandalye']['ulusal'].items())])
    tablo('E1a. Parti başına bölge MAE (puan) ve sandalye hatası', satir,
          ['Yöntem'] + H + ['Ort. MAE', 'Ort. RMSE', 'Yanlış sandalye', 'Ulusal sandalye farkı'])
    d = sonuc['E1']['Akış θ=0, yeni = ½ düz + ½ donör (bugünkü yöntem)']['parti']
    tablo('E1b. Bugünkü yöntem: parti başına ayrıntı', [[p, 100 * c.T[c.partiler.index(p)], d[p]['mae'], d[p]['rmse'],
                                                        d[p]['goreli'], d[p]['r'], d[p]['n']] for p in H],
          ['Parti', 'Ulusal %', 'MAE', 'RMSE', 'Göreli MAE (MAE/ulusal)', 'r (tahmin, gerçek)', 'Bölge sayısı'])


# ======================================================================== E2
def e2(c, sonuc):
    print('\n### E2 — 2023\'ün yeni partileri: profil seçenekleri (diğer partiler bugünkü yöntemle)\n')
    satir = []
    for p in YENI23:
        d = DONOR_ONSEL[p]
        s = sum(d.values())
        sec = [
            ('düz', {'tur': 'yeni', 'duz': 1.0, 'donorler': {}}),
            ('½ düz + ½ önsel donör', {'tur': 'yeni', 'duz': 0.5, 'donorler': {k: 0.5 * v / s for k, v in d.items()}}),
            ('önsel donör', {'tur': 'yeni', 'duz': 0.0, 'donorler': d}),
            ('0 tabandan akış', {'tur': 'sifir'}),
        ]
        # tek kolon donörler (sonradan bakış: hangi 2018 partisi en iyi profil olurdu?)
        for kol in ['akphuda', 'mhp', 'chpsp', 'iyi', 'hdp', 'sp', 'vp', 'hudapar']:
            sec.append((f'½ düz + ½ {kol}', {'tur': 'yeni', 'duz': 0.5, 'donorler': {kol: 0.5}}))
        sonuc.setdefault('E2', {})[p] = {}
        for ad, kural in sec:
            pr = gecmis_yontem(c, kurallar_23('yarim', {p: kural}))
            h = hata(c, pr, p)
            sonuc['E2'][p][ad] = h
            satir.append([p, ad, h['mae'], h['rmse'], h['goreli'], h['r'], h['n']])
    tablo('E2a. Yeni parti profili (yalnız o partinin hatası)', satir,
          ['Parti', 'Profil', 'MAE', 'RMSE', 'Göreli MAE', 'r', 'Bölge'])

    # Bölünme kuralı (uygulamadaki YEP/CHP mekanizması) + eğim η taraması
    print('\nE2b. Bölünme kuralı: kaynak 2018 kolonu φ = hedef oranında paylaşılır, eğim η ile '
          '(η>0: yeni parti kaynağın kalelerinde görece güçlü). Sonra akış.\n')
    vakalar = [('memleket', 'chp', 'chpsp'), ('zafer', 'iyi', 'iyi'), ('iyi', 'zafer', 'iyi')]
    satir = []
    for yeni, ana, kaynak in vakalar[:2]:
        for eta in (-2.0, -1.5, -1.0, -0.6, -0.3, 0.0, 0.3, 0.6, 1.0):
            oz = {yeni: {'tur': 'bolunme', 'kaynak': kaynak}, ana: {'tur': 'bolunme', 'kaynak': kaynak}}
            pr = gecmis_yontem(c, kurallar_23('yarim', oz), egim={H.index(yeni): eta})
            hy, ha = hata(c, pr, yeni), hata(c, pr, ana)
            satir.append([f'{kaynak}18 → {ana} + {yeni}', eta, hy['mae'], hy['goreli'], hy['r'], ha['mae']])
            sonuc.setdefault('E2b', {})[f'{yeni}|{eta}'] = {'yeni': hy, 'ana': ha}
    tablo('E2b. Bölünme + η', satir, ['Vaka', 'η (yeni parti)', 'Yeni MAE', 'Yeni göreli MAE', 'Yeni r', 'Ana parti MAE'])


# ======================================================================== E3: 2015 Kasım → 2018, İYİ
def baglam_il(ad, taban, hedef, kol_taban, kol_hedef):
    iller = sorted(hedef)
    assert set(iller) == set(taban), set(iller) ^ set(taban)
    q = [V.paylar(taban[i], kol_taban) for i in iller]
    g = [V.paylar(hedef[i], kol_hedef) for i in iller]
    w = [sum(hedef[i].values()) for i in iller]
    return Baglam(ad, iller, kol_taban, q, kol_hedef, g, w, M.ulusal(g, w), nuts=[V.IL_NUTS[i] for i in iller])


def e3(sonuc):
    t15 = V.yukle_paket('genel_secim_kasim_2015_il', {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['HDP']})
    h18 = V.yukle_paket('genel_secim_2018_il', {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['HDP'],
                                                'iyi': ['IYI_Parti']})
    kt = ['akp', 'chp', 'mhp', 'hdp', 'diger']
    kh = ['akp', 'chp', 'mhp', 'hdp', 'iyi', 'diger']
    c = baglam_il('2015K→2018', t15, h18, kt, kh)
    print('\n### E3 — 2015 Kasım → 2018, 81 il: İYİ (MHP\'den kopan yeni parti)\n')
    print('2015K ulusal (il toplamı): ' + ', '.join(f'{k} {f(100 * v)}' for k, v in zip(kt, M.ulusal(c.q, c.w))))
    print('2018 ulusal (il toplamı): ' + ', '.join(f'{k} {f(100 * v)}' for k, v in zip(kh, c.T)))
    base = [{'tur': 'mevcut', 'kolon': ['akp']}, {'tur': 'mevcut', 'kolon': ['chp']}, {'tur': 'mevcut', 'kolon': ['mhp']},
            {'tur': 'mevcut', 'kolon': ['hdp']}, None, {'tur': 'mevcut', 'kolon': ['diger']}]

    def kur(iyi, mhp=None):
        r = [dict(x) if x else None for x in base]
        r[4] = iyi
        if mhp:
            r[2] = mhp
        return r

    sec = [
        ('Düz', kur({'tur': 'yeni', 'duz': 1.0, 'donorler': {}})),
        ('½ düz + ½ MHP', kur({'tur': 'yeni', 'duz': 0.5, 'donorler': {'mhp': 0.5}})),
        ('Yalnız MHP profili', kur({'tur': 'yeni', 'duz': 0.0, 'donorler': {'mhp': 1.0}})),
        ('½ düz + ¼ MHP + ¼ CHP', kur({'tur': 'yeni', 'duz': 0.5, 'donorler': {'mhp': 0.25, 'chp': 0.25}})),
        ('½ MHP + ½ CHP', kur({'tur': 'yeni', 'duz': 0.0, 'donorler': {'mhp': 0.5, 'chp': 0.5}})),
        ('0 tabandan akış', kur({'tur': 'sifir'})),
    ]
    satir = []
    for ad, r in sec:
        p = M.akis(M.yapisal(c.q, kt, c.w, r, c.T), c.w, c.T)
        d = degerlendir(c, p)
        sonuc.setdefault('E3', {})[ad] = d
        satir.append([ad] + [d['parti'][k]['mae'] for k in kh] + [d['parti']['iyi']['r'], d['ort_mae']])
    for eta in (-1.0, -0.6, -0.3, 0.0, 0.3, 0.6, 1.0):
        r = kur({'tur': 'bolunme', 'kaynak': 'mhp'}, {'tur': 'bolunme', 'kaynak': 'mhp'})
        p = M.akis(M.yapisal(c.q, kt, c.w, r, c.T, egim={4: eta}), c.w, c.T)
        d = degerlendir(c, p)
        ad = f'Bölünme MHP15 → MHP + İYİ, η={f(eta, 1)}'
        sonuc['E3'][ad] = d
        satir.append([ad] + [d['parti'][k]['mae'] for k in kh] + [d['parti']['iyi']['r'], d['ort_mae']])
    tablo('E3. İl MAE (puan)', satir, ['Yöntem'] + kh + ['İYİ r', 'Ort. MAE'])
    return c


# ======================================================================== E4: yerel seçimlerin bilgi değeri
KAPPA_YEREL = 0.01


def yerel_duzelt(q, kolonlar, il_of, yerel, genel, kip, alfa, iktidar):
    """Taban paylarını yerel seçimle düzelt.
    kip 'ham': q_ik ∝ q_ik · ((y_il,k + κ)/(g_il,k + κ) / ulusal oran)^α   (parti başına göreli yerel salınım)
    kip 'blok': iktidar bloğu ve geri kalanı için aynı göreli salınım, blok içinde orantılı.
    yerel/genel: {il: {kolon: pay}} aynı kolon adlarıyla (genel = tabanın il düzeyi)."""
    if alfa == 0:
        return q
    iller = sorted(yerel)
    Wy = {k: sum(yerel[i][k] for i in iller) for k in kolonlar}
    Wg = {k: sum(genel[i][k] for i in iller) for k in kolonlar}
    out = []
    for n, row in enumerate(q):
        il = il_of[n]
        y, g = yerel[il], genel[il]
        if kip == 'ham':
            fac = [((y[k] + KAPPA_YEREL) / (g[k] + KAPPA_YEREL)) for k in kolonlar]
        else:
            yb = sum(y[k] for k in iktidar)
            gb = sum(g[k] for k in iktidar)
            fi = yb / gb
            fo = (1 - yb) / (1 - gb)
            fac = [fi if k in iktidar else fo for k in kolonlar]
        new = [row[j] * fac[j] ** alfa for j in range(len(kolonlar))]
        s = sum(new)
        out.append([v / s for v in new])
    return out


def il_paylari(sayilar, kolonlar):
    return {il: dict(zip(kolonlar, V.paylar(d, kolonlar))) for il, d in sayilar.items()}


def e4(c23, sonuc):
    print('\n### E4 — Yerel seçimlerin bilgi değeri\n')
    # --- (1) 2018 genel + 2019 yerel → 2023 genel, 87 bölge
    yer = V.yukle_paket('yerel_secim_2019_il', {'akp': ['AK_PARTI'], 'mhp': ['MHP'], 'chp': ['CHP'], 'iyi': ['IYI_PARTI'],
                                               'sp': ['SAADET'], 'hdp': ['HDP'], 'vp': ['VATAN_PARTISI'],
                                               'bbp': ['BBP']})
    kol = ['akp', 'mhp', 'chp', 'iyi', 'sp', 'hdp', 'vp', 'diger']
    # 2018 il payları (bölgelerden), aynı kolonlarla; HÜDA PAR ve BBP 'diger'e
    il_of = [V.bolge_il(b) for b in c23.bolgeler]
    g18 = {}
    for n, b in enumerate(c23.bolgeler):
        d = g18.setdefault(il_of[n], {k: 0.0 for k in kol})
        row = dict(zip(c23.kolonlar, c23.q[n]))
        for k in kol[:-1]:
            d[k] += row[k] * c23.w[n]
        d['diger'] += (row['hudapar'] + row['diger18']) * c23.w[n]
    g18 = il_paylari(g18, kol)
    for d in yer.values():
        d['diger'] += d.pop('bbp')
    y19 = il_paylari(yer, kol)
    # yerel düzeltmeyi 2018 kolonlarına uygula: hudapar ve diger18 'diger' faktörünü alır
    eslem = {'akp': 'akp', 'mhp': 'mhp', 'chp': 'chp', 'iyi': 'iyi', 'sp': 'sp', 'hdp': 'hdp', 'vp': 'vp',
             'hudapar': 'diger', 'diger18': 'diger'}
    print('2019 yerel (il toplamı, meclis üyeliği oyları) ulusal: ' + ', '.join(
        f'{k} {f(100 * sum(yer[i][k] for i in yer) / sum(sum(yer[i].values()) for i in yer))}' for k in kol))

    def taban_duzelt(kip, alfa):
        Y = {il: {k18: y19[il][eslem[k18]] for k18 in V.K18} for il in y19}
        G = {il: {k18: g18[il][eslem[k18]] for k18 in V.K18} for il in g18}
        base = [row[:len(V.K18)] for row in q0]  # her zaman düzeltilmemiş 2018 tabanından
        if kip == 'blok':
            yeni = yerel_duzelt(base, V.K18, il_of, Y, G, 'blok', alfa, {'akp', 'mhp'})
        else:
            yeni = yerel_duzelt(base, V.K18, il_of, Y, G, 'ham', alfa, None)
        # 'hudapar' ve 'diger18' aynı 'diger' faktörünü iki kez saymasın diye ham kipte aynı faktör kullanılır (eslem)
        return [r + [r[V.K18.index('chp')] + r[V.K18.index('sp')], r[V.K18.index('akp')] + r[V.K18.index('hudapar')]]
                for r in yeni]

    satir = []
    q0 = c23.q
    for kip in ('yok', 'ham', 'blok'):
        for alfa in ((0.0,) if kip == 'yok' else (0.25, 0.5, 0.75, 1.0)):
            c23.q = q0 if kip == 'yok' else taban_duzelt(kip, alfa)
            p = gecmis_yontem(c23, kurallar_23('yarim'))
            d = degerlendir(c23, p)
            sonuc.setdefault('E4a', {})[f'{kip}|{alfa}'] = d
            satir.append([kip, alfa] + [d['parti'][k]['mae'] for k in ANA + ['yrp']] +
                         [d['ort_mae'], d['sandalye']['yanlis']])
    c23.q = q0
    tablo('E4a. 2018 genel + 2019 yerel → 2023 genel (87 bölge; bugünkü yöntem, yerel düzeltme il düzeyinde)', satir,
          ['Yerel kipi', 'α', *ANA, 'yrp', 'Ort. MAE (11 parti)', 'Yanlış sandalye'])

    # Tanı: bugünkü yöntemin 2023 artığı (gerçek − tahmin) ile yerel sapmanın (2019 yerel − 2018 genel) ilişkisi, il düzeyi
    p = gecmis_yontem(c23, kurallar_23('yarim'))
    gruplar = [('Cumhur (AKP+MHP+YRP+BBP | AKP+MHP)', ('akp', 'mhp', 'yrp', 'bbp'), ('akp', 'mhp')),
               ('CHP', ('chp',), ('chp',)), ('İYİ', ('iyi',), ('iyi',)), ('YSP+TİP | HDP', ('ysp', 'tip'), ('hdp',)),
               ('Muhalefet toplamı', ('chp', 'iyi', 'ysp', 'tip', 'zafer', 'memleket', 'diger'),
                ('chp', 'iyi', 'sp', 'hdp', 'vp', 'diger'))]
    tani = []
    for ad, g23, gy in gruplar:
        iK = [H.index(x) for x in g23]
        art = {}
        for n in range(c23.I):
            a_ = art.setdefault(il_of[n], [0.0, 0.0])
            a_[0] += c23.w[n] * sum(c23.gercek[n][k] - p[n][k] for k in iK)
            a_[1] += c23.w[n]
        xs = [100 * sum(y19[il][k] - g18[il][k] for k in gy) for il in sorted(art)]
        ys = [100 * art[il][0] / art[il][1] for il in sorted(art)]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sxy = sum((u - mx) * (v - my) for u, v in zip(xs, ys))
        sxx = sum((u - mx) ** 2 for u in xs)
        syy = sum((v - my) ** 2 for v in ys)
        r = sxy / math.sqrt(sxx * syy)
        tani.append([ad, r, sxy / sxx, math.sqrt(syy / len(ys))])
        sonuc.setdefault('E4_tani', {})[ad] = {'r': r, 'egim': sxy / sxx}
    tablo('E4a-tanı. Bugünkü yöntemin 2023 il artığı ile (2019 yerel − 2018 genel) sapmasının ilişkisi (81 il)', tani,
          ['Grup', 'r', 'Eğim (artık puanı / yerel sapma puanı)', 'Artık SD (puan)'])

    # --- (2) 2011 genel + 2014 yerel → 2015 Haziran genel, 81 il (aynı yapı, bağımsız ikinci örnek)
    g11 = V.yukle_paket('genel_secim_2011_il', {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['Bagimsiz']})
    y14 = V.yukle_paket('yerel_secim_2014_il', {'akp': ['AK_PARTI'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['BDP', 'HDP']})
    h15 = V.yukle_paket('genel_secim_haziran_2015_il', {'akp': ['AK_Parti'], 'chp': ['CHP'], 'mhp': ['MHP'], 'hdp': ['HDP']})
    kk = ['akp', 'chp', 'mhp', 'hdp', 'diger']
    c = baglam_il('2011→2015H', g11, h15, kk, kk)
    G = il_paylari(g11, kk)
    Y = il_paylari(y14, kk)
    rules = [{'tur': 'mevcut', 'kolon': [k]} for k in kk]
    satir = []
    for kip in ('yok', 'ham', 'blok'):
        for alfa in ((0.0,) if kip == 'yok' else (0.25, 0.5, 0.75, 1.0)):
            q = c.q if kip == 'yok' else yerel_duzelt(c.q, kk, c.bolgeler, Y, G, kip, alfa, {'akp'})
            p = M.akis(M.yapisal(q, kk, c.w, rules, c.T), c.w, c.T)
            d = degerlendir(c, p)
            sonuc.setdefault('E4b', {})[f'{kip}|{alfa}'] = d
            satir.append([kip, alfa] + [d['parti'][k]['mae'] for k in kk] + [d['ort_mae']])
    tablo('E4b. 2011 genel + 2014 yerel → 2015 Haziran genel (81 il; iktidar bloğu = AKP; 2011 bağımsızları = HDP öncülü)',
          satir, ['Yerel kipi', 'α', *kk, 'Ort. MAE'])


# ======================================================================== E5: demografik bileşen
def yukle_profil(yol, bolgeler, degiskenler=None):
    """Profil CSV: ilk kolon (ya da 'bolge'/'id' kolonu) bölge kimliği (ör. istanbul1, adana), diğerleri sayısal.
    İl düzeyi profil verilirse bölünmüş illerin bölgelerine aynen kopyalanır. Döner: I × p z-skor matrisi, ad listesi."""
    rows = list(csv.DictReader(open(yol, encoding='utf-8')))
    idk = next((k for k in rows[0] if V.norm(k) in ('bolge', 'id', 'bolgeid', 'secimbolgesi')), list(rows[0])[0])
    tab = {V.norm(r[idk]): r for r in rows}
    sayisal = [k for k in rows[0] if k != idk and all(V.fnum(r[k]) is not None for r in rows)]
    if degiskenler:
        sayisal = [k for k in sayisal if k in degiskenler]
    X = []
    for b in bolgeler:
        r = tab.get(b) or tab.get(V.bolge_il(b))
        if r is None:
            raise SystemExit(f'profilde yok: {b}')
        X.append([V.fnum(r[k]) for k in sayisal])
    p = len(sayisal)
    for j in range(p):
        col = [x[j] for x in X]
        m = sum(col) / len(col)
        s = math.sqrt(sum((v - m) ** 2 for v in col) / len(col)) or 1.0
        for x in X:
            x[j] = (x[j] - m) / s
    return X, sayisal


def kalibre_logit(z, w, T):
    """Her parti için logit kayması: Σ w_i expit(z_ik + δ_k) / W = T_k (iki bölme), sonra çarpımsal merkezleme."""
    I, K = len(z), len(T)
    W = sum(w)
    p = [[0.0] * K for _ in range(I)]
    for k in range(K):
        lo, hi = -20.0, 20.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if sum(w[i] * M.expit(z[i][k] + mid) for i in range(I)) / W < T[k]:
                lo = mid
            else:
                hi = mid
        for i in range(I):
            p[i][k] = M.expit(z[i][k] + lo)
    return M.yeniden_merkezle(p, w, T)


def demo_ridge(X, Y, w, lam, egitim, tahmin):
    """Parti başına ridge (logit pay ~ profil); egitim/tahmin: bölge indeksleri. Döner {i: [logit tahmin]}."""
    K = len(Y[0])
    out = {i: [0.0] * K for i in tahmin}
    for k in range(K):
        y = [M.logit(Y[i][k], 1e-4) for i in egitim]
        b0, b = M.ridge([X[i] for i in egitim], y, [w[i] for i in egitim], lam)
        for i in tahmin:
            out[i][k] = b0 + sum(bj * xj for bj, xj in zip(b, X[i]))
    return out


def demo_bilesen(c, X, lam, hist, katlar):
    """İki demografik bileşen: (a) tavan-CV: katsayılar 2023 gerçeğinden, 10 katlı çapraz doğrulama
    (yeni partiler için 'anket kırılımı mükemmel olsaydı' üst sınırı); (b) 2018-katsayı: katsayılar 2018
    tabanından (yalnız 2018'de olan partiler; yeni partilerde tarihsel bileşen)."""
    idx = [i for kat in katlar for i in kat]
    z = [None] * c.I
    for kat in katlar:
        eg = [i for i in idx if i not in kat]
        for i, v in demo_ridge(X, c.gercek, c.w, lam, eg, kat).items():
            z[i] = v
    demo_cv = liste_duzelt(c, kalibre_logit(z, c.w, c.T))
    q18 = M.yapisal(c.q, c.kolonlar, c.w, kurallar_23('sifir'), c.T)
    zg = demo_ridge(X, q18, c.w, lam, idx, idx)
    zz = [[zg[i][k] if H[k] not in YENI23 else M.logit(hist[i][k], 1e-4) for k in range(c.K)] for i in range(c.I)]
    return {'tavan-CV': demo_cv, '2018-katsayı': liste_duzelt(c, kalibre_logit(zz, c.w, c.T))}


def karistir(c, hist, demo, lmb):
    """z = (1−λ_k)·logit(tarihsel) + λ_k·logit(demo), λ parti başına (dict) ya da tek sayı; sonra ulusal kalibrasyon."""
    L = [lmb.get(p, 0.0) if isinstance(lmb, dict) else lmb for p in H]
    zk = [[(1 - L[k]) * M.logit(hist[i][k], 1e-4) + L[k] * M.logit(demo[i][k], 1e-4) if hist[i][k] > 0 else -30
           for k in range(c.K)] for i in range(c.I)]
    return liste_duzelt(c, kalibre_logit(zk, c.w, c.T))


def e5(c, sonuc, profil, degiskenler=None):
    X, adlar = yukle_profil(profil, c.bolgeler, degiskenler)
    print(f'\n### E5 — Demografik bileşen ({len(adlar)} değişken: {", ".join(adlar)})\n')
    hist = gecmis_yontem(c, kurallar_23('yarim'))
    rnd = random.Random(2023)
    idx = list(range(c.I))
    rnd.shuffle(idx)
    katlar = [idx[j::10] for j in range(10)]
    # E5a: demografik bileşenin tek başına açıklama gücü (r) ve tarihsel bileşenle karşılaştırma
    satir = []
    demolar = {}
    for lam in (0.1, 1.0, 3.0):
        demolar[lam] = demo_bilesen(c, X, lam, hist, katlar)
        for ad, d in demolar[lam].items():
            e = degerlendir(c, d)
            satir.append([ad, lam] + [f'{e["parti"][k]["mae"]:.2f} ({e["parti"][k]["r"]:.2f})'.replace('.', ',')
                                      for k in H])
    eh = degerlendir(c, hist)
    satir.insert(0, ['tarihsel (bugünkü)', '–'] + [f'{eh["parti"][k]["mae"]:.2f} ({eh["parti"][k]["r"]:.2f})'
                                                   .replace('.', ',') for k in H])
    tablo('E5a. Bileşenler tek başına: MAE (r)', satir, ['Bileşen', 'ridge λ'] + H)
    # E5b: tek (global) karışım ağırlığı vs yalnız yeni partilere karışım
    satir = []
    for lam in (1.0,):
        for ad, d in demolar[lam].items():
            for kapsam in (('tüm partiler', 'yalnız yeni partiler') if ad == 'tavan-CV' else ('tüm partiler',)):
                for lmb in (0.25, 0.5, 0.75, 1.0):
                    L = lmb if kapsam == 'tüm partiler' else {p: lmb for p in YENI23}
                    e = degerlendir(c, karistir(c, hist, d, L))
                    sonuc.setdefault('E5', {})[f'{ad}|ridge{lam}|{kapsam}|λ{lmb}'] = e
                    satir.append([ad, lam, kapsam, lmb] + [e['parti'][k]['mae'] for k in H] +
                                 [e['ort_mae'], e['sandalye']['yanlis']])
    satir.insert(0, ['tarihsel (bugünkü)', '–', '–', 0.0] + [eh['parti'][k]['mae'] for k in H] +
                 [eh['ort_mae'], eh['sandalye']['yanlis']])
    tablo('E5b. Logit karışım z = (1−λ)·logit(tarihsel) + λ·logit(demo); MAE (puan)', satir,
          ['Demo kaynağı', 'ridge λ', 'Karışım kapsamı', 'λ'] + H + ['Ort. MAE', 'Yanlış sandalye'])


# ======================================================================== ana
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--deney', default='E1,E2,E3,E4,E5')
    ap.add_argument('--profil', help='Bölge profili CSV (E5)')
    ap.add_argument('--degiskenler', help='Profil kolonları, virgülle (varsayılan: tüm sayısal kolonlar)')
    ap.add_argument('--json', default=str(CIKTI / 'geri_test_sonuc.json'))
    a = ap.parse_args()
    deney = set(a.deney.split(','))
    sonuc = {}
    c, atilan = baglam_2018_2023()
    print('# Geri test çıktısı (geri_test.py)\n')
    print(f'Atılan 2018 ilçe satırları: {atilan}')
    if 'E1' in deney:
        e1(c, sonuc)
    if 'E2' in deney:
        e2(c, sonuc)
    if 'E3' in deney:
        e3(sonuc)
    if 'E4' in deney:
        e4(c, sonuc)
    if 'E5' in deney and a.profil:
        e5(c, sonuc, a.profil, a.degiskenler.split(',') if a.degiskenler else None)
    CIKTI.mkdir(exist_ok=True)
    pathlib.Path(a.json).write_text(json.dumps(sonuc, ensure_ascii=False, indent=1, default=str), encoding='utf-8')


if __name__ == '__main__':
    main()
