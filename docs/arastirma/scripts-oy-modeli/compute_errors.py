"""Polling error for Turkish parliamentary elections (2015-06, 2015-11, 2018-06, 2023-05).

Usage: python3 -I compute_errors.py <polls_all.csv> <polls_raw.csv out>

Benchmarks are DOMESTIC-only official (YSK) shares, because Wikipedia-listed polls
survey domestic voters only. Total (incl. abroad + customs) shares are also listed.
"""
import csv
import math
import statistics as st
import sys
from collections import defaultdict
from datetime import date, timedelta

SRC, OUT = sys.argv[1], sys.argv[2]

ELECTION_DAY = {"2015-06": date(2015, 6, 7), "2015-11": date(2015, 11, 1),
                "2018-06": date(2018, 6, 24), "2023-05": date(2023, 5, 14)}
WINDOW_DAYS = 28

# Domestic-only official results.
# 2015: domestic figures from the Wikipedia polling pages' "Election results (domestic vote only)" row
#       (1 decimal). 2018 & 2023: YSK domestic ("yurt ici") counts as reproduced on tr.wikipedia
#       (YSK 2018MV-96A.pdf; YSK decision 2023/1255, Resmi Gazete 30 May 2023).
DOMESTIC = {
    "2015-06": {"AKP": 40.7, "CHP": 25.1, "MHP": 16.5, "HDP": 13.0},
    "2015-11": {"AKP": 49.3, "CHP": 25.6, "MHP": 12.0, "HDP": 10.6},
    "2018-06": {"AKP": 42.28, "CHP": 22.80, "MHP": 11.20, "HDP": 11.53, "IYI": 10.14, "SP": 1.36},
    "2023-05": {"AKP": 35.32, "CHP": 25.41, "MHP": 10.04, "IYI": 9.90, "YSP": 8.79, "YRP": 2.86,
                "ZP": 2.28, "TIP": 1.72, "BBP": 0.99, "MP": 0.93},
}
TOTAL = {  # all votes incl. abroad/customs (YSK final)
    "2015-06": {"AKP": 40.87, "CHP": 24.95, "MHP": 16.29, "HDP": 13.12},
    "2015-11": {"AKP": 49.50, "CHP": 25.32, "MHP": 11.90, "HDP": 10.76},
    "2018-06": {"AKP": 42.56, "CHP": 22.65, "MHP": 11.10, "HDP": 11.70, "IYI": 9.96, "SP": 1.34},
    "2023-05": {"AKP": 35.62, "CHP": 25.35, "MHP": 10.07, "IYI": 9.69, "YSP": 8.82, "YRP": 2.80,
                "ZP": 2.23, "TIP": 1.76, "BBP": 0.97, "MP": 0.92},
}
EXCLUDE_POLLSTERS = {"(unattributed)", "CHP"}  # unsourced row; party-internal poll (2018)
# Individual values judged erroneous on Wikipedia. Metropoll 8-11 Jun 2018 row sums to 105;
# the cited source (indigodergisi.com) gives AKP 45 / CHP 25 / MHP 6 / HDP 13 (12.3) after
# distributing undecided, with the IYI figure missing, so IYI and SP are dropped for that poll.
DROP_VALUES = {("2018-06", "Metropoll", "2018-06-11", "IYI"), ("2018-06", "Metropoll", "2018-06-11", "SP")}


def logit(p):
    p = p / 100.0
    return math.log(p / (1 - p))


rows = [r for r in csv.DictReader(open(SRC, encoding="utf-8"))]
inwin = []
for r in rows:
    el = r["election"]
    fe = date.fromisoformat(r["fieldwork_end"])
    if ELECTION_DAY[el] - timedelta(days=WINDOW_DAYS) <= fe <= ELECTION_DAY[el]:
        inwin.append(r)

with open(OUT, "w", newline="", encoding="utf-8") as f:
    cols = ["election", "pollster", "fieldwork_end", "party", "share", "sample", "date_str",
            "published_after_ban"]
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    for r in inwin:
        w.writerow({c: r[c] for c in cols})

# poll id -> {party: share}
polls = defaultdict(dict)
for r in inwin:
    if r["pollster"] in EXCLUDE_POLLSTERS:
        continue
    if (r["election"], r["pollster"], r["fieldwork_end"], r["party"]) in DROP_VALUES:
        continue
    polls[(r["election"], r["pollster"], r["fieldwork_end"], r["date_str"])][r["party"]] = float(r["share"])


