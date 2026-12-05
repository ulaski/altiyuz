"""Kayıtlı seçmen sayısı: resmî seriler, geriye dönük sınama ve bir sonraki seçim için tahmin.

Girdi:
  <ysk_ist.txt>: YSK Seçmen Kütüğü Genel Müdürlüğü "Seçim İstatistikleri (2020-2024)" (Ağustos 2025)
                 PDF'inin pypdf ile çıkarılmış metni (sayfalar '\n=====PAGE\n' ile ayrılmış).
                 https://www.ysk.gov.tr/doc/dosyalar/docs/SE%C3%87%C4%B0M-%C4%B0STAT%C4%B0ST%C4%B0K-2020_2024-TR-11-11-2025.pdf
  <ysk2023_cevre.csv>: parse_rg2023.py çıktısı (RG 2023/1255 çevre tabloları)
Kullanım: python3 -I secmen_tahmin.py <ysk_ist.txt> <ysk2023_cevre.csv> <repo_kökü> [<çıktı.csv>]
"""
import csv
import datetime as dt
import json
import math
import pathlib
import re
import statistics
import sys
import unicodedata

# YSK istatistik kitabı s. 87 (yurt içi kesinleşmiş seçmen, seçim tarihleriyle eşlenmiş)
ULUSAL = [
    (dt.date(2009, 3, 29), 48_006_650, 'yerel'), (dt.date(2010, 9, 12), 49_446_269, 'referandum'),
    (dt.date(2011, 6, 12), 50_189_930, 'genel'), (dt.date(2014, 3, 30), 52_695_832, 'yerel'),
    (dt.date(2014, 8, 10), 52_894_115, 'CB'), (dt.date(2015, 6, 7), 53_741_838, 'genel'),
    (dt.date(2015, 11, 1), 54_049_940, 'genel'), (dt.date(2017, 4, 16), 55_319_222, 'referandum'),
    (dt.date(2018, 6, 24), 56_322_632, 'genel'), (dt.date(2019, 3, 31), 57_058_636, 'yerel'),
    (dt.date(2023, 5, 14), 60_721_745, 'genel'), (dt.date(2024, 3, 31), 61_441_882, 'yerel'),
]
# Yurt dışı kesinleşmiş seçmen (aynı kitap s. 17) ve askı öncesi (s. 8, 10)
YURTDISI = [(dt.date(2018, 6, 24), 3_044_837), (dt.date(2023, 5, 14), 3_423_759)]
YURTDISI_2015_11 = 2_899_069   # Vikipedi "Kasım 2015 Türkiye genel seçimleri" (YSK kesin sonuç tablosu)
YURTDISI_ASKI_ONCESI = {2018: 1_418_361 + 1_592_364, 2023: 3_286_786}

DEPREM = {'adana', 'adiyaman', 'diyarbakir', 'elazig', 'gaziantep', 'hatay', 'kahramanmaras',
          'kilis', 'malatya', 'osmaniye', 'sanliurfa'}


def norm(s: str) -> str:
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def yil(d: dt.date) -> float:
    return d.year + (d.timetuple().tm_yday - 1) / 365.25


def il_tablosu(sayfa: str, beklenen_toplam: int) -> tuple[dict, dict]:
    """'İL ADI x y İL ADI x y' satırlarını ayrıştırır → ({il: a}, {il: b})."""
    a, b, bozuk = {}, {}, []
    pat = re.compile(r"([A-ZÇĞİÖŞÜÂ][A-ZÇĞİÖŞÜÂ ]+?)\s+([0-9.,]+)\s+([0-9.,]+)")
    for line in sayfa.split('\n'):
        for m in pat.finditer(line):
            ad = m.group(1).strip()
            if ad in ('TOPLAM', 'İL ADI') or 'SEÇMEN' in ad:
                continue
            il = norm(ad)
            for hedef, ham in ((a, m.group(2)), (b, m.group(3))):
                parca = re.split(r'[.,]', ham)
                if len(parca) > 1 and len(parca[-1]) != 3:   # '159.84' gibi kesik değer
                    bozuk.append((il, ham, hedef is a))
                    hedef[il] = None
                else:
                    hedef[il] = int(re.sub(r'[.,]', '', ham))
    return a, b, bozuk


