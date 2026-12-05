#!/usr/bin/env python3
"""Toplanan kırılım satırlarını tek CSV'de birleştirir, denetler, tekrarları
ayıklar.

Kullanım:
  python3 -I birlestir.py CIKTI_DIZINI A.csv C.csv B.csv WIKI.csv

  A.csv    2025-2026 parti tercihi kırılımları (haber/rapor taraması)
  C.csv    genç / ilk kez oy / katılım
  B.csv    2023 profilleri ve 2023 -> bugün geçişleri
  WIKI.csv wiki_secmen_kitleleri.py çıktısı (tr.wikipedia derlemesi)

Girdi başlığı:  sirket,saha_bitis,orneklem,kirilim_turu,grup,parti,yuzde,url,not
Çıktı başlığı:  sirket,saha_bitis,orneklem,kirilim_turu,grup,parti,yuzde,url,olcu,not

olcu:
  grup_ici   gruptaki seçmenlerin yüzde kaçı o partiyi seçiyor (satır %).
             Geçiş satırlarında grup = 2023 oyu (ya da bugünkü tercih).
  parti_ici  partinin seçmenlerinin yüzde kaçı o grupta (sütun %).
  katilim    grup içi katılım / katılmama oranı.
  belirsiz   kaynağın ifadesinden hangisi olduğu anlaşılmıyor.

Değerler kaynakta yayımlandığı gibidir; hesaplanmış değer yoktur.

Çıktılar: kirilimlar.csv, kapsam.csv (kirilim_turu başına kaynak sayısı),
          elenen.csv (denetimden ya da tekrar ayıklamasından düşenler + neden).
"""
import csv
import os
import re
import sys
import unicodedata
from collections import defaultdict

GIRDI = ["sirket", "saha_bitis", "orneklem", "kirilim_turu", "grup",
         "parti", "yuzde", "url", "not"]
CIKTI = GIRDI[:8] + ["olcu", "not"]
PARTILER = {"akp", "yep", "chp", "dem", "mhp", "iyi", "zafer", "anahtar",
            "yrp", "tip", "bbp", "memleket", "diger", "kararsiz",
            "oy_kullanmadi", "katilim", "katilmama"}
TARIH = re.compile(r"^\d{4}(-\d{2}(-\d{2})?)?$")

# Aynı kurumun farklı yazımları
SIRKET = {
    "Gundemar": "Gündemar",
    "Kontak": "Kontak Araştırma",
    "Ozdemir Arastirma": "Özdemir Araştırma",
    "Özdemir": "Özdemir Araştırma",
    "Özdemir/USPUM": "Özdemir Araştırma (USPUM)",
    "KONDA (GoFor için)": "KONDA/GoFor",
    "Asosyal Arastirma": "Asosyal Araştırma",
    "Arayüz Kampanyası (Arayüz Gençlik Araştırması 2026)": "Arayüz Kampanyası",
    "Toplum. Çlş. Ens.": "Toplum Çalışmaları Enstitüsü",
    "Toplum Çlş. Ens.": "Toplum Çalışmaları Enstitüsü",
    "CHP": "CHP (parti kaynaklı anket)",
}


def katla(s):
    s = unicodedata.normalize("NFKD", s.replace("ı", "i").replace("İ", "I"))
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


def ele(dosya, s):
    """Kaynak bazında bilinçli eleme kuralları. Neden metni ya da None."""
    sir, tur = s["sirket"], s["kirilim_turu"]
    if dosya == "A":
        if sir == "Arayüz Kampanyası":
            return "C dosyasında aynı anket (genc) var"
        if sir == "PİAR Araştırma":
            return "C dosyasında aynı anket var"
        if sir == "ORC Araştırma" and tur == "yas" and s["saha_bitis"] == "2026-01-13":
            return "C dosyasında aynı anket (genc) var"
    if dosya == "C":
        if sir == "KONDA/GoFor" and tur == "2023_ilk_kez_oy":
            return "B dosyasında aynı tablo 2023_yas olarak var (18-30 tümü, ilk kez oy değil)"
    if dosya == "B":
        if sir == "SAROS":
            return "Vikipedi ayrıştırmasında aynı tablo (oldid'li) var"
        if sir.startswith("CHP beyani"):
            return "parti yöneticisi beyanı, anket değil (raporda anılıyor)"
    if dosya == "WIKI":
        if tur == "ideoloji":
            return "kapsam dışı (ideoloji); İslamcı tablosunda yıl tutarsızlığı da var"
        if sir == "Özdemir Araştırma" and s["saha_bitis"] == "2026-07-26":
            return "A dosyasında birincil haberden alınmış hali var"
        if sir == "BETİMAR" and s["saha_bitis"].startswith("2026-07"):
            return "A dosyasında birincil haberden alınmış hali var"
    return None


