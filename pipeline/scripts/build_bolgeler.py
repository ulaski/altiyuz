"""2023 tabanından 87 seçim bölgesi verisini üretir → public/data/bolgeler.json

Kaynaklar:
- data/raw/wiki/tr_2023_genel_secim.wiki
  - "İllere göre sonuçlar": 87 bölgenin geçerli oyu; AKP, CHP, MHP, İYİ ve YSP
    oy sayıları; "Diğer" toplamı ve kazanılan sandalyeler (YSK kesin sonuçları).
  - "Tüm sonuçlar": parti bazında yurt içi ve yurt dışı (gümrük dahil) oylar.
- data/raw/secim_sonuclari_2023_2018.csv: ilçe bazlı yüzdeler. Yalnızca "Diğer"
  içindeki küçük partilerin (YRP, Zafer, TİP, BBP, Memleket) bölgelere
  dağılımını belirlemek için kullanılır.

Küçük partiler, bölge "Diğer" toplamları ve ulusal toplamlarla aynı anda tutarlı
olacak şekilde IPF (iterative proportional fitting) ile kalibre edilir.

Yurt dışı oyları: YSK, her partinin yurt dışı ve gümrük oylarını o partinin yurt
içi bölge oylarıyla orantılı olarak seçim bölgelerine ekler; sandalyeler bu
toplam üzerinden dağıtılır. Vikipedi'nin bölge tablosu bu eklenmiş toplamları
verir (bölge toplamı = genel toplam). Bu betik bölge başına YURT İÇİ oyu
(toplam / (1 + yurtdışı_p / yurtiçi_p)) ve yurt dışı oylarını ayrı saklar.

Kullanım: python3 -I pipeline/scripts/build_bolgeler.py
"""
import csv
import json
import math
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
WIKI = ROOT / 'data' / 'raw' / 'wiki' / 'tr_2023_genel_secim.wiki'
CSV = ROOT / 'data' / 'raw' / 'secim_sonuclari_2023_2018.csv'
OUT = ROOT / 'public' / 'data' / 'bolgeler.json'

# 2023 taban partileri (sıra JSON'daki dizilerin sırasıdır)
PARTILER = ['akp', 'chp', 'mhp', 'iyi', 'ysp', 'yrp', 'zafer', 'tip', 'bbp', 'memleket', 'diger']
BUYUK = ['akp', 'chp', 'mhp', 'iyi', 'ysp']           # bölge oyu Vikipedi'den kesin
KUCUK = ['yrp', 'zafer', 'tip', 'bbp', 'memleket', 'diger']  # "Diğer" içinden kalibre edilir
CSV_KOLON = {'yrp': 'yrefah', 'zafer': 'zafer', 'tip': 'tip', 'bbp': 'bbp', 'memleket': 'memleket'}

ULUSAL_AD = {
    'Adalet ve Kalkınma Partisi': 'akp', 'Cumhuriyet Halk Partisi': 'chp',
    'Milliyetçi Hareket Partisi': 'mhp', 'İYİ Parti': 'iyi',
    'Halkların Eşitlik ve Demokrasi Partisi': 'ysp', 'Yeniden Refah Partisi': 'yrp',
    'Zafer Partisi': 'zafer', 'Türkiye İşçi Partisi (2017)': 'tip',
    'Büyük Birlik Partisi': 'bbp', 'Memleket Partisi': 'memleket',
}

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


def parse_ulusal(text: str) -> tuple[dict, dict, dict]:
    """'Tüm sonuçlar' → (yurt içi oy, yurt dışı oy, sandalye) parti bazında; tanınmayanlar 'diger'."""
    ic, dis, mv = {p: 0 for p in PARTILER}, {p: 0 for p in PARTILER}, {p: 0 for p in PARTILER}
    toplam_ic = toplam_dis = None
    for l in bolum(text, 'Tüm sonuçlar'):
        if l.startswith('==') and 'Tüm sonuçlar' not in l:
            break
        hucre = [c.strip() for c in l.split('||')]
        if l.startswith('|Geçerli oy'):
            toplam_ic, toplam_dis = sayi(hucre[1]), sayi(hucre[2])
            continue
        if len(hucre) < 11 or '[[' not in hucre[1] and not re.search(r'Parti', hucre[1]):
            continue
        link = re.search(r'\[\[([^|\]]+)', hucre[1])
        ad = link.group(1) if link else hucre[1]
        try:
            v_ic, v_dis = sayi(hucre[3]), sayi(hucre[5])
        except ValueError:
            continue
        p = ULUSAL_AD.get(ad, 'diger')
        ic[p] += v_ic
        dis[p] += v_dis
        m = re.match(r'\s*(\d+)', hucre[10])
        if m:
            mv[p] += int(m.group(1))
    assert toplam_ic and toplam_dis, 'geçerli oy satırı bulunamadı'
    # Tabloda listelenmeyen çok küçük partiler: geçerli oy toplamından tamamla
    ic['diger'] += toplam_ic - sum(ic.values())
    dis['diger'] += toplam_dis - sum(dis.values())
    return ic, dis, mv


