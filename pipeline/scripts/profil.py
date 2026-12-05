"""Seçim bölgesi profili: arayüz özeti, benzer bölgeler ve aday gösterilmeyen bölgeler için gizli oy tahmini.

Girdi: data/raw/profil/bolge_profili.csv (87 bölge × demografik/sosyoekonomik değişken, 2018/2023/2025;
tanımlar profil_meta.csv'de, üretim docs/arastirma/scripts-profil/, rapor docs/arastirma/bolge-profili-veri-raporu.md).

Gizli oy modeli (docs/arastirma/scripts-model/gizli_oy_cv.py): partinin 2023'te aday gösterdiği bölgelerde
logit(pay) ~ 11 profil değişkeni (2023, z-skoru) ridge regresyonu; aday göstermediği bölgelere uygulanır.
Birini-dışarıda-bırak doğrulamada Zafer'in hatası 0,80 → 0,39 puana iner; TİP'te bugünkü NUTS-1 oranıyla
ortalaması en iyisidir (oy ağırlıklı hata 0,83 → 0,74). Karışım ağırlığı varsayimlar.json'dadır.
"""
import csv
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
PROFIL = ROOT / 'data' / 'raw' / 'profil' / 'bolge_profili.csv'

# Gizli oy modelinin değişkenleri (2023 değerleri; yoğunluk logaritmik)
MODEL = ['egt_univ_2023', 'p18_24_2023', 'p65_2023', 'emekli_toplam_pay_2023', 'hane_buyuklugu_2023',
         'kayit_ayni_il_2023', 'sege2022_ilce_ort', 'yogunluk_2023', 'sgk_4a_pay_2023', 'bkd_tarim_payi_2023',
         'kurt_mutlu_1965_1990']
RIDGE = 0.3

# Benzer bölgeler: z-skoru uzayında en yakın üç bölge (2025)
BENZER = ['egt_univ_2025', 'p18_24_2025', 'p65_2025', 'hane_buyuklugu_2025', 'kayit_ayni_il_2025',
          'sege2022_ilce_ort', 'yogunluk_2025', 'sgk_4a_pay_2025', 'bkd_tarim_payi_2025', 'kurt_mutlu_1965_1990']


def oku() -> dict:
    with open(PROFIL, encoding='utf-8', newline='') as f:
        return {r['id']: r for r in csv.DictReader(f)}


def _deger(r: dict, c: str) -> float:
    v = float(r[c])
    return math.log(v) if c.startswith('yogunluk') else v


def _zskor(prof: dict, ids: list, cols: list) -> dict:
    X = {i: [_deger(prof[i], c) for c in cols] for i in ids}
    for j in range(len(cols)):
        col = [X[i][j] for i in ids]
        m = sum(col) / len(col)
        s = math.sqrt(sum((v - m) ** 2 for v in col) / len(col)) or 1.0
        for i in ids:
            X[i][j] = (X[i][j] - m) / s
    return X


def _coz(A: list, b: list) -> list:
    """Gauss eleme (kısmi pivot)."""
    n = len(b)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[p] = M[p], M[c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            for k in range(c, n + 1):
                M[r][k] -= f * M[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (M[r][n] - sum(M[r][k] * x[k] for k in range(r + 1, n))) / M[r][r]
    return x


def _ridge(X: list, y: list, lam: float) -> tuple:
    """Ridge regresyonu, kesişim cezasız (docs/arastirma/scripts-model/motor.py ile aynı)."""
    n, p = len(X), len(X[0])
    Z = [[1.0] + x for x in X]
    A = [[sum(Z[i][a] * Z[i][b] for i in range(n)) for b in range(p + 1)] for a in range(p + 1)]
    for a in range(1, p + 1):
        A[a][a] += lam * n
    beta = _coz(A, [sum(Z[i][a] * y[i] for i in range(n)) for a in range(p + 1)])
    return beta[0], beta[1:]


def gizli_oy(prof: dict, pay: dict) -> dict:
    """pay: bölge → partinin 2023 yurt içi payı. Döner: aday gösterilmeyen bölge → tahmini pay."""
    ids = sorted(pay)
    X = _zskor(prof, ids, MODEL)
    girdi = [i for i in ids if pay[i] > 0]
    lg = lambda p: math.log(p / (1 - p))
    b0, b = _ridge([X[i] for i in girdi], [lg(pay[i]) for i in girdi], RIDGE)
    return {i: 1 / (1 + math.exp(-(b0 + sum(x * y for x, y in zip(b, X[i]))))) for i in ids if pay[i] <= 0}


def benzer_bolgeler(prof: dict, ids: list, n: int = 3) -> dict:
    X = _zskor(prof, ids, BENZER)
    d = lambda a, b: sum((x - y) ** 2 for x, y in zip(X[a], X[b]))
    return {i: sorted((j for j in ids if j != i), key=lambda j: d(i, j))[:n] for i in ids}


def ozet(r: dict) -> dict:
    """Arayüz için 2025 profil özeti (paylar 0–1)."""
    f = lambda c: round(float(r[c]), 4)
    return {
        # 18+ nüfus içinde: 18–24, 25–34, 35–44, 45–54, 55+
        'yas': [f('p18_24_2025'), f('p25_34_2025'), f('p35_44_2025'), f('p45_54_2025'),
                round(float(r['p55_64_2025']) + float(r['p65_2025']), 4)],
        # 25+ nüfus içinde (bilinmeyen hariç): ilkokul ve altı, ortaokul, lise, yükseköğretim
        'egitim': [f('egt_ilkokul_alti_2025'), f('egt_ortaokul_2025'), f('egt_lise_2025'), f('egt_univ_2025')],
        'p65': f('p65_2025'),
        'ogrenci': f('ogrenci_pay_2025'),
        'emekli': f('emekli_toplam_pay_2025'),          # il değeri
        'gocmen': round(1 - float(r['kayit_ayni_il_2025']), 4),
        'sege': round(float(r['sege2022_ilce_ort']), 3),
        'yogunluk': round(float(r['yogunluk_2025']), 1),
    }


def ortalama(prof: dict, ids: list) -> dict:
    """Türkiye ortalaması: 18+ nüfusla ağırlıklı (eğitim için yaklaşık)."""
    w = {i: float(prof[i]['nufus18_2025']) for i in ids}
    W = sum(w.values())
    oz = {i: ozet(prof[i]) for i in ids}
    sonuc = {}
    for k, v in oz[ids[0]].items():
        if k in ('sege', 'yogunluk'):
            continue
        if isinstance(v, list):
            sonuc[k] = [round(sum(w[i] * oz[i][k][j] for i in ids) / W, 4) for j in range(len(v))]
        else:
            sonuc[k] = round(sum(w[i] * oz[i][k] for i in ids) / W, 4)
    return sonuc
