import sys, os, runpy, ast, re
bt = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backtest.py'), run_name='bt')
off = {}
for line in open(sys.argv[2], encoding='utf-8'):
    d, n, dic = line.rstrip('\n').split('\t')
    if d == 'TOPLAM': continue
    m = re.match(r'(.+?)\s*\(?([IV]+)\.?\)?\s*(bölge)?\s*$', d)
    roman = {'I': '1', 'II': '2', 'III': '3'}
    key = bt['norm'](d).lower()
    for nm in ['istanbul', 'ankara', 'izmir', 'bursa']:
        if key.startswith(nm):
            r = re.search(r'\b(I{1,3})\b', d)
            key = nm + roman[r.group(1)] if r else key
    off[key.replace('ı','i')] = ast.literal_eval(dic)
lines = open(sys.argv[1], encoding='utf-8').read().splitlines()
mine = {}
for l in lines:
    g, n, rest = l.split(' ', 2)
    mine[g] = ast.literal_eval(rest.split('  |  ')[0])
miss = [g for g in mine if g not in off]
print('eşleşmeyen:', miss, [k for k in off if k not in mine])
tot = 0; diffs = []
for g in sorted(mine):
    if g not in off: continue
    ps = set(mine[g]) | set(off[g])
    d = sum(abs(mine[g].get(p, 0) - off[g].get(p, 0)) for p in ps) / 2
    if d: diffs.append((g, mine[g], off[g]))
    tot += d
print('Toplam yanlış dağıtılan sandalye (motor vs resmî):', tot)
for x in diffs: print(' ', x[0], 'motor', x[1], 'resmî', x[2])