def csv_kucuk_partiler(bolgeler: dict) -> dict:
    """İlçe CSV'sinden bölge bazında küçük parti oy tahminleri (ham, kalibrasyon öncesi)."""
    eslesme = {}
    for il, d in BOLUNMUS.items():
        for no, adlar in d.items():
            for a in adlar.split():
                eslesme[(il, norm(a))] = f'{il}{no}'
    agg = {b: {p: 0.0 for p in KUCUK} for b in bolgeler}
    with CSV.open(encoding='utf-8') as f:
        for r in csv.DictReader(f):
            il = norm(r['sehir'])
            try:
                v = float(r['gecerli_oy_sayisi_2023'])
                pay = {p: float(r[c] or 0) for p, c in CSV_KOLON.items()}
                buyuk = sum(float(r[c] or 0) for c in ['akp', 'mhp', 'chp', 'iyip', 'ysp'])
            except ValueError:
                continue
            if not math.isfinite(v) or v <= 0:
                continue
            if il in BOLUNMUS:
                bid = eslesme.get((il, norm(r['ilce'])))
                if bid is None:
                    raise SystemExit(f'eşlenmeyen ilçe: {il}/{r["ilce"]}')
            else:
                bid = il
            pay['diger'] = max(0.0, 100 - buyuk - sum(pay.values()))
            for p in KUCUK:
                agg[bid][p] += v * pay[p] / 100
    return agg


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


def ipf(seed: dict, satir: dict, sutun: dict, tur: int = 200) -> dict:
    """Satır (bölge) ve sütun (parti) toplamlarına uyan matris."""
    m = {b: {p: max(seed[b][p], 1e-6) for p in sutun} for b in seed}
    for _ in range(tur):
        for b in m:
            s = sum(m[b].values())
            f = satir[b] / s if s else 0
            for p in m[b]:
                m[b][p] *= f
        for p in sutun:
            s = sum(m[b][p] for b in m)
            f = sutun[p] / s if s else 0
            for b in m:
                m[b][p] *= f
    return m


def yuvarla(m: dict, satir: dict) -> dict:
    """En büyük kalan yöntemiyle satır toplamını koruyarak tamsayıya yuvarlar."""
    out = {}
    for b, row in m.items():
        taban = {p: math.floor(v) for p, v in row.items()}
        eksik = satir[b] - sum(taban.values())
        for p in sorted(row, key=lambda p: row[p] - taban[p], reverse=True)[:eksik]:
            taban[p] += 1
        out[b] = taban
    return out


ITTIFAK_2023 = [['akp', 'mhp', 'yrp', 'bbp'], ['chp', 'iyi'], ['ysp', 'tip'], ['zafer']]


def dhondt(oy: list[float], n: int) -> list[int]:
    s = [0] * len(oy)
    for _ in range(n):
        i = max(range(len(oy)), key=lambda k: (oy[k] / (s[k] + 1) if oy[k] > 0 else -1, oy[k]))
        s[i] += 1
    return s


def dogrula(kayitlar: list, ic: dict, dis: dict, carpan: dict) -> None:
    """Saklanan yurt içi oy + yurt dışı dağıtımıyla 2023 sandalyelerini yeniden üretir."""
    yurtici_toplam = {p: sum(k['oy'][i] for k in kayitlar) for i, p in enumerate(PARTILER)}
    genel = {p: ic[p] + dis[p] for p in PARTILER}
    G = sum(genel.values())
    gecen = set()
    for itt in ITTIFAK_2023:
        if sum(genel[p] for p in itt) / G >= 0.07:
            gecen |= set(itt)
    gecen |= {p for p in PARTILER if p != 'diger' and genel[p] / G >= 0.07}
    adaylar = [p for p in PARTILER if p in gecen]

    hata, ulusal = [], {p: 0 for p in adaylar}
    for k in kayitlar:
        oy = [k['oy'][PARTILER.index(p)] * (1 + dis[p] / yurtici_toplam[p]) for p in adaylar]
        mv = dict(zip(adaylar, dhondt(oy, k['sandalye'])))
        for p in adaylar:
            ulusal[p] += mv[p]
        resmi = dict(zip(BUYUK, k['mv2023']))
        sim_diger = mv.get('yrp', 0) + mv.get('tip', 0)
        if any(mv.get(p, 0) != resmi[p] for p in BUYUK) or sim_diger != k['digerMv2023']:
            hata.append((k['id'], {p: mv.get(p, 0) for p in BUYUK + ['yrp', 'tip']}, resmi, k['digerMv2023']))
    print(f'Barajı geçen: {", ".join(adaylar)}')
    print(f'Doğrulama: {87 - len(hata)}/87 bölge resmî sonuçla birebir aynı. Ulusal: {ulusal}')
    for h in hata:
        print('  FARK', h)


