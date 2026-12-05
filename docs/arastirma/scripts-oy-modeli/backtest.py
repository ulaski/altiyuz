#!/usr/bin/env python3
"""2018 -> 2023 swing-method backtest for TBMM seat simulator planning.

Usage:  python3 -I backtest.py /path/to/liberbey.csv  > backtest_output.txt

Pure standard library (no numpy).  Data file is treated as untrusted input:
values are parsed with float() only, nothing is evaluated.
"""
import csv, sys, math, unicodedata, statistics, random

# ---------------------------------------------------------------- helpers
def norm(s):
    s = s.strip().replace('i', 'İ').replace('ı', 'I').upper()
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return s.replace('İ', 'I').replace(' ', '').replace('-', '')

def fnum(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None

def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))

def expit(x):
    if x > 35: return 1.0
    if x < -35: return 0.0
    return 1 / (1 + math.exp(-x))

# ---------------------------------------------------------------- geography
SEATS = {'adana':15,'adiyaman':5,'afyonkarahisar':6,'agri':4,'aksaray':4,'amasya':3,
 'ankara1':13,'ankara2':11,'ankara3':12,'antalya':17,'ardahan':2,'artvin':2,'aydin':8,
 'balikesir':9,'bartin':2,'batman':5,'bayburt':1,'bilecik':2,'bingol':3,'bitlis':3,'bolu':3,
 'burdur':3,'bursa1':10,'bursa2':10,'canakkale':4,'cankiri':2,'corum':4,'denizli':7,
 'diyarbakir':12,'duzce':3,'edirne':4,'elazig':5,'erzincan':2,'erzurum':6,'eskisehir':6,
 'gaziantep':14,'giresun':4,'gumushane':2,'hakkari':3,'hatay':11,'igdir':2,'isparta':4,
 'istanbul1':35,'istanbul2':27,'istanbul3':36,'izmir1':14,'izmir2':14,'kahramanmaras':8,
 'kars':3,'kastamonu':3,'karabuk':3,'karaman':3,'kayseri':10,'kilis':2,'kirklareli':3,
 'kirikkale':3,'kirsehir':2,'kocaeli':14,'konya':15,'kutahya':5,'malatya':6,'manisa':10,
 'mardin':6,'mersin':13,'mugla':7,'mus':3,'nevsehir':3,'nigde':3,'ordu':6,'osmaniye':4,
 'rize':3,'sakarya':8,'samsun':9,'siirt':3,'sinop':2,'sivas':5,'sanliurfa':14,'sirnak':4,
 'tekirdag':8,'tokat':5,'trabzon':6,'tunceli':1,'usak':3,'van':8,'yalova':3,'yozgat':4,
 'zonguldak':5}
assert sum(SEATS.values()) == 600 and len(SEATS) == 87

SPLIT = {
 'istanbul': {1: 'Adalar Ataşehir Beykoz Çekmeköy Kadıköy Kartal Maltepe Pendik Sancaktepe Sultanbeyli Şile Tuzla Ümraniye Üsküdar',
              2: 'Bayrampaşa Beşiktaş Beyoğlu Esenler Eyüpsultan Fatih Gaziosmanpaşa Kağıthane Sarıyer Sultangazi Şişli Zeytinburnu',
              3: 'Arnavutköy Avcılar Bağcılar Bahçelievler Bakırköy Başakşehir Beylikdüzü Büyükçekmece Çatalca Esenyurt Güngören Küçükçekmece Silivri'},
 'ankara':   {1: 'Bala Çankaya Elmadağ Evren Gölbaşı Haymana Mamak Polatlı Şereflikoçhisar',
              2: 'Akyurt Altındağ Çamlıdere Çubuk Güdül Kahramankazan Kalecik Keçiören Kızılcahamam Pursaklar',
              3: 'Ayaş Beypazarı Etimesgut Nallıhan Sincan Yenimahalle'},
 'izmir':    {1: 'Balçova Buca Çeşme Gaziemir Güzelbahçe Karabağlar Karaburun Konak Menderes Narlıdere Seferihisar Selçuk Torbalı Urla',
              2: 'Aliağa Bayındır Bayraklı Bergama Beydağ Bornova Çiğli Dikili Foça Karşıyaka Kemalpaşa Kınık Kiraz Menemen Ödemiş Tire'},
 'bursa':    {1: 'Osmangazi Nilüfer Karacabey Mustafakemalpaşa Büyükorhan Orhaneli',
              2: 'Gemlik Gürsu Harmancık İnegöl İznik Keles Kestel Mudanya Orhangazi Yenişehir Yıldırım'},
}
SPLITMAP = {}
for prov, d in SPLIT.items():
    for k, names in d.items():
        for n in names.split():
            SPLITMAP[(prov, norm(n))] = f'{prov}{k}'

