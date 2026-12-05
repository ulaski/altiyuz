#!/usr/bin/env python3
"""2024 yerel seçim meclis oyu (data/raw/yerel2024/bolge.csv, tur=meclis), partinin 2023'te aday göstermediği
bölgelerdeki gizli oyunu tahmin etmeye yarar mı? Partinin 2023'te aday gösterdiği bölgelerde birini-dışarıda-bırak.

Kullanım (repo kökünden): python3 -I docs/arastirma/scripts-model/yerel2024_cv.py
"""
import csv
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(pathlib.Path(__file__).parent))
src = (pathlib.Path(__file__).parent / 'gizli_oy_cv.py').read_text(encoding='utf-8').split("print('# Gizli")[0]
g = {'__file__': str(pathlib.Path(__file__).parent / 'gizli_oy_cv.py')}
exec(compile(src, 'gizli_oy_cv', 'exec'), g)
M, P, I, pay, w, nuts, B, zskor, lg, DEG, degerlendir = (g[k] for k in
    ('M', 'P', 'I', 'pay', 'w', 'nuts', 'B', 'zskor', 'lg', 'DEG', 'degerlendir'))

yerel = {}
for r in csv.DictReader(open(ROOT / 'data/raw/yerel2024/bolge.csv', encoding='utf-8')):
    if r['tur'] == 'meclis':
        yerel[(r['bolge_id'], r['parti'])] = float(r['pay'])
ids = [b['id'] for b in B]
Z = zskor(DEG)


def oran(k, kb, kume_tum, i):
    ayni = [j for j in kume_tum if nuts[j] == nuts[i]]
    kume = ayni if len(ayni) >= 2 else kume_tum
    return sum(w[j] * pay[j][k] for j in kume) / sum(w[j] * sum(pay[j][c] for c in kb) for j in kume) * sum(pay[i][c] for c in kb)


def calis(parti, benzer, a_mevcut):
    k = P.index(parti); kb = [P.index(x) for x in benzer]
    y24 = [yerel.get((ids[i], parti), 0.0) for i in range(I)]
    girdi = [i for i in range(I) if pay[i][k] > 0]
    ikisi = [i for i in girdi if y24[i] > 0]
    gercek = [pay[i][k] for i in girdi]; ag = [w[i] for i in girdi]
    t = {x: [] for x in ('nuts', 'profil', 'mevcut', 'yerel', 'profil+yerel', 'mevcut⊕yerel')}
    for i in girdi:
        eg = [j for j in girdi if j != i]
        n = oran(k, kb, eg, i)
        b0, b = M.ridge([Z[j] for j in eg], [lg(pay[j][k]) for j in eg], [1.0] * len(eg), 0.3)
        pr = M.expit(b0 + sum(x * y for x, y in zip(b, Z[i])))
        mv = (1 - a_mevcut) * n + a_mevcut * pr
        t['nuts'].append(n); t['profil'].append(pr); t['mevcut'].append(mv)
        egi = [j for j in ikisi if j != i]
        if y24[i] > 0:
            rho = sum(w[j] * pay[j][k] for j in egi) / sum(w[j] * y24[j] for j in egi)
            ye = rho * y24[i]
            X = [Z[j] + [lg(y24[j])] for j in egi]
            b0, b = M.ridge(X, [lg(pay[j][k]) for j in egi], [1.0] * len(egi), 0.3)
            py = M.expit(b0 + sum(x * y for x, y in zip(b, Z[i] + [lg(y24[i])])))
        else:
            ye = py = mv
        t['yerel'].append(ye); t['profil+yerel'].append(py); t['mevcut⊕yerel'].append((mv + ye) / 2)
    print(f'\n### {parti.upper()}: 2023\'te {len(girdi)} bölgede aday; bunların {len(ikisi)} tanesinde 2024 meclis listesi var')
    print('| Yöntem | MAE (puan) | Oy ağırlıklı MAE | r |\n|---|---|---|---|')
    for ad, v in t.items():
        print(degerlendir(ad, gercek, v, ag))
    # 2023 / 2024 ölçeği
    rho = sum(w[j] * pay[j][k] for j in ikisi) / sum(w[j] * y24[j] for j in ikisi)
    r = [(pay[j][k], y24[j]) for j in ikisi]
    ma = sum(a for a, _ in r) / len(r); mb = sum(b for _, b in r) / len(r)
    kor = sum((a - ma) * (b - mb) for a, b in r) / math.sqrt(sum((a - ma) ** 2 for a, _ in r) * sum((b - mb) ** 2 for _, b in r))
    print(f'\n2023 pay / 2024 meclis payı (oy ağırlıklı) = {rho:.2f}; korelasyon r = {kor:.2f}')
    return k, kb, girdi, ikisi, y24, rho


def tahminler(parti, benzer, a_mevcut, odak):
    k, kb, girdi, ikisi, y24, rho = calis(parti, benzer, a_mevcut)
    b0, b = M.ridge([Z[j] for j in girdi], [lg(pay[j][k]) for j in girdi], [1.0] * len(girdi), 0.3)
    print(f'\n{parti.upper()} girmediği bölgeler: 2024 meclis payı, tahminler (yüzde)')
    print('| Bölge | 2024 meclis | mevcut yöntem | yerel (ρ × 2024) | ortalama |\n|---|---|---|---|---|')
    for i in range(I):
        if pay[i][k] > 0:
            continue
        mv = (1 - a_mevcut) * oran(k, kb, girdi, i) + a_mevcut * M.expit(b0 + sum(x * y for x, y in zip(b, Z[i])))
        ye = rho * y24[i] if y24[i] > 0 else None
        ort = (mv + ye) / 2 if ye is not None else mv
        if odak is None or B[i]['id'] in odak or y24[i] > 0.005:
            print(f"| {B[i]['ad']} | {100 * y24[i]:.2f} | {100 * mv:.2f} | {'–' if ye is None else f'{100 * ye:.2f}'} | {100 * ort:.2f} |")


print('# 2024 yerel meclis oyu ve gizli oy: LOO doğrulama')
tahminler('tip', ['chp'], 0.5, None)
tahminler('zafer', ['mhp', 'iyi'], 1.0, None)
