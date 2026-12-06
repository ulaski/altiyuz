"""87 seçim bölgesinin 2023 tabanını ve bir sonraki seçimin parametrelerini üretir → public/data/bolgeler.json

Kaynaklar (bkz. data/raw/KAYNAKLAR.md, docs/arastirma/secmen-verisi-raporu.md):
- data/raw/ysk2023/cevre.csv, cevre_parti.csv: YSK 2023/1255 kesin sonuç kararı (RG 30.05.2023).
  Bölge başına kayıtlı seçmen, oy kullanan, geçerli oy ve 25 partinin yurt içi ve yurt dışı oyu.
- data/raw/wiki/tr_2023_genel_secim.wiki: bölge adları ve kazanılan sandalyeler (çapraz kontrol).
- data/raw/secmen/sandalye_il.csv: il milletvekili sayıları, 2023 ve YSK 2026/109 (ADNKS 31.12.2025).
- data/raw/secmen/secmen_tahmin_2028.csv: 7 Mayıs 2028 için bölge bazında kayıtlı seçmen tahmini.
- data/raw/secim_sonuclari_2023_2018.csv: yalnızca CHP–İYİ ortak liste illerinde 2018 CHP/İYİ oranı.
- data/raw/yerel2024/bolge.csv: 31 Mart 2024 yerel seçimi, meclis oyu (büyükşehirde belediye meclisi, öteki illerde
  il genel meclisi; YSK Sonuç Bilgi Sistemi, docs/arastirma/yerel2024-veri-raporu.md), bölgelere toplanmış.
- data/raw/yerel2024/ilce.csv + data/raw/secim_sonuclari_2023_2018.csv: DEM'in 2024 meclis / 2023 genel oranı
  (yerel.py; taban eğimi).
- data/raw/profil/bolge_profili.csv: bölge profili (yaş, eğitim, göç, SEGE…); arayüz özeti, benzer bölgeler,
  aday gösterilmeyen bölgelerde gizli oy tahmini (bkz. profil.py).

Yurt dışı oyları (298 sayılı Kanun md. 94/B): her bölgenin geçerli oyu aynı oranda
(yurt dışı geçerli / yurt içi geçerli) artırılır, bu ek oy partilere yurt dışı oydaki
payları oranında bölünür: yd[p, c] = YD[p] × geçerli[c] / Σ geçerli.

Kullanım: python3 -I pipeline/scripts/build_bolgeler.py
"""
import csv
import datetime as dt
import json
import math
import pathlib
import re
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import profil as PROFIL  # noqa: E402
import yerel as YEREL  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
WIKI = ROOT / 'data' / 'raw' / 'wiki' / 'tr_2023_genel_secim.wiki'
CSV = ROOT / 'data' / 'raw' / 'secim_sonuclari_2023_2018.csv'
YSK = ROOT / 'data' / 'raw' / 'ysk2023'
SECMEN = ROOT / 'data' / 'raw' / 'secmen'
YEREL2024 = ROOT / 'data' / 'raw' / 'yerel2024' / 'bolge.csv'
OUT = ROOT / 'public' / 'data' / 'bolgeler.json'

# 2023 taban partileri (sıra JSON'daki dizilerin sırasıdır); geri kalan partiler ve bağımsızlar "diger"
PARTILER = ['akp', 'chp', 'mhp', 'iyi', 'ysp', 'yrp', 'zafer', 'tip', 'bbp', 'memleket', 'diger']
BUYUK = ['akp', 'chp', 'mhp', 'iyi', 'ysp']

# Yurt dışı ve gümrük, 2023 (YSK 2023/1255; kayıtlı: kesinleşmiş yurt dışı kütüğü)
YD_2023 = {'kayitli': 3_423_759, 'kullanan': 1_841_846, 'gecerli': 1_814_406}
YD_2018 = 3_044_837

# Bir sonraki seçim: olağan takvimde en geç 7 Mayıs 2028 (2839 md. 6)
SECIM_TARIHI = dt.date(2028, 5, 7)
# YSK 2026/109: büyükşehir bölgelerinin milletvekili sayıları (il toplamı sandalye_il.csv'de)
BOLGE_2026 = {'istanbul': [35, 25, 36], 'ankara': [13, 11, 13], 'izmir': [14, 14], 'bursa': [11, 10]}


