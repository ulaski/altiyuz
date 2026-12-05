"""Extract poll rows from raw Wikipedia wikitext tables into polls_raw.csv.

Usage: python3 -I extract_polls.py <rawdir> <outcsv>
"""
import csv
import re
import sys
from datetime import date

RAW = sys.argv[1]
OUT = sys.argv[2]

MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}

# election: (file, first table line (1-based), last line, election date, year, party columns after sample)
ELECTIONS = {
    "2015-06": ("Opinion_polling_for_the_June_2015_Turkish_general_election.wiki", 18, 155,
                date(2015, 6, 7), 2015, ["AKP", "CHP", "MHP", "HDP", "ANAPAR", "Others"]),
    "2015-11": ("Opinion_polling_for_the_November_2015_Turkish_general_election.wiki", 45, 205,
                date(2015, 11, 1), 2015, ["AKP", "CHP", "MHP", "HDP", "Others"]),
    "2018-06": ("2018.wiki", 607, 1030,
                date(2018, 6, 24), 2018, ["AKP", "CHP", "MHP", "HDP", "IYI", "SP", "Others"]),
    "2023-05": ("Opinion_polling_for_the_2023_Turkish_parliamentary_election.wiki", 22, 1136,
                date(2023, 5, 14), 2023,
                ["AKP", "MHP", "BBP", "YRP", "PEOPLE_TOTAL", "CHP", "IYI", "NATION_TOTAL",
                 "YSP", "TIP", "LFA_TOTAL", "ZP", "MP", "Others"]),
}


def strip_refs(s):
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    return s


def split_top(s, sep):
    """Split s on sep, ignoring occurrences inside [[ ]] / {{ }} / [ ]."""
    out, depth, cur, i = [], 0, "", 0
    while i < len(s):
        two = s[i:i + 2]
        if two in ("[[", "{{"):
            depth += 1; cur += two; i += 2; continue
        if two in ("]]", "}}"):
            depth = max(0, depth - 1); cur += two; i += 2; continue
        if s.startswith(sep, i) and depth == 0:
            out.append(cur); cur = ""; i += len(sep); continue
        cur += s[i]; i += 1
    out.append(cur)
    return out


def cell_content(c):
    parts = split_top(c, "|")
    if len(parts) > 1 and re.search(r"(style|colspan|rowspan|data-sort-value|class|width)\s*=", parts[0]):
        attr, val = parts[0], "|".join(parts[1:])
    else:
        attr, val = "", c
    return attr, val.strip()


def clean_text(v):
    v = re.sub(r"\{\{efn[^{}]*\}\}", "", v)
    v = re.sub(r"\{\{fontcolor\|[^|]*\|([^{}]*)\}\}", r"\1", v)
    v = re.sub(r"\{\{(?:nowrap|center|small)\|([^{}]*)\}\}", r"\1", v)
    v = re.sub(r"\{\{[^{}]*\}\}", "", v)
    v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v)
    v = re.sub(r"\[https?://\S+\s+([^\]]*)\]", r"\1", v)
    v = re.sub(r"\[https?://\S+\]", "", v)
    v = v.replace("'''", "").replace("''", "").replace("&nbsp;", " ")
    v = re.sub(r"<br\s*/?>", " ", v)
    v = re.sub(r"<[^>]+>", "", v)
    return v.strip()


def parse_rows(lines):
    text = strip_refs("\n".join(lines))
    rows, cur = [], None
    for line in text.split("\n"):
        if line.startswith("|-"):
            if cur is not None:
                rows.append(cur)
            cur = {"rowattr": line, "cells": []}
            continue
        if cur is None or line.startswith("|}") or line.startswith("{|"):
            continue
        if line.startswith("|") or line.startswith("!"):
            body = line[1:]
            sep = "||" if line.startswith("|") else "!!"
            for c in split_top(body, sep):
                for c2 in (split_top(c, "!!") if sep == "||" else [c]):
                    attr, val = cell_content(c2)
                    cur["cells"].append((attr, val))
        elif cur["cells"]:
            # continuation line of previous cell
            a, v = cur["cells"][-1]
            cur["cells"][-1] = (a, v + " " + line)
    if cur is not None:
        rows.append(cur)
    return rows


def end_date(dstr, year):
    d = dstr.replace("–", "-").replace("—", "-")
    found = re.findall(r"(\d{1,2})\s*([A-Za-z]{3})[a-z]*", d)
    if not found:
        return None
    day, mon = found[-1]
    m = MONTHS.get(mon.lower())
    if not m:
        return None
    return date(year, m, int(day))


def to_num(v):
    v = clean_text(v)
    m = re.match(r"^\s*(\d+(?:\.\d+)?)\s*$", v)
    return float(m.group(1)) if m else None


def main():
    out = []
    for el, (fn, l0, l1, edate, year, cols) in ELECTIONS.items():
        lines = open(f"{RAW}/{fn}", encoding="utf-8").read().split("\n")[l0 - 1:l1]
        for r in parse_rows(lines):
            cells = r["cells"]
            if len(cells) < 3 + len(cols):
                continue
            if any("colspan" in a for a, _ in cells[:3]):
                continue
            # expand colspan cells; merged values (covering >1 party) are dropped
            exp = []
            for a, v in cells:
                m = re.search(r"colspan\s*=\s*\"?(\d+)", a)
                n = int(m.group(1)) if m else 1
                exp.extend([(a, v if n == 1 else "MERGED")] * n)
            cells = exp
            dstr = clean_text(cells[0][1])
            pollster = clean_text(cells[1][1])
            if "election" in pollster.lower() or "election" in dstr.lower():
                continue
            fe = end_date(dstr, year)
            if fe is None or fe > edate:
                continue
            sample = clean_text(cells[2][1])
            after_ban = "FFEEEE" in r["rowattr"] or "FFEEEE" in cells[0][0]
            for party, (a, v) in zip(cols, cells[3:3 + len(cols)]):
                share = to_num(v)
                if share is None:
                    continue
                out.append(dict(election=el, pollster=pollster or "(unattributed)",
                                fieldwork_end=fe.isoformat(), party=party, share=share,
                                sample=sample, date_str=dstr, published_after_ban=int(after_ban)))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["election", "pollster", "fieldwork_end", "party", "share",
                                          "sample", "date_str", "published_after_ban"])
        w.writeheader()
        w.writerows(out)
    print(f"wrote {len(out)} rows")


main()