def lineer(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return my - b * mx, b


def main() -> None:
    sayfalar = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8').split('\n=====PAGE\n')
    cevre = {r['id']: r for r in csv.DictReader(open(sys.argv[2], encoding='utf-8'))}
    root = pathlib.Path(sys.argv[3])

    # --- 1. İl bazında kesinleşmiş seçmen: 2018, 2023 (s. 29) ve 2019, 2024 (s. 114)
    p23 = next(p for p in sayfalar if '2.5. 2018 ve 2023 Cumhurbaşkanı Seçimleri Seçmen' in p and 'ADANA' in p)
    p24 = next(p for p in sayfalar if '2019 ve 2024 Yılları Mahalli İdareler Genel Seçimleri Seçmen Sayıları' in p
               and 'ADANA' in p)
    s18, s23, boz1 = il_tablosu(p23, 56_322_632)
    s19, s24, boz2 = il_tablosu(p24, 61_441_882)
    assert len(s18) == len(s23) == len(s19) == len(s24) == 81, (len(s18), len(s19))
    # Kesik 2018 değerleri (Sinop '159.84', Aksaray '266.87'): toplamdan kalan ilçe CSV oranıyla bölünür
    eksik = [il for il, v in s18.items() if v is None]
    kalan = 56_322_632 - sum(v for v in s18.values() if v is not None)
    print('Kesik 2018 hücreleri:', boz1 + boz2, '→ kalan', kalan)
    if eksik:
        on_ek = {'sinop': 159_840, 'aksaray': 266_870}
        fark = kalan - sum(on_ek[il] for il in eksik)
        assert 0 <= fark <= 18, fark   # iki son hanenin toplamı
        # paylaştırma belirsiz (≤ 9 seçmen); yarı yarıya
        s18['sinop'] = on_ek['sinop'] + fark // 2
        s18['aksaray'] = on_ek['aksaray'] + fark - fark // 2
    for ad, d, t in (('2018', s18, 56_322_632), ('2023', s23, 60_721_745), ('2019', s19, 57_058_636),
                     ('2024', s24, 61_441_882)):
        assert sum(d.values()) == t, (ad, sum(d.values()), t)
    print('İl tabloları: 2018, 2019, 2023, 2024 toplamları resmî toplamlarla aynı.')

    # --- 2. RG çevre "kayıtlı seçmen" toplamı ile kesinleşmiş kütük farkı
    il_rg = {}
    for bid, r in cevre.items():
        il = re.sub(r'\d$', '', bid)
        il_rg[il] = il_rg.get(il, 0) + int(r['kayitli'])
    fk = {il: il_rg[il] - s23[il] for il in s23}
    print(f'\nRG çevre kayıtlı − kütük (2023): toplam {sum(fk.values()):+,}; '
          f'oran ort %{100 * statistics.fmean(fk[i] / s23[i] for i in s23):.3f}, '
          f'min {min(fk.values()):+,}, max {max(fk.values()):+,}; negatif il sayısı {sum(v < 0 for v in fk.values())}')
    print('  en büyük farklar:', sorted(fk.items(), key=lambda kv: -kv[1])[:6])

    # --- 3. Ulusal seri ve doğrusal trend sınaması
    print('\nUlusal yurt içi kütük (yıllık artış):')
    for (d0, n0, _), (d1, n1, t1) in zip(ULUSAL, ULUSAL[1:]):
        print(f'  {d0} → {d1} ({t1:10}): {n1:,}  yıllık {((n1 - n0) / (yil(d1) - yil(d0))):,.0f}')

    def trend_tahmin(noktalar, hedef_tarih):
        xs = [yil(d) for d, _, _ in noktalar]
        ys = [n for _, n, _ in noktalar]
        a, b = lineer(xs, ys)
        return a + b * yil(hedef_tarih), b

    print('\nGeriye dönük sınama (ulusal):')
    sinama = [
        ('2015-11..2019 doğrusal → 2023', ULUSAL[6:10], ULUSAL[10]),
        ('2018+2019 iki nokta → 2023', ULUSAL[8:10], ULUSAL[10]),
        ('2011..2015-11 doğrusal → 2018', ULUSAL[2:7], ULUSAL[8]),
        ('2014-08..2017 doğrusal → 2018', ULUSAL[4:8], ULUSAL[8]),
        ('2011..2018 doğrusal → 2023', ULUSAL[2:9], ULUSAL[10]),
        ('2015-11..2023 doğrusal → 2024', ULUSAL[6:11], ULUSAL[11]),
    ]
    hatalar = []
    for ad, noktalar, (d, gercek, _) in sinama:
        t, b = trend_tahmin(noktalar, d)
        h = 100 * (t - gercek) / gercek
        hatalar.append(h)
        print(f'  {ad:34} tahmin {t:,.0f}  gerçek {gercek:,}  hata %{h:+.2f}  (eğim {b:,.0f}/yıl)')

    print('\nBir sonraki seçim — ulusal yurt içi tahmin (doğrusal trend, 2015-11..2024-03):')
    taban = ULUSAL[6:]
    for hedef in (dt.date(2027, 5, 9), dt.date(2027, 10, 31), dt.date(2028, 5, 7)):
        t, b = trend_tahmin(taban, hedef)
        t2, b2 = trend_tahmin(ULUSAL[10:], hedef)   # yalnız 2023–2024
        print(f'  {hedef}: {t:,.0f} (eğim {b:,.0f}/yıl);  yalnız 2023→2024 eğimiyle {t2:,.0f} (eğim {b2:,.0f}/yıl)')
    a_, b_ = lineer([yil(d) for d, _, _ in taban], [n for _, n, _ in taban])
    print(f'  Formül: N(t) ≈ {a_ + b_ * yil(dt.date(2024, 3, 31)):,.0f} + {b_:,.0f} × (t − 31.03.2024, yıl)')

    print('\nYurt dışı:')
    (d0, n0), (d1, n1) = YURTDISI
    r = (n1 - n0) / (yil(d1) - yil(d0))
    print(f'  2018 {n0:,} → 2023 {n1:,}: yıllık +{r:,.0f} (%{100 * ((n1 / n0) ** (1 / (yil(d1) - yil(d0))) - 1):.2f}/yıl)')
    r0 = (n0 - YURTDISI_2015_11) / (yil(d0) - yil(dt.date(2015, 11, 1)))
    print(f'  2015-11 {YURTDISI_2015_11:,} → 2018: yıllık +{r0:,.0f}')
    print(f'  askı öncesi 2018 {YURTDISI_ASKI_ONCESI[2018]:,} → 2023 {YURTDISI_ASKI_ONCESI[2023]:,}')
    for hedef in (dt.date(2027, 5, 9), dt.date(2028, 5, 7)):
        print(f'  {hedef}: doğrusal {n1 + r * (yil(hedef) - yil(d1)):,.0f}')

    # --- 4. İl payı sınaması: 2018 (genel) + 2019 (yerel) → 2023 (genel)
    T23 = sum(s23.values())
    def pay(d):
        T = sum(d.values())
        return {il: v / T for il, v in d.items()}
    p18, p19, p23_, p24 = pay(s18), pay(s19), pay(s23), pay(s24)
    adim_obs = yil(dt.date(2019, 3, 31)) - yil(dt.date(2018, 6, 24))
    adim_hedef = yil(dt.date(2023, 5, 14)) - yil(dt.date(2019, 3, 31))
    yontemler = {
        'A: 2019 (yerel) payı sabit': p19,
        'B: 2018 (genel) payı sabit': p18,
        'C: 2018→2019 pay trendi uzatılmış': {il: p19[il] + (p19[il] - p18[il]) * adim_hedef / adim_obs for il in p19},
    }
    # Uzun dönem genel→genel trendi için 2018→2023 payları (yalnızca ileri tahminde kullanılır)
    print('\nİl payı sınaması (2023 ulusal toplam bilindiği varsayımıyla, 81 il):')
    for ad, p in yontemler.items():
        hata = [100 * (p[il] * T23 - s23[il]) / s23[il] for il in s23]
        mae = statistics.fmean(abs(h) for h in hata)
        w = sum(abs(p[il] * T23 - s23[il]) for il in s23) / T23 * 100
        en = sorted(zip(hata, s23), key=lambda x: -abs(x[0]))[:5]
        print(f'  {ad:46} MAPE %{mae:.2f}  ağırlıklı %{w:.2f}  en büyük: {[(i, round(h, 1)) for h, i in en]}')
    # 2023 → 2024 sınaması (genel → yerel, 10 ay): 2023 payı sabit
    T24 = sum(s24.values())
    hata = [100 * (p23_[il] * T24 - s24[il]) / s24[il] for il in s24]
    print(f'  2023 payı sabit → 2024: MAPE %{statistics.fmean(abs(h) for h in hata):.2f}; '
          f'en büyük {sorted(zip(hata, s24), key=lambda x: -abs(x[0]))[:5]}')
    # Genel-yerel kütük farkı (yerel seçimde seçmen taşıma etkisi): 2018→2019 ve 2023→2024 değişim korelasyonu
    g1 = [s19[il] / s18[il] - 1 for il in s18]
    g2 = [s24[il] / s23[il] - 1 for il in s23]
    print(f'  il büyümesi 2018→2019 ile 2023→2024 korelasyonu: r = {statistics.correlation(g1, g2):.2f}')
    g3 = [s23[il] / s18[il] - 1 for il in s18]
    print(f'  il büyümesi 2018→2023 ile 2023→2024 korelasyonu: r = {statistics.correlation(g3, g2):.2f}')

    # --- 5. Bir sonraki seçim için il ve çevre tahmini (7 Mayıs 2028)
    hedef = dt.date(2028, 5, 7)
    N, _ = trend_tahmin(taban, hedef)
    # İl payı: 2023 genel payı + 2018→2023 yıllık pay değişiminin yarısı × (hedef − 2023) [sönümlü]
    yil_fark = yil(dt.date(2023, 5, 14)) - yil(dt.date(2018, 6, 24))
    ileri = yil(hedef) - yil(dt.date(2023, 5, 14))
    p28 = {il: max(1e-6, p23_[il] + 0.5 * (p23_[il] - p18[il]) * ileri / yil_fark) for il in p23_}
    S = sum(p28.values())
    il28 = {il: N * v / S for il, v in p28.items()}
    # Aynı yöntemin geriye dönük sınaması: 2011 yok; 2018 payı + 0.5×(2018−?)… yalnızca 2018–2023 var.
    # Çevre payı: RG 2023 çevre kayıtlı oranı; Ankara'da Güdül 2→3 (2026/109) için ilçe CSV'sinden düzeltme
    guidul = 0
    with (root / 'data' / 'raw' / 'secim_sonuclari_2023_2018.csv').open(encoding='utf-8') as fh:
        for rr in csv.DictReader(fh):
            if norm(rr['sehir']) == 'ankara' and norm(rr['ilce']) == 'gudul':
                guidul = int(float(rr['secmen_sayisi_2023']))
    ck = {bid: int(r['kayitli']) for bid, r in cevre.items()}
    ck['ankara2'] -= guidul
    ck['ankara3'] += guidul
    print(f'\nGüdül 2023 seçmeni (CSV): {guidul:,} → Ankara 2\'den 3\'e taşındı (YSK 2026/109).')
    satir = []
    for bid in sorted(ck):
        il = re.sub(r'\d$', '', bid)
        ic = sum(v for k, v in ck.items() if re.sub(r'\d$', '', k) == il)
        satir.append({'id': bid, 'kayitli_2023_rg': int(cevre[bid]['kayitli']),
                      'kutuk_il_2023': s23[il], 'kutuk_il_2024': s24[il],
                      'tahmin_2028_05_07': round(il28[il] * ck[bid] / ic)})
    print(f'7 Mayıs 2028 tahmini: ulusal yurt içi {N:,.0f}; il toplamı {sum(il28.values()):,.0f}')
    print('  en hızlı büyüyen iller (2023→2028 tahmini):',
          sorted(((round(100 * (il28[i] / s23[i] - 1), 1), i) for i in s23), reverse=True)[:8])
    print('  küçülen iller:', sorted(((round(100 * (il28[i] / s23[i] - 1), 1), i) for i in s23))[:8])
    if len(sys.argv) > 4:
        with open(sys.argv[4], 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=list(satir[0].keys()))
            w.writeheader()
            w.writerows(satir)
        # il tablosu da yaz
        with open(sys.argv[4].replace('.csv', '_il.csv'), 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh)
            w.writerow(['il', 'kutuk_2018', 'kutuk_2019', 'kutuk_2023', 'kutuk_2024', 'rg_cevre_toplam_2023', 'tahmin_2028_05_07'])
            for il in sorted(s23):
                w.writerow([il, s18[il], s19[il], s23[il], s24[il], il_rg[il], round(il28[il])])


if __name__ == '__main__':
    main()