def yil(d: dt.date) -> float:
    return d.year + (d.timetuple().tm_yday - 1) / 365.25


# Seçim bölgesi tanımları: büyükşehir ilçe eşlemesi ve NUTS-1 (ortak dosya)
_TANIM = json.loads((ROOT / 'pipeline' / 'secim_bolgeleri.json').read_text(encoding='utf-8'))
BOLUNMUS = {il: {int(no): ' '.join(adlar) for no, adlar in d.items()} for il, d in _TANIM['bolunmus'].items()}
NUTS1 = {k: (v['ad'], ' '.join(v['iller'])) for k, v in _TANIM['nuts1'].items()}
IL_NUTS = {il: kod for kod, (_, iller) in NUTS1.items() for il in iller.split()}
ROMA = {'I': 1, 'II': 2, 'III': 3}


def norm(s: str) -> str:
    """Türkçe adı ASCII küçük harfli anahtara çevirir: 'Hakkâri' → 'hakkari'."""
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower()
    s = s.replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def sayi(s: str) -> int:
    s = s.strip()
    if not re.fullmatch(r'[0-9.]+', s):
        raise ValueError(f'sayı değil: {s!r}')
    return int(s.replace('.', ''))


def bolum(text: str, baslik: str) -> list[str]:
    lines = text.split('\n')
    i = next(k for k, l in enumerate(lines) if re.match(rf'=+\s*{re.escape(baslik)}\s*=+', l))
    return lines[i + 1:]


def parse_bolge_tablosu(text: str) -> dict:
    """'İllere göre sonuçlar' tablosu → {bolge_id: {...}}"""
    rows, cur, in_table = [], None, False
    for l in bolum(text, 'İllere göre sonuçlar'):
        if l.startswith('{|'):
            in_table = True
            continue
        if not in_table:
            continue
        if l.startswith('|}'):
            if cur:
                rows.append(cur)
            break
        if l.startswith('|-'):
            if cur:
                rows.append(cur)
            cur = []
        elif cur is not None and l.startswith('|'):
            cur.append(re.sub(r'^align="left"\s*\|', '', l[1:].strip()).strip())
    out = {}
    for r in rows:
        ad = re.sub(r'\[\[[^|\]]*\|([^\]]*)\]\]', r'\1', r[0])
        ad = re.sub(r"[\[\]']", '', ad).strip()
        if '(toplam)' in ad:
            continue
        m = re.fullmatch(r'(.+?)\s*\((I{1,3})\)', ad)
        il_ad, no = (m.group(1), ROMA[m.group(2)]) if m else (ad, None)
        il = norm(il_ad)
        bid = f'{il}{no}' if no else il
        vals = r[1:]
        assert len(vals) == 20, (ad, len(vals))
        sandalye, gecerli = int(vals[0]), sayi(vals[1])
        oy, mv = {}, {}
        for k, p in enumerate(BUYUK + ['diger_toplam']):
            oy[p] = sayi(vals[2 + 3 * k])
            mv[p] = int(vals[4 + 3 * k])
        out[bid] = {
            'id': bid, 'il': il, 'ilAd': il_ad, 'no': no,
            'ad': f'{il_ad} {"I" * no}' if no else il_ad,
            'sandalye': sandalye, 'gecerli': gecerli, 'oy': oy, 'mv': mv,
        }
    return out


# ilçe CSV'sinin parti kolonları → taban partileri (kalan: diger)
ILCE_KOLON = {'akp': 'akp', 'chp': 'chp', 'mhp': 'mhp', 'iyi': 'iyip', 'ysp': 'ysp', 'yrp': 'yrefah',
              'zafer': 'zafer', 'tip': 'tip', 'bbp': 'bbp', 'memleket': 'memleket'}


