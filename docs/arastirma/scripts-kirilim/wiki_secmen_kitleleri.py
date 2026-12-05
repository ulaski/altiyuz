#!/usr/bin/env python3
"""Türkçe Vikipedi "Seçmen kitlelerine göre bir sonraki Türkiye genel
seçimleri için yapılan anketler" sayfasının wikitext'ini kırılım CSV'sine
çevirir.

Kullanım:
  python3 -I wiki_secmen_kitleleri.py SAYFA.json CIKTI.csv

SAYFA.json: MediaWiki API çıktısı
  https://tr.wikipedia.org/w/api.php?action=parse&page=Se%C3%A7men_kitlelerine_g%C3%B6re_bir_sonraki_T%C3%BCrkiye_genel_se%C3%A7imleri_i%C3%A7in_yap%C4%B1lan_anketler&prop=wikitext|revid&format=json&formatversion=2

Notlar:
- Sayfadaki tablolar satır yüzdesidir: o gruptaki seçmenlerin partilere
  dağılımı (2023 bölümünde: 2023'te X'e oy verenlerin bugünkü tercihi).
- Yıl ayırıcı satırları ("! colspan=15 | 2026") kendi ÜSTÜNDEKİ satırların
  yılını belirtir (sayfa ters kronolojik; ayırıcı yıl bloğunun sonunda).
  Bu, X (Twitter) bağlantılarındaki gönderi kimliğinden (snowflake zaman
  damgası) çıkan yılla denetlenir; uyuşmazlık 'not' alanına yazılır.
- Değerler sayfada yazıldığı gibi alınır; hesaplama yapılmaz.
"""
import csv
import datetime as dt
import json
import re
import sys

PAGE = ("https://tr.wikipedia.org/wiki/Se%C3%A7men_kitlelerine_g%C3%B6re_"
        "bir_sonraki_T%C3%BCrkiye_genel_se%C3%A7imleri_i%C3%A7in_yap%C4%B1lan_"
        "anketler")
PARTI = {"AKP": "akp", "CHP": "chp", "MHP": "mhp", "İYİ": "iyi",
         "DEM": "dem", "YRP": "yrp", "ZP": "zafer", "TİP": "tip",
         "A": "anahtar", "YEP": "yep", "Diğer": "diger", "BBP": "bbp",
         "Kararsız": "kararsiz"}
AYLAR = {"Oca": 1, "Şub": 2, "Mar": 3, "Nis": 4, "May": 5, "Haz": 6,
         "Tem": 7, "Ağu": 8, "Eyl": 9, "Eki": 10, "Kas": 11, "Ara": 12}

# Bölüm başlığı -> (kirilim_turu, grup)
def bolum_esle(ust, alt):
    a = alt.replace(" seçmenler", "").replace(" Seçmenler", "").strip()
    if ust.startswith("2023 genel"):
        kisa = {"Adalet ve Kalkınma Partisine oy veren": "AKP",
                "Cumhuriyet Halk Partisine oy veren": "CHP",
                "İYİ Partiye oy veren": "İYİ",
                "Milliyetçi Hareket Partisine oy veren": "MHP",
                "Türkiye İşçi Partisine oy veren": "TİP",
                "Yeniden Refah Partisine oy veren": "YRP",
                "Yeşil Sol Partiye oy veren": "YSP(DEM)",
                "Zafer Partisine oy veren": "Zafer",
                "Oy kullanmayan": "oy kullanmayan"}.get(a, a)
        return "gecis_2023", "2023:" + kisa
    tur = {"Cinsiyete göre": "cinsiyet", "Çalışma durumuna göre": "meslek",
           "Eğitim durumuna göre": "egitim", "Etnisiteye göre": "kimlik",
           "İdeolojiye göre": "ideoloji",
           "Yaş grubuna göre": "yas"}.get(ust, ust)
    if tur == "yas":
        a = a.replace(" yaş arası", "").replace(" yaş üstü", "+")
    return tur, a