NUTS1 = {'TR1 İstanbul':'istanbul','TR2 Batı Marmara':'tekirdag edirne kirklareli balikesir canakkale',
 'TR3 Ege':'izmir aydin denizli mugla manisa afyonkarahisar kutahya usak',
 'TR4 Doğu Marmara':'bursa eskisehir bilecik kocaeli sakarya duzce bolu yalova',
 'TR5 Batı Anadolu':'ankara konya karaman',
 'TR6 Akdeniz':'antalya isparta burdur adana mersin hatay kahramanmaras osmaniye',
 'TR7 Orta Anadolu':'kirikkale aksaray nigde nevsehir kirsehir kayseri sivas yozgat',
 'TR8 Batı Karadeniz':'zonguldak karabuk bartin kastamonu cankiri sinop samsun tokat corum amasya',
 'TR9 Doğu Karadeniz':'trabzon ordu giresun rize artvin gumushane',
 'TRA Kuzeydoğu Anadolu':'erzurum erzincan bayburt agri kars igdir ardahan',
 'TRB Ortadoğu Anadolu':'malatya elazig bingol tunceli van mus bitlis hakkari',
 'TRC Güneydoğu Anadolu':'gaziantep adiyaman kilis sanliurfa diyarbakir mardin batman sirnak siirt'}
REGION = {p: r for r, ps in NUTS1.items() for p in ps.split()}
assert len(REGION) == 81

# ---------------------------------------------------------------- load data
P23 = ['akp','mhp','bbp','yrefah','chp','iyip','ysp','tip','zafer','memleket']
P18 = ['akp_2018','mhp_2018','chp_2018','iyip_2018','sp_2018','hdp_2018','vp_2018','hudapar_2018']

def load(path):
    raw = list(csv.DictReader(open(path, encoding='utf-8')))
    units = {}
    dropped = []
    for r in raw:
        prov = r['sehir'].strip()
        il = norm(r['ilce'])
        if il == 'EYUP':            # 2018 name of Eyüpsultan
            il = 'EYUPSULTAN'
        key = (prov, il)
        u = units.setdefault(key, {'prov': prov, 'ilce': r['ilce'].strip()})
        v23 = fnum(r['gecerli_oy_sayisi_2023']); v18 = fnum(r['gecerli_oy_sayisi_2018'])
        if v23 and fnum(r['akp']) is not None:
            u['v23'] = v23
            u['s23'] = {k: (fnum(r[k]) or 0.0) for k in P23}
        if v18 and fnum(r['akp_2018']) is not None:
            u['v18'] = v18
            u['s18'] = {k: (fnum(r[k]) or 0.0) for k in P18}
    good = {}
    for key, u in units.items():
        if 's23' in u and 's18' in u:
            good[key] = u
        else:
            dropped.append((key, u.get('v23'), u.get('v18')))
    for key, u in good.items():
        prov = u['prov']
        u['dist'] = SPLITMAP.get((prov, key[1])) if prov in SPLIT else prov
        if u['dist'] is None:
            raise SystemExit(f'unmapped ilçe {key}')
    return good, dropped

# ---------------------------------------------------------------- bloc schemes
def blocs_A(u, yr):
    """5 comparable blocs (CHP+İYİ merged)."""
    if yr == 18:
        s = u['s18']
        b = {'AKP': s['akp_2018'], 'MHP': s['mhp_2018'],
             'MİLLET': s['chp_2018'] + s['iyip_2018'] + s['sp_2018'], 'HDP': s['hdp_2018']}
    else:
        s = u['s23']
        b = {'AKP': s['akp'], 'MHP': s['mhp'], 'MİLLET': s['chp'] + s['iyip'], 'HDP': s['ysp'] + s['tip']}
    b['DİĞER'] = max(0.0, 100 - sum(b.values()))
    t = sum(b.values())
    return {k: v / t for k, v in b.items()}

def blocs_B(u, yr):
    """6 blocs: CHP and İYİ separate (SP 2018 -> CHP, as Saadet ran on CHP lists in 2023)."""
    if yr == 18:
        s = u['s18']
        b = {'AKP': s['akp_2018'], 'MHP': s['mhp_2018'], 'CHP': s['chp_2018'] + s['sp_2018'],
             'İYİ': s['iyip_2018'], 'HDP': s['hdp_2018']}
    else:
        s = u['s23']
        b = {'AKP': s['akp'], 'MHP': s['mhp'], 'CHP': s['chp'], 'İYİ': s['iyip'], 'HDP': s['ysp'] + s['tip']}
    b['DİĞER'] = max(0.0, 100 - sum(b.values()))
    t = sum(b.values())
    return {k: v / t for k, v in b.items()}

def aggregate(units, keyf, sharef, yr, wkey):
    """Aggregate unit shares to groups (district/province) using vote weights."""
    out = {}
    for u in units:
        g = keyf(u)
        w = u[wkey]
        sh = sharef(u, yr)
        o = out.setdefault(g, {'w': 0.0, 'v': {}})
        o['w'] += w
        for k, p in sh.items():
            o['v'][k] = o['v'].get(k, 0.0) + p * w
    return {g: {'w': o['w'], 's': {k: v / o['w'] for k, v in o['v'].items()}} for g, o in out.items()}

def national(rows):
    W = sum(r['w'] for r in rows)
    parties = rows[0]['s'].keys()
    return {k: sum(r['w'] * r['s'][k] for r in rows) / W for k in parties}