def sinir_degisiklikleri(kayitlar: list) -> list:
    """YSK 2026/109 sınır değişiklikleri: taşınan ilçenin 2023 yurt içi oyu (ilçe CSV'sindeki paylar × geçerli oy)
    ve seçmeni. 2023 alanları değişmez (2023'ü yeniden üretme testi); motor gelecek seçimde taşır. Gelecek seçimin
    seçmen tahmini (secmen_tahmin_2028.csv) Güdül'ü zaten 3. bölgede sayar (secmen-verisi-raporu.md §5)."""
    satirlar = {(norm(r['sehir']), norm(r['ilce'])): r for r in oku_csv(CSV)}
    byid = {k['id']: k for k in kayitlar}
    out = []
    for d in _TANIM.get('degisiklik2026', []):
        r = satirlar[(d['il'], norm(d['ilce']))]
        gecerli = float(r['gecerli_oy_sayisi_2023'])
        secmen = float(r['secmen_sayisi_2023'])
        oy = [round(float(r[ILCE_KOLON[p]] or 0) / 100 * gecerli) if p in ILCE_KOLON else 0 for p in PARTILER]
        oy[PARTILER.index('diger')] = round(gecerli) - sum(oy)
        assert oy[-1] >= 0, oy
        kaynak, hedef = byid[f"{d['il']}{d['eski']}"], byid[f"{d['il']}{d['yeni']}"]
        out.append({'ilce': d['ilce'], 'kaynak': kaynak['id'], 'hedef': hedef['id'], 'oy': oy,
                    'secmen2023': round(secmen), 'kullanan2023': round(secmen * float(r['katilim_orani_2023']) / 100),
                    'belge': d['kaynak']})
        print(f"Sınır değişikliği: {d['ilce']} {kaynak['ad']} → {hedef['ad']} ({round(gecerli)} geçerli oy)")
    return out


def chp_iyi_orani_2018() -> dict:
    """İl bazında 2018 CHP oyunun CHP + İYİ toplamına oranı (ilçe CSV'sinden)."""
    chp, iyi = {}, {}
    with CSV.open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            try:
                v = float(r['gecerli_oy_sayisi_2018'])
                c, i = float(r['chp_2018'] or 0), float(r['iyip_2018'] or 0)
            except ValueError:
                continue
            if not math.isfinite(v) or v <= 0 or v > 5e6:   # bozuk satır (Samsun 19 Mayıs)
                continue
            il = norm(r['sehir'])
            chp[il] = chp.get(il, 0) + v * c
            iyi[il] = iyi.get(il, 0) + v * i
    return {il: chp[il] / (chp[il] + iyi[il]) for il in chp if chp[il] + iyi[il] > 0}



ITTIFAK_2023 = [['akp', 'mhp', 'yrp', 'bbp'], ['chp', 'iyi'], ['ysp', 'tip'], ['zafer']]


def dhondt(oy: list[float], n: int) -> list[int]:
    s = [0] * len(oy)
    for _ in range(n):
        i = max(range(len(oy)), key=lambda k: (oy[k] / (s[k] + 1) if oy[k] > 0 else -1, oy[k]))
        s[i] += 1
    return s


def dagit_yurtdisi(ic: dict, dis: dict, gecerli: dict) -> dict:
    """298 md. 94/B: bölge × parti yurt dışı oyu (yuvarlamasız)."""
    G = sum(gecerli.values())
    return {b: {p: dis[p] * gecerli[b] / G for p in PARTILER} for b in ic}


def secilen(ic: dict, yd: dict, baraj_toplam: dict) -> list[str]:
    G = sum(baraj_toplam.values())
    gecen = set()
    for itt in ITTIFAK_2023:
        if sum(baraj_toplam[p] for p in itt) / G > 0.07:
            gecen |= set(itt)
    gecen |= {p for p in PARTILER if p != 'diger' and baraj_toplam[p] / G > 0.07}
    return [p for p in PARTILER if p in gecen]


def dogrula(kayitlar: list, bolgeler: dict, ic: dict, yd: dict, ulusal: dict) -> None:
    """Kesin oylar + 94/B yurt dışı kuralıyla 2023 sandalyelerini yeniden üretir; 2026 dağılımıyla da sayar."""
    adaylar = secilen(ic, yd, ulusal)
    for anahtar, etiket in (('sandalye2023', '2023'), ('sandalye', 'YSK 2026/109')):
        hata, top = [], {p: 0 for p in adaylar}
        for k in kayitlar:
            b = k['id']
            oy = [ic[b][p] + yd[b][p] for p in adaylar]
            mv = dict(zip(adaylar, dhondt(oy, k[anahtar])))
            for p in adaylar:
                top[p] += mv[p]
            if anahtar == 'sandalye2023':
                resmi = dict(zip(BUYUK, k['mv2023']))
                if any(mv.get(p, 0) != resmi[p] for p in BUYUK) or mv.get('yrp', 0) + mv.get('tip', 0) != k['digerMv2023']:
                    hata.append((b, mv, resmi))
        print(f'{etiket} sandalyeleri, 2023 oylarıyla: {top}')
        if anahtar == 'sandalye2023':
            print(f'  Doğrulama: {87 - len(hata)}/87 bölge resmî sonuçla birebir aynı.')
            for h in hata:
                print('  FARK', h)
            assert not hata


