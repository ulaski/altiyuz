#!/usr/bin/env python3
"""2026 scenario demo: CHP split into YEP + rump CHP, new Anahtar Parti, threshold probabilities, abroad votes.
Usage: python3 -I scenario_2026.py /path/to/liberbey.csv
Poll input (domestic, 5 Dec 2026 Kalman average supplied by the coordinator; NOT independently verified):
AKP 29.9, YEP 23.5, DEM 9.2, MHP 7.6, İYİ 7.6, CHP 6.4, Zafer 3.9, Anahtar 3.4, YRP 2.9, TİP 1.6, other 4.2
"""
import sys, os, math, random, statistics, runpy
bt = runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'backtest.py'), run_name='bt')
mc = None
logit, expit, SPLIT, REGION = bt['logit'], bt['expit'], bt['SPLIT'], bt['REGION']
units_d, _ = bt['load'](sys.argv[1]); units = list(units_d.values())
CHP_ON_IYI = {'aksaray', 'bayburt', 'bitlis', 'cankiri', 'gumushane', 'mus', 'yozgat'}

def base23(u, yr):
    s = u['s23']; s18 = u['s18']
    chp, iyi = s['chp'], s['iyip']
    if u['prov'] in CHP_ON_IYI:            # İYİ list carried CHP candidates: split by 2018 local CHP/İYİ ratio
        tot = chp + iyi
        r = s18['chp_2018'] / max(s18['chp_2018'] + s18['iyip_2018'], 1e-9)
        chp, iyi = tot * r, tot * (1 - r)
    d = {'AKP': s['akp'], 'MHP': s['mhp'], 'YRP': s['yrefah'], 'CHP': chp, 'İYİ': iyi, 'DEM': s['ysp'],
         'TİP': s['tip'], 'ZAFER': s['zafer']}
    d['DİĞER'] = max(0.0, 100 - sum(d.values()))   # BBP, Memleket, others folded into DİĞER
    return {k: v / 100 for k, v in d.items()}
agg = bt['aggregate'](units, lambda u: u['dist'], base23, 23, 'v23')
G = sorted(agg); rows0 = [agg[g] for g in G]; W = sum(r['w'] for r in rows0)
prov_of = lambda g: g.rstrip('123') if g[:-1] in SPLIT else g

# Rough 2023 abroad shares (back-solved from domestic vs total YSK figures; ±several points; replace with YSK table)
ABROAD_ALPHA = 0.033
ABROAD = {'AKP': .44, 'MHP': .11, 'YRP': .01, 'CHP': .24, 'İYİ': .035, 'DEM': .10, 'TİP': .03, 'ZAFER': .008}
ABROAD['DİĞER'] = 1 - sum(ABROAD.values())

POLL = {'AKP': 29.9, 'YEP': 23.5, 'DEM': 9.2, 'MHP': 7.6, 'İYİ': 7.6, 'CHP': 6.4, 'ZAFER': 3.9, 'ANAHTAR': 3.4,
        'YRP': 2.9, 'TİP': 1.6, 'DİĞER': 4.2}
S = sum(POLL.values()); T0 = {k: v / S for k, v in POLL.items()}
ANAHTAR_DONORS = {'İYİ': 0.30, 'ZAFER': 0.10, 'MHP': 0.10}   # ω_j ; ω0 (flat) = 0.5
ALLIANCES = {'Cumhur': ['AKP', 'MHP']}
for k in T0:
    if k not in ALLIANCES['Cumhur']: ALLIANCES[k] = [k]
ALLIANCES['DİĞER'] = ['DİĞER']
BLOC = {'AKP': 1, 'MHP': 1, 'DİĞER': 0}

