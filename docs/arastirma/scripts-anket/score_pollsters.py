"""Score pollsters vs. 2023 and 2018 domestic results; empirical-Bayes shrinkage.
Usage: python3 -I score_pollsters.py <data_dir>
Writes: pollster_scores_<year>_polls.csv, pollster_ratings.csv"""
import csv, datetime as dt, math, os, statistics as st, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pollsters import key

ELECTIONS = {
    # domestic (yurt içi) valid-vote shares, tr.wikipedia election articles citing YSK
    2023: {'date': dt.date(2023, 5, 14), 'file': 'polls_2023.csv',
           'actual': {'AKP': 35.32, 'CHP': 25.41, 'MHP': 10.04, 'IYI': 9.90, 'YSP': 8.79,
                      'YRP': 2.86, 'ZP': 2.28, 'TIP': 1.72},
           'core': ['AKP', 'CHP', 'MHP', 'IYI', 'YSP'], 'weight': 1.0},
    2018: {'date': dt.date(2018, 6, 24), 'file': 'polls_2018.csv',
           'actual': {'AKP': 42.28, 'CHP': 22.80, 'MHP': 11.20, 'HDP': 11.53, 'IYI': 10.14, 'SP': 1.36},
           'core': ['AKP', 'CHP', 'MHP', 'HDP', 'IYI'], 'weight': 0.5},
}
WINDOW = 21
M_EFF_CAP = 3          # same-firm polls within 3 weeks are highly correlated
UNRATED_PM = 0.30      # default plus-minus for firms with no track record (pp, worse than avg)


def f(x):
    return float(x) if x not in ('', None) else None


def ols(xs, ys):
    mx, my = st.mean(xs), st.mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else 0.0
    return my - b * mx, b


def score_election(ddir, year, E):
    rows = list(csv.DictReader(open(os.path.join(ddir, E['file']), encoding='utf-8')))
    eday = E['date']
    polls = []
    for r in rows:
        k = key(r['pollster'])
        if k in ('UNKNOWN', 'POLLSTER', 'CHP_INTERNAL', ''):
            continue
        end = dt.date.fromisoformat(r['fieldwork_end'])
        if r['date_precision'] == 'month' and end >= eday:
            end = eday - dt.timedelta(days=1)
        days = (eday - end).days
        if not (1 <= days <= WINDOW):
            continue
        vals = {p: f(r.get(p)) for p in E['core']}
        if any(v is None for v in vals.values()):
            continue
        bias = {p: vals[p] - E['actual'][p] for p in E['core']}
        mae = st.mean(abs(b) for b in bias.values())
        lead = (vals['AKP'] - vals['CHP']) - (E['actual']['AKP'] - E['actual']['CHP'])
        polls.append({'year': year, 'firm': k, 'label': r['pollster'].split(' / ')[0], 'end': end, 'days': days,
                      'n': r['sample_size'], 'mae': mae, 'lead_err': lead, **{'b_' + p: bias[p] for p in E['core']}})
    a, b = ols([p['days'] for p in polls], [p['mae'] for p in polls])
    for p in polls:
        p['expected'] = a + b * p['days']
        p['pm'] = p['mae'] - p['expected']
    return polls, (a, b)