# ---------------------------------------------------------------- swing methods
# Each method: f(rows, target) -> list of projected share dicts (same order as rows)
# rows: list of {'w': weight(baseline votes), 's': {party: share}}; target: {party: national share}

def m_noswing(rows, T):
    return [dict(r['s']) for r in rows]

def m_flat(rows, T):
    return [dict(T) for r in rows]

def _renorm(d):
    t = sum(d.values())
    return {k: v / t for k, v in d.items()} if t > 0 else d

def m_uns_naive(rows, T):
    B = national(rows)
    out = []
    for r in rows:
        d = {k: max(0.0, r['s'][k] + T[k] - B[k]) for k in T}
        out.append(_renorm(d))
    return out

def m_uns(rows, T, iters=60):
    """Uniform swing with clip at 0 + renormalisation, shifts re-calibrated until national matches."""
    B = national(rows)
    delta = {k: T[k] - B[k] for k in T}
    W = sum(r['w'] for r in rows)
    for _ in range(iters):
        proj = [_renorm({k: max(0.0, r['s'][k] + delta[k]) for k in T}) for r in rows]
        N = {k: sum(r['w'] * p[k] for r, p in zip(rows, proj)) / W for k in T}
        for k in T:
            delta[k] += T[k] - N[k]
    return proj

def m_prop_naive(rows, T):
    B = national(rows)
    return [_renorm({k: r['s'][k] * T[k] / max(B[k], 1e-9) for k in T}) for r in rows]

def m_mlr(rows, T, iters=200):
    """Multiplicative / multinomial log-ratio shift: p'_ik ∝ p_ik·exp(δ_k), δ calibrated (= iterated proportional
    swing / raking). Equivalent to an additive shift on the additive-log-ratio (ALR) scale."""
    W = sum(r['w'] for r in rows)
    f = {k: 1.0 for k in T}
    for _ in range(iters):
        proj = [_renorm({k: r['s'][k] * f[k] for k in T}) for r in rows]
        N = {k: sum(r['w'] * p[k] for r, p in zip(rows, proj)) / W for k in T}
        for k in T:
            if N[k] > 0: f[k] *= T[k] / N[k]
    return proj

def m_logit(rows, T, outer=40):
    """Binary-logit shift per party: logit p'_ik = logit p_ik + δ_k, then renormalise; δ re-calibrated."""
    W = sum(r['w'] for r in rows)
    L = [{k: logit(r['s'][k]) for k in T} for r in rows]
    delta = {}
    for k in T:  # initial δ by bisection on the un-renormalised share
        lo, hi = -15, 15
        for _ in range(60):
            mid = (lo + hi) / 2
            n = sum(r['w'] * expit(l[k] + mid) for r, l in zip(rows, L)) / W
            lo, hi = (mid, hi) if n < T[k] else (lo, mid)
        delta[k] = (lo + hi) / 2
    for _ in range(outer):
        proj = [_renorm({k: expit(l[k] + delta[k]) for k in T}) for l in L]
        N = {k: sum(r['w'] * p[k] for r, p in zip(rows, proj)) / W for k in T}
        for k in T:
            delta[k] += logit(T[k]) - logit(max(N[k], 1e-9))
    return proj

def m_mix(rows, T):
    a = m_uns(rows, T); b = m_mlr(rows, T)
    return [{k: 0.5 * x[k] + 0.5 * y[k] for k in T} for x, y in zip(a, b)]

def _transition(rows_s, W_list, B, T):
    """Electoral Calculus Transition Model on arbitrary 'party' keys.
    Losers keep fraction T/B everywhere; their lost votes are given to gainers in proportion to national gains."""
    gains = {k: max(0.0, T[k] - B[k]) for k in T}
    G = sum(gains.values())
    out = []
    for s in rows_s:
        d = {}
        lost = 0.0
        for k in T:
            if T[k] < B[k]:
                keep = T[k] / B[k] if B[k] > 0 else 0.0
                d[k] = s[k] * keep
                lost += s[k] - d[k]
            else:
                d[k] = s[k]
        for k in T:
            if gains[k] > 0 and G > 0:
                d[k] += lost * gains[k] / G
        out.append(d)
    return out

def m_tm(rows, T):
    B = national(rows)
    return [_renorm(d) for d in _transition([r['s'] for r in rows], None, B, T)]

def m_stm(rows, T, alpha=0.20):
    """Electoral Calculus Strong Transition Model (Baxter 2007), threshold α of strong supporters."""
    W = sum(r['w'] for r in rows)
    ext_rows = []
    for r in rows:
        e = {}
        for k, v in r['s'].items():
            st = max(v - alpha, 0.0)
            e[k + '|S'] = st; e[k + '|W'] = v - st
        ext_rows.append(e)
    VB = {k: sum(r['w'] * e[k] for r, e in zip(rows, ext_rows)) / W for k in ext_rows[0]}
    PT = {}
    for k in T:
        VS = VB[k + '|S']
        PT[k + '|W'] = max(T[k] - VS, 0.0)
        PT[k + '|S'] = min(T[k], VS)
    proj_ext = _transition(ext_rows, None, VB, PT)
    return [_renorm({k: d[k + '|S'] + d[k + '|W'] for k in T}) for d in proj_ext]

