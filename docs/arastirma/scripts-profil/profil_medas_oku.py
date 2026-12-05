"""TÜİK MEDAS pivot CSV'lerini (| ayraçlı) uzun biçime çevirir.
İki yerleşim görülür:
  A) satır = yıl × yer, sütun = kırılım etiketi   (ör. yaş grupları)
  B) satır = gösterge × kırılım × yıl, sütun = yer (ör. eğitim; MEDAS çok göstergede çevirir)
Yer etiketleri: il 'Adana-1' (plaka), ilçe 'Ankara(Akyurt)-1872' (TÜİK ilçe kodu).
Boş hücre: değer yok (MEDAS'ta 0 ya da gizli); None döner."""
import re

def _yer(s):
    s = s.strip()
    m = re.match(r'^(.+?)\((.+)\)-(\d+)$', s)
    if m:
        return {'il_ad': m.group(1), 'ilce_ad': m.group(2), 'kod': int(m.group(3))}
    m = re.match(r'^(.+?)-(\d+)$', s)
    if m:
        return {'il_ad': m.group(1), 'ilce_ad': None, 'kod': int(m.group(2))}
    return None

def _sayi(s):
    s = s.strip()
    return float(s) if s else None

def oku(yol):
    satirlar = [l.rstrip('\n').lstrip('﻿').split('|') for l in open(yol, encoding='utf-8-sig')]
    satirlar = [r[:-1] if r and r[-1] == '' else r for r in satirlar]
    out = []
    # B: ikinci satırda yer etiketleri
    if any(_yer(x) for x in satirlar[1][1:] if x.strip()):
        bas = None
        for j, x in enumerate(satirlar[1]):
            if _yer(x):
                bas = j; break
        yerler = [_yer(x) for x in satirlar[1][bas:]]
        g = k = None
        for r in satirlar[2:]:
            if len(r) <= bas or not r[bas - 1].strip().isdigit():
                continue
            if r[0].strip(): g = r[0].strip()
            if r[1].strip(): k = r[1].strip()
            yil = int(r[bas - 1])
            for y, v in zip(yerler, r[bas:]):
                if y: out.append(dict(y, yil=yil, gosterge=g, etiket=k, deger=_sayi(v)))
        return out
    # A: üçüncü satırda kırılım etiketleri
    etiketler = satirlar[2][2:]
    yil = None
    for r in satirlar[3:]:
        if len(r) < 3: continue
        if r[0].strip(): yil = int(r[0])
        y = _yer(r[1])
        if not y: continue
        for e, v in zip(etiketler, r[2:]):
            out.append(dict(y, yil=yil, gosterge=satirlar[1][2].strip(), etiket=e.strip() or 'toplam', deger=_sayi(v)))
    return out

if __name__ == '__main__':
    import sys, collections
    k = oku(sys.argv[1])
    print(len(k), k[:2])
    print(collections.Counter((r['yil']) for r in k))
