import sys, os, runpy
bt = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backtest.py'), run_name='bt')
units_d, _ = bt['load'](sys.argv[1]); units = list(units_d.values())
def s23(u, yr):
    s = u['s23']
    d = {'AKP': s['akp'], 'MHP': s['mhp'], 'YRP': s['yrefah'], 'BBP': s['bbp'], 'CHP': s['chp'], 'İYİ': s['iyip'],
         'YSP': s['ysp'], 'TİP': s['tip'], 'ZAFER': s['zafer'], 'MEMLEKET': s['memleket']}
    d['DİĞER'] = max(0, 100 - sum(d.values())); return {k: v / 100 for k, v in d.items()}
agg = bt['aggregate'](units, lambda u: u['dist'], s23, 23, 'v23')
G = sorted(agg); B = bt['national']([agg[g] for g in G])
al = {'Cumhur': ['AKP', 'MHP', 'YRP', 'BBP'], 'Millet': ['CHP', 'İYİ'], 'Emek': ['YSP', 'TİP'], 'Z': ['ZAFER'], 'M': ['MEMLEKET'], 'x': ['DİĞER']}
el = bt['eligible_parties'](B, al)
st = bt['allocate']({g: agg[g]['s'] for g in G}, al, el)
for g in G:
    print(g, bt['SEATS'][g], {k: v for k, v in st[g].items() if v}, ' | ', {k: round(100*v,1) for k, v in agg[g]['s'].items() if v > 0.02})