def etiket(h):
    """Başlık hücresinden parti etiketi."""
    h = h.split("|", 1)[-1] if "[[" not in h else h
    m = re.search(r"\[\[[^\]|]*\|([^\]]+)\]\]", h)
    if m:
        return m.group(1).strip()
    m = re.search(r"\[\[([^\]]+)\]\]", h)
    if m:
        return m.group(1).strip()
    return h.strip()


def hucre_ayir(satir):
    """'|' ya da '!' ile başlayan satırı hücrelere böl."""
    govde = satir[1:]
    sep = "||" if satir[0] == "|" else "!!"
    return [h for h in govde.split(sep)]


def icerik(h):
    """Hücre özniteliklerini at, içeriği döndür."""
    # [[...|...]] ve [url ad] içindeki '|' bölmeyi bozmasın
    temiz = re.sub(r"\[\[[^\]]*\]\]", lambda m: m.group(0).replace("|", "\0"), h)
    temiz = re.sub(r"\{\{[^}]*\}\}", lambda m: m.group(0).replace("|", "\0"), temiz)
    if "|" in temiz:
        temiz = temiz.split("|", 1)[1]
    return temiz.replace("\0", "|").strip()


def snowflake_yil(url):
    m = re.search(r"(?:x|twitter)\.com/[^/]+/status/(\d+)", url)
    if not m:
        return None
    ms = (int(m.group(1)) >> 22) + 1288834974657
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).date()


def saha_bitis(tarih, yil):
    """'24-29 Ağu' -> 'YYYY-08-29'; '28 Şub-14 Mar' -> 'YYYY-03-14'."""
    t = tarih.replace("–", "-").strip()
    son = t.split("-")[-1].strip()
    m = re.match(r"(\d{1,2})\s+(\w+)", son)
    if m and m.group(2)[:3] in AYLAR and yil:
        return f"{yil}-{AYLAR[m.group(2)[:3]]:02d}-{int(m.group(1)):02d}"
    m = re.match(r"(\w+)", son)
    if m and m.group(1)[:3] in AYLAR and yil:
        return f"{yil}-{AYLAR[m.group(1)[:3]]:02d}"
    return None


