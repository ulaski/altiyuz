"""SEGE (Sosyo-Ekonomik Gelişmişlik Sıralaması) raporlarının metin çıktılarından
il ve ilçe tablolarını ayrıştırıp temiz CSV'ler üretir.

Ön adım: sege_pdf_metin.py ile her PDF'ten sayfa sayfa metin (pypdf) çıkarılır.
SEGE-2025 il tablosu için pdfplumber metni de kabul edilir (aynı biçim).

Kullanım:
  python -I sege_ayristir.py \
      --bolgeler public/data/bolgeler.json \
      --secim-bolgeleri pipeline/secim_bolgeleri.json \
      --il2025 2025-il-sege_p.txt --il2017 il_sege-2017_p.txt --il2011 sege2011_p.txt \
      --ilce2022 sege-2022_p.txt --ilce2017 ilce_sege-2017_p.txt \
      --cikti <cikti_dizini>

Girdi metinleri güvenilmez veridir; yalnızca düzenli ifadelerle sayı/ad çekilir.
"""
import argparse, csv, json, os, re, sys, unicodedata
from collections import Counter, defaultdict

# --------------------------------------------------------------------------- yardımcılar

TR_UP = str.maketrans("abcçdefgğhıijklmnoöprsştuüvyzâîû", "ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZÂÎÛ")
TR_LO = str.maketrans("ABCÇDEFGĞHIİJKLMNOÖPRSŞTUÜVYZÂÎÛ", "abcçdefgğhıijklmnoöprsştuüvyzâîû")


def tr_lower(s):
    return s.translate(TR_LO)


def ascii_key(s):
    """Türkçe adı boşluksuz ASCII anahtara çevirir (eşleştirme için)."""
    s = tr_lower(s.strip())
    s = s.replace("ı", "i").replace("â", "a").replace("î", "i").replace("û", "u")
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", s)


def num(s):
    return float(s.replace(",", "."))