def m_tm_aff(rows, T, theta=0.5, iters=200):
    """Transition model with gainer affinity: losers keep T/B of their votes (proportional loss); each unit's
    lost-vote pool L_i is split among gainers ∝ c_k·(p_ik/B_k + ε)^θ, with c_k fitted by IPF so that every
    gainer's national gain is matched exactly. θ=0 reproduces the EC Transition Model."""
    B = national(rows)
    W = sum(r['w'] for r in rows)
    gainers = [k for k in T if T[k] > B[k]]
    out, pools = [], []
    for r in rows:
        d = {}
        L = 0.0
        for k in T:
            if T[k] < B[k]:
                d[k] = r['s'][k] * T[k] / B[k]; L += r['s'][k] - d[k]
            else:
                d[k] = r['s'][k]
        out.append(d); pools.append(L)
    if not gainers:
        return [_renorm(d) for d in out]
    aff = [{k: (r['s'][k] / max(B[k], 1e-9) + 0.05) ** theta for k in gainers} for r in rows]
    c = {k: 1.0 for k in gainers}
    G = {k: (T[k] - B[k]) for k in gainers}
    for _ in range(iters):
        got = {k: 0.0 for k in gainers}
        for r, L, a in zip(rows, pools, aff):
            z = sum(c[k] * a[k] for k in gainers)
            for k in gainers:
                got[k] += r['w'] * L * c[k] * a[k] / z
        for k in gainers:
            c[k] *= (G[k] * W) / got[k] if got[k] > 0 else 1.0
    for d, L, a in zip(out, pools, aff):
        z = sum(c[k] * a[k] for k in gainers)
        for k in gainers:
            d[k] += L * c[k] * a[k] / z
    return [_renorm(d) for d in out]

def default_flows(B, T):
    """National flow matrix F[j][k] (share of total electorate moving j->k), EC Transition-Model rule:
    every loser's loss is split among gainers in proportion to their national gains."""
    gains = {k: T[k] - B[k] for k in T if T[k] > B[k]}
    G = sum(gains.values())
    F = {}
    for j in T:
        if T[j] < B[j] and G > 0:
            F[j] = {k: (B[j] - T[j]) * g / G for k, g in gains.items()}
    return F

def m_flow(rows, T, theta=1.0, kappa=0.02, F=None, affinity=None, iters=30):
    """Generalised transition (flow) model.
    f_ijk = F_jk · p_ij·a_ik / Σ_i' w_i' p_i'j a_i'k · W   (votes moving j->k in unit i, as share of unit i)
    a_ik  = ((p_ik + κ)/(B_k + κ))^θ   (recipient affinity; θ=0 ⇒ EC Transition Model) or a supplied proxy profile.
    p'_ik = p_ik + Σ_j f_ijk − Σ_k f_ikj.  National totals are matched exactly (linear in p) unless the
    feasibility clip (outflow ≤ 98% of p_ij) binds; then flows are re-scaled iteratively."""
    B = national(rows)
    W = sum(r['w'] for r in rows)
    if F is None:
        F = default_flows(B, T)
    ks = list(T)
    if affinity is None:
        affinity = [{k: ((r['s'][k] + kappa) / (B[k] + kappa)) ** theta for k in ks} for r in rows]
    scale = {j: {k: 1.0 for k in F[j]} for j in F}
    for _ in range(iters):
        out = [dict(r['s']) for r in rows]
        moved = {j: {k: 0.0 for k in F[j]} for j in F}
        for j in F:
            for k, Fjk in F[j].items():
                den = sum(r['w'] * r['s'][j] * a[k] for r, a in zip(rows, affinity))
                if den <= 0: continue
                c = Fjk * W * scale[j][k] / den
                for i, (r, a) in enumerate(zip(rows, affinity)):
                    out[i].setdefault(('f', j, k), r['s'][j] * a[k] * c)
        # feasibility: total outflow of j in unit i <= 98% of p_ij
        for i, r in enumerate(rows):
            for j in F:
                tot = sum(out[i][('f', j, k)] for k in F[j] if ('f', j, k) in out[i])
                lim = 0.98 * r['s'][j]
                fac = lim / tot if tot > lim else 1.0
                for k in F[j]:
                    if ('f', j, k) in out[i]:
                        f = out[i].pop(('f', j, k)) * fac
                        out[i][j] -= f; out[i][k] += f
                        moved[j][k] += r['w'] * f
        ok = True
        for j in F:
            for k in F[j]:
                if moved[j][k] > 0 and abs(moved[j][k] / W - F[j][k]) > 1e-6:
                    scale[j][k] *= F[j][k] * W / moved[j][k]; ok = False
        if ok: break
    return [_renorm({k: max(0.0, d[k]) for k in ks}) for d in out]