def structural(rows, abroad, T, eta=0.0):
    """Split CHP -> YEP+CHP (YEP fraction φ_i = φ·(c_i/C)^η, renormalised), seed ANAHTAR from donors + flat."""
    B = bt['national'](rows)
    phi = T['YEP'] / (T['YEP'] + T['CHP'])
    C = B['CHP']
    raw = [(r['s']['CHP'] / C) ** eta if r['s']['CHP'] > 0 else 0 for r in rows]
    scale = phi * sum(r['w'] * r['s']['CHP'] for r in rows) / sum(r['w'] * r['s']['CHP'] * x for r, x in zip(rows, raw))
    out = []
    for r, x in zip(rows, raw):
        s = dict(r['s']); f = min(0.98, scale * x)
        s['YEP'] = s['CHP'] * f; s['CHP'] *= (1 - f)
        out.append({'w': r['w'], 's': s})
    a = dict(abroad); a['YEP'] = a['CHP'] * phi; a['CHP'] *= (1 - phi)
    # Anahtar seeding: p_iN = T_N·[ω0 + Σ ω_j p_ij/B_j], removed proportionally from donors / from everyone (flat part)
    B1 = bt['national'](out); TN = T['ANAHTAR']; w0 = 1 - sum(ANAHTAR_DONORS.values())
    for unit in out + [{'s': a}]:
        s = unit['s']
        flat = TN * w0
        for k in list(s): s[k] *= (1 - flat)
        add = flat
        for j, wj in ANAHTAR_DONORS.items():
            take = TN * wj * s[j] / B1[j] / (1 - flat)   # computed on pre-flat share
            take = min(take, 0.98 * s[j]); s[j] -= take; add += take
        s['ANAHTAR'] = add
    return out, a

def project(T, eta=0.0, theta_dem=0.5):
    rows, a = structural(rows0, ABROAD, T, eta)
    ks = list(T)
    for r in rows:
        for k in ks: r['s'].setdefault(k, 0.0)
    for k in ks: a.setdefault(k, 0.0)
    B = bt['national'](rows)
    aff = [{k: (((r['s'][k] + 0.02) / (B[k] + 0.02)) ** (theta_dem if k == 'DEM' else 0.0)) for k in ks} for r in rows]
    proj = bt['m_flow'](rows, T, affinity=aff)
    # abroad: proportional (ALR) update with domestic national ratios (3.3% weight, method choice immaterial)
    ab = bt['_renorm']({k: a[k] * T[k] / max(B[k], 1e-9) for k in ks})
    return rows, proj, ab

def total_share(Tdom, ab):
    return {k: (1 - ABROAD_ALPHA) * Tdom[k] + ABROAD_ALPHA * ab[k] for k in Tdom}

SIG = lambda T: (0.08, 0.18) if T >= 0.20 else ((0.15, 0.35) if T >= 0.05 else (0.30, 0.50))
NEW = {'YEP', 'ANAHTAR'}   # profile-derived parties get the 'small/new' geographic noise class

def t5(rng):
    z = rng.gauss(0, 1); c = sum(rng.gauss(0, 1) ** 2 for _ in range(5))
    return z / math.sqrt(c / 5) * math.sqrt(3 / 5)

def mc(n=800, a=0.05, sB=0.08, seed=11, eta_sd=0.3):
    rng = random.Random(seed); ks = list(T0)
    regs = sorted(set(REGION[prov_of(g)] for g in G))
    res, nat = [], []
    for _ in range(n):
        z0 = t5(rng); Tn = {}
        for k in ks:
            sd = min(0.6, a / math.sqrt(T0[k] * (1 - T0[k])))
            Tn[k] = expit(logit(T0[k]) + BLOC.get(k, -1) * sB * z0 + sd * t5(rng))
        s = sum(Tn.values()); Tn = {k: v / s for k, v in Tn.items()}
        eta = rng.gauss(0, eta_sd)
        rows, proj, ab = project(Tn, eta)
        u = {(r, k): rng.gauss(0, SIG(0.01 if k in NEW else T0[k])[0]) for r in regs for k in ks}
        P = []
        for g, p in zip(G, proj):
            r = REGION[prov_of(g)]
            v = {k: expit(logit(p[k]) + u[(r, k)] + rng.gauss(0, SIG(0.01 if k in NEW else T0[k])[1])) for k in ks}
            t = sum(v.values()); P.append({k: v[k] / t for k in ks})
        for _ in range(3):
            N = {k: sum(rw['w'] * p[k] for rw, p in zip(rows, P)) / W for k in ks}
            P = [bt['_renorm']({k: p[k] * Tn[k] / N[k] for k in ks}) for p in P]
        Ttot = total_share(Tn, ab)
        el = bt['eligible_parties'](Ttot, ALLIANCES)
        st = bt['allocate']({g: p for g, p in zip(G, P)}, ALLIANCES, el)
        res.append({k: sum(st[g][k] for g in G) for k in ks}); nat.append((Tn, Ttot))
    return res, nat

