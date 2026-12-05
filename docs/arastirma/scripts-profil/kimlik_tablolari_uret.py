"""Kürt / Alevi nüfus payı tahminlerini (kaynağı açık) temiz CSV'lere dönüştürür.

Kullanım:
    python3 -I kimlik_tablolari_uret.py \
        --bolgeler   public/data/bolgeler.json \
        --wiki1965   <en.wikipedia "1965 Turkish census" action=raw metni> \
        --hazama     <Hazama 2003 ek tablosu PDF metni (kimlik_pdf_metin.py çıktısı)> \
        --konda2008  <KONDA 2008 "Kürtler ve Kürt Sorunu" PDF metni> \
        --cikti      docs/arastirma/scripts-profil/cikti

Girdi dosyaları güvenilmez veri kabul edilir; yalnızca sayılar ayrıştırılır.
Metinden ayrıştırılamayan (grafik/görüntü içindeki ya da düz yazıdaki) küçük
tablolar aşağıda SABIT_* sözlüklerinde, sayfa numarasıyla birlikte elle
girilmiştir.
"""
import argparse
import csv
import json
import os
import re
import sys

# --------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------
TR_MAP = str.maketrans({
    "İ": "i", "I": "i", "ı": "i", "Ğ": "g", "ğ": "g", "Ü": "u", "ü": "u",
    "Ş": "s", "ş": "s", "Ö": "o", "ö": "o", "Ç": "c", "ç": "c", "Â": "a",
    "â": "a", "Î": "i", "î": "i", "Û": "u", "û": "u",
})
# Eski / kısa il adları -> güncel slug
TAKMA_AD = {
    "afyon": "afyonkarahisar", "icel": "mersin", "maras": "kahramanmaras",
    "urfa": "sanliurfa", "antep": "gaziantep",
}


def slug(ad):
    s = ad.strip().translate(TR_MAP).lower()
    s = re.sub(r"[^a-z]", "", s)
    return TAKMA_AD.get(s, s)


# 1965 (67 il) sonrası kurulan iller -> 1965'teki ana ebeveyn il ve diğer
# ebeveyn iller (kısmi). Ana ebeveyn, ilin merkez ilçesinin bağlı olduğu ildir.
YENI_IL_EBEVEYN = {
    "aksaray": ("nigde", ""),
    "ardahan": ("kars", ""),
    "bartin": ("zonguldak", ""),
    "batman": ("siirt", "mardin"),
    "bayburt": ("gumushane", ""),
    "duzce": ("bolu", "kastamonu"),
    "igdir": ("kars", ""),
    "karabuk": ("zonguldak", "cankiri"),
    "karaman": ("konya", ""),
    "kilis": ("gaziantep", ""),
    "kirikkale": ("ankara", ""),
    "osmaniye": ("adana", ""),
    "sirnak": ("siirt", "mardin;hakkari"),
    "yalova": ("istanbul", ""),
}

# TNSA 2003 beş bölge tanımı (BETAM Araştırma Notu 09/49, dipnot 2).
TNSA5 = {
    "Batı": "Aydın, Balıkesir, Bursa, Çanakkale, Denizli, Edirne, İstanbul, İzmir, Kırklareli, Kocaeli, Manisa, Muğla, Sakarya, Tekirdağ",
    "Güney": "Adana, Antalya, Burdur, Hatay, Isparta, İçel, Kahramanmaraş, Osmaniye",
    "Orta": "Afyon, Amasya, Ankara, Bilecik, Bolu, Çankırı, Çorum, Eskişehir, Kayseri, Kırşehir, Konya, Kütahya, Nevşehir, Niğde, Sivas, Tokat, Uşak, Yozgat, Aksaray, Karaman, Kırıkkale, Düzce",
    "Kuzey": "Artvin, Giresun, Gümüşhane, Kastamonu, Ordu, Rize, Samsun, Sinop, Trabzon, Zonguldak, Bartın, Karabük",
    "Doğu": "Adıyaman, Ağrı, Bingöl, Bitlis, Diyarbakır, Elazığ, Erzincan, Gaziantep, Hakkari, Kars, Malatya, Mardin, Muş, Siirt, Tunceli, Şanlıurfa, Van, Bayburt, Batman, Şırnak, Ardahan, Iğdır, Kilis",
}
# Not: BETAM dipnot listesinde Yalova ve Erzurum yok. Yalova (İstanbul'dan
# ayrıldı, komşuları Batı'da) ve Erzurum (komşuları Doğu'da) "liste dışı"
# işaretiyle atanır; bu atama kaynağa değil coğrafi komşuluğa dayanır.
LISTE_DISI = {"yalova": "Batı (liste dışı)", "erzurum": "Doğu (liste dışı)"}

