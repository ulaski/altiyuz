#!/usr/bin/env python3
"""Monte Carlo parameter checks + seat-engine validation + small reference MC (prototype for the JS engine).
Usage: python3 -I mc_params.py /path/to/liberbey.csv
"""
import sys, os, math, random, statistics, runpy
bt = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backtest.py'), run_name='bt')
logit, expit, SEATS, SPLIT, REGION = bt['logit'], bt['expit'], bt['SEATS'], bt['SPLIT'], bt['REGION']
units_d, _ = bt['load'](sys.argv[1])
units = list(units_d.values())

def prov_of(g): return g.rstrip('123') if g[:-1] in SPLIT else g

# ------------------------------------------------------------------ 1. geographic concentration (2023)
def s23(u, yr):
    s = u['s23']
    d = {'AKP': s['akp'], 'MHP': s['mhp'], 'YRP': s['yrefah'], 'BBP': s['bbp'], 'CHP': s['chp'], 'İYİ': s['iyip'],
         'YSP': s['ysp'], 'TİP': s['tip'], 'ZAFER': s['zafer'], 'MEMLEKET': s['memleket']}
    d['DİĞER'] = max(0, 100 - sum(d.values()))
    t = sum(d.values()); return {k: v / t for k, v in d.items()}
agg = bt['aggregate'](units, lambda u: u['dist'], s23, 23, 'v23')
G = sorted(agg); rows = [agg[g] for g in G]
B = bt['national'](rows)
print('=== 2023 bölge düzeyi coğrafi yoğunlaşma (ağırlıksız, 87 bölge)')
print('  parti     ulusal   CV(bölge payı)  min    max')
for k in B:
    v = [r['s'][k] for r in rows]
    print(f'  {k:9} {100*B[k]:6.2f}   {statistics.pstdev(v)/statistics.mean(v):6.2f}       {100*min(v):5.2f}  {100*max(v):5.2f}')

# ------------------------------------------------------------------ 2. seat engine validation on actual 2023
al23 = {'Cumhur': ['AKP', 'MHP', 'YRP', 'BBP'], 'Millet': ['CHP', 'İYİ'], 'Emek': ['YSP', 'TİP'],
        'ZAFER': ['ZAFER'], 'MEMLEKET': ['MEMLEKET'], 'x': ['DİĞER']}
el = bt['eligible_parties'](B, al23)
seats = bt['allocate']({g: agg[g]['s'] for g in G}, al23, el)
tot = {k: sum(seats[g][k] for g in G) for k in B}
print('\n=== Sandalye motoru doğrulaması (2023 gerçek yurt içi bölge payları, ittifak kuralı):', {k: v for k, v in tot.items() if v})
print('    Resmî 2023: AKP 268, CHP 169, MHP 50, YSP 61, İYİ 43, YRP 5, TİP 4 (BBP 0)')

# ------------------------------------------------------------------ 3. residuals of the TM / flow model (backtest)
def residual_table(bf, label, method):
    act = bt['aggregate'](units, lambda u: u['dist'], bf, 23, 'v23')
    base = bt['aggregate'](units, lambda u: u['dist'], bf, 18, 'v18')
    g = sorted(act); br = [base[x] for x in g]; T = bt['national']([act[x] for x in g])
    proj = method(br, T)
    print(f'\n=== {label}: logit artık SD (bölge=NUTS1 rastgele etki, bölge-içi=ilçe-grubu/seçim bölgesi)')
    out = {}
    for k in T:
        r = {x: logit(act[x]['s'][k]) - logit(p[k]) for x, p in zip(g, proj)}
        sb, sw, st = bt['_anova'](r, g)
        out[k] = (sb, sw)
        print(f'  {k:8} toplam {st:.3f}  bölge {sb:.3f}  bölge-içi {sw:.3f}')
    return g, act, proj, T, out
gA, actA, projA, TA, resA = residual_table(bt['blocs_A'], 'Şema A, Akış θ=0 (TM)', bt['m_tm'])
gC, actC, projC, TC, resC = residual_table(bt['blocs_C'], 'Şema C, Akış θ=0 (TM)', bt['m_tm'])

# ------------------------------------------------------------------ 4. coverage of the proposed noise (in-sample sanity)
SIG = {  # proposed (σ_reg, σ_dist) on logit scale by party size class
    'büyük (≥20%)': (0.08, 0.18), 'orta (5–20%)': (0.15, 0.35), 'küçük/yeni (<5%)': (0.30, 0.50)}
def sig_for(T):
    if T >= 0.20: return SIG['büyük (≥20%)']
    if T >= 0.05: return SIG['orta (5–20%)']
    return SIG['küçük/yeni (<5%)']

def coverage(g, act, proj, T, label, n=2000, seed=1):
    rng = random.Random(seed)
    ks = list(T)
    inside80 = inside95 = total = 0
    sims = {(x, k): [] for x in g for k in ks}
    regs = sorted(set(REGION[prov_of(x)] for x in g))
    for _ in range(n):
        u = {(r, k): rng.gauss(0, sig_for(T[k])[0]) for r in regs for k in ks}
        for x, p in zip(g, proj):
            r = REGION[prov_of(x)]
            v = {k: expit(logit(p[k]) + u[(r, k)] + rng.gauss(0, sig_for(T[k])[1])) for k in ks}
            s = sum(v.values())
            for k in ks: sims[(x, k)].append(v[k] / s)
    for x in g:
        for k in ks:
            a = sorted(sims[(x, k)]); y = act[x]['s'][k]
            lo80, hi80 = a[int(0.10 * n)], a[int(0.90 * n) - 1]
            lo95, hi95 = a[int(0.025 * n)], a[int(0.975 * n) - 1]
            inside80 += lo80 <= y <= hi80; inside95 += lo95 <= y <= hi95; total += 1
    print(f'  {label}: %80 aralık kapsaması {100*inside80/total:.1f}%, %95 aralık kapsaması {100*inside95/total:.1f}%  (n hücre={total})')

