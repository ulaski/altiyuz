"""Geri test verisi: 2018 ilçe → 87 bölge, YSK 2023 bölge kesin sonuçları, turkeyelections il tabloları.

Tüm girdiler güvenilmeyen veri olarak ele alınır: yalnızca float()/int() ile ayrıştırılır.
"""
import csv
import json
import math
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
ILCE_CSV = ROOT / 'data' / 'raw' / 'secim_sonuclari_2023_2018.csv'
YSK = ROOT / 'data' / 'raw' / 'ysk2023'
TANIM = ROOT / 'pipeline' / 'secim_bolgeleri.json'
PAKET = HERE / 'veri' / 'turkeyelections'


def norm(s):
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def fnum(x):
    try:
        v = float(str(x).replace('%', ''))
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


_T = json.loads(TANIM.read_text(encoding='utf-8'))
BOLUNMUS = {}
for il, d in _T['bolunmus'].items():
    for no, adlar in d.items():
        for a in adlar:
            BOLUNMUS[(il, norm(a))] = f'{il}{no}'
IL_NUTS = {il: kod for kod, v in _T['nuts1'].items() for il in v['iller']}


def bolge_il(b):
    return re.sub(r'\d+$', '', b)


# ---------------------------------------------------------------- 2018 ilçe → bölge
K18 = ['akp', 'mhp', 'chp', 'iyi', 'sp', 'hdp', 'vp', 'hudapar', 'diger18']
_C18 = {'akp': 'akp_2018', 'mhp': 'mhp_2018', 'chp': 'chp_2018', 'iyi': 'iyip_2018', 'sp': 'sp_2018',
        'hdp': 'hdp_2018', 'vp': 'vp_2018', 'hudapar': 'hudapar_2018'}


def yukle_2018_bolge():
    """2018 genel seçim, 2023 bölge sınırlarına toplanmış oy sayıları {bolge: {kolon: oy}}.
    Samsun 19 Mayıs'ın bozuk 2018 satırı (geçerli oy > 5 milyon) atılır; Derecik'in 2018 verisi yok."""
    out, atilan = {}, []
    for r in csv.DictReader(open(ILCE_CSV, encoding='utf-8')):
        il = r['sehir'].strip()
        ilce = norm(r['ilce'])
        if ilce == 'eyup':
            ilce = 'eyupsultan'
        v = fnum(r['gecerli_oy_sayisi_2018'])
        if not v or fnum(r['akp_2018']) is None or v > 5e6:
            atilan.append((il, r['ilce']))
            continue
        b = BOLUNMUS.get((il, ilce), il) if any(k[0] == il for k in BOLUNMUS) else il
        if b == il and any(k[0] == il for k in BOLUNMUS):
            raise SystemExit(f'eşlenmeyen ilçe: {il} {r["ilce"]}')
        d = out.setdefault(b, {k: 0.0 for k in K18})
        s = 0.0
        for k, c in _C18.items():
            x = (fnum(r[c]) or 0.0)
            d[k] += x / 100 * v
            s += x
        d['diger18'] += max(0.0, 100 - s) / 100 * v
    return out, atilan


# ---------------------------------------------------------------- YSK 2023 bölge
def yukle_2023():
    """{bolge: {'mv', 'gecerli', 'oy': {parti: yurt içi oy}}}, {parti: yurt dışı oy}"""
    b = {}
    for r in csv.DictReader(open(YSK / 'cevre.csv', encoding='utf-8')):
        b[r['id']] = {'mv': int(r['mv']), 'gecerli': int(r['gecerli']), 'oy': {}}
    yd = {}
    for r in csv.DictReader(open(YSK / 'cevre_parti.csv', encoding='utf-8')):
        b[r['id']]['oy'][r['parti']] = int(r['cevre_oyu'])
        yd[r['parti']] = yd.get(r['parti'], 0) + int(r['yurtdisi_oyu'])
    return b, yd


# ---------------------------------------------------------------- turkeyelections il tabloları
def yukle_paket(ad, kolonlar, il_kolon=None, toplam_kolon=None):
    """İl düzeyi tablo → {il: {hedef: oy}} ; 'diger' = toplam − seçilenler.
    kolonlar: {hedef_ad: [kaynak kolon, ...]}. Alt bölge satırları ('(I)') ve Türkiye satırı atlanır,
    '(toplam)' satırları il olarak alınır."""
    rows = list(csv.DictReader(open(PAKET / f'{ad}.csv', encoding='utf-8')))
    il_kolon = il_kolon or next(c for c in rows[0] if norm(c) in ('il', 'iladi'))
    toplam_kolon = toplam_kolon or next(c for c in rows[0] if norm(c) in ('toplam', 'gecerlioytoplami'))
    out = {}
    for r in rows:
        ad_ = r[il_kolon]
        if 'rkiye' in ad_.lower() or 'RKİYE' in ad_ or re.search(r'\((I|II|III)\)', ad_):
            continue
        il = norm(re.sub(r'\(.*\)', '', ad_))
        tot = fnum(r[toplam_kolon])
        if not tot:
            continue
        d = {h: sum(fnum(r[c]) or 0.0 for c in cs) for h, cs in kolonlar.items()}
        d['diger'] = max(0.0, tot - sum(d.values()))
        out[il] = d
    if len(out) != 81:
        raise SystemExit(f'{ad}: {len(out)} il')
    return out


def paylar(d, kolonlar):
    t = sum(d[k] for k in kolonlar)
    return [d[k] / t for k in kolonlar]
