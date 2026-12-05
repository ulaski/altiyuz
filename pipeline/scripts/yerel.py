"""2024 yerel seçimi meclis oyundan bölge oranı (taban eğimi için).

Geri test (docs/arastirma/yerel-geri-test-raporu.md): 2018 + 2019 meclis → 2023'te genel bir "meclis oyuna doğru
eğ" düzeltmesi işe yaramadı; yalnız HDP → YSP'de oran karışımı bölge hatasını 1,83'ten 0,85 puana indirdi
(2014 → 2015 testinde de aynı yönde). Bu modül o oranı 2023 → 2024 için hesaplar:

    r_b = (parti24 / geçerli24)_S / (kolon23 / geçerli23)_S

S, bölgede partinin 2024'te meclis listesi verdiği (oyu > 0) ilçeler ("eşleşik" kip; stratejik aday
çıkarmamayı ayıklar). Bu ilçeler bölgenin 2023 geçerli oyunun %50'sinden azını kapsıyorsa oran yok.
Motor oranı q' = (1 − λ)·q + λ·ρ·q·r biçiminde uygular (src/engine/taban.ts).

Girdi: data/raw/yerel2024/ilce.csv (meclis: büyükşehirde belediye meclisi, öteki illerde il genel meclisi) ve
data/raw/secim_sonuclari_2023_2018.csv (2023 ilçe sonuçları, yüzde).
"""
import csv
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
ILCE24 = ROOT / 'data' / 'raw' / 'yerel2024' / 'ilce.csv'
ILCE23 = ROOT / 'data' / 'raw' / 'secim_sonuclari_2023_2018.csv'
KAPSAMA = 0.5


def _norm(s: str) -> str:
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def _ilce23(kolon: str) -> dict:
    """(il, ilçe) → (parti oyu, geçerli oy), 2023 yurt içi."""
    out = {}
    with open(ILCE23, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            il, ilce = r['sehir'].strip(), _norm(r['ilce'])
            if ilce == 'merkez':  # 2023 CSV 'MERKEZ', YSK '<İL> MERKEZ'
                ilce = il + 'merkez'
            if ilce == 'eyup':
                ilce = 'eyupsultan'
            g = float(r['gecerli_oy_sayisi_2023'] or 0)
            if g <= 0 or g > 5e6:  # il toplamı satırları
                continue
            out[(il, ilce)] = (float(r[kolon] or 0) / 100 * g, g)
    return out


def _ilce24(parti: str) -> dict:
    """(il, ilçe) → (bölge, parti oyu, geçerli oy), 2024 meclis."""
    out = {}
    with open(ILCE24, encoding='utf-8', newline='') as f:
        for r in csv.DictReader(f):
            if r['tur'] != 'meclis':
                continue
            k = (r['il'], _norm(r['ilce']))
            d = out.setdefault(k, [r['bolge_id'], 0, int(r['gecerli'])])
            if r['parti'] == parti:
                d[1] += int(r['oy'])
    return out


def oran(parti24: str, kolon23: str) -> tuple[dict, list]:
    """Döner: ({bölge: r}, eşleşmeyen 2024 ilçeleri). Kapsaması yetersiz bölge sözlükte yoktur."""
    i23, i24 = _ilce23(kolon23), _ilce24(parti24)
    eslesmeyen = sorted(k for k in i24 if k not in i23)
    t = {}
    for k, (b, v24, g24) in i24.items():
        if k not in i23:
            continue
        v23, g23 = i23[k]
        d = t.setdefault(b, [0.0, 0.0, 0.0, 0.0, 0.0])  # v24, g24, v23, g23 (listeli) ve g23 (bütün)
        d[4] += g23
        if v24 > 0:
            d[0] += v24
            d[1] += g24
            d[2] += v23
            d[3] += g23
    r = {b: (d[0] / d[1]) / (d[2] / d[3]) for b, d in t.items() if d[2] > 0 and d[3] / d[4] >= KAPSAMA}
    return r, eslesmeyen