def oku_csv(yol: pathlib.Path) -> list[dict]:
    with yol.open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def main() -> None:
    text = WIKI.read_text(encoding='utf-8')
    bolgeler = parse_bolge_tablosu(text)
    assert len(bolgeler) == 87, len(bolgeler)
    assert sum(b['sandalye'] for b in bolgeler.values()) == 600

    cevre = {r['id']: r for r in oku_csv(YSK / 'cevre.csv')}
    assert set(cevre) == set(bolgeler), set(cevre) ^ set(bolgeler)
    ic = {b: {p: 0 for p in PARTILER} for b in cevre}
    dis = {p: 0 for p in PARTILER}
    for r in oku_csv(YSK / 'cevre_parti.csv'):
        p = r['parti'] if r['parti'] in PARTILER else 'diger'
        ic[r['id']][p] += int(r['cevre_oyu'])
        dis[p] += int(r['yurtdisi_oyu'])
    gecerli = {b: int(r['gecerli']) for b, r in cevre.items()}
    for b in cevre:
        assert sum(ic[b].values()) == gecerli[b], (b, sum(ic[b].values()), gecerli[b])
        # Vikipedi'nin bölge geçerli oyu yurt dışı eklenmiş toplamdır
        assert int(cevre[b]['toplam_gecerli']) == bolgeler[b]['gecerli'], b
    assert sum(gecerli.values()) == 52_628_182
    assert abs(sum(dis.values()) - YD_2023['gecerli']) <= 87, sum(dis.values())
    dis['diger'] += YD_2023['gecerli'] - sum(dis.values())   # bölge yuvarlamalarından kalan

    yd = dagit_yurtdisi(ic, dis, gecerli)
    ulusal = {p: sum(ic[b][p] for b in ic) + dis[p] for p in PARTILER}

    # Sandalyeler: 2023 (Vikipedi/YSK) ve YSK 2026/109
    il_mv = {r['il']: (int(r['mv_2023']), int(r['mv_ysk_2026_109'])) for r in oku_csv(SECMEN / 'sandalye_il.csv')}
    assert sum(v[1] for v in il_mv.values()) == 600
    for il, (m23, _) in il_mv.items():
        assert sum(b['sandalye'] for b in bolgeler.values() if b['il'] == il) == m23, il
    def sandalye_2026(b: dict) -> int:
        if b['il'] in BOLGE_2026:
            liste = BOLGE_2026[b['il']]
            assert sum(liste) == il_mv[b['il']][1], b['il']
            return liste[b['no'] - 1]
        return il_mv[b['il']][1]

    tahmin = {r['id']: int(r['tahmin_2028_05_07']) for r in oku_csv(SECMEN / 'secmen_tahmin_2028.csv')}
    assert set(tahmin) == set(cevre)
    yd_egim = (YD_2023['kayitli'] - YD_2018) / (yil(dt.date(2023, 5, 14)) - yil(dt.date(2018, 6, 24)))
    yd_tahmin = round(YD_2023['kayitli'] + yd_egim * (yil(SECIM_TARIHI) - yil(dt.date(2023, 5, 14))))

    kayitlar = []
    for bid in sorted(bolgeler, key=lambda k: (bolgeler[k]['il'], bolgeler[k]['no'] or 0)):
        b, c = bolgeler[bid], cevre[bid]
        kayitlar.append({
            'id': bid, 'ad': b['ad'], 'il': b['il'], 'ilAd': b['ilAd'],
            'nuts1': IL_NUTS[b['il']],
            'sandalye': sandalye_2026(b), 'sandalye2023': b['sandalye'],
            'oy': [ic[bid][p] for p in PARTILER],
            'secmen2023': int(c['kayitli']), 'kullanan2023': int(c['oy_kullanan']),
            'secmen': tahmin[bid],
            # Resmî 2023 sandalyeleri: büyük 5 parti kesin; digerMv2023 = YRP+TİP toplamı
            'mv2023': [b['mv'][p] for p in BUYUK], 'digerMv2023': b['mv']['diger_toplam'],
        })
    assert sum(k['sandalye'] for k in kayitlar) == 600

    dogrula(kayitlar, bolgeler, ic, yd, ulusal)

    # CHP adaylarının İYİ listesinden girdiği iller: İYİ listesinin oyunu ayırmak için
    # 2018'deki CHP / (CHP + İYİ) oranı. Motor bunu taban temizliğinde kullanır.
    oran18 = chp_iyi_orani_2018()
    i_chp = PARTILER.index('chp')
    ortak = []
    for k in kayitlar:
        if k['oy'][i_chp] / sum(k['oy']) < 0.03:
            k['ortakListeChpOrani'] = round(oran18[k['il']], 4)
            ortak.append(f"{k['ad']} ({k['ortakListeChpOrani']:.2f})")
    print('CHP-İYİ ortak liste bölgeleri:', ', '.join(ortak))
    assert len(ortak) == 7, ortak
    # Tersi: İYİ'nin liste vermediği 9 il (YSK 2023/643; 5'inde İYİ il başkanı CHP listesinde 2. sıradaydı).
    # CHP listesinin oyunun İYİ'ye ait sayılacak kısmı = 2018 İYİ / (CHP + İYİ).
    i_iyi = PARTILER.index('iyi')
    ters = []
    for k in kayitlar:
        if k['oy'][i_iyi] / sum(k['oy']) < 0.005:
            k['ortakListeIyiOrani'] = round(1 - oran18[k['il']], 4)
            ters.append(f"{k['ad']} ({k['ortakListeIyiOrani']:.2f})")
    print('İYİ adaylarının CHP listesinde olduğu bölgeler:', ', '.join(ters))
    assert {k['id'] for k in kayitlar if 'ortakListeIyiOrani' in k} == {
        'adiyaman', 'bartin', 'batman', 'corum', 'duzce', 'erzincan', 'hakkari', 'rize', 'van'}, ters

    # Bölge profili (2025), benzer bölgeler, gizli oy tahmini (2023 profili; TİP ve Zafer)
    prof = PROFIL.oku()
    ids = [k['id'] for k in kayitlar]
    assert set(prof) >= set(ids), set(ids) - set(prof)
    benzer = PROFIL.benzer_bolgeler(prof, ids)
    sege_sira = {i: n + 1 for n, i in enumerate(sorted(ids, key=lambda i: -float(prof[i]['sege2022_ilce_ort'])))}
    gizli = {p: PROFIL.gizli_oy(prof, {k['id']: k['oy'][PARTILER.index(p)] / sum(k['oy']) for k in kayitlar})
             for p in ('tip', 'zafer')}
    for k in kayitlar:
        k['profil'] = PROFIL.ozet(prof[k['id']]) | {'segeSira': sege_sira[k['id']]}
        k['benzer'] = benzer[k['id']]
        g = {p: round(v[k['id']], 5) for p, v in gizli.items() if k['id'] in v}
        if g:
            k['gizliOy'] = g
    # 2024 yerel seçimi meclis oyu (parti → pay); gizli oy tahmininde ve bölge ayrıntısında
    yerel = {}
    for r in oku_csv(YEREL2024):
        if r['tur'] == 'meclis' and float(r['pay']) > 0:
            yerel.setdefault(r['bolge_id'], {})[r['parti']] = round(float(r['pay']), 5)
    assert set(yerel) == set(ids), set(ids) ^ set(yerel)
    for k in kayitlar:
        k['yerel2024'] = yerel[k['id']]
    # Taban eğimi için 2024 meclis / 2023 genel oranı (eşleşik ilçeler; docs/arastirma/yerel-geri-test-raporu.md).
    # Yalnız DEM: geri testte tutarlı kazanç veren tek parti.
    oran, eslesmeyen = YEREL.oran('dem', 'ysp')
    assert not eslesmeyen, eslesmeyen
    for k in kayitlar:
        if k['id'] in oran:
            k['yerelOran'] = {'dem': round(oran[k['id']], 4)}
    print(f'DEM 2024/2023 oranı: {len(oran)} bölge (kapsaması yetersiz {len(kayitlar) - len(oran)});',
          ', '.join(f'{i} {v:.2f}' for i, v in sorted(oran.items(), key=lambda t: t[1])[:4]), '…',
          ', '.join(f'{i} {v:.2f}' for i, v in sorted(oran.items(), key=lambda t: t[1])[-3:]))
    for p, v in gizli.items():
        print(f'Gizli {p} (profil modeli, {len(v)} bölge):',
              ', '.join(f"{i} {100 * x:.1f}" for i, x in sorted(v.items(), key=lambda t: -t[1])[:6]), '…')

    sinir = sinir_degisiklikleri(kayitlar)

    degisen = [f"{k['ad']} {k['sandalye2023']}→{k['sandalye']}" for k in kayitlar if k['sandalye'] != k['sandalye2023']]
    print('Sandalyesi değişen bölgeler:', ', '.join(degisen))

    data = {
        'aciklama': '2023 milletvekili genel seçimi tabanı (YSK 2023/1255) ve bir sonraki seçimin parametreleri. '
                    'bolgeler[].oy yurt içi geçerli oylardır. Yurt dışı oyları 298 md. 94/B uyarınca her bölgeye '
                    'geçerli oyuyla orantılı eklenir ve partilere yurt dışı paylarıyla bölünür. sandalye: YSK 2026/109; '
                    'sandalye2023: 2023 seçimi. secmen: seçim tarihi için kayıtlı seçmen tahmini (2026 sınırlarıyla). '
                    'sinirDegisiklikleri: YSK 2026/109 ile bölge değiştiren ilçelerin 2023 oyu ve seçmeni; '
                    'bolgeler[] 2023 sınırlarındadır, motor gelecek seçimde taşır.',
        'secim': {
            'tarih': SECIM_TARIHI.isoformat(),
            'sandalyeKaynagi': 'YSK 2026/109 (ADNKS 31.12.2025)',
        },
        'partiler': PARTILER,
        'nuts1': {k: ad for k, (ad, _) in NUTS1.items()},
        'bolgeler': kayitlar,
        'sinirDegisiklikleri': sinir,
        'profil': {
            'yil': 2025,
            'kaynak': 'TÜİK ADNKS ve Ulusal Eğitim İstatistikleri (MEDAS), SGK, YÖK, Sanayi ve Teknoloji Bak. SEGE-2022',
            'ortalama': PROFIL.ortalama(prof, ids),
        },
        'yurtdisi': {
            'oy': [dis[p] for p in PARTILER],
            'secmen2023': YD_2023['kayitli'], 'kullanan2023': YD_2023['kullanan'],
            'secmen': yd_tahmin,
        },
        'ulusal2023': {
            'yurtici': [sum(ic[b][p] for b in ic) for p in PARTILER],
            'sandalye': [sum(k['mv2023'][BUYUK.index(p)] for k in kayitlar) if p in BUYUK else 0 for p in PARTILER],
        },
    }
    # Küçük partilerin 2023 sandalyeleri (YRP 5, TİP 4): digerMv2023 bölge bölge D'Hondt ile ayrıştırılır
    adaylar = secilen(ic, yd, ulusal)
    for k in kayitlar:
        mv = dict(zip(adaylar, dhondt([ic[k['id']][p] + yd[k['id']][p] for p in adaylar], k['sandalye2023'])))
        for p in ('yrp', 'tip'):
            data['ulusal2023']['sandalye'][PARTILER.index(p)] += mv.get(p, 0)
    assert sum(data['ulusal2023']['sandalye']) == 600

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    toplam = sum(ulusal.values())
    print(f"{len(kayitlar)} bölge; yurt içi geçerli {sum(gecerli.values()):,}, yurt dışı {sum(dis.values()):,}, toplam {toplam:,}")
    print(f"Kayıtlı seçmen: 2023 yurt içi {sum(k['secmen2023'] for k in kayitlar):,}; "
          f"{SECIM_TARIHI} tahmini yurt içi {sum(k['secmen'] for k in kayitlar):,}, yurt dışı {yd_tahmin:,}")
    for p, v, s_ in zip(PARTILER, ulusal.values(), data['ulusal2023']['sandalye']):
        print(f'  {p:9} {100 * v / toplam:6.2f}%  {s_:3} MV')
    print(f'→ {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.1f} KB)')


if __name__ == '__main__':
    main()