if __name__ == '__main__':
    # deterministic central run
    rows, proj, ab = project(T0)
    Ttot = total_share(T0, ab)
    el = bt['eligible_parties'](Ttot, ALLIANCES)
    st = bt['allocate']({g: p for g, p in zip(G, proj)}, ALLIANCES, el)
    print('Girdi (yurt içi, normalize):', {k: round(100 * v, 2) for k, v in T0.items()})
    print('Yurt dışı (kaba projeksiyon):', {k: round(100 * v, 1) for k, v in ab.items()})
    print('Toplam (baraj için):', {k: round(100 * v, 2) for k, v in Ttot.items()})
    print('Merkez senaryo sandalye:', {k: sum(st[g][k] for g in G) for k in T0 if sum(st[g][k] for g in G)})
    show = ['istanbul1', 'izmir2', 'ankara1', 'tunceli', 'konya', 'trabzon', 'diyarbakir', 'aydin']
    print('\nBölge payları (merkez): YEP / CHP / ANAHTAR / İYİ')
    for g in show:
        i = G.index(g); p = proj[i]
        print(f'  {g:11} {100*p["YEP"]:5.1f} / {100*p["CHP"]:4.1f} / {100*p["ANAHTAR"]:4.1f} / {100*p["İYİ"]:4.1f}')
    # threshold sensitivity (national layer only)
    print('\nBaraj olasılığı duyarlılığı (yalnız ulusal katman; yurt içi→toplam düzeltmesi dahil, 20000 çekiliş)')
    rng = random.Random(3)
    for a in (0.035, 0.05, 0.07):
        cnt = {k: 0 for k in ('İYİ', 'CHP', 'MHP', 'ZAFER')}; N = 20000
        for _ in range(N):
            z0 = t5(rng); Tn = {}
            for k in T0:
                sd = min(0.6, a / math.sqrt(T0[k] * (1 - T0[k])))
                Tn[k] = expit(logit(T0[k]) + BLOC.get(k, -1) * 0.08 * z0 + sd * t5(rng))
            s = sum(Tn.values()); Tn = {k: v / s for k, v in Tn.items()}
            abk = bt['_renorm']({k: ab[k] * Tn[k] / T0[k] for k in T0})
            Tt = total_share(Tn, abk)
            for k in cnt: cnt[k] += Tt[k] >= 0.07
        sds = {k: 100 * min(0.6, a / math.sqrt(T0[k] * (1 - T0[k]))) * T0[k] * (1 - T0[k]) for k in cnt}
        print(f'  a={a}: ' + ', '.join(f'P({k} kendi başına ≥7%)={cnt[k]/N:.2f} (σ≈{sds[k]:.1f}p)' for k in cnt))
    res, nat = mc()
    print(f'\nMC (n={len(res)}; ulusal + bölgesel + bölge gürültüsü + YEP/CHP profil belirsizliği η~N(0,0.3))')
    for k in T0:
        v = sorted(r[k] for r in res)
        if v[-1] == 0: continue
        print(f'  {k:8} medyan {v[len(v)//2]:4d}  %5–95: {v[int(.05*len(v))]:4d}–{v[int(.95*len(v))-1]:4d}  P(>0 sandalye)={sum(x>0 for x in v)/len(v):.2f}')
    cum = [r['AKP'] + r['MHP'] for r in res]
    for th in (301, 360, 400):
        print(f'  P(Cumhur AKP+MHP ≥ {th}) = {sum(c >= th for c in cum)/len(cum):.3f}')
    opp = [r['YEP'] + r['CHP'] + r['İYİ'] + r['DEM'] for r in res]
    print(f'  P(YEP+CHP+İYİ+DEM ≥ 301) = {sum(c >= 301 for c in opp)/len(opp):.3f}')
