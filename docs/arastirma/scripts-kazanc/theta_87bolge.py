#!/usr/bin/env python3
"""Bütün kazananlara θ: 2018 → 2023, 87 bölge geri testi (geri_test.py E1 bağlamı, bugünkü yöntem).

Kullanım (repo kökünden): python3 -I docs/arastirma/scripts-kazanc/theta_87bolge.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'scripts-model'))
import geri_test as G  # noqa: E402

c, _ = G.baglam_2018_2023()
H = G.H
p0 = G.M.yapisal(c.q, c.kolonlar, c.w, G.kurallar_23('yarim'), c.T)
B = {p: 100 * v for p, v in zip(H, G.M.ulusal(p0, c.w))}
T = {p: 100 * t for p, t in zip(c.partiler, c.T)}
print('Taban → hedef (yurt içi, %; kazananlar θ\'dan etkilenir):', ', '.join(f'{p} {B[p]:.1f}→{T[p]:.1f}' for p in H))


def th(f):
    return [f(p) for p in H]


uygulama = {'ysp': 0.5, 'tip': 0.5}
varyantlar = [
    ('θ = 0 (hepsi)', th(lambda p: 0.0)),
    ('Uygulama (YSP, TİP 0,5)', th(lambda p: uygulama.get(p, 0.0))),
    ('Uygulama + Zafer 1 (v2.1)', th(lambda p: {**uygulama, 'zafer': 1.0}.get(p, 0.0))),
    ('Bütün kazananlar 0,5', th(lambda p: 0.5)),
    ('Küçükler 0,5 (CHP, AKP hariç)', th(lambda p: 0.0 if p in ('chp', 'akp') else 0.5)),
    ('Küçükler 0,5, Zafer 1', th(lambda p: 0.0 if p in ('chp', 'akp') else (1.0 if p == 'zafer' else 0.5))),
    ('Bütün kazananlar 1', th(lambda p: 1.0)),
    ('Küçükler 1 (CHP, AKP hariç)', th(lambda p: 0.0 if p in ('chp', 'akp') else 1.0)),
]
print(f"\n| Varyant | {' | '.join(H)} | Ort. MAE | Ort. RMSE | Yanlış sandalye | Ulusal sandalye farkı |")
print('|---|' + '---:|' * (len(H) + 3) + '---|')
for ad, t in varyantlar:
    d = G.degerlendir(c, G.gecmis_yontem(c, G.kurallar_23('yarim'), t))
    h = d['parti']
    print(f"| {ad} | {' | '.join(f'{h[p]['mae']:.2f}' for p in H)} | {d['ort_mae']:.3f} | {d['ort_rmse']:.3f} | "
          f"{d['sandalye']['yanlis']} | {' '.join(f'{k}{v:+d}' for k, v in d['sandalye']['ulusal'].items())} |")