def olcu(dosya, s):
    n = s["not"].lower()
    if s["parti"] in ("katilim", "katilmama") or s["kirilim_turu"].startswith("katilim"):
        return "katilim"
    if dosya == "B" and s["sirket"] == "KONDA" and s["kirilim_turu"] in ("2023_cinsiyet", "2023_kimlik"):
        return "parti_ici"
    if s["sirket"] == "BETİMAR" and s["saha_bitis"] == "2026-11-21" and s["parti"] == "akp" and s["grup"] == "18-24":
        return "belirsiz"
    if s["sirket"] == "Optimar" and "teyit yok" in n:
        return "belirsiz"
    return "grup_ici"


def denetle(s):
    if not s["sirket"] or not s["kirilim_turu"] or not s["grup"]:
        return "zorunlu alan boş"
    if s["saha_bitis"] and not TARIH.match(s["saha_bitis"]):
        return "tarih biçimi"
    if s["orneklem"] and not s["orneklem"].isdigit():
        return "örneklem tamsayı değil"
    if s["parti"] not in PARTILER:
        return "bilinmeyen parti kimliği"
    try:
        y = float(s["yuzde"])
    except ValueError:
        return "yüzde sayı değil"
    if not 0 <= y <= 100:
        return "yüzde aralık dışı"
    if not s["url"].startswith("http"):
        return "url yok"
    return None


def main():
    if len(sys.argv) != 6:
        sys.exit(__doc__)
    cikti_dir = sys.argv[1]
    satirlar, elenen, gorulen = [], [], {}
    for etiket, yol in zip(["A", "C", "B", "WIKI"], sys.argv[2:]):
        with open(yol, newline="", encoding="utf-8") as f:
            for ham in csv.DictReader(f):
                s = {k: (ham.get(k) or "").strip() for k in GIRDI}
                s["sirket"] = SIRKET.get(s["sirket"], s["sirket"])
                s["parti"] = s["parti"].lower()
                s["yuzde"] = s["yuzde"].replace(",", ".")
                neden = denetle(s) or ele(etiket, s)
                # Tekrar: aynı kurum, ay, kırılım, grup, parti VE aynı değer.
                # (Değer farklıysa ayrı dalga/ölçü olabilir; ikisi de kalır.)
                anahtar = (katla(s["sirket"]), s["saha_bitis"][:7],
                           s["kirilim_turu"], katla(s["grup"]), s["parti"],
                           float(s["yuzde"]) if not denetle(s) else s["yuzde"])
                # Aynı dosyada birden çok "diğer/kararsız" satırı (ör. Saadet
                # ve HÜDA PAR ayrı) olabilir; onlar tekrar sayılmaz.
                ayni_dosya_cok = (gorulen.get(anahtar) == etiket and s["parti"]
                                  in ("diger", "kararsiz", "oy_kullanmadi"))
                if not neden and anahtar in gorulen and not ayni_dosya_cok:
                    neden = f"tekrar ({gorulen[anahtar]} dosyasında var)"
                if neden:
                    elenen.append({**s, "olcu": "", "not": f"[{etiket}: {neden}] {s['not']}"})
                    continue
                gorulen[anahtar] = etiket
                s["olcu"] = olcu(etiket, s)
                satirlar.append(s)
    satirlar.sort(key=lambda s: (s["kirilim_turu"], s["sirket"],
                                 s["saha_bitis"], s["grup"], s["parti"]))
    os.makedirs(cikti_dir, exist_ok=True)
    for ad, veri in (("kirilimlar.csv", satirlar), ("elenen.csv", elenen)):
        with open(os.path.join(cikti_dir, ad), "w", newline="",
                  encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CIKTI)
            w.writeheader()
            w.writerows(veri)
    # Dönem: anket YENİ Parti'yi ölçüyorsa (ya da saha 24.07.2026 sonrası)
    # "YEP sonrası".
    # (Saha tarihi gün içermiyorsa ve Temmuz 2026 ise YENİ'yi ölçmesine
    # bakılır; Temmuz öncesi "yeni parti" senaryoları öncesi sayılır.)
    yep_olcen = {(s["sirket"], s["saha_bitis"]) for s in satirlar
                 if s["saha_bitis"] >= "2026-07-24"
                 or s["saha_bitis"][:7] > "2026-07"
                 or (s["saha_bitis"] == "2026-07" and s["parti"] == "yep")}
    kapsam = defaultdict(lambda: defaultdict(int))
    for s in satirlar:
        donem = ("YEP sonrası" if (s["sirket"], s["saha_bitis"]) in yep_olcen
                 else "YEP öncesi")
        kapsam[(s["kirilim_turu"], donem)][(s["sirket"], s["saha_bitis"])] += 1
    with open(os.path.join(cikti_dir, "kapsam.csv"), "w", newline="",
              encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["kirilim_turu", "donem", "anket_sayisi", "sirket_sayisi",
                    "satir_sayisi", "kaynaklar"])
        for (tur, donem) in sorted(kapsam):
            k = kapsam[(tur, donem)]
            w.writerow([tur, donem, len(k), len({a for a, _ in k}),
                        sum(k.values()),
                        "; ".join(f"{a} ({t})" for a, t in sorted(k))])
    print(f"{len(satirlar)} satır, {len(elenen)} elendi -> {cikti_dir}")


if __name__ == "__main__":
    main()