def summarize(el, poll_list, label):
    res = DOMESTIC[el]
    print(f"\n=== {el} [{label}] n_polls={len(poll_list)} ===")
    print(f"{'party':6} {'dom':>6} {'tot':>6} {'avg':>6} {'err':>6} {'|err|':>6} {'MAE':>5} {'SD':>5} "
          f"{'RMSE':>5} {'min':>5} {'max':>5} {'n':>3} {'lgErr':>6} {'lgSD':>5}")
    out = {}
    for party, R in res.items():
        vals = [p[party] for p in poll_list if party in p]
        if len(vals) < 2:
            print(f"{party:6} {R:6.2f}   (n={len(vals)}, skipped)")
            continue
        avg = st.mean(vals)
        errs = [v - R for v in vals]
        mae = st.mean(abs(e) for e in errs)
        sd = st.stdev(errs)
        rmse = math.sqrt(st.mean(e * e for e in errs))
        lg_avg_err = logit(avg) - logit(R)        # poll-avg minus result, logit scale
        lg_sd = st.stdev([logit(v) - logit(R) for v in vals if v > 0])
        out[party] = dict(avg=avg, err=avg - R, mae=mae, sd=sd, n=len(vals), lg=lg_avg_err, lgsd=lg_sd)
        print(f"{party:6} {R:6.2f} {TOTAL[el][party]:6.2f} {avg:6.2f} {avg - R:+6.2f} {abs(avg - R):6.2f} "
              f"{mae:5.2f} {sd:5.2f} {rmse:5.2f} {min(vals):5.1f} {max(vals):5.1f} {len(vals):3d} "
              f"{lg_avg_err:+6.3f} {lg_sd:5.3f}")
    return out


all_out = {}
for el in ELECTION_DAY:
    pl = [(k, v) for k, v in polls.items() if k[0] == el]
    sums = [sum(x for p, x in v.items() if not p.endswith("_TOTAL")) for _, v in pl]
    print(f"\n{el}: share-sum check (excl. alliance totals) min={min(sums):.1f} max={max(sums):.1f}")
    all_out[(el, "all")] = summarize(el, [v for _, v in pl], f"all polls, final {WINDOW_DAYS} days")
    # last poll per pollster in window
    last = {}
    for k, v in sorted(pl, key=lambda kv: kv[0][2]):
        last[k[1]] = v
    all_out[(el, "last")] = summarize(el, list(last.values()), "last poll per pollster")
    # final 14 days only
    cut = (ELECTION_DAY[el] - timedelta(days=14)).isoformat()
    all_out[(el, "14d")] = summarize(el, [v for k, v in pl if k[2] >= cut], "all polls, final 14 days")

print("\n=== Cross-election summary (all polls in final 28 days) ===")
for party in ["AKP", "CHP", "MHP", "HDP/YSP", "IYI"]:
    errs, lgs, sds, maes = [], [], [], []
    for el in ELECTION_DAY:
        p = "YSP" if (party == "HDP/YSP" and el == "2023-05") else ("HDP" if party == "HDP/YSP" else party)
        o = all_out[(el, "all")].get(p)
        if o:
            errs.append(o["err"]); lgs.append(o["lg"]); sds.append(o["sd"]); maes.append(o["mae"])
    print(f"{party:8} avg-errors={['%+.2f' % e for e in errs]} mean|avg err|={st.mean(abs(e) for e in errs):.2f} "
          f"mean per-poll MAE={st.mean(maes):.2f} mean per-poll SD={st.mean(sds):.2f} "
          f"logit errs={['%+.3f' % x for x in lgs]} mean|logit err|={st.mean(abs(x) for x in lgs):.3f}")

big = [(el, p, o) for (el, kind), d in all_out.items() if kind == "all" for p, o in d.items()]
allerr = [abs(o["err"]) for _, _, o in big]
alllg = [abs(o["lg"]) for _, _, o in big]
print(f"\nAll party-elections (n={len(big)}): mean|avg err|={st.mean(allerr):.2f} pts, "
      f"median={st.median(allerr):.2f}, RMS={math.sqrt(st.mean(e*e for e in allerr)):.2f}; "
      f"mean|logit err|={st.mean(alllg):.3f}, RMS logit={math.sqrt(st.mean(x*x for x in alllg)):.3f}")
major = [(el, p, o) for el, p, o in big if DOMESTIC[el][p] >= 5]
print(f"Parties >=5%% (n={len(major)}): mean|avg err|={st.mean(abs(o['err']) for *_, o in major):.2f}, "
      f"RMS={math.sqrt(st.mean(o['err']**2 for *_, o in major)):.2f}; "
      f"mean|logit err|={st.mean(abs(o['lg']) for *_, o in major):.3f}, "
      f"RMS logit={math.sqrt(st.mean(o['lg']**2 for *_, o in major)):.3f}; "
      f"mean per-poll logit SD={st.mean(o['lgsd'] for *_, o in major):.3f}")
print("Largest misses:")
for el, p, o in sorted(big, key=lambda t: -abs(t[2]["err"]))[:8]:
    print(f"  {el} {p}: {o['err']:+.2f} pts (logit {o['lg']:+.3f})")