def main() -> None:
    text = WIKI.read_text(encoding='utf-8')
    bolgeler = parse_bolge_tablosu(text)
    assert len(bolgeler) == 87, len(bolgeler)
    assert sum(b['sandalye'] for b in bolgeler.values()) == 600
    ic, dis, mv_ulusal = parse_ulusal(text)

    # Kontroller: bölge toplamları (yurt dışı eklenmiş) = ulusal genel toplam
    for p in BUYUK:
        s = sum(b['oy'][p] for b in bolgeler.values())
        assert abs(s - ic[p] - dis[p]) <= 87, (p, s, ic[p] + dis[p])
    assert sum(b['gecerli'] for b in bolgeler.values()) == sum(ic.values()) + sum(dis.values())
    for b in bolgeler.values():
        assert sum(b['oy'][p] for p in BUYUK) + b['oy']['diger_toplam'] == b['gecerli'], b['id']

    # Küçük partiler: bölge "Diğer" toplamı (yurt dışı dahil) × ulusal genel toplam
    seed = csv_kucuk_partiler(bolgeler)
    satir = {bid: b['oy']['diger_toplam'] for bid, b in bolgeler.items()}
    sutun = {p: ic[p] + dis[p] for p in KUCUK}
    assert sum(satir.values()) == sum(sutun.values())
    kucuk = yuvarla(ipf(seed, satir, sutun), satir)

    carpan = {p: 1 + dis[p] / ic[p] for p in PARTILER}
    kayitlar = []
    for bid in sorted(bolgeler, key=lambda k: (bolgeler[k]['il'], bolgeler[k]['no'] or 0)):
        b = bolgeler[bid]
        toplam = {**{p: b['oy'][p] for p in BUYUK}, **kucuk[bid]}
        yurtici = {p: round(toplam[p] / carpan[p]) for p in PARTILER}
        kayitlar.append({
            'id': bid, 'ad': b['ad'], 'il': b['il'], 'ilAd': b['ilAd'],
            'nuts1': IL_NUTS[b['il']], 'sandalye': b['sandalye'],
            'oy': [yurtici[p] for p in PARTILER],
            # Resmî 2023 sandalyeleri: büyük 5 parti kesin; digerMv2023 = YRP+TİP toplamı
            'mv2023': [b['mv'][p] for p in BUYUK], 'digerMv2023': b['mv']['diger_toplam'],
            '_toplam': toplam,
        })

    dogrula(kayitlar, ic, dis, carpan)
    for k in kayitlar:
        del k['_toplam']

    # CHP adaylarının İYİ listesinden girdiği iller: İYİ listesinin oyunu ayırmak için
    # 2018'deki CHP / (CHP + İYİ) oranı. Motor bunu taban temizliğinde kullanır.
    oran18 = chp_iyi_orani_2018()
    i_chp, i_iyi = PARTILER.index('chp'), PARTILER.index('iyi')
    ortak = []
    for k in kayitlar:
        toplam_oy = sum(k['oy'])
        if k['oy'][i_chp] / toplam_oy < 0.03:
            k['ortakListeChpOrani'] = round(oran18[k['il']], 4)
            ortak.append(f"{k['ad']} ({k['ortakListeChpOrani']:.2f})")
    print('CHP-İYİ ortak liste bölgeleri:', ', '.join(ortak))
    assert len(ortak) == 7, ortak

    data = {
        'aciklama': '2023 milletvekili genel seçimi tabanı. bolgeler[].oy yurt içi oylardır; '
                    'yurt dışı oyları partinin yurt içi bölge oylarıyla orantılı olarak bölgelere eklenir.',
        'partiler': PARTILER,
        'nuts1': {k: ad for k, (ad, _) in NUTS1.items()},
        'bolgeler': kayitlar,
        'yurtdisi': {'oy': [dis[p] for p in PARTILER]},
        'ulusal2023': {
            'yurtici': [ic[p] for p in PARTILER],
            'sandalye': [mv_ulusal[p] for p in PARTILER],
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    toplam = sum(ic.values()) + sum(dis.values())
    data['ulusal2023']['oy'] = [ic[p] + dis[p] for p in PARTILER]
    print(f'{len(kayitlar)} bölge, yurt içi {sum(ic.values()):,}, yurt dışı {sum(dis.values()):,}, toplam {toplam:,}')
    for p, v, s in zip(PARTILER, data['ulusal2023']['oy'], data['ulusal2023']['sandalye']):
        print(f'  {p:9} {100 * v / toplam:6.2f}%  {s:3} MV')
    print(f'→ {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1024:.1f} KB)')


if __name__ == '__main__':
    main()