METHODS = [
    ('Sabit (2018 aynen)', m_noswing),
    ('Düz (her yere ulusal pay)', m_flat),
    ('Tekdüze (UNS, naif)', m_uns_naive),
    ('Tekdüze (UNS, kalibre)', m_uns),
    ('Oransal (naif, tek geçiş)', m_prop_naive),
    ('Oransal-kalibre = ALR/çok terimli log-oran', m_mlr),
    ('İkili logit kayması', m_logit),
    ('Karma ½UNS+½Oransal', m_mix),
    ('Transition Model (EC)', m_tm),
    ('Strong Transition Model α=20%', m_stm),
    ('Akış modeli θ=0 (=TM)', lambda r, T: m_flow(r, T, 0.0)),
    ('Akış modeli θ=0.5', lambda r, T: m_flow(r, T, 0.5)),
    ('Akış modeli θ=1', lambda r, T: m_flow(r, T, 1.0)),
]

# ---------------------------------------------------------------- D'Hondt with alliances
def dhondt(votes, seats):
    """votes: {list: v}. returns {list: seats}. Ties broken by larger total vote."""
    res = {k: 0 for k in votes}
    for _ in range(seats):
        best = max(votes, key=lambda k: (votes[k] / (res[k] + 1), votes[k]))
        res[best] += 1
    return res

ALLOC_MODE = 'party'   # 'party' = law since 2022 (No. 7393): D'Hondt on each party's own votes; alliance only for threshold
                       # 'alliance' = 2018 rule: D'Hondt on alliance totals, then inside alliance
def allocate(dist_shares, alliances, eligible, mode=None):
    """dist_shares: {dist: {party: share}}; alliances: {alliance: [parties]}; eligible: set of parties.
    Returns {dist: {party: seats}}."""
    mode = mode or ALLOC_MODE
    out = {}
    if mode == 'party':
        for d, s in dist_shares.items():
            res = {p: 0 for p in s}
            votes = {p: s[p] for p in s if p in eligible and s[p] > 0}
            for p, k in dhondt(votes, SEATS[d]).items():
                res[p] += k
            out[d] = res
        return out
    for d, s in dist_shares.items():
        n = SEATS[d]
        al_votes = {}
        for a, ps in alliances.items():
            v = sum(s[p] for p in ps if p in eligible)
            if v > 0: al_votes[a] = v
        a_seats = dhondt(al_votes, n)
        res = {p: 0 for p in s}
        for a, k in a_seats.items():
            if k == 0: continue
            inner = {p: s[p] for p in alliances[a] if p in eligible}
            for p, kk in dhondt(inner, k).items():
                res[p] += kk
        out[d] = res
    return out

def eligible_parties(nat, alliances, thr=0.07, never=('DİĞER',)):
    el = set()
    for a, ps in alliances.items():
        tot = sum(nat[p] for p in ps)
        for p in ps:
            if p in never: continue
            if tot >= thr or nat[p] >= thr: el.add(p)
    return el

# ---------------------------------------------------------------- metrics
def errs(proj, act, parties, mask=None):
    out = {}
    allabs = []
    for k in parties:
        e = [100 * (p[k] - a[k]) for i, (p, a) in enumerate(zip(proj, act)) if mask is None or mask[i]]
        out[k] = (sum(abs(x) for x in e) / len(e), math.sqrt(sum(x * x for x in e) / len(e)))
        allabs += e
    out['ORT'] = (sum(abs(x) for x in allabs) / len(allabs), math.sqrt(sum(x * x for x in allabs) / len(allabs)))
    return out

def fmt(x): return f'{x:5.2f}'

