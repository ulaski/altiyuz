"""Poll aggregation demo: rating x sample x recency x duplicate weights, house effects,
(A) exponentially weighted average and (B) local-level Kalman filter + RTS smoother.
Usage: python3 -I aggregate.py <polls_merged.csv> <pollster_ratings.csv> <out_dir> [today] [break_date]"""
import csv, datetime as dt, json, math, os, statistics as st, sys

PARTIES = ['AKP', 'YEP', 'CHP', 'DEM', 'MHP', 'IYI', 'ZP', 'ANAHTAR', 'YRP', 'TIP']
P = dict(
    half_life_days=21,       # method A recency half-life
    window_days=120,         # method A look-back (also capped by structural break)
    n_ref=1500, n_cap=5000, n_missing=1200,
    deff=1.5,                # design effect for sampling variance
    unrated_weight=0.79,     # = (MAE_bar/(MAE_bar+0.30))^2
    internal_weight=0.5,     # party-commissioned / aggregator in-house polls
    month_precision_penalty=0.8,
    house_prior_sd=lambda m: 0.5 + 0.12 * m,   # pp, prior SD of a firm's house effect for party at level m
    sigma_day=lambda m: 0.10 * math.sqrt(max(m, 1.0) / 25.0),  # random-walk SD per day (pp)
    p0_sd=5.0,               # state SD at the structural break
    dup_window=30,
    iterations=4,
)
INTERNAL = {'CHP_INTERNAL', 'SIYASETMARKT'}
NOHOUSE = 'nohouse' in sys.argv
HL = [a for a in sys.argv if a.startswith('hl=')]
if HL:
    P['half_life_days'] = float(HL[0][3:])