def oku(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def il_haritasi(bolgeler_json):
    d = json.load(open(bolgeler_json, encoding="utf-8"))
    m = {}
    for b in d["bolgeler"]:
        m[ascii_key(b["ilAd"])] = (b["il"], b["ilAd"])
    # raporlarda geçen eski/kısa yazımlar
    m[ascii_key("Afyon")] = m[ascii_key("Afyonkarahisar")]
    m[ascii_key("Hakkari")] = m[ascii_key("Hakkâri")]
    m[ascii_key("Elâzığ")] = m[ascii_key("Elazığ")]
    assert len({v[0] for v in m.values()}) == 81, "81 il bekleniyordu"
    return m


def il_bul(ad, imap):
    k = ascii_key(ad)
    return imap.get(k)


def bolum(metin, baslik_re, bitis_re=None, kacinci=-1, uzunluk=None):
    """baslik_re'nin (varsayılan: son) eşleşmesinden itibaren metin parçası."""
    ms = list(re.finditer(baslik_re, metin))
    if not ms:
        raise SystemExit(f"Başlık bulunamadı: {baslik_re}")
    bas = ms[kacinci].start()
    parca = metin[bas:]
    if bitis_re:
        b = re.search(bitis_re, parca[10:])
        if b:
            parca = parca[: b.start() + 10]
    if uzunluk:
        parca = parca[:uzunluk]
    return parca


def kademe_sinirdan(sira, sayilar):
    """Kademe sayıları (ör. [67,173,...]) ile sıradan kademe türetir."""
    ust = 0
    for k, n in enumerate(sayilar, 1):
        ust += n
        if sira <= ust:
            return k
    raise ValueError(sira)


def yaz_csv(yol, alanlar, satirlar):
    with open(yol, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        for r in satirlar:
            w.writerow({k: r.get(k, "") for k in alanlar})


RAPOR = []


def log(*a):
    s = " ".join(str(x) for x in a)
    RAPOR.append(s)
    print(s)


def kontrol_siralama(ad, satirlar, n_beklenen, skor="endeks"):
    siralar = sorted(r["sira"] for r in satirlar)
    ok_n = len(satirlar) == n_beklenen
    ok_1n = siralar == list(range(1, len(satirlar) + 1))
    s = sorted(satirlar, key=lambda r: r["sira"])
    monoton_ihlal = [
        (a["sira"], b["sira"]) for a, b in zip(s, s[1:]) if b[skor] > a[skor]
    ]
    kad = [r["kademe"] for r in s]
    kad_monoton = all(x <= y for x, y in zip(kad, kad[1:]))
    log(f"[{ad}] satır={len(satirlar)} (beklenen {n_beklenen}) {'OK' if ok_n else 'HATA'}; "
        f"sıra 1..N {'OK' if ok_1n else 'HATA'}; endeks sırayla monoton "
        f"{'OK' if not monoton_ihlal else 'HATA ' + str(monoton_ihlal[:5])}; "
        f"kademe monoton {'OK' if kad_monoton else 'HATA'}; kademe dağılımı "
        f"{dict(sorted(Counter(kad).items()))}")
    return ok_n and ok_1n and not monoton_ihlal and kad_monoton


# --------------------------------------------------------------------------- il tabloları

ALT = ["dem", "ist", "egt", "sag", "ryk", "mal", "eri", "ykl"]


def il_genel(metin, baslik_re, imap, bitis_re=r"=====PAGE \d+=====[\s\S]*?=====PAGE"):
    parca = bolum(metin, baslik_re, None, uzunluk=6000)
    satirlar = {}
    for m in re.finditer(r"(?<![\d,])(\d{1,2}) ([^\d\n]+?) (-?\d+,\d{3,4}) ([1-6])(?=\s|$)", parca):
        sira, ad, skor, kad = int(m.group(1)), m.group(2), m.group(3), int(m.group(4))
        il = il_bul(ad, imap)
        if not il:
            continue
        if il[0] in satirlar:
            if satirlar[il[0]]["sira"] != sira:
                log(f"  UYARI çelişkili satır {il[0]}: {satirlar[il[0]]['sira']} vs {sira}")
            continue
        satirlar[il[0]] = {"il": il[0], "il_ad": il[1], "sira": sira, "endeks": num(skor), "kademe": kad}
        if len(satirlar) == 81:
            break
    return list(satirlar.values())


def il_alt_boyut(metin, baslik_re, imap):
    parca = bolum(metin, baslik_re, None, kacinci=-1, uzunluk=20000)
    sonuc = {}
    for line in parca.splitlines():
        m = re.match(r"^\s*(\D+?)\s+(\d+)((?:\s+\d+){8})\s*$", line)
        if not m:
            continue
        il = il_bul(m.group(1), imap)
        if not il:
            continue
        vals = [int(m.group(2))] + [int(x) for x in m.group(3).split()]
        if il[0] in sonuc and sonuc[il[0]] != vals:
            log(f"  UYARI alt boyut çelişkisi {il[0]}: {sonuc[il[0]]} vs {vals}")
            continue
        sonuc[il[0]] = vals
    return sonuc


def alt_boyut_kontrol(ad, alt, genel):
    sorun = []
    for col_i, col in enumerate(["sege"] + ALT):
        vs = sorted(v[col_i] for v in alt.values())
        if vs != list(range(1, 82)):
            c = Counter(v[col_i] for v in alt.values())
            dup = [k for k, n in c.items() if n > 1]
            eksik = sorted(set(range(1, 82)) - set(c))
            sorun.append(f"{col}: tekrar={dup} eksik={eksik}")
    g = {r["il"]: r["sira"] for r in genel}
    uyumsuz = [k for k, v in alt.items() if g.get(k) != v[0]]
    log(f"[{ad} alt boyut] il={len(alt)}; her sütun 1..81 permütasyon: "
        f"{'OK' if not sorun else 'HATA ' + '; '.join(sorun)}; genel sıra ile uyum: "
        f"{'OK' if not uyumsuz else 'HATA ' + str(uyumsuz)}")


def il_2011(metin, imap):
    parca = bolum(metin, r"Tablo-13: İllerin Sosyo-Ekonomik Gelişmişlik Sıralaması", None, uzunluk=6000)
    satirlar = {}
    for m in re.finditer(r"(TR[0-9A-C]{3}) (\S+) (\d{1,2}) (-?\d+,\d{4})", parca):
        il = il_bul(m.group(2), imap)
        if not il:
            log("  2011 eşleşmeyen il adı:", m.group(2))
            continue
        satirlar[il[0]] = {"il": il[0], "il_ad": il[1], "nuts3": m.group(1), "sira": int(m.group(3)),
                           "endeks": num(m.group(4))}
    # Kademe: rapor Tablo-14 il sayıları (8,13,12,17,16,15) ve Tablo-15..20 üyelik listeleri.
    sayilar = [8, 13, 12, 17, 16, 15]
    for r in satirlar.values():
        r["kademe"] = kademe_sinirdan(r["sira"], sayilar)
    # Kademe tablolarından (Tablo-15..20) üyelik doğrulaması
    adlar = ["Birinci", "İkinci", "Üçüncü", "Dördüncü", "Beşinci", "Altıncı"]
    uyumsuz = []
    for k, a in enumerate(adlar, 1):
        ms = list(re.finditer(rf"Tablo-\d+: {a} Kademe Gelişmiş İller", metin))
        if not ms:
            log(f"  2011 kademe tablosu bulunamadı: {a}")
            continue
        p = metin[ms[-1].start(): ms[-1].start() + 3000]
        p = p.split("Tablo-", 2)
        p = "Tablo-" + p[1] if len(p) > 1 else ""
        for m in re.finditer(r"(TR[0-9A-C]{3}) (\S+) (\d{1,2}) (-?\d+,\d{4})", p):
            il = il_bul(m.group(2), imap)
            if il and satirlar[il[0]]["kademe"] != k:
                uyumsuz.append((il[0], k, satirlar[il[0]]["kademe"]))
    log(f"[il2011] kademe tablolarıyla (Tablo-15..20) uyum: {'OK' if not uyumsuz else 'HATA ' + str(uyumsuz)}")
    return list(satirlar.values())


# --------------------------------------------------------------------------- ilçe tabloları

def ilce_ad_duzelt(ad):
    ad = re.sub(r"\s+", " ", ad).strip().rstrip("-").strip()
    return ad


def ilce_ek2(metin, imap):
    parca = bolum(metin, r"Ek-2: İlçelerin İl Bazında Sosyo-Ekonomik Gelişmişlik Sıralamaları")
    satirlar = []
    il = None
    for line in parca.splitlines():
        t = line.strip()
        if not t:
            continue
        # İl başlığı: tamamı büyük harf tek satır
        if re.fullmatch(r"[A-ZÇĞİÖŞÜÂ ]{3,}", t) and t.translate(TR_UP) == t:
            cand = il_bul(t, imap)
            if cand:
                il = cand
                continue
        m = re.match(r"^(.+?)\s+(\d{1,3})\s+(\d{1,2})\s+(-?\d+,\d{3})\s+([1-6])$", t)
        if m and il:
            satirlar.append({"il": il[0], "il_ad": il[1], "ilce": ilce_ad_duzelt(m.group(1)),
                             "ilce_ham": m.group(1), "sira": int(m.group(2)), "il_ici_sira": int(m.group(3)),
                             "endeks": num(m.group(4)), "kademe": int(m.group(5))})
    return satirlar


def ilce_ek1(metin, imap):
    parca = bolum(metin, r"Ek-1: İlçelerin Sosyo-Ekonomik Gelişmişlik Sıralaması",
                  r"Ek-2: İlçelerin İl Bazında")
    out = {}
    for line in parca.splitlines():
        for m in re.finditer(r"(?<![\d,])(\d{1,3}) (\S+) (.+?) (-?\d+,\d{3})(?=\s|$)", line):
            il = il_bul(m.group(2), imap)
            if not il:
                continue
            out[int(m.group(1))] = (il[0], ilce_ad_duzelt(m.group(3)), num(m.group(4)))
    return out


def ilce_kontrol(ad, ek2, ek1, kademe_sayilari):
    n = sum(kademe_sayilari)
    ok = kontrol_siralama(ad, ek2, n)
    # Ek-1 ile çapraz kontrol
    farklar = []
    for r in ek2:
        e = ek1.get(r["sira"])
        if not e:
            farklar.append((r["sira"], "Ek-1'de yok"))
        elif e[0] != r["il"] or ascii_key(e[1]) != ascii_key(r["ilce"]) or abs(e[2] - r["endeks"]) > 1e-9:
            farklar.append((r["sira"], e, (r["il"], r["ilce"], r["endeks"])))
    log(f"[{ad}] Ek-1 (genel liste) satır={len(ek1)}; Ek-2 ile çapraz kontrol: "
        f"{'OK' if not farklar else 'FARK ' + str(farklar[:10])}")
    # kademe-sıra tutarlılığı (rapor metnindeki kademe sayıları)
    kt = [(r["sira"], r["kademe"]) for r in ek2 if kademe_sinirdan(r["sira"], kademe_sayilari) != r["kademe"]]
    log(f"[{ad}] rapor metnindeki kademe sayıları {kademe_sayilari} ile tutarlılık: "
        f"{'OK' if not kt else 'HATA ' + str(kt[:10])}")
    # il içi sıra tutarlılığı
    byil = defaultdict(list)
    for r in ek2:
        byil[r["il"]].append(r)
    hatali = []
    for il, rs in byil.items():
        rs = sorted(rs, key=lambda r: r["sira"])
        if [r["il_ici_sira"] for r in rs] != list(range(1, len(rs) + 1)):
            hatali.append(il)
    log(f"[{ad}] il sayısı={len(byil)}; il içi sıralar 1..n: {'OK' if not hatali else 'HATA ' + str(hatali)}")
    dup = [k for k, c in Counter((r["il"], r["ilce"]) for r in ek2).items() if c > 1]
    log(f"[{ad}] yinelenen (il, ilçe): {dup if dup else 'yok'}")
    return byil


def buyuksehir_eslestir(ad, ek2, secim_json):
    d = json.load(open(secim_json, encoding="utf-8"))["bolunmus"]
    for il, bolgeler in d.items():
        ref = {x for v in bolgeler.values() for x in v}
        sege = {r["ilce"] for r in ek2 if r["il"] == il}
        eksik = sorted(ref - sege)
        fazla = sorted(sege - ref)
        log(f"[{ad} eşleşme {il}] secim_bolgeleri={len(ref)} SEGE={len(sege)}; "
            f"SEGE'de bulunmayan: {eksik if eksik else 'yok'}; secim_bolgeleri'nde olmayan: {fazla if fazla else 'yok'}")


# --------------------------------------------------------------------------- ana akış

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bolgeler", required=True)
    ap.add_argument("--secim-bolgeleri", required=True)
    ap.add_argument("--il2025", required=True)
    ap.add_argument("--il2017", required=True)
    ap.add_argument("--il2011", required=True)
    ap.add_argument("--ilce2022", required=True)
    ap.add_argument("--ilce2017", required=True)
    ap.add_argument("--cikti", required=True)
    a = ap.parse_args()
    imap = il_haritasi(a.bolgeler)
    os.makedirs(a.cikti, exist_ok=True)

    # ---- İl SEGE-2025
    t = oku(a.il2025)
    il25 = il_genel(t, r"Tablo 12\. İllerin Sosyo-Ekonomik Gelişmişlik Sıralaması\s*\n\s*Sıra", imap)
    kontrol_siralama("il2025", il25, 81)
    alt25 = il_alt_boyut(t, r"Tablo 20\. İllerin Alt Boyutlar İtibarıyla Gelişmişlik Sıralamaları\s*\n", imap)
    alt_boyut_kontrol("il2025", alt25, il25)
    # ---- İl SEGE-2017
    t = oku(a.il2017)
    il17 = il_genel(t, r"Tablo 15\. İllerin Sosyo-Ekonomik Gelişmişlik Sıralaması\s*\n\s*Sıra", imap)
    kontrol_siralama("il2017", il17, 81)
    alt17 = il_alt_boyut(t, r"Tablo 2[13]\. İllerin Alt Boyutlar İtibarıyla Gelişmişlik Sıralamaları\s*\n\s*İl SEGE", imap)
    alt_boyut_kontrol("il2017", alt17, il17)
    # ---- İl SEGE-2011
    il11 = il_2011(oku(a.il2011), imap)
    kontrol_siralama("il2011", il11, 81)

    alanlar_il = ["il", "il_ad", "sira", "endeks", "kademe"] + [f"{c}_sira" for c in ALT]
    for ad, rows, alt in [("sege2025_il.csv", il25, alt25), ("sege2017_il.csv", il17, alt17)]:
        for r in rows:
            for i, c in enumerate(ALT, 1):
                r[f"{c}_sira"] = alt[r["il"]][i]
        yaz_csv(os.path.join(a.cikti, ad), alanlar_il, sorted(rows, key=lambda r: r["sira"]))
    yaz_csv(os.path.join(a.cikti, "sege2011_il.csv"), ["il", "il_ad", "nuts3", "sira", "endeks", "kademe"],
            sorted(il11, key=lambda r: r["sira"]))

    # ---- İlçe SEGE-2022 ve 2017
    secim = a.secim_bolgeleri
    for ad, yol, kad_say in [("ilce2022", a.ilce2022, [67, 173, 175, 215, 222, 121]),
                             ("ilce2017", a.ilce2017, [56, 173, 229, 205, 197, 110])]:
        t = oku(yol)
        ek2 = ilce_ek2(t, imap)
        ek1 = ilce_ek1(t, imap)
        # Ek-2'de (il bazında tablo) bulunmayıp Ek-1'de (genel liste) olan satırları tamamla.
        # (İlçe SEGE-2017 Ek-2 Kars tablosunda Kağızman ve Digor basılmamış.)
        var = {r["sira"] for r in ek2}
        for sira, (il_s, ilce, skor) in sorted(ek1.items()):
            if sira in var:
                continue
            il_ad = next(v[1] for v in imap.values() if v[0] == il_s)
            ek2.append({"il": il_s, "il_ad": il_ad, "ilce": ilce, "ilce_ham": ilce, "sira": sira,
                        "il_ici_sira": None, "endeks": skor, "kademe": kademe_sinirdan(sira, kad_say),
                        "not": "Ek-2'de yok; Ek-1'den alındı, kademe ve il içi sıra türetildi"})
            log(f"[{ad}] Ek-1'den tamamlandı: {sira} {il_s} {ilce} {skor}")
        byil_t = defaultdict(list)
        for r in ek2:
            byil_t[r["il"]].append(r)
        for rs in byil_t.values():
            if any(r["il_ici_sira"] is None for r in rs):
                for i, r in enumerate(sorted(rs, key=lambda r: r["sira"]), 1):
                    if r["il_ici_sira"] is None:
                        r["il_ici_sira"] = i
                    elif r["il_ici_sira"] != i:
                        log(f"  UYARI il içi sıra çelişkisi {r['il']} {r['ilce']}")
        GUNCEL = {("istanbul", "Eyüp"): "Eyüpsultan", ("ankara", "Kazan"): "Kahramankazan"}
        for r in ek2:
            r["ilce_guncel"] = GUNCEL.get((r["il"], r["ilce"]), r["ilce"])
        ilce_kontrol(ad, ek2, ek1, kad_say)
        duz = [r for r in ek2 if r["ilce"] != r["ilce_ham"].strip()]
        if duz:
            log(f"[{ad}] ad düzeltmeleri: {[(r['ilce_ham'], r['ilce']) for r in duz]}")
        buyuksehir_eslestir(ad, ek2, secim)
        if ad == "ilce2017":
            buyuksehir_eslestir(ad + " (ilce_guncel)", [dict(r, ilce=r["ilce_guncel"]) for r in ek2], secim)
        alan = ["il", "il_ad", "ilce", "sira", "il_ici_sira", "endeks", "kademe"]
        if ad == "ilce2017":
            alan = ["il", "il_ad", "ilce", "ilce_guncel", "sira", "il_ici_sira", "endeks", "kademe", "not"]
        yaz_csv(os.path.join(a.cikti, f"sege{ad[4:]}_ilce.csv"), alan,
                sorted(ek2, key=lambda r: r["sira"]))

    with open(os.path.join(a.cikti, "sege_kontrol_raporu.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(RAPOR) + "\n")


if __name__ == "__main__":
    main()