# ---------------------------------------------------------------- main
def run_scheme(name, units, bf, alliances, level='district', apply_level='district', mask_fn=None, show_seats=True):
    keyf = (lambda u: u['dist']) if level == 'district' else (lambda u: u['prov'])
    act = aggregate(units, keyf, bf, 23, 'v23')
    groups = sorted(act)
    act_rows = [act[g] for g in groups]
    T = national(act_rows)
    parties = list(T)
    mask = [mask_fn(g, act[g]) for g in groups] if mask_fn else None
    print(f'\n=== Şema {name} | değerlendirme: {level} ({len(groups)}) | swing uygulandığı birim: {apply_level}')
    print('Hedef ulusal (2023, yurt içi bu veri):', {k: round(100 * v, 2) for k, v in T.items()})
    if apply_level == 'district' or apply_level == 'province':
        base = aggregate(units, keyf, bf, 18, 'v18')
        base_rows = [base[g] for g in groups]
        print('Baz ulusal (2018):', {k: round(100 * v, 2) for k, v in national(base_rows).items()})
    results = {}
    hdr = 'Yöntem'.ljust(44) + ''.join(f'{p:>13}' for p in parties) + '      ORT(MAE/RMSE)'
    print(hdr)
    for mname, mf in METHODS:
        if apply_level in ('district', 'province'):
            proj = mf(base_rows, T)
        else:  # ilçe level then aggregate to groups with 2018 weights
            urows = [{'w': u['v18'], 's': bf(u, 18)} for u in units]
            uproj = mf(urows, T)
            acc = {}
            for u, p, r in zip(units, uproj, urows):
                g = keyf(u)
                o = acc.setdefault(g, {'w': 0.0, 'v': {k: 0.0 for k in parties}})
                o['w'] += r['w']
                for k in parties: o['v'][k] += p[k] * r['w']
            proj = [{k: acc[g]['v'][k] / acc[g]['w'] for k in parties} for g in groups]
        e = errs(proj, [r['s'] for r in act_rows], parties, mask)
        results[mname] = (proj, e)
        print(mname.ljust(44) + ''.join(f'  {fmt(e[p][0])}/{fmt(e[p][1])}' for p in parties) + f'   {fmt(e["ORT"][0])}/{fmt(e["ORT"][1])}')
    if show_seats and level == 'district':
        el = eligible_parties(T, alliances)
        truth = allocate({g: act[g]['s'] for g in groups}, alliances, el)
        tnat = {p: sum(truth[g][p] for g in groups) for p in parties}
        print('Sandalye (gerçek 2023 bölge paylarıyla aynı kurallar):', tnat)
        print('Yöntem'.ljust(44) + ' yanlış dağıtılan sandalye (Σ|Δ|/2) | ulusal sandalye farkı')
        for mname, (proj, e) in results.items():
            ps = allocate({g: p for g, p in zip(groups, proj)}, alliances, el)
            mis = sum(abs(ps[g][p] - truth[g][p]) for g in groups for p in parties) / 2
            pn = {p: sum(ps[g][p] for g in groups) for p in parties}
            diff = {p: pn[p] - tnat[p] for p in parties if pn[p] or tnat[p]}
            print(mname.ljust(44) + f' {mis:5.0f}   ' + ' '.join(f'{p}:{d:+d}' for p, d in diff.items()))
            results[mname] = (proj, e, mis, diff)
    return groups, act, results, T

def slope_check(units, bf):
    """Curtice-style check: regress change (pts) on baseline share across districts."""
    act = aggregate(units, lambda u: u['dist'], bf, 23, 'v23')
    base = aggregate(units, lambda u: u['dist'], bf, 18, 'v18')
    g = sorted(act)
    T = national([act[x] for x in g]); B = national([base[x] for x in g])
    print('\n=== Swing biçimi: Δpay = a + b·baz_pay (87 bölge, ağırlıksız OLS)')
    print('  Parti   b(gözlenen)  b(UNS=0)  b(oransal=T/B-1)  | logit ölçeğinde: Δlogit = a + c·(logit baz - ort), c=0 ⇒ logit kayması')
    for k in T:
        x = [base[d]['s'][k] for d in g]; y = [act[d]['s'][k] - base[d]['s'][k] for d in g]
        b = _ols(x, y)
        lx = [logit(v) for v in x]; ly = [logit(act[d]['s'][k]) - logit(base[d]['s'][k]) for d in g]
        c = _ols(lx, ly)
        print(f'  {k:7} {b:+8.3f}   {0:+8.3f}   {T[k]/B[k]-1:+8.3f}            | c={c:+.3f}')

def _ols(x, y):
    mx = sum(x) / len(x); my = sum(y) / len(y)
    sxx = sum((a - mx) ** 2 for a in x); sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / sxx

# ------------------------------------------------ new-party proxy experiment
def newparty_experiment(units):
    print('\n=== Yeni parti / küçük parti coğrafi profil deneyi (87 bölge, 2018 tabanından 2023 gerçek bölge paylarını tahmin)')
    act = {}
    def s23(u, yr): return {k: u['s23'][k] / 100 for k in P23}
    def s18(u, yr): return {k: u['s18'][k] / 100 for k in P18}
    A = aggregate(units, lambda u: u['dist'], s23, 23, 'v23')
    Bs = aggregate(units, lambda u: u['dist'], s18, 18, 'v18')
    g = sorted(A)
    W18 = [Bs[d]['w'] for d in g]; Wt = sum(W18)
    tests = [('yrefah', 'YRP', ['sp_2018', 'akp_2018', 'hudapar_2018']),
             ('zafer', 'Zafer', ['iyip_2018', 'mhp_2018', 'chp_2018']),
             ('memleket', 'Memleket', ['chp_2018', 'iyip_2018']),
             ('bbp', 'BBP', ['mhp_2018', 'akp_2018']),
             ('tip', 'TİP', ['hdp_2018', 'chp_2018'])]
    print('  parti  ulusal  yöntem                                  MAE(puan)  RMSE   MAE/ulusal  korelasyon')
    rows_out = []
    for col, label, proxies in tests:
        a = [A[d]['s'][col] for d in g]
        T = sum(A[d]['w'] * A[d]['s'][col] for d in g) / sum(A[d]['w'] for d in g)
        cands = [('düz (her bölgede ulusal pay)', [T] * len(g))]
        for px in proxies:
            q = [Bs[d]['s'][px] for d in g]
            Q = sum(w * v for w, v in zip(W18, q)) / Wt
            prof = [T * v / Q for v in q]
            cands.append((f'oransal profil ← {px}', prof))
            # logit-shift of proxy profile
            lo, hi = -20, 20
            for _ in range(60):
                mid = (lo + hi) / 2
                n = sum(w * expit(logit(v) + mid) for w, v in zip(W18, q)) / Wt
                lo, hi = (mid, hi) if n < T else (lo, mid)
            cands.append((f'logit profil ← {px}', [expit(logit(v) + (lo + hi) / 2) for v in q]))
            cands.append((f'½düz+½oransal ← {px}', [0.5 * T + 0.5 * v for v in prof]))
            # 'sqrt-shrunk' profile: p ∝ T·(q/Q)^0.5, renormalised to T
            sh = [T * (v / Q) ** 0.5 if v > 0 else 0 for v in q]
            S = sum(w * v for w, v in zip(W18, sh)) / Wt
            cands.append((f'kök-büzülmüş profil (q/Q)^½ ← {px}', [v * T / S for v in sh]))
        for nm, pr in cands:
            e = [100 * (p - y) for p, y in zip(pr, a)]
            mae = sum(abs(x) for x in e) / len(e); rmse = math.sqrt(sum(x * x for x in e) / len(e))
            corr = _corr(pr, a) if len(set(round(v, 9) for v in pr)) > 1 else float('nan')
            print(f'  {label:8} {100*T:5.2f}  {nm:40} {mae:6.2f}  {rmse:6.2f}   {mae/(100*T):6.2f}     {corr:5.2f}')
        print()

