"""YSK 2023/1255 sayılı kararın (Resmî Gazete 30.05.2023, 32206 mükerrer) OCR çıktısını
seçim çevresi tablosuna çevirir.

Girdi : ocr.swift'in ürettiği sayfa JSON'ları (her biri: [{t, x, y, w, h}], 0-1 koordinat)
Çıktı : ysk2023_cevre.csv  (87 çevre: kayıtlı seçmen, oy kullanan, katılım, geçerli,
        geçersiz, yurt dışı payı, yansımış toplam, MV)
        ysk2023_cevre_parti.csv (87 çevre × 24 parti + bağımsız: çevre oyu, yurt dışı oyu, toplam)

Kullanım: python3 -I parse_rg2023.py <ocr_dizini> <çıktı_dizini>

PDF: https://www.resmigazete.gov.tr/eskiler/2023/05/20230530M1-1.pdf (taranmış görüntü;
sayfa görüntüleri pypdf ile çıkarılıp macOS Vision ile okunmuştur).
"""
import csv
import json
import pathlib
import re
import sys
import unicodedata

ROMA = {'1': 1, '2': 2, '3': 3}


def norm(s: str) -> str:
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def sayi(t: str) -> int | None:
    d = re.sub(r'[^0-9]', '', t)
    return int(d) if d else None


ETIKET = {
    'kayitli': 'KAYITLI SEÇMEN',
    'oy_kullanan': 'OY KULLANAN',
    'katilim': 'KATILMA',
    'gecerli': None,  # özel: 'GEÇERLİ OY SAYISI' ama 'TOPLAM' ile başlamayan
    'yurtdisi_payi': 'YURT DIŞI',
    'toplam_gecerli': 'TOPLAM GEÇERLİ',
    'mv': 'MİLLETVEKİLİ SAYISI',
}

PARTI_KOD = {
    'milletpartisi': 'mp', 'hakveozgurluklerpartisi': 'hak', 'turkiyekomunistpartisi': 'tkp',
    'turkiyekomunisthareketi': 'tkh', 'solparti': 'sol', 'gencparti': 'genc',
    'memleketpartisi': 'memleket', 'buyukbirlikpartisi': 'bbp', 'adaletvekalkinmapartisi': 'akp',
    'yenidenrefahpartisi': 'yrp', 'milliyetcihareketpartisi': 'mhp',
    'yesillervesolgelecekpartisi': 'ysp', 'turkiyeiscipartisi': 'tip',
    'adaletbirlikpartisi': 'abp', 'anavatanpartisi': 'anap', 'yenilikpartisi': 'yenilik',
    'halkinkurtuluspartisi': 'hkp', 'milliyolpartisi': 'myp', 'vatanpartisi': 'vatan',
    'gucbirligipartisi': 'gbp', 'cumhuriyethalkpartisi': 'chp', 'iyiparti': 'iyi',
    'adaletpartisi': 'ap', 'zaferpartisi': 'zafer', 'bagimsizlar': 'bagimsiz',
}


def ust_tablo(obs: list) -> dict:
    """Sayfanın üst kısmındaki 7 satırlık özet tablo."""
    etiketler = [o for o in obs if o['x'] < 0.5 and 0.05 < o['y'] < 0.17]
    sayilar = [o for o in obs if o['x'] > 0.6 and 0.05 < o['y'] < 0.17]
    out = {}
    for e in etiketler:
        t = e['t'].upper().replace('I', 'İ')  # OCR bazen İ yerine I okur
        t_raw = e['t'].upper()
        key = None
        if 'KAYITLI' in t_raw:
            key = 'kayitli'
        elif 'KULLANAN' in t_raw:
            key = 'oy_kullanan'
        elif 'KATILMA' in t_raw:
            key = 'katilim'
        elif 'YURT' in t_raw:
            key = 'yurtdisi_payi'
        elif 'TOPLAM' in t_raw:
            key = 'toplam_gecerli'
        elif 'GE' in t_raw and 'OY' in t_raw:
            key = 'gecerli'
        elif 'MİLLETVEK' in t or 'MILLETVEK' in t_raw:
            key = 'mv'
        if key is None:
            continue
        yakin = sorted(sayilar, key=lambda s: abs(s['y'] - e['y']))
        if not yakin or abs(yakin[0]['y'] - e['y']) > 0.008:
            continue
        txt = yakin[0]['t']
        if key == 'katilim':
            m = re.search(r'(\d+)[,.](\d+)', txt)
            out[key] = float(f'{m.group(1)}.{m.group(2)}') if m else None
        else:
            out[key] = sayi(txt)
    return out