NUTS1_AD_TO_KOD = {
    "istanbul": "TR1", "batimarmara": "TR2", "ege": "TR3", "dogumarmara": "TR4",
    "batianadolu": "TR5", "akdeniz": "TR6", "ortaanadolu": "TR7",
    "batikaradeniz": "TR8", "dogukaradeniz": "TR9", "kuzeydoguanadolu": "TRA",
    "ortadoguanadolu": "TRB", "guneydoguanadolu": "TRC",
}

# --------------------------------------------------------------------------
# Elle girilen küçük tablolar (kaynak sayfasıyla)
# --------------------------------------------------------------------------
# Sirkeci (2000) Genus 56(1-2): s.156 Tablo 3 ve s.156 metin.
SABIT_SIRKECI = [
    # bolge, kurt_pay_1965, kurt_pay_1993, dagilim_hane_1993, dagilim_birey_1993
    ("Batı", 0.9, 4, 10.8, 8.5),
    ("Güney", 5, 11, 11.6, 9.9),
    ("Orta", 4, 6, 12.5, 11.2),
    ("Kuzey", 0.5, 2, 0.1, 0.2),
    ("Doğu", 48, 60, 64.8, 70.1),
]
# Sirkeci (2000) dipnot 10: Mutlu (1996) s.526-7, 539-40'tan büyükşehir payları.
SABIT_MUTLU_METROPOL = [("ankara", 3.84, 6.74), ("istanbul", 2.77, 8.16), ("izmir", 1.04, 6.91)]
# BETAM (2009) Araştırma Notu 09/49, s.2 metin (Orta ve Kuzey yalnızca grafikte, sayı yok).
SABIT_BETAM = [("Batı", 6), ("Güney", 11), ("Orta", None), ("Kuzey", None), ("Doğu", 57)]
# YADA / Yeğen (2015) s.35 Şekil 4 ve Şekil 5, s.36 metin (anadil).
SABIT_YADA = [
    ("etnik_kimlik", "Kürt", 73.0), ("etnik_kimlik", "Zaza", 12.8),
    ("etnik_kimlik", "Türk", 8.9), ("etnik_kimlik", "Arap", 4.6),
    ("etnik_kimlik", "Diğer", 0.7),
    ("mezhep", "Şafii", 63.7), ("mezhep", "Hanefi", 30.5),
    ("mezhep", "Alevi", 4.7), ("mezhep", "Diğer", 0.5),
    ("anadil", "Kürtçe", 67.0), ("anadil", "Zazaca", 15.0),
    ("anadil", "Türkçe", 14.8),
]