def _corr(x, y):
    mx = sum(x) / len(x); my = sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy)

# ------------------------------------------------ residual variance decomposition
def variance_decomp(groups, act, proj, parties, label):
    """Residuals on logit scale: r = logit(actual) - logit(projected); decompose region + district."""
    print(f'\n=== Artık (residual) ayrıştırması — {label}; ölçek: logit ve ALR(ref=AKP) ; NUTS-1 bölgeleri')
    print('  parti    SD_toplam  SD_bölge(NUTS1)  SD_bölge-içi | SD puan')
    for k in parties:
        r = {}; rp = {}
        for g, p in zip(groups, proj):
            r[g] = logit(act[g]['s'][k]) - logit(p[k]); rp[g] = 100 * (act[g]['s'][k] - p[k])
        sb, sw, st = _anova(r, groups)
        print(f'  {k:8} {st:8.3f}   {sb:8.3f}         {sw:8.3f}     | {statistics.pstdev(rp.values()):5.2f}')

def _anova(r, groups):
    prov_of = lambda g: g.rstrip('123') if g[:-1] in SPLIT else g
    reg = {}
    for g in groups:
        reg.setdefault(REGION[prov_of(g)], []).append(r[g])
    allv = [r[g] for g in groups]
    mu = sum(allv) / len(allv)
    st = statistics.pstdev(allv)
    # method-of-moments one-way random effects
    k = len(reg); N = len(allv)
    ssw = sum(sum((x - sum(v) / len(v)) ** 2 for x in v) for v in reg.values())
    ssb = sum(len(v) * (sum(v) / len(v) - mu) ** 2 for v in reg.values())
    msw = ssw / (N - k); msb = ssb / (k - 1)
    n0 = (N - sum(len(v) ** 2 for v in reg.values()) / N) / (k - 1)
    sb2 = max(0.0, (msb - msw) / n0)
    return math.sqrt(sb2), math.sqrt(msw), st

def alr_decomp(groups, act, proj, parties, ref, label):
    print(f'\n=== ALR artıkları (log(p_k/p_{ref})) — {label}')
    print('  parti    SD_toplam  SD_bölge  SD_bölge-içi   korelasyon matrisi aşağıda')
    R = {}
    for k in parties:
        if k == ref: continue
        r = {g: math.log(max(act[g]['s'][k], 1e-4) / act[g]['s'][ref]) - math.log(max(p[k], 1e-4) / p[ref]) for g, p in zip(groups, proj)}
        R[k] = r
        sb, sw, st = _anova(r, groups)
        print(f'  {k:8} {st:8.3f}  {sb:8.3f}  {sw:8.3f}')
    ks = list(R)
    print('  corr: ' + ' '.join(f'{k:>8}' for k in ks))
    for a in ks:
        print(f'  {a:6} ' + ' '.join(f'{_corr([R[a][g] for g in groups],[R[b][g] for g in groups]):8.2f}' for b in ks))