def parti_tablosu(obs: list) -> dict:
    """'TOPLAM GEÇERLİ OYLARIN ... DAĞILIMI' tablosu → {parti: (çevre, yurt dışı, toplam)}"""
    bas = [o for o in obs if 'DAĞILIMI' in o['t'].upper() and 'TOPLAM' in o['t'].upper()]
    if not bas:
        return {}
    y0 = bas[0]['y']
    son = [o for o in obs if 'KAZANDIK' in o['t'].upper() and o['y'] > y0]
    y1 = son[0]['y'] if son else 1.0
    alan = [o for o in obs if y0 + 0.02 < o['y'] < y1]
    out = {}
    for e in [o for o in alan if o['x'] < 0.3]:
        k = PARTI_KOD.get(norm(e['t']))
        if k is None:
            continue
        satir = [o for o in alan if o['x'] > 0.45 and abs(o['y'] - e['y']) < 0.006]
        kol = {'c': None, 'd': None, 't': None}
        for o in satir:
            xr = o['x'] + o['w']
            if xr < 0.68:
                kol['c'] = sayi(o['t'])
            elif xr < 0.84:
                kol['d'] = sayi(o['t'])
            else:
                kol['t'] = sayi(o['t'])
        out[k] = (kol['c'], kol['d'], kol['t'])
    return out


def main() -> None:
    ocr_dir, out_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    cevreler: dict = {}
    partiler: dict = {}
    for f in sorted(ocr_dir.glob('p*.json')):
        n = int(f.name[1:4])
        if n < 5:
            continue
        obs = json.loads(f.read_text())
        bas = [o for o in obs if 'SEÇİM ÇEVRESİ' in o['t'].upper().replace('SEÇIM', 'SEÇİM').replace('ÇEVRESI', 'ÇEVRESİ')]
        if not bas:
            print('başlık yok', f.name)
            continue
        t = bas[0]['t']
        m = re.match(r'(.+?)\s+[İI]L[İI]\s*(?:\((\d)\)\s*NUMARALI)?', t.upper())
        il = norm(m.group(1))
        bid = f'{il}{m.group(2)}' if m.group(2) else il
        ust = ust_tablo(obs)
        if bid in cevreler:
            # devam sayfası: üst tabloyu çapraz kontrol için kullan
            for k, v in ust.items():
                if v is not None and cevreler[bid].get(k) not in (None, v):
                    print(f'UYUŞMAZLIK {bid} {k}: {cevreler[bid][k]} vs {v} ({f.name})')
                elif v is not None and cevreler[bid].get(k) is None:
                    cevreler[bid][k] = v
        else:
            cevreler[bid] = {'id': bid, **ust, '_sayfa': f.name}
        pt = parti_tablosu(obs)
        if pt:
            partiler[bid] = pt

    # Tutarlılık kontrolleri
    sorun = 0
    for bid, c in cevreler.items():
        eksik = [k for k in ETIKET if c.get(k) is None and k != 'mv']
        if eksik:
            print('EKSİK', bid, eksik, c['_sayfa'])
            sorun += 1
            continue
        if c['gecerli'] + c['yurtdisi_payi'] != c['toplam_gecerli']:
            print('TOPLAM≠', bid, c)
            sorun += 1
        kat = round(100 * c['oy_kullanan'] / c['kayitli'], 2)
        if abs(kat - c['katilim']) > 0.011:
            print('KATILIM≠', bid, kat, c['katilim'])
            sorun += 1
        c['gecersiz'] = c['oy_kullanan'] - c['gecerli']
        pt = partiler.get(bid, {})
        if False:
            print('PARTİ SATIRI', bid, len(pt), sorted(set(PARTI_KOD.values()) - set(pt)))
            sorun += 1
        else:
            sc = sum(v[0] or 0 for v in pt.values())
            sd = sum(v[1] or 0 for v in pt.values())
            for k, (a, b, tt) in pt.items():
                if None in (a, b, tt) or a + b != tt:
                    print('PARTİ SATIRI≠', bid, k, a, b, tt)
                    sorun += 1
            if sc != c['gecerli'] or sd != c['yurtdisi_payi']:
                print('PARTİ TOPLAMI≠', bid, sc, c['gecerli'], sd, c['yurtdisi_payi'])
                sorun += 1
    print(f'{len(cevreler)} çevre, {sorun} sorun')

    alanlar = ['id', 'kayitli', 'oy_kullanan', 'katilim', 'gecerli', 'gecersiz',
               'yurtdisi_payi', 'toplam_gecerli', 'mv']
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / 'ysk2023_cevre.csv').open('w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=alanlar, extrasaction='ignore')
        w.writeheader()
        for bid in sorted(cevreler):
            w.writerow(cevreler[bid])
    kodlar = list(dict.fromkeys(PARTI_KOD.values()))
    with (out_dir / 'ysk2023_cevre_parti.csv').open('w', newline='', encoding='utf-8') as fh:
        w = csv.writer(fh)
        w.writerow(['id', 'parti', 'cevre_oyu', 'yurtdisi_oyu', 'toplam'])
        for bid in sorted(partiler):
            for k in kodlar:
                if k in partiler[bid]:
                    w.writerow([bid, k, *partiler[bid][k]])
    t = {k: sum(c.get(k) or 0 for c in cevreler.values()) for k in alanlar[1:] if k != 'katilim'}
    print('Toplamlar:', t)


if __name__ == '__main__':
    main()