def yaz(yol, basliklar, satirlar):
    with open(yol, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(basliklar)
        for s in satirlar:
            w.writerow(["" if v is None else v for v in s])
    print(f"{os.path.basename(yol)}: {len(satirlar)} satır")


def yuvarla(x, n=2):
    return None if x is None else round(x, n)


# --------------------------------------------------------------------------
# Ayrıştırıcılar
# --------------------------------------------------------------------------
def iller_oku(yol):
    d = json.load(open(yol, encoding="utf-8"))
    iller = {}
    for b in d["bolgeler"]:
        iller.setdefault(b["il"], (b["ilAd"], b["nuts1"]))
    assert len(iller) == 81, len(iller)
    return iller, d["nuts1"]


WIKI_DILLER = ["turkce", "kurtce", "arapca", "zazaca", "cerkezce", "rumca",
               "gurcuce", "ermenice", "lazca", "pomakca", "bosnakca",
               "arnavutca", "yahudi_dilleri"]


def wiki1965_oku(yol):
    t = open(yol, encoding="utf-8").read()
    bas = t.index("=== Provincial level ===")
    son = t.index("|}", bas)
    tablo = t[bas:son]
    # Başlık sütunlarını doğrula
    basliklar = re.findall(r"^!\[\[[^|\]]+\|([^\]]+)\]\]", tablo, re.M)
    beklenen = ["Province", "Turkish", "Kurdish", "Arabic", "Zazaki", "Circassian",
                "Greek", "Georgian", "Armenian", "Laz", "Pomak", "Bosnian",
                "Albanian", "Jewish"]
    if basliklar != beklenen:
        sys.exit(f"1965 tablo başlıkları beklenenden farklı: {basliklar}")
    satirlar = []
    for blok in tablo.split("\n|-")[1:]:
        hucreler = [h.strip() for h in blok.strip().split("\n") if h.strip().startswith("|")]
        if not hucreler:
            continue
        m = re.search(r"\[\[[^|\]]+\|([^\]]+)\]\]|\[\[([^\]]+)\]\]", hucreler[0])
        ad = m.group(1) or m.group(2)
        sayilar = [int(h.lstrip("|").replace(",", "").strip()) for h in hucreler[1:]]
        if len(sayilar) != len(WIKI_DILLER):
            sys.exit(f"{ad}: {len(sayilar)} sütun")
        satirlar.append((slug(ad), ad, sayilar))
    if len(satirlar) != 67:
        sys.exit(f"1965 tablosunda {len(satirlar)} il var, 67 bekleniyordu")
    return satirlar


def hazama_oku(yol):
    t = open(yol, encoding="utf-8").read()
    rx = re.compile(r"^\s*(\d+)\s+(\S+)\s+([\d.]+)\s+([\d.]+)\s+(\d+)\s*$", re.M)
    out = []
    for m in rx.finditer(t):
        no, ad, _imam, kurt, alevi = m.groups()
        out.append((int(no), slug(ad), ad, float(kurt), int(alevi)))
    if [o[0] for o in out] != list(range(1, 68)):
        sys.exit(f"Hazama tablosu eksik: {len(out)} satır")
    return out


def konda2008_oku(yol):
    t = open(yol, encoding="utf-8").read()
    i = t.index("Bölgelere Dağ.%")
    blok = t[i:i + 1500]
    rx = re.compile(r"^([A-Za-zÇĞİÖŞÜçğıöşüĠ ]+?)\s+([\d,]+)\s+([\d,]+)\s*$", re.M)
    out = []
    for m in rx.finditer(blok):
        ad = m.group(1).replace("Ġ", "İ").strip()
        dag = float(m.group(2).replace(",", "."))
        pay = float(m.group(3).replace(",", "."))
        out.append((ad, dag, pay))
    toplam = [o for o in out if o[0] == "Toplam"]
    bolgeler = [o for o in out if o[0] != "Toplam"]
    if len(bolgeler) != 12:
        sys.exit(f"KONDA 2008 tablosu: {len(bolgeler)} bölge")
    return bolgeler, toplam


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    for a in ("bolgeler", "wiki1965", "hazama", "konda2008", "cikti"):
        ap.add_argument("--" + a, required=True)
    args = ap.parse_args()
    o = args.cikti
    iller, nuts1_ad = iller_oku(args.bolgeler)

    # TNSA5 il -> bölge
    tnsa = {}
    for b, liste in TNSA5.items():
        for ad in liste.split(","):
            s = slug(ad)
            assert s in iller, s
            tnsa[s] = b
    for il, b in LISTE_DISI.items():
        if il not in tnsa:
            tnsa[il] = b
    assert set(tnsa) == set(iller), set(iller) - set(tnsa)

    # 1965 ebeveyn eşlemesi
    w65 = wiki1965_oku(args.wiki1965)
    il1965 = {s for s, _, _ in w65}
    ebeveyn = {}
    for il in iller:
        if il in il1965:
            ebeveyn[il] = (il, "")
        else:
            ebeveyn[il] = YENI_IL_EBEVEYN[il]
    assert all(e[0] in il1965 for e in ebeveyn.values())

    yaz(os.path.join(o, "kimlik_bolge_il_esleme.csv"),
        ["il", "il_ad", "nuts1", "nuts1_ad", "tnsa5_bolge", "il1965_ebeveyn", "il1965_diger_ebeveynler"],
        [(il, ad, n1, nuts1_ad[n1], tnsa[il], ebeveyn[il][0], ebeveyn[il][1])
         for il, (ad, n1) in sorted(iller.items())])

    # 1965 sayımı anadil
    s67 = []
    pay65 = {}
    for s, ad, say in w65:
        top = sum(say)
        d = dict(zip(WIKI_DILLER, say))
        kp, zp = 100 * d["kurtce"] / top, 100 * d["zazaca"] / top
        pay65[s] = (kp, zp)
        s67.append([s, ad] + say + [top, yuvarla(kp), yuvarla(zp), yuvarla(kp + zp)])
    yaz(os.path.join(o, "kimlik_anadil1965_il67.csv"),
        ["il1965", "il1965_ad"] + WIKI_DILLER + ["listelenen_toplam", "kurtce_pay", "zazaca_pay", "kurtce_zazaca_pay"],
        s67)
    yaz(os.path.join(o, "kimlik_anadil1965_il81.csv"),
        ["il", "il1965_ebeveyn", "sinir_ayni", "kurtce_pay", "zazaca_pay", "kurtce_zazaca_pay"],
        [(il, ebeveyn[il][0], int(ebeveyn[il][0] == il),
          yuvarla(pay65[ebeveyn[il][0]][0]), yuvarla(pay65[ebeveyn[il][0]][1]),
          yuvarla(sum(pay65[ebeveyn[il][0]]))) for il in sorted(iller)])

    # Hazama (2003) ek tablo: Mutlu (1996) 1965/1990 ortalaması + Alevi köy sayısı
    hz = hazama_oku(args.hazama)
    assert {h[1] for h in hz} == il1965, {h[1] for h in hz} ^ il1965
    hzd = {h[1]: h for h in hz}
    yaz(os.path.join(o, "kimlik_kurt_mutlu1996_hazama2003_il67.csv"),
        ["il1965", "il_ad_kaynak", "kurt_pay_1965_1990_ort"],
        [(h[1], h[2], h[3]) for h in hz])
    yaz(os.path.join(o, "kimlik_kurt_mutlu1996_hazama2003_il81.csv"),
        ["il", "il1965_ebeveyn", "sinir_ayni", "kurt_pay_1965_1990_ort"],
        [(il, ebeveyn[il][0], int(ebeveyn[il][0] == il), hzd[ebeveyn[il][0]][3]) for il in sorted(iller)])
    yaz(os.path.join(o, "kimlik_alevi_koy_andrews1989_il67.csv"),
        ["il1965", "il_ad_kaynak", "alevi_koy_sayisi"],
        [(h[1], h[2], h[4]) for h in hz])

    # Mutlu (1996) büyükşehir 1965/1990 (Sirkeci 2000 üzerinden) + tutarlılık
    for il, a, b in SABIT_MUTLU_METROPOL:
        ort = round((a + b) / 2, 2)
        if abs(ort - hzd[il][3]) > 0.011:
            print(f"UYARI: {il} Mutlu ort {ort} != Hazama {hzd[il][3]}")
        else:
            print(f"kontrol: {il} (Mutlu 1965+1990)/2 = {ort} == Hazama {hzd[il][3]}")
    yaz(os.path.join(o, "kimlik_kurt_mutlu1996_metropol.csv"),
        ["il", "kurt_pay_1965", "kurt_pay_1990"], SABIT_MUTLU_METROPOL)

    # KONDA 2006+2008 bölge tablosu
    kb, kt = konda2008_oku(args.konda2008)
    satir = []
    for ad, dag, pay in kb:
        kod = NUTS1_AD_TO_KOD[slug(ad)]
        satir.append((kod, nuts1_ad[kod], pay, dag))
    satir.sort()
    print(f"KONDA 2008 dağılım toplamı = {sum(s[3] for s in satir):.1f}; Toplam satırı = {kt}")
    yaz(os.path.join(o, "kimlik_kurt_konda2006_2008_bolge.csv"),
        ["nuts1", "nuts1_ad", "kurt_pay_bolge_ici", "kurtlerin_bolgelere_dagilimi"], satir)

    yaz(os.path.join(o, "kimlik_kurt_sirkeci2000_tdhs1993_5bolge.csv"),
        ["tnsa5_bolge", "kurt_pay_1965", "kurt_pay_1993", "kurtlerin_dagilimi_hane_1993", "kurtlerin_dagilimi_birey_1993"],
        SABIT_SIRKECI)
    yaz(os.path.join(o, "kimlik_kurtce_betam2009_tnsa2003_5bolge.csv"),
        ["tnsa5_bolge", "kurtce_anadil_pay"], SABIT_BETAM)
    yaz(os.path.join(o, "kimlik_yada2015_dogu_toplu.csv"),
        ["degisken", "kategori", "pay"], SABIT_YADA)


if __name__ == "__main__":
    main()