def main():
    units_d, dropped = load(sys.argv[1])
    units = list(units_d.values())
    print('Kullanılan ilçe sayısı:', len(units), '| atılan:', dropped)
    print('Bölge sayısı:', len(set(u['dist'] for u in units)), '| il:', len(set(u['prov'] for u in units)))
    al_A = {'Cumhur': ['AKP', 'MHP'], 'Millet': ['MİLLET'], 'Emek': ['HDP'], 'x': ['DİĞER']}
    al_B = {'Cumhur': ['AKP', 'MHP'], 'Millet': ['CHP', 'İYİ'], 'Emek': ['HDP'], 'x': ['DİĞER']}
    gA, actA, resA, TA = run_scheme('A (5 blok, CHP+İYİ birleşik)', units, blocs_A, al_A)
    run_scheme('A', units, blocs_A, al_A, apply_level='ilce')
    run_scheme('A', units, blocs_A, al_A, level='province', show_seats=False)
    # Scheme B: mask provinces where CHP ran on İYİ lists (CHP < 3% in 2023)
    actB = aggregate(units, lambda u: u['dist'], blocs_B, 23, 'v23')
    chp_on_iyi = sorted(g for g, a in actB.items() if a['s']['CHP'] < 0.03)
    print('\nCHP adaylarının İYİ listesinden girdiği bölgeler (CHP<3%):', chp_on_iyi)
    run_scheme('B (6 blok; CHP/İYİ ayrı; hata metriklerinde bu bölgeler hariç)', units, blocs_B, al_B,
               mask_fn=lambda g, a: a['s']['CHP'] >= 0.03)
    slope_check(units, blocs_A)
    newparty_experiment(units)
    # residuals for MC calibration
    for mname in ['Oransal-kalibre = ALR/çok terimli log-oran', 'İkili logit kayması', 'Tekdüze (UNS, kalibre)', 'Strong Transition Model α=20%']:
        proj = resA[mname][0]
        variance_decomp(gA, actA, proj, list(TA), mname)
    alr_decomp(gA, actA, resA['Oransal-kalibre = ALR/çok terimli log-oran'][0], list(TA), 'AKP', 'ALR yöntemi')
    # regional mean residual (logit) table for ALR method, to show earthquake/region effects
    proj = resA['Oransal-kalibre = ALR/çok terimli log-oran'][0]
    print('\n=== NUTS-1 bölge ortalama logit artığı (ALR yöntemi; + = parti tahminden iyi)')
    parties = list(TA)
    reg = {}
    for g, p in zip(gA, proj):
        pv = g.rstrip('123') if g[:-1] in SPLIT else g
        reg.setdefault(REGION[pv], []).append({k: logit(actA[g]['s'][k]) - logit(p[k]) for k in parties})
    print('  bölge'.ljust(26) + ''.join(f'{k:>9}' for k in parties))
    for rg in sorted(reg):
        v = reg[rg]
        print(f'  {rg:24}' + ''.join(f'{sum(x[k] for x in v)/len(v):+9.2f}' for k in parties))

if __name__ == "__main__" and len(sys.argv) == 2:
    main()

# ------------------------------------------------ extra schemes (appended)
def blocs_C(u, yr):
    """4 established blocs only, renormalised (DİĞER removed) — isolates swing geometry of established parties."""
    b = blocs_A(u, yr)
    b.pop('DİĞER')
    t = sum(b.values())
    return {k: v / t for k, v in b.items()}

def blocs_P(u, yr):
    """Presidential 1st round: Erdoğan vs rest (2018 -> 2023)."""
    if yr == 18:
        s = u['s18p']
    else:
        s = u['s23p']
    return s

def add_pres(units_d, path):
    raw = list(csv.DictReader(open(path, encoding='utf-8')))
    idx = {}
    for r in raw:
        il = norm(r['ilce']); il = 'EYUPSULTAN' if il == 'EYUP' else il
        idx.setdefault((r['sehir'].strip(), il), []).append(r)
    for key, u in units_d.items():
        rs = idx[key]
        for r in rs:
            if fnum(r['rte']) is not None:
                t = sum(fnum(r[k]) or 0 for k in ['rte', 'kk', 'so', 'mi'])
                u['s23p'] = {'RTE': fnum(r['rte']) / t, 'DİĞER': 1 - fnum(r['rte']) / t}
            if fnum(r['rte_2018']) is not None:
                t = sum(fnum(r[k]) or 0 for k in ['rte_2018', 'mi_2018', 'ma_2018', 'sd_2018', 'tk_2018', 'dp_2018'])
                u['s18p'] = {'RTE': fnum(r['rte_2018']) / t, 'DİĞER': 1 - fnum(r['rte_2018']) / t}

def main2():
    units_d, _ = load(sys.argv[1])
    units = list(units_d.values())
    al_C = {'Cumhur': ['AKP', 'MHP'], 'Millet': ['MİLLET'], 'Emek': ['HDP']}
    gC, actC, resC, TC = run_scheme('C (yalnız 4 yerleşik blok, DİĞER çıkarılıp yeniden normalize)', units, blocs_C, al_C)
    slope_check(units, blocs_C)
    variance_decomp(gC, actC, resC['Transition Model (EC)'][0], list(TC), 'Şema C, Transition Model')
    variance_decomp(gC, actC, resC['Oransal-kalibre = ALR/çok terimli log-oran'][0], list(TC), 'Şema C, ALR')
    alr_decomp(gC, actC, resC['Oransal-kalibre = ALR/çok terimli log-oran'][0], list(TC), 'AKP', 'Şema C, ALR yöntemi')
    add_pres(units_d, sys.argv[1])
    units = [u for u in units_d.values() if 's23p' in u and 's18p' in u]
    run_scheme('P (Cumhurbaşkanlığı 1. tur: Erdoğan / diğer, 2018→2023)', units, blocs_P, {}, show_seats=False)

if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] == 'extra':
    main2()