print('\n=== Önerilen bölgesel+bölge gürültüsünün kapsama kontrolü (ulusal pay doğru varsayıldı; örneklem-içi)')
print('   σ (logit):', SIG)
coverage(gA, actA, projA, TA, 'Şema A (DİĞER dahil)')
coverage(gC, actC, projC, TC, 'Şema C (4 yerleşik blok)')

# ------------------------------------------------------------------ 5. reference MC from the 2023 baseline
def t5(rng):
    z = rng.gauss(0, 1); c = sum(rng.gauss(0, 1) ** 2 for _ in range(5))
    return z / math.sqrt(c / 5) * math.sqrt(3 / 5)   # t5 rescaled to unit variance

CUMHUR = {'AKP', 'MHP', 'YRP', 'BBP'}
def run_mc(T_user, n=1000, a=0.05, cap=0.6, sB=0.08, seed=7, theta=0.0, recenter=True, nat=True, stats=None):
    """Recommended structure:
    (1) national: ε_k = s_k·σ_B·z0 + σ_k·z_k, z ~ t5 (unit var), σ_k = min(cap, a/sqrt(T(1-T))), s_k=+1 Cumhur / −1 others
    (2) deterministic flow projection with the perturbed national shares
    (3) regional (NUTS-1) + district logit noise, by party size class
    (4) re-centre districts to the perturbed national shares (3 raking passes), threshold, D'Hondt (party-level)."""
    rng = random.Random(seed)
    ks = list(T_user)
    regs = sorted(set(REGION[prov_of(x)] for x in G))
    dist_res = []
    for _ in range(n):
        z0 = t5(rng)
        Tn = {}
        for k in ks:
            sd = min(cap, a / math.sqrt(T_user[k] * (1 - T_user[k])))
            e = ((1 if k in CUMHUR else -1) * sB * z0 + sd * t5(rng)) if nat else 0.0
            Tn[k] = expit(logit(T_user[k]) + e)
        S = sum(Tn.values()); Tn = {k: v / S for k, v in Tn.items()}
        if stats is not None:
            stats.append(Tn)
        proj = bt['m_flow'](rows, Tn, theta)
        u = {(r, k): rng.gauss(0, sig_for(T_user[k])[0]) for r in regs for k in ks}
        P = []
        for x, p in zip(G, proj):
            r = REGION[prov_of(x)]
            v = {k: expit(logit(p[k]) + u[(r, k)] + rng.gauss(0, sig_for(T_user[k])[1])) for k in ks}
            s = sum(v.values()); P.append({k: v[k] / s for k in ks})
        if recenter:
            W = sum(rw['w'] for rw in rows)
            for _ in range(3):
                N = {k: sum(rw['w'] * p[k] for rw, p in zip(rows, P)) / W for k in ks}
                P = [bt['_renorm']({k: p[k] * Tn[k] / N[k] for k in ks}) for p in P]
        N = {k: sum(rw['w'] * p[k] for rw, p in zip(rows, P)) / sum(rw['w'] for rw in rows) for k in ks}
        el = bt['eligible_parties'](N, al23)
        st = bt['allocate']({g: p for g, p in zip(G, P)}, al23, el)
        dist_res.append({k: sum(st[g][k] for g in G) for k in ks})
    return dist_res

def nat_stats(stats, T):
    print('  ulusal pay SD (puan): ' + ', '.join(f"{k} {100*statistics.pstdev([s[k] for s in stats]):.2f}" for k in T if T[k] > 0.005))
    cb = [sum(s[k] for k in CUMHUR) for s in stats]
    print(f'  Cumhur toplamı SD: {100*statistics.pstdev(cb):.2f} puan; ortalama mutlak sapma: {100*statistics.mean([abs(c-statistics.mean(cb)) for c in cb]):.2f}')

def summarize(res, label):
    print(f'\n--- {label} (n={len(res)})')
    for k in res[0]:
        v = sorted(r[k] for r in res)
        if v[-1] == 0: continue
        print(f'  {k:9} medyan {v[len(v)//2]:4d}  %5–95: {v[int(.05*len(v))]:4d}–{v[int(.95*len(v))-1]:4d}')
    cum = [r['AKP'] + r['MHP'] + r['YRP'] + r['BBP'] for r in res]
    opp = [r['CHP'] + r['İYİ'] for r in res]
    for th in (301, 360, 400):
        print(f'  P(Cumhur ≥ {th}) = {sum(c >= th for c in cum)/len(cum):.3f}   P(Millet ≥ {th}) = {sum(c >= th for c in opp)/len(opp):.3f}')

print('\n=== Referans MC: 2023 tabanı, senaryo = 2023 gerçek yurt içi payları')
st = []
summarize(run_mc(B, n=600, stats=st), 'önerilen tam model (ulusal + bölgesel + bölge)')
nat_stats(st, B)
summarize(run_mc(B, n=600, nat=False), 'yalnız bölgesel + bölge gürültüsü (ulusal pay sabit)')
T2 = dict(B); T2['CHP'] += 0.04; T2['AKP'] -= 0.04
summarize(run_mc(T2, n=600), 'Senaryo: CHP +4, AKP −4 puan (tam model)')
