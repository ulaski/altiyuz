"""OCR'dan gelen çevre × parti tablosundaki boşlukları/okuma hatalarını giderir ve
YSK'nın yurt dışı oylarını çevrelere dağıtma kuralını sınar.

Sınanan kural: her partinin yurt dışı + gümrük oyu, çevrelere o çevrenin YURT İÇİ TOPLAM
geçerli oyunun ülke yurt içi geçerli oyuna oranıyla dağıtılır:
    yd[p, c] ≈ YD[p] × geçerli[c] / 52.628.182
(Partinin o çevredeki kendi oyuyla orantılı DEĞİL.)

Kullanım: python3 -I parti_tamamla.py <ysk2023_cevre.csv> <ysk2023_cevre_parti.csv> <çıktı.csv>
"""
import csv
import math
import sys

# YSK 2023/1255, "C) Yurt içi, yurt dışı ve gümrük sandıkları dahil" tablosu (RG s. 5)
YD = {'mp': 1194, 'hak': 1302, 'tkp': 1705, 'tkh': 543, 'sol': 2796, 'genc': 1974,
      'memleket': 14759, 'bbp': 8300, 'akp': 806325, 'yrp': 21312, 'mhp': 201475,
      'ysp': 179828, 'tip': 52315, 'abp': 2418, 'anap': 1509, 'yenilik': 163, 'hkp': 807,
      'myp': 281, 'vatan': 1218, 'gbp': 862, 'chp': 427720, 'iyi': 64349, 'ap': 3499,
      'zafer': 17752, 'bagimsiz': 0}
IC = {'mp': 51121, 'hak': 41207, 'tkp': 62104, 'tkh': 16933, 'sol': 75196, 'genc': 110998,
      'memleket': 487910, 'bbp': 522470, 'akp': 18586137, 'yrp': 1505736, 'mhp': 5283345,
      'ysp': 4624094, 'tip': 903742, 'abp': 38778, 'anap': 64593, 'yenilik': 11008, 'hkp': 31024,
      'myp': 17477, 'vatan': 51502, 'gbp': 25497, 'chp': 13374463, 'iyi': 5211632, 'ap': 105737,
      'zafer': 1198647, 'bagimsiz': 226831}
G = 52628182

# OCR'ın yanlış/eksik okuduğu ve sayfa görüntüsüne bakılarak elle girilen hücreler
# (çevre oyu, yurt dışı oyu, toplam). RG sayfaları: Ağrı s.p009, Nevşehir p083, Niğde p084, Siirt p090.
ELLE = {
    ('agri', 'tkp'): (284, 7, 291), ('agri', 'gbp'): (0, 4, 4),
    ('nevsehir', 'abp'): (0, 9, 9), ('nevsehir', 'gbp'): (0, 3, 3),
    ('nigde', 'hak'): (200, 5, 205), ('nigde', 'bagimsiz'): (0, 0, 0),
    ('siirt', 'yenilik'): (0, 1, 1), ('siirt', 'myp'): (0, 1, 1), ('siirt', 'gbp'): (0, 3, 3),
}
assert sum(YD.values()) == 1814406 and sum(IC.values()) == G


def iv(x):
    return int(x) if x not in ('', 'None', None) else None


