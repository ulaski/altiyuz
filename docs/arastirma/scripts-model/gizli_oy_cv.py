#!/usr/bin/env python3
"""Aday gösterilmeyen bölgelerde gizli oy tahmini: bugünkü NUTS-1 oran kuralı ile bölge profili regresyonunun
birini-dışarıda-bırak (LOO) çapraz doğrulaması. Yalnızca partinin 2023'te aday gösterdiği bölgelerde ölçülür.

Kullanım (repo kökünden): python3 -I docs/arastirma/scripts-model/gizli_oy_cv.py
"""
import csv
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import motor as M  # noqa: E402

veri = json.loads((ROOT / 'public/data/bolgeler.json').read_text(encoding='utf-8'))
P = veri['partiler']
prof = {r['id']: r for r in csv.DictReader(open(ROOT / 'docs/arastirma/scripts-profil/cikti/bolge_profili.csv', encoding='utf-8'))}
B = veri['bolgeler']
I = len(B)
pay = [[v / sum(b['oy']) for v in b['oy']] for b in B]
w = [sum(b['oy']) for b in B]
nuts = [b['nuts1'] for b in B]

DEG = ['egt_univ_2023', 'p18_24_2023', 'p65_2023', 'emekli_toplam_pay_2023', 'hane_buyuklugu_2023',
       'kayit_ayni_il_2023', 'sege2022_ilce_ort', 'yogunluk_2023', 'sgk_4a_pay_2023', 'bkd_tarim_payi_2023',
       'kurt_mutlu_1965_1990']


def zskor(cols):
    X = [[float(prof[b['id']][c]) if c != 'yogunluk_2023' else math.log(float(prof[b['id']][c])) for c in cols] for b in B]
    for j in range(len(cols)):
        col = [x[j] for x in X]
        m = sum(col) / I
        s = math.sqrt(sum((v - m) ** 2 for v in col) / I) or 1
        for x in X:
            x[j] = (x[j] - m) / s
    return X


def lg(p):
    return math.log(max(p, 1e-4) / (1 - max(p, 1e-4)))


def degerlendir(ad, gercek, tahmin, agirlik):
    n = len(gercek)
    mae = sum(abs(a - b) for a, b in zip(gercek, tahmin)) / n * 100
    wmae = sum(abs(a - b) * c for a, b, c in zip(gercek, tahmin, agirlik)) / sum(agirlik) * 100
    ma, mb = sum(gercek) / n, sum(tahmin) / n
    r = sum((a - ma) * (b - mb) for a, b in zip(gercek, tahmin)) / math.sqrt(
        sum((a - ma) ** 2 for a in gercek) * sum((b - mb) ** 2 for b in tahmin))
    return f'| {ad} | {mae:.2f} | {wmae:.2f} | {r:.2f} |'


def calis(parti, benzer):
    k = P.index(parti)
    kb = [P.index(x) for x in benzer]
    girdi = [i for i in range(I) if pay[i][k] > 0]
    gercek = [pay[i][k] for i in girdi]
    agirlik = [w[i] for i in girdi]
    satir = [f'\n### {parti.upper()}: {len(girdi)} bölgede aday gösterdi, {I - len(girdi)} bölgede göstermedi\n',
             '| Yöntem | MAE (puan) | Oy ağırlıklı MAE | r |', '|---|---|---|---|']
    # (a) bugünkü kural: ρ (NUTS-1, n≥2, yoksa ülke) × benzer partilerin oyu
    t = []
    for i in girdi:
        diger = [j for j in girdi if j != i]
        ayni = [j for j in diger if nuts[j] == nuts[i]]
        kume = ayni if len(ayni) >= 2 else diger
        rho = sum(w[j] * pay[j][k] for j in kume) / sum(w[j] * sum(pay[j][c] for c in kb) for j in kume)
        t.append(rho * sum(pay[i][c] for c in kb))
    satir.append(degerlendir(f'Bugünkü: NUTS-1 oranı × {"+".join(benzer)}', gercek, t, agirlik))
    # (b, c) ridge logit, LOO
    siyasi = [[lg(pay[i][c]) for c in kb] + [lg(pay[i][P.index('ysp')])] for i in range(I)]
    for ad, X in (('Profil (11 değişken)', zskor(DEG)),
                  ('Profil + 2023 siyasi yapı (logit benzer, logit YSP)', [a + s for a, s in zip(zskor(DEG), siyasi)]),
                  ('Yalnız 2023 siyasi yapı', siyasi)):
        for lam in (0.1, 0.3, 1.0):
            t = []
            for i in girdi:
                eg = [j for j in girdi if j != i]
                b0, b = M.ridge([X[j] for j in eg], [lg(pay[j][k]) for j in eg], [1.0] * len(eg), lam)
                t.append(M.expit(b0 + sum(x * y for x, y in zip(b, X[i]))))
            satir.append(degerlendir(f'{ad}, ridge {lam}', gercek, t, agirlik))
    return '\n'.join(satir)


print('# Gizli oy tahmini: LOO çapraz doğrulama (2023, partinin aday gösterdiği bölgeler)')
print(calis('tip', ['chp']))
print(calis('zafer', ['mhp', 'iyi']))