def main(ddir):
    allpolls, firmstats = [], {}
    summary = {}
    for year, E in ELECTIONS.items():
        polls, (a, b) = score_election(ddir, year, E)
        allpolls += polls
        by = {}
        for p in polls:
            by.setdefault(p['firm'], []).append(p)
        # pooled within-firm variance of pm
        resid = []
        for fpolls in by.values():
            if len(fpolls) >= 2:
                m = st.mean(q['pm'] for q in fpolls)
                resid += [(q['pm'] - m) ** 2 for q in fpolls]
                dof = len(resid)
        within = sum(resid) / max(1, len(resid) - sum(1 for v in by.values() if len(v) >= 2)) if resid else 1.0
        within = max(within, 0.25)
        fpm = {fk: st.mean(q['pm'] for q in v) for fk, v in by.items()}
        noise = {fk: within / min(len(v), M_EFF_CAP) for fk, v in by.items()}
        tau2 = max(0.05, st.pvariance(list(fpm.values())) - st.mean(noise.values()))
        final = {fk: max(v, key=lambda q: q['end']) for fk, v in by.items()}
        summary[year] = {'n_polls': len(polls), 'n_firms': len(by), 'mean_mae': st.mean(p['mae'] for p in polls),
                         'mean_mae_final': st.mean(q['mae'] for q in final.values()),
                         'median_mae_final': st.median(q['mae'] for q in final.values()),
                         'mean_lead_err_final': st.mean(q['lead_err'] for q in final.values()),
                         'bias_final': {p: st.mean(q['b_' + p] for q in final.values()) for p in E['core']},
                         'ols': (a, b), 'within_var': within, 'tau2': tau2}
        for fk, v in by.items():
            fs = firmstats.setdefault(fk, {'label': final[fk]['label']})
            fs[year] = {'m': len(v), 'pm': fpm[fk], 'noise': noise[fk], 'tau2': tau2,
                        'final': final[fk], 'mean_mae': st.mean(q['mae'] for q in v)}
    # write poll-level
    with open(os.path.join(ddir, 'pollster_scores_polls.csv'), 'w', newline='', encoding='utf-8') as fh:
        cols = ['year', 'firm', 'label', 'end', 'days', 'n', 'mae', 'expected', 'pm', 'lead_err',
                'b_AKP', 'b_CHP', 'b_MHP', 'b_IYI', 'b_YSP', 'b_HDP']
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for p in sorted(allpolls, key=lambda q: (q['year'], q['firm'], q['end'])):
            w.writerow({c: (round(p[c], 2) if isinstance(p.get(c), float) else p.get(c, '')) for c in cols})
    # empirical Bayes combination across elections
    tau2 = summary[2023]['tau2']  # 2018 has only 8 firms -> unstable
    mae_bar = summary[2023]['mean_mae']
    ratings = []
    for fk, fs in firmstats.items():
        prec, num = 1 / tau2, 0.0
        for year, E in ELECTIONS.items():
            if year in fs:
                v = fs[year]['noise'] + 0.15  # +election-to-election inconsistency
                v /= E['weight']
                prec += 1 / v
                num += fs[year]['pm'] / v
        post = num / prec
        sd = math.sqrt(1 / prec)
        exp_mae = mae_bar + post
        wr = min(1.6, max(0.3, (mae_bar / exp_mae) ** 2))
        f23 = fs.get(2023, {}).get('final')
        f18 = fs.get(2018, {}).get('final')
        ratings.append({
            'firm': fk, 'label': fs['label'],
            'n2023': fs.get(2023, {}).get('m', 0), 'n2018': fs.get(2018, {}).get('m', 0),
            'final2023_end': f23['end'] if f23 else '', 'mae2023_final': round(f23['mae'], 2) if f23 else '',
            'lead_err2023_final': round(f23['lead_err'], 1) if f23 else '',
            'b2023_AKP': round(f23['b_AKP'], 1) if f23 else '', 'b2023_CHP': round(f23['b_CHP'], 1) if f23 else '',
            'b2023_MHP': round(f23['b_MHP'], 1) if f23 else '', 'b2023_IYI': round(f23['b_IYI'], 1) if f23 else '',
            'b2023_YSP': round(f23['b_YSP'], 1) if f23 else '',
            'pm2023_raw': round(fs[2023]['pm'], 2) if 2023 in fs else '',
            'rel_AKP_2023': round(f23['b_AKP'] - summary[2023]['bias_final']['AKP'], 1) if f23 else '',
            'rel_MHP_2023': round(f23['b_MHP'] - summary[2023]['bias_final']['MHP'], 1) if f23 else '',
            'mae_vs_consensus_2023': round(st.mean(abs(f23['b_' + p] - summary[2023]['bias_final'][p]) for p in ELECTIONS[2023]['core']), 2) if f23 else '',
            'mae2018_final': round(f18['mae'], 2) if f18 else '',
            'pm2018_raw': round(fs[2018]['pm'], 2) if 2018 in fs else '',
            'pm_shrunk': round(post, 2), 'pm_sd': round(sd, 2), 'exp_mae': round(exp_mae, 2),
            'rating_weight': round(wr, 2),
        })
    ratings.sort(key=lambda r: r['pm_shrunk'])
    for i, r in enumerate(ratings, 1):
        r['rank'] = i
    cols = ['rank', 'firm', 'label', 'n2023', 'final2023_end', 'mae2023_final', 'lead_err2023_final', 'b2023_AKP',
            'b2023_CHP', 'b2023_MHP', 'b2023_IYI', 'b2023_YSP', 'pm2023_raw', 'rel_AKP_2023', 'rel_MHP_2023',
            'mae_vs_consensus_2023', 'n2018', 'mae2018_final',
            'pm2018_raw', 'pm_shrunk', 'pm_sd', 'exp_mae', 'rating_weight']
    with open(os.path.join(ddir, 'pollster_ratings.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in ratings:
            w.writerow(r)
    # default for unrated
    exp_mae = mae_bar + UNRATED_PM
    print('UNRATED default: pm', UNRATED_PM, 'exp_mae', round(exp_mae, 2), 'weight',
          round((mae_bar / exp_mae) ** 2, 2))
    for y, s in summary.items():
        print(y, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items() if k != 'bias_final'},
              {p: round(b, 2) for p, b in s['bias_final'].items()})
    print('tau2 pooled', round(tau2, 3), 'mae_bar', round(mae_bar, 3))
    for r in ratings:
        print(r['rank'], r['firm'], r['n2023'], r['mae2023_final'], r['lead_err2023_final'], r['pm2023_raw'],
              r['n2018'], r['mae2018_final'], r['pm2018_raw'], '->', r['pm_shrunk'], '±', r['pm_sd'], 'w=',
              r['rating_weight'])


if __name__ == '__main__':
    main(sys.argv[1])