def main() -> None:
    cev = {r['id']: r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))}
    ham: dict = {}
    for r in csv.DictReader(open(sys.argv[2], encoding='utf-8')):
        ham.setdefault(r['id'], {})[r['parti']] = [iv(r['cevre_oyu']), iv(r['yurtdisi_oyu']), iv(r['toplam'])]
    for (bid, p), v in ELLE.items():
        ham[bid][p] = list(v)

    # 1) Kural sınaması: OCR'da üç değeri de okunmuş ve a+b=t tutan satırlarda yd beklenenle aynı mı?
    sapma, n = [], 0
    for bid, pt in ham.items():
        g = int(cev[bid]['gecerli'])
        for p, (a, b, t) in pt.items():
            if None in (a, b, t) or a + b != t or p == 'bagimsiz':
                continue
            beklenen = YD[p] * g / G
            sapma.append(b - beklenen)
            n += 1
    print(f'Kural sınaması: {n} satır; |okunan − beklenen| ≤ 0,5: {sum(abs(s) <= 0.5 for s in sapma)}, '
          f'≤ 1: {sum(abs(s) <= 1 for s in sapma)}, en büyük {max(abs(s) for s in sapma):.2f}')
    # Alternatif (yanlış) kural: partinin kendi yurt içi oyuyla orantılı
    alt = []
    for bid, pt in ham.items():
        for p, (a, b, t) in pt.items():
            if None in (a, b, t) or a + b != t or p == 'bagimsiz' or IC[p] == 0:
                continue
            alt.append(b - YD[p] * a / IC[p])
    print(f'Alternatif kural (parti oyuyla orantılı) ile ortalama |sapma|: '
          f'{sum(abs(s) for s in alt) / len(alt):.1f} oy')

    # 2) Tamamla: yd'yi kuraldan (en yakın tamsayı, satır toplamı yurtdisi_payi'ye eşit olacak
    #    şekilde en büyük kalan), çevre oyunu OCR'dan; eksikse t − yd; çevre toplamıyla kontrol.
    out, sorun = [], 0
    for bid in sorted(cev):
        g = int(cev[bid]['gecerli'])
        ydc = int(cev[bid]['yurtdisi_payi'])
        ham_yd = {p: YD[p] * g / G for p in YD}
        taban = {p: math.floor(v + 0.5) for p, v in ham_yd.items()}  # parti başına yuvarlama
        pt = ham.get(bid, {})
        cevre = {}
        for p in YD:
            a, b, t = pt.get(p, [None, None, None])
            d = taban[p]
            if a is not None and t is not None and abs((t - a) - ham_yd[p]) <= 1.01:
                c, d = a, t - a          # OCR satırı tutarlı: kuraldan ±1 sapmayı (yuvarlama) kabul et
            elif b is not None and t is not None and abs(b - ham_yd[p]) <= 1.01:
                c, d = t - b, b
            elif t is not None:
                c = t - d
            else:
                c = a
            cevre[p] = (c, d)
        sc = sum(v[0] for v in cevre.values() if v[0] is not None)
        sd = sum(v[1] for v in cevre.values())
        eksik = [p for p, v in cevre.items() if v[0] is None]
        if eksik and sc == g:
            # okunamayan hücreler: çevre toplamı zaten tutuyorsa bunlar 0'dır (tek haneli '0' OCR'da kaçıyor)
            for p in eksik:
                cevre[p] = (0, cevre[p][1])
            eksik = []
        if eksik and len(eksik) == 1:
            p = eksik[0]
            cevre[p] = (g - sc, cevre[p][1])
            sc = g
            eksik = []
        durum = 'tamam' if (sc == g and sd == ydc and not eksik) else f'SORUN sc={sc} g={g} sd={sd} yd={ydc} eksik={eksik}'
        if durum != 'tamam':
            sorun += 1
            print(bid, durum)
        for p, (c, d) in cevre.items():
            out.append({'id': bid, 'parti': p, 'cevre_oyu': c, 'yurtdisi_oyu': d,
                        'toplam': None if c is None else c + d})
    # Ulusal parti toplamları
    for p in YD:
        s = sum(r['cevre_oyu'] or 0 for r in out if r['parti'] == p)
        sd = sum(r['yurtdisi_oyu'] for r in out if r['parti'] == p)
        if s != IC[p] or sd != YD[p]:
            print(f'ULUSAL ≠ {p}: çevre {s} vs {IC[p]}, yd {sd} vs {YD[p]}')
            sorun += 1
    print(f'{sorun} sorun')
    with open(sys.argv[3], 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=['id', 'parti', 'cevre_oyu', 'yurtdisi_oyu', 'toplam'])
        w.writeheader()
        w.writerows(out)


if __name__ == '__main__':
    main()
