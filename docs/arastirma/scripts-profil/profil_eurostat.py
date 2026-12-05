"""Eurostat NUTS-3 (= il) göstergeleri: toplam doğurganlık hızı, nüfus yoğunluğu, 5'li yaş grupları.
Kaynak verisi TÜİK (ADNKS, doğum istatistikleri); Eurostat yeniden kullanım politikası (CC BY 4.0).
Kullanım: python3 -I profil_eurostat.py <indirme_dizini> <nuts3_esleme_csv> <cikti_csv>
nuts3_esleme_csv: il,nuts3 sütunları olan dosya (cikti/calisma_tarim_il.csv kullanılabilir)."""
import csv, json, os, sys, urllib.request, urllib.parse

ind, esleme, cikti = sys.argv[1:4]
os.makedirs(ind, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (research script)"}
API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"

n3 = {}
for r in csv.DictReader(open(esleme, encoding="utf-8")):
    n3[r["nuts3"]] = r["il"]
assert len(n3) == 81, len(n3)

def getir(ds, params):
    q = urllib.parse.urlencode([("format", "JSON"), ("lang", "EN")] + params + [("geo", g) for g in sorted(n3)])
    yol = os.path.join(ind, ds + ".json")
    if not os.path.exists(yol):
        with urllib.request.urlopen(urllib.request.Request(API + ds + "?" + q, headers=UA), timeout=180) as f:
            open(yol, "wb").write(f.read())
    return json.load(open(yol, encoding="utf-8"))

def acik(d):
    """JSON-stat -> {(boyut değerleri...): değer}"""
    ids = d["id"]; boy = d["size"]
    kat = [{v: k for k, v in d["dimension"][i]["category"]["index"].items()} for i in ids]
    out = {}
    for k, v in d["value"].items():
        k = int(k); idx = []
        for s in reversed(boy):
            idx.append(k % s); k //= s
        idx = list(reversed(idx))
        out[tuple(kat[j][idx[j]] for j in range(len(ids)))] = v
    return ids, out

satir = {}  # (il, yil) -> dict
def koy(il, yil, ad, v):
    satir.setdefault((il, yil), {})[ad] = v

ids, v = acik(getir("demo_r_find3", [("indic_de", "TOTFERRT"), ("unit", "NR")]))
for k, x in v.items():
    d = dict(zip(ids, k)); koy(n3[d["geo"]], d["time"], "tdh", x)
ids, v = acik(getir("demo_r_d3dens", []))
for k, x in v.items():
    d = dict(zip(ids, k)); koy(n3[d["geo"]], d["time"], "yogunluk_km2", x)
ids, v = acik(getir("demo_r_pjangrp3", [("sex", "T"), ("unit", "NR")]))
for k, x in v.items():
    d = dict(zip(ids, k)); koy(n3[d["geo"]], d["time"], "es_yas_" + d["age"], x)

alanlar = sorted({a for r in satir.values() for a in r})
with open(cikti, "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["il", "yil"] + alanlar)
    for (il, yil) in sorted(satir):
        if int(yil) < 2014: continue
        w.writerow([il, yil] + [satir[(il, yil)].get(a, "") for a in alanlar])
print("yazıldı", cikti, len(satir))