def fnum(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load(polls_csv, ratings_csv, today, brk):
    ratings = {r['firm']: float(r['rating_weight']) for r in csv.DictReader(open(ratings_csv, encoding='utf-8'))}
    polls = []
    for r in csv.DictReader(open(polls_csv, encoding='utf-8')):
        end = dt.date.fromisoformat(r['fieldwork_end'])
        prec = r['date_precision']
        if prec == 'day' and r['fieldwork_start']:
            s = dt.date.fromisoformat(r['fieldwork_start'])
            t = s + (end - s) / 2
        elif prec == 'month':
            t = end.replace(day=15)
        else:  # publication date only
            t = end - dt.timedelta(days=3)
        if t < brk or t > today:
            continue
        if r['firm'] == 'CHP_INTERNAL':
            continue
        vals = {p: fnum(r.get(p)) for p in PARTIES + ['OTHER']}
        tot = sum(v for v in vals.values() if v is not None)
        if tot <= 0:
            continue
        if abs(tot - 100) > 0.5:
            vals = {p: (v * 100 / tot if v is not None else None) for p, v in vals.items()}
        n = fnum(r['sample_size'])
        rw = ratings.get(r['firm'], P['unrated_weight'])
        if r['firm'] in INTERNAL:
            rw = min(rw, P['internal_weight'])
        if prec == 'month':
            rw *= P['month_precision_penalty']
        polls.append({'firm': r['firm'], 't': t, 'n': n, 'rw': rw, 'vals': vals, 'src': r['source'],
                      'rated': r['firm'] in ratings})
    polls.sort(key=lambda q: q['t'])
    # duplicate counts: polls by same firm within dup_window days (incl. itself)
    for q in polls:
        q['k'] = sum(1 for o in polls if o['firm'] == q['firm'] and abs((o['t'] - q['t']).days) <= P['dup_window'])
        neff = min(q['n'] or P['n_missing'], P['n_cap'])
        q['neff'] = neff
        q['sw'] = math.sqrt(neff / P['n_ref'])
    return polls


def kalman_rts(obs, start, end, m_level, ns_var):
    """obs: list of (date, y, R). Returns dict date->(mean,var) smoothed, and filtered last."""
    days = (end - start).days + 1
    q = P['sigma_day'](m_level) ** 2
    by = {}
    for d, y, R in obs:
        by.setdefault((d - start).days, []).append((y, R))
    # init from first two weeks
    first = [y for d, y, R in obs if (d - start).days <= 14] or [y for _, y, _ in obs]
    x, Pv = st.mean(first), P['p0_sd'] ** 2
    xf, Pf, xp, Pp = [], [], [], []
    for i in range(days):
        if i > 0:
            Pv += q
        xp.append(x); Pp.append(Pv)
        for y, R in by.get(i, []):
            Rt = R + ns_var
            K = Pv / (Pv + Rt)
            x += K * (y - x)
            Pv *= (1 - K)
        xf.append(x); Pf.append(Pv)
    xs, Ps = xf[:], Pf[:]
    for i in range(days - 2, -1, -1):
        C = Pf[i] / Pp[i + 1]
        xs[i] = xf[i] + C * (xs[i + 1] - xp[i + 1])
        Ps[i] = Pf[i] + C * C * (Ps[i + 1] - Pp[i + 1])
    return xs, Ps, xf, Pf


def run(polls_csv, ratings_csv, outdir, today, brk):
    polls = load(polls_csv, ratings_csv, today, brk)
    firms = sorted({q['firm'] for q in polls})
    house = {f: {p: 0.0 for p in PARTIES} for f in firms}
    ns_var = {p: 1.0 for p in PARTIES}
    res = {}
    for it in range(P['iterations']):
        trend = {}
        for p in PARTIES:
            obs = []
            vals = [q['vals'][p] for q in polls if q['vals'][p] is not None]
            if len(vals) < 5:
                continue
            m = st.mean(vals)
            for q in polls:
                y = q['vals'][p]
                if y is None:
                    continue
                samp = max(m, 0.5) * (100 - m) / q['neff'] * P['deff']
                R = samp / q['rw'] * math.sqrt(q['k'])
                obs.append((q['t'], y - house[q['firm']][p], R))
            xs, Ps, xf, Pf = kalman_rts(obs, brk, today, m, ns_var[p])
            trend[p] = (xs, Ps, xf, Pf, m)
        # house effects from smoothed trend
        new_house = {f: {} for f in firms}
        for p, (xs, Ps, xf, Pf, m) in trend.items():
            tau2 = P['house_prior_sd'](m) ** 2
            num = {f: 0.0 for f in firms}
            den = {f: 1 / tau2 for f in firms}
            resid_sq, samp_sum, cnt = 0.0, 0.0, 0
            for q in polls:
                y = q['vals'][p]
                if y is None:
                    continue
                mu = xs[(q['t'] - brk).days]
                samp = max(m, 0.5) * (100 - m) / q['neff'] * P['deff']
                R = samp + ns_var[p]
                num[q['firm']] += (y - mu) / R
                den[q['firm']] += 1 / R
                e = y - mu - house[q['firm']][p]
                resid_sq += e * e; samp_sum += samp; cnt += 1
            h = {f: num[f] / den[f] for f in firms}
            # centre: rating-weighted mean over firms (weight = rating * min(polls,3))
            wts = {f: max(q['rw'] for q in polls if q['firm'] == f) *
                   min(3, sum(1 for q in polls if q['firm'] == f and q['vals'][p] is not None)) for f in firms}
            c = sum(h[f] * wts[f] for f in firms) / sum(wts.values())
            for f in firms:
                new_house[f][p] = h[f] - c
            if cnt > 5:
                ns_var[p] = max(0.25, resid_sq / cnt - samp_sum / cnt)  # floor 0.5pp
        if not NOHOUSE:
            house = {f: {p: new_house[f].get(p, 0.0) for p in PARTIES} for f in firms}
        res = trend
    # ---- outputs
    T = (today - brk).days
    out = {'as_of': today.isoformat(), 'structural_break': brk.isoformat(), 'n_polls': len(polls),
           'n_firms': len(firms), 'params': {k: v for k, v in P.items() if not callable(v)}, 'parties': {}}
    # Method A
    for p, (xs, Ps, xf, Pf, m) in res.items():
        num = den = den2 = 0.0
        ys = []
        for q in polls:
            y = q['vals'][p]
            age = (today - q['t']).days
            if y is None or age > P['window_days']:
                continue
            w = q['rw'] * q['sw'] * 0.5 ** (age / P['half_life_days']) / math.sqrt(q['k'])
            ya = y - house[q['firm']][p]
            num += w * ya; den += w; den2 += w * w; ys.append((w, ya))
        muA = num / den
        neff = den * den / den2
        varw = sum(w * (y - muA) ** 2 for w, y in ys) / den
        seA = math.sqrt(varw / neff)
        rv = [q['vals'][p] for q in polls if q['vals'][p] is not None and (today - q['t']).days <= 45]
        rawmean = st.mean(rv) if rv else float('nan')
        hv = [house[f][p] for f in firms if any(q['firm'] == f and q['vals'][p] is not None for q in polls)]
        anchor_sd = (st.pstdev(hv) / math.sqrt(len(hv))) if len(hv) > 1 and not NOHOUSE else 0.0
        out['parties'][p] = {
            'kalman_mean': round(xf[T], 2), 'kalman_sd': round(math.sqrt(Pf[T]), 2),
            'house_anchor_sd': round(anchor_sd, 2),
            'nowcast_sd': round(math.sqrt(Pf[T] + anchor_sd ** 2), 2),
            'weighted_avg_mean': round(muA, 2), 'weighted_avg_se': round(seA, 2), 'n_eff': round(neff, 1),
            'raw_mean_last45d': round(rawmean, 2), 'nonsampling_sd': round(math.sqrt(ns_var[p]), 2),
            'trend_30d_ago': round(xs[T - 30], 2) if T >= 30 else None,
        }
    # OTHER as residual
    s = sum(v['kalman_mean'] for v in out['parties'].values())
    out['OTHER_residual'] = round(100 - s, 2)
    out['house_effects'] = {f: {p: round(v, 2) for p, v in hp.items()} for f, hp in house.items()}
    out['poll_counts'] = {f: sum(1 for q in polls if q['firm'] == f) for f in firms}
    out['rating_weight_used'] = {f: round(max(q['rw'] for q in polls if q['firm'] == f), 2) for f in firms}
    # daily smoothed series for charting
    out['series'] = {p: [[(brk + dt.timedelta(days=i)).isoformat(), round(res[p][0][i], 2),
                          round(math.sqrt(res[p][1][i]), 2)] for i in range(0, T + 1, 7)] for p in res}
    os.makedirs(outdir, exist_ok=True)
    tag = ('_nohouse' if NOHOUSE else '') + (f"_hl{int(P['half_life_days'])}" if HL else '')
    fn = os.path.join(outdir, f'aggregate_{today.isoformat()}{tag}.json')
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('polls used', len(polls), 'firms', len(firms), '->', fn)
    print(f"{'party':8s} {'KF mean':>8s} {'KF sd':>6s} {'anch':>5s} {'NOWsd':>5s} {'WA mean':>8s} {'WA se':>6s} {'raw45':>6s} {'ns_sd':>6s} {'30d ago':>7s}")
    for p, v in out['parties'].items():
        print(f"{p:8s} {v['kalman_mean']:8.2f} {v['kalman_sd']:6.2f} {v['house_anchor_sd']:5.2f} {v['nowcast_sd']:5.2f} {v['weighted_avg_mean']:8.2f} {v['weighted_avg_se']:6.2f} "
              f"{v['raw_mean_last45d']:6.2f} {v['nonsampling_sd']:6.2f} {v['trend_30d_ago']!s:>7s}")
    print('OTHER residual', out['OTHER_residual'])
    print('house effects (AKP, YEP, CHP, MHP, DEM, IYI) by firm [n polls, rating w]:')
    for f in sorted(firms, key=lambda f: -out['poll_counts'][f]):
        h = out['house_effects'][f]
        print(f"  {f:16s} n={out['poll_counts'][f]:2d} w={out['rating_weight_used'][f]:.2f}  " +
              ' '.join(f"{p}:{h[p]:+5.1f}" for p in ['AKP', 'YEP', 'CHP', 'MHP', 'DEM', 'IYI']))


if __name__ == '__main__':
    a = sys.argv
    today = dt.date.fromisoformat(a[4]) if len(a) > 4 else dt.date.today()
    brk = dt.date.fromisoformat(a[5]) if len(a) > 5 else dt.date(2026, 7, 25)
    run(a[1], a[2], a[3], today, brk)