def main():
    sayfa = json.load(open(sys.argv[1], encoding="utf-8"))["parse"]
    revid, metin = sayfa.get("revid"), sayfa["wikitext"]
    url_sayfa = f"{PAGE}?oldid={revid}" if revid else PAGE
    satirlar = metin.splitlines()

    ust = alt = None
    tablolar = []  # (ust, alt, [satir listeleri])
    i = 0
    while i < len(satirlar):
        s = satirlar[i]
        m = re.match(r"^(=+)\s*(.*?)\s*=+\s*$", s)
        if m:
            seviye = len(m.group(1))
            if seviye == 2:
                ust, alt = m.group(2), None
            else:
                alt = m.group(2)
        if s.startswith("{|") and ust and alt and ust not in ("Notlar",):
            j = i
            while not satirlar[j].startswith("|}"):
                j += 1
            tablolar.append((ust, alt, satirlar[i + 1:j]))
            i = j
        i += 1

    cikti = []
    uyari = []
    for ust, alt, govde in tablolar:
        if ust == "2023 genel seçimlerinde oy verilen partiye göre" or True:
            pass
        # satırlara böl
        tsat, cur = [], []
        for s in govde:
            if s.startswith("|-"):
                if cur:
                    tsat.append(cur)
                cur = []
            elif s.startswith(("|", "!")):
                for h in hucre_ayir(s):
                    cur.append((s[0], h))
            elif cur and s.strip():
                # önceki hücrenin devamı
                k, h = cur[-1]
                cur[-1] = (k, h + "\n" + s)
        if cur:
            tsat.append(cur)
        if not tsat:
            continue
        basliklar = [etiket(h) for _, h in tsat[0]]
        if basliklar[:3] != ["Tarih", "Anket şirketi", "Örneklem"]:
            uyari.append(f"{alt}: beklenmeyen başlık {basliklar[:4]}")
            continue
        kolonlar = basliklar[3:]
        tur, grup = bolum_esle(ust, alt)
        # veri satırları (yıl ayırıcısı altındakiler bir sonraki ayırıcıya
        # kadar bekletilir)
        bekleyen, yayilan = [], {}
        veri = []
        for sat in tsat[2:]:
            if sat and sat[0][0] == "!" and "colspan" in sat[0][1]:
                yil = icerik(sat[0][1]).strip()
                if re.fullmatch(r"\d{4}", yil):
                    for b in bekleyen:
                        b["yil"] = int(yil)
                    veri.extend(bekleyen)
                    bekleyen = []
                continue  # olay satırı
            hucreler = [h for _, h in sat]
            tam = []
            k = 0
            n_kol = 3 + len(kolonlar)
            for pos in range(n_kol):
                if pos in yayilan and yayilan[pos][0] > 0:
                    yayilan[pos][0] -= 1
                    tam.append(yayilan[pos][1])
                    continue
                if k >= len(hucreler):
                    tam.append("")
                    continue
                h = hucreler[k]
                k += 1
                rs = re.search(r'rowspan="?(\d+)', h)
                if rs:
                    yayilan[pos] = [int(rs.group(1)) - 1, h]
                tam.append(h)
            bekleyen.append({"hucreler": tam, "yil": None})
        veri.extend(bekleyen)

        for v in veri:
            h = v["hucreler"]
            tarih = icerik(h[0])
            sirket_h = icerik(h[1])
            m = re.search(r"\[(https?://\S+)\s+([^\]]+)\]", sirket_h)
            kaynak = m.group(1) if m else ""
            sirket = (m.group(2) if m else re.sub(r"<[^>]+>", "", sirket_h)).strip()
            sirket = re.sub(r"\[\[[^\]|]*\|([^\]]+)\]\]", r"\1", sirket)
            sirket = re.sub(r"<ref.*", "", sirket).strip()
            ornek = re.sub(r"[^\d]", "", icerik(h[2]))
            yil = v["yil"]
            sf = snowflake_yil(kaynak)
            notlar = []
            if sf and yil and sf.year not in (yil, yil + 1):
                notlar.append(f"UYARI: X gönderi tarihi {sf} ile yıl {yil} uyuşmuyor")
            if sf:
                notlar.append(f"X gönderi tarihi {sf}")
            bitis = saha_bitis(tarih, yil) or ""
            for kol, hh in zip(kolonlar, h[3:]):
                pid = PARTI.get(kol)
                if not pid:
                    continue
                d = icerik(hh)
                d = re.sub(r"'''", "", d).strip()
                if "{{NA}}" in hh or d in ("", "–", "-", "—"):
                    continue
                d = d.replace(",", ".")
                if not re.fullmatch(r"\d+(\.\d+)?", d):
                    uyari.append(f"{alt} {sirket} {tarih} {kol}: '{d}'")
                    continue
                cikti.append({
                    "sirket": sirket, "saha_bitis": bitis, "orneklem": ornek,
                    "kirilim_turu": tur, "grup": grup, "parti": pid,
                    "yuzde": d, "url": kaynak or url_sayfa,
                    "not": "; ".join([
                        "satır % (grup içindeki parti payı); Vikipedi tablosundan "
                        f"({url_sayfa}); saha '{tarih}' yıl={yil}"] + notlar)})
    alanlar = ["sirket", "saha_bitis", "orneklem", "kirilim_turu", "grup",
               "parti", "yuzde", "url", "not"]
    with open(sys.argv[2], "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=alanlar)
        w.writeheader()
        w.writerows(cikti)
    print(f"revid={revid} tablo={len(tablolar)} satır={len(cikti)}")
    for u in uyari:
        print("UYARI:", u, file=sys.stderr)


if __name__ == "__main__":
    main()
