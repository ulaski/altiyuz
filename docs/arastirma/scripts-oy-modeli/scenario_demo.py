#!/usr/bin/env python3
"""Illustrate gainer-affinity θ on a 2023-baseline scenario (DEM/YSP gains, AKP loses).
Usage: python3 -I scenario_demo.py /path/to/liberbey.csv"""
import sys, os, runpy
bt = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backtest.py'), run_name='bt')
units_d, _ = bt['load'](sys.argv[1])
units = list(units_d.values())
def s23(u, yr):
    s = u['s23']
    d = {'AKP': s['akp'], 'MHP': s['mhp'], 'CHP': s['chp'], 'İYİ': s['iyip'], 'DEM': s['ysp'], 'YRP': s['yrefah'],
         'ZAFER': s['zafer'], 'TİP': s['tip'], 'DİĞER': 0}
    d['DİĞER'] = max(0, 100 - sum(d.values()))
    t = sum(d.values()); return {k: v / t for k, v in d.items()}
agg = bt['aggregate'](units, lambda u: u['dist'], s23, 23, 'v23')
g = sorted(agg); rows = [agg[x] for x in g]
B = bt['national'](rows)
print('2023 baz (yurt içi):', {k: round(100*v, 2) for k, v in B.items()})
T = dict(B); T['DEM'] = B['DEM'] + 0.03; T['AKP'] = B['AKP'] - 0.03
print('Senaryo: DEM +3, AKP -3 puan')
show = ['diyarbakir', 'van', 'sanliurfa', 'konya', 'kayseri', 'rize', 'istanbul3', 'izmir2']
meth = [('UNS', bt['m_uns']), ('ALR/oransal', bt['m_mlr']), ('TM θ=0', bt['m_tm']),
        ('Akış θ=0.5', lambda r, t: bt['m_flow'](r, t, 0.5)), ('Akış θ=1', lambda r, t: bt['m_flow'](r, t, 1.0))]
print('bölge'.ljust(12) + 'baz DEM/AKP'.rjust(14) + ''.join(f'{m:>18}' for m, _ in meth))
res = {m: f(rows, T) for m, f in meth}
for d in show:
    i = g.index(d)
    print(f'{d:12} {100*rows[i]["s"]["DEM"]:5.1f}/{100*rows[i]["s"]["AKP"]:5.1f}  ' +
          ''.join(f'   {100*res[m][i]["DEM"]:5.1f}/{100*res[m][i]["AKP"]:5.1f}' for m, _ in meth))
# Scenario 2: CHP +5 from AKP (-3) and İYİ (-2)
T2 = dict(B); T2['CHP'] += 0.05; T2['AKP'] -= 0.03; T2['İYİ'] -= 0.02
res2 = {m: f(rows, T2) for m, f in meth}
print('\nSenaryo 2: CHP +5, AKP -3, İYİ -2 → CHP payı')
for d in show:
    i = g.index(d)
    print(f'{d:12} {100*rows[i]["s"]["CHP"]:5.1f}       ' + ''.join(f'   {100*res2[m][i]["CHP"]:11.1f}' for m, _ in meth))
