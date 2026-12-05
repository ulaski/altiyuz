"""İlçe CSV'sini (liberbey/secim-sonuclari) 87 seçim bölgesine toplar ve
YSK 2023 kesin sonuçları (parse_rg2023.py çıktısı), Vikipedi bölge tablosu ve
public/data/bolgeler.json ile karşılaştırır. 2018-2023 katılım korelasyonunu da hesaplar.

Kullanım:
  python3 -I bolge_karsilastir.py <repo_kökü> <ysk2023_cevre.csv> <çıktı_dizini> [ysk2018_cevre.csv]
Çıktı: bolge_secmen_2023.csv (bölge başına YSK + CSV + bolgeler.json değerleri)
"""
import csv
import json
import math
import pathlib
import re
import statistics
import sys
import unicodedata


def norm(s: str) -> str:
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def f(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return sab / (sa * sb)


def main() -> None:
    root = pathlib.Path(sys.argv[1])
    ysk = {r['id']: r for r in csv.DictReader(open(sys.argv[2], encoding='utf-8'))}
    out_dir = pathlib.Path(sys.argv[3])
    ysk18 = {}
    if len(sys.argv) > 4:
        ysk18 = {r['id']: r for r in csv.DictReader(open(sys.argv[4], encoding='utf-8'))}

    tanim = json.loads((root / 'pipeline' / 'secim_bolgeleri.json').read_text(encoding='utf-8'))
    esle = {}
    for il, d in tanim['bolunmus'].items():
        for no, adlar in d.items():
            for a in adlar:
                esle[(il, norm(a))] = f'{il}{no}'
    esle[('istanbul', 'eyup')] = 'istanbul2'  # 2018 adı

    agg = {}
    with (root / 'data' / 'raw' / 'secim_sonuclari_2023_2018.csv').open(encoding='utf-8') as fh:
        for r in csv.DictReader(fh):
            il = norm(r['sehir'])
            bid = esle.get((il, norm(r['ilce']))) if il in tanim['bolunmus'] else il
            if bid is None:
                raise SystemExit(f'eşlenmeyen ilçe {il}/{r["ilce"]}')
            a = agg.setdefault(bid, {k: 0.0 for k in ['s23', 'g23', 'k23', 's18', 'g18', 'k18']})
            s23, g23, p23 = f(r['secmen_sayisi_2023']), f(r['gecerli_oy_sayisi_2023']), f(r['katilim_orani_2023'])
            s18, g18, p18 = f(r['secmen_sayisi_2018']), f(r['gecerli_oy_sayisi_2018']), f(r['katilim_orani_2018'])
            if s23:
                a['s23'] += s23
                a['g23'] += g23 or 0
                a['k23'] += s23 * (p23 or 0) / 100
            if s18 and s18 < 5e6:  # Samsun "19-May" 2018 satırı ulusal toplam içeriyor
                a['s18'] += s18
                a['g18'] += g18 or 0
                a['k18'] += s18 * (p18 or 0) / 100

    bj = json.loads((root / 'public' / 'data' / 'bolgeler.json').read_text(encoding='utf-8'))
    oy_bj = {b['id']: sum(b['oy']) for b in bj['bolgeler']}
    mv_bj = {b['id']: b['sandalye'] for b in bj['bolgeler']}

    sys.path.insert(0, str(root / 'pipeline' / 'scripts'))
    import build_bolgeler as bb  # repo kodu: Vikipedi bölge tablosu ayrıştırıcısı
    wiki = bb.parse_bolge_tablosu(bb.WIKI.read_text(encoding='utf-8'))

    assert set(ysk) == set(agg) == set(oy_bj) == set(wiki), (set(ysk) ^ set(agg), set(ysk) ^ set(oy_bj))
    satirlar = []
    T = {k: 0 for k in ['kayitli', 'oy_kullanan', 'gecerli', 'gecersiz', 'yd', 'csv_s23', 'csv_g23', 'bj_oy', 'wiki']}
    for bid in sorted(ysk):
        y, a = ysk[bid], agg[bid]
        kay, kul, gec = int(y['kayitli']), int(y['oy_kullanan']), int(y['gecerli'])
        row = {
            'id': bid, 'mv': mv_bj[bid],
            'kayitli': kay, 'oy_kullanan': kul, 'gecerli': gec, 'gecersiz': int(y['gecersiz']),
            'yurtdisi_payi': int(y['yurtdisi_payi']), 'toplam_gecerli': int(y['toplam_gecerli']),
            'katilim': round(100 * kul / kay, 2), 'gecerli_orani': round(100 * gec / kul, 2),
            'csv_secmen23': int(a['s23']), 'csv_gecerli23': int(a['g23']),
            'fark_secmen': int(a['s23']) - kay, 'fark_gecerli_csv': int(a['g23']) - gec,
            'csv_katilim23': round(100 * a['k23'] / a['s23'], 2),
            'bj_oy': oy_bj[bid], 'fark_bj': oy_bj[bid] - gec,
            'wiki_gecerli': wiki[bid]['gecerli'], 'fark_wiki': wiki[bid]['gecerli'] - int(y['toplam_gecerli']),
            'csv_secmen18': int(a['s18']), 'csv_katilim18': round(100 * a['k18'] / a['s18'], 2) if a['s18'] else None,
        }
        if bid in ysk18:
            r18 = ysk18[bid]
            row['ysk_secmen18'] = int(r18['kayitli'])
            row['ysk_katilim18'] = round(100 * int(r18['oy_kullanan']) / int(r18['kayitli']), 2)
        satirlar.append(row)
        T['kayitli'] += kay; T['oy_kullanan'] += kul; T['gecerli'] += gec
        T['gecersiz'] += int(y['gecersiz']); T['yd'] += int(y['yurtdisi_payi'])
        T['csv_s23'] += a['s23']; T['csv_g23'] += a['g23']; T['bj_oy'] += oy_bj[bid]; T['wiki'] += wiki[bid]['gecerli']

    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / 'bolge_secmen_2023.csv').open('w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=list(satirlar[0].keys()) + (['ysk_secmen18', 'ysk_katilim18'] if ysk18 and 'ysk_secmen18' not in satirlar[0] else []))
        w.writeheader()
        w.writerows(satirlar)

    print('TOPLAMLAR', {k: int(v) for k, v in T.items()})
    print('\nCSV seçmen − YSK kayıtlı (|fark|>0):')
    for r in satirlar:
        if r['fark_secmen']:
            print(f"  {r['id']:15} {r['fark_secmen']:+d}")
    fg = [r['fark_gecerli_csv'] for r in satirlar]
    print(f'\nCSV geçerli − YSK geçerli: toplam {sum(fg):+d}, min {min(fg):+d}, max {max(fg):+d}')
    fk = [r['csv_katilim23'] - r['katilim'] for r in satirlar]
    print(f'CSV katılım − YSK katılım (puan): ort {statistics.fmean(fk):+.2f}, min {min(fk):+.2f}, max {max(fk):+.2f}')
    fb = [r['fark_bj'] for r in satirlar]
    print(f'bolgeler.json oy toplamı − YSK çevre geçerli: toplam {sum(fb):+d}, min {min(fb):+d}, max {max(fb):+d}; sıfır olmayan {sum(1 for x in fb if x)}')
    for r in satirlar:
        if r['fark_bj']:
            print(f"  {r['id']:15} {r['fark_bj']:+d}")
    fw = [r['fark_wiki'] for r in satirlar]
    print(f'Vikipedi geçerli − YSK yansımış toplam: sıfır olmayan {sum(1 for x in fw if x)}')
    for r in satirlar:
        if r['fark_wiki']:
            print(f"  {r['id']:15} {r['fark_wiki']:+d}")
    mvf = [(r['id']) for r in satirlar if r['mv'] != (r['mv'])]

    # Katılım istatistikleri
    k23 = [r['katilim'] for r in satirlar]
    print(f'\n2023 YSK katılım: min {min(k23)} max {max(k23)} sd {statistics.pstdev(k23):.2f}')
    for kaynak in (['ysk_katilim18'] if ysk18 else []) + ['csv_katilim18']:
        ok = [r for r in satirlar if r.get(kaynak)]
        a = [r[kaynak] for r in ok]
        b = [r['katilim'] for r in ok]
        d = [y - x for x, y in zip(a, b)]
        wts = [r['kayitli'] for r in ok]
        print(f'{kaynak} vs 2023: n={len(ok)} r={pearson(a, b):.3f}; 2018 sd {statistics.pstdev(a):.2f}, '
              f'2023 sd {statistics.pstdev(b):.2f}; Δ ort {statistics.fmean(d):+.2f} sd {statistics.pstdev(d):.2f}, '
              f'min {min(d):+.2f} max {max(d):+.2f}')
        # Ulusal sapma (bölge katılımı − ulusal) kalıcılığı
        n18 = sum(x * w for x, w in zip(a, wts)) / sum(wts)
        n23 = sum(x * w for x, w in zip(b, wts)) / sum(wts)
        ea = [x - n18 for x in a]
        eb = [x - n23 for x in b]
        # Sabit sapma varsayımı (2023 = 2018 sapması + ulusal değişim) hatası
        hata = [y - x for x, y in zip(ea, eb)]
        print(f'   sabit sapma varsayımı hatası: RMSE {math.sqrt(statistics.fmean([h * h for h in hata])):.2f} puan, '
              f'MAE {statistics.fmean([abs(h) for h in hata]):.2f}, max |h| {max(abs(h) for h in hata):.2f}')
        # Regresyon eğimi (2023 sapması ~ 2018 sapması)
        beta = sum(x * y for x, y in zip(ea, eb)) / sum(x * x for x in ea)
        print(f'   eğim (2023 sapma / 2018 sapma) = {beta:.3f}')
        deprem = {'adana', 'adiyaman', 'diyarbakir', 'elazig', 'gaziantep', 'hatay', 'kahramanmaras',
                  'kilis', 'malatya', 'osmaniye', 'sanliurfa'}
        ok2 = [r for r in ok if r['id'] not in deprem]
        a2, b2 = [r[kaynak] for r in ok2], [r['katilim'] for r in ok2]
        n18b = sum(r[kaynak] * r['kayitli'] for r in ok2) / sum(r['kayitli'] for r in ok2)
        n23b = sum(r['katilim'] * r['kayitli'] for r in ok2) / sum(r['kayitli'] for r in ok2)
        h2 = [(y - n23b) - (x - n18b) for x, y in zip(a2, b2)]
        print(f'   deprem bölgesi (11 il) hariç: n={len(ok2)} r={pearson(a2, b2):.3f}, sabit sapma RMSE '
              f'{math.sqrt(statistics.fmean([h * h for h in h2])):.2f} puan, max |h| {max(abs(h) for h in h2):.2f}')
        # Ulusal katılım değişimi
        print(f'   ağırlıklı ulusal katılım 2018 {n18:.2f} → 2023 {n23:.2f}')
        uc = sorted(zip(d, [r['id'] for r in ok]))
        print('   en çok düşen:', [(i, round(x, 2)) for x, i in uc[:8]])
        print('   en çok artan:', [(i, round(x, 2)) for x, i in uc[-8:]])
    # Geçerli oy oranı
    go = [r['gecerli_orani'] for r in satirlar]
    print(f'\nGeçerli/kullanılan 2023: min {min(go)} max {max(go)} sd {statistics.pstdev(go):.2f}')
    print('  en düşük:', sorted(((r['gecerli_orani'], r['id']) for r in satirlar))[:6])


if __name__ == '__main__':
    main()
