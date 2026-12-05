"""Uygulama motorunun (src/engine/akis.ts, taban.ts `yapisal`) saf Python kopyası ve geri test yardımcıları.

Saf standart kütüphane. Matrisler satır listesi: p[i][k] (bölge i, parti k), paylar oran (toplam 1).
TS ile birebir: akis() = akis(), yeniden_merkezle() = yenidenMerkezle(), yapisal() = yapisal()
(η'li bölünme dahil). Fark: yurt dışı satırı yok (geri testte yurt dışı ayrıca eklenir).
"""
import math

KAPPA = 0.02
KIRPMA = 0.98


def logit(p, e=1e-6):
    p = min(max(p, e), 1 - e)
    return math.log(p / (1 - p))


def expit(x):
    if x > 35:
        return 1.0
    if x < -35:
        return 0.0
    return 1 / (1 + math.exp(-x))


def ulusal(p, w):
    W = sum(w)
    K = len(p[0])
    return [sum(w[i] * p[i][k] for i in range(len(p))) / W for k in range(K)]


def yeniden_merkezle(p, w, T, tur=30):
    """Çarpımsal (IPF benzeri) ulusal kalibrasyon; sıfırları korur. Yerinde değiştirir ve döndürür."""
    I, K = len(p), len(T)
    W = sum(w)
    for _ in range(tur):
        N = [sum(w[i] * p[i][k] for i in range(I)) / W for k in range(K)]
        for i in range(I):
            row = [p[i][k] * T[k] / N[k] if N[k] > 0 else 0.0 for k in range(K)]
            s = sum(row)
            p[i] = [v / s for v in row] if s > 0 else row
    return p


def akis(p, w, T, theta=None):
    """Genelleştirilmiş geçiş modeli (Electoral Calculus TM); theta=None → θ=0."""
    I, K = len(p), len(T)
    theta = theta or [0.0] * K
    W = sum(w)
    B = [sum(w[i] * p[i][k] for i in range(I)) / W for k in range(K)]
    kazanan = [k for k in range(K) if T[k] - B[k] > 1e-12]
    kaybeden = [k for k in range(K) if T[k] - B[k] < -1e-12]
    G = sum(T[k] - B[k] for k in kazanan)
    out = [row[:] for row in p]
    if G <= 1e-12:
        return out
    F = {(j, k): (B[j] - T[j]) * (T[k] - B[k]) / G for j in kaybeden for k in kazanan}
    a = None
    if any(theta[k] != 0 for k in kazanan):
        a = [[1.0 if theta[k] == 0 else ((p[i][k] + KAPPA) / (B[k] + KAPPA)) ** theta[k] for k in range(K)]
             for i in range(I)]
        D = {(j, k): sum(w[i] * p[i][j] * a[i][k] for i in range(I)) / W for j in kaybeden for k in kazanan}
    else:
        D = {(j, k): B[j] for j in kaybeden for k in kazanan}
    kirpildi = False
    for i in range(I):
        for j in kaybeden:
            pj = p[i][j]
            if pj <= 0:
                continue
            akim = {}
            for k in kazanan:
                d = D[(j, k)]
                if d > 0:
                    akim[k] = F[(j, k)] * pj * (a[i][k] if a else 1.0) / d
            cikis = sum(akim.values())
            olcek = 1.0
            if cikis > KIRPMA * pj:
                olcek = KIRPMA * pj / cikis
                kirpildi = True
            for k, f in akim.items():
                out[i][k] += f * olcek
                out[i][j] -= f * olcek
    if kirpildi:
        yeniden_merkezle(out, w, T, 5)
    return out


def yapisal(q, kolonlar, w, kurallar, T, egim=None):
    """2023 tabanı yerine herhangi bir taban seçimiyle `yapisal` (taban.ts).

    q: I × K0 taban payları, kolonlar: K0 kolon adı.
    kurallar: hedef parti sırasıyla dict listesi:
      {'tur': 'mevcut', 'kolon': [ad, ...]}   (birden çok kolon = birleşme, toplanır)
      {'tur': 'bolunme', 'kaynak': ad}         (aynı kaynağı paylaşan kardeşler, φ = hedef oranı)
      {'tur': 'yeni', 'duz': ω0, 'donorler': {ad: ωj}}
      {'tur': 'kalan'}
    egim: {hedef_indeks: η} bölünmede φ_i ∝ φ·((q+0,02)/(B+0,02))^η
    """
    I, K = len(q), len(kurallar)
    egim = egim or {}
    ci = {c: n for n, c in enumerate(kolonlar)}
    W = sum(w)
    B0 = [sum(w[i] * q[i][c] for i in range(I)) / W for c in range(len(kolonlar))]
    p = [[0.0] * K for _ in range(I)]
    atanmis = set()
    kardes = {}
    for k, r in enumerate(kurallar):
        if r['tur'] == 'mevcut':
            atanmis.update(ci[c] for c in r['kolon'])
        elif r['tur'] == 'bolunme':
            atanmis.add(ci[r['kaynak']])
            kardes.setdefault(r['kaynak'], []).append(k)
    kalan = [c for c in range(len(kolonlar)) if c not in atanmis]
    for k, r in enumerate(kurallar):
        if r['tur'] == 'mevcut':
            for i in range(I):
                p[i][k] = sum(q[i][ci[c]] for c in r['kolon'])
        elif r['tur'] == 'kalan':
            for i in range(I):
                p[i][k] = sum(q[i][c] for c in kalan)
    for kaynak, uyeler in kardes.items():
        c = ci[kaynak]
        tT = sum(T[k] for k in uyeler)
        phi = [T[k] / tT if tT > 0 else 1 / len(uyeler) for k in uyeler]
        eta = [egim.get(k, 0.0) for k in uyeler]
        if all(e == 0 for e in eta):
            for i in range(I):
                for u, k in enumerate(uyeler):
                    p[i][k] = q[i][c] * phi[u]
        else:
            g = [[0.0] * len(uyeler) for _ in range(I)]
            for u in range(len(uyeler)):
                pay = 0.0
                for i in range(I):
                    v = q[i][c]
                    g[i][u] = phi[u] * ((v + 0.02) / (B0[c] + 0.02)) ** eta[u]
                    pay += w[i] * v * g[i][u] / W
                f = phi[u] * B0[c] / pay if pay > 0 else 0.0
                for i in range(I):
                    g[i][u] *= f
            for i in range(I):
                s = sum(g[i])
                for u, k in enumerate(uyeler):
                    p[i][k] = q[i][c] * g[i][u] / s if s > 0 else q[i][c] * phi[u]
    yeniler = [k for k, r in enumerate(kurallar) if r['tur'] == 'yeni']
    if yeniler:
        yeni_pay = [0.0] * I
        for k in yeniler:
            r = kurallar[k]
            don = [(ci[d], a) for d, a in r['donorler'].items()]
            tA = r['duz'] + sum(a for _, a in don)
            for i in range(I):
                prof = r['duz'] + sum(a * q[i][c] / B0[c] for c, a in don if B0[c] > 0)
                p[i][k] = T[k] * prof / tA
                yeni_pay[i] += p[i][k]
        for i in range(I):
            y = yeni_pay[i]
            if y > 0.95:
                for k in yeniler:
                    p[i][k] *= 0.95 / y
                y = 0.95
            for k in range(K):
                if kurallar[k]['tur'] != 'yeni':
                    p[i][k] *= 1 - y
    return p


# ---------------------------------------------------------------- D'Hondt (2023 kuralı: ittifak yalnız barajda)

def dhondt(oylar, n):
    s = [0] * len(oylar)
    for _ in range(n):
        k = max(range(len(oylar)), key=lambda j: oylar[j] / (s[j] + 1))
        s[k] += 1
    return s


def sandalyeler(p, gecerli, yd, mv, uygun):
    """p: I×K yurt içi pay; gecerli: bölge yurt içi geçerli oy; yd: K yurt dışı oyu;
    mv: bölge sandalye; uygun: K bool (barajı geçen). Yurt dışı kuralı: yd[k]·gecerli[i]/Σgecerli."""
    G = sum(gecerli)
    out = []
    for i in range(len(p)):
        oy = [(p[i][k] * gecerli[i] + yd[k] * gecerli[i] / G) if uygun[k] else 0.0 for k in range(len(yd))]
        out.append(dhondt(oy, mv[i]))
    return out


# ---------------------------------------------------------------- küçük doğrusal cebir (ridge için)

def coz(A, b):
    """Gauss eliminasyonu (kısmi pivot)."""
    n = len(A)
    M = [A[r][:] + [b[r]] for r in range(n)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        M[c], M[piv] = M[piv], M[c]
        if abs(M[c][c]) < 1e-14:
            continue
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]
                if f:
                    for j in range(c, n + 1):
                        M[r][j] -= f * M[c][j]
    return [M[r][n] / M[r][r] if abs(M[r][r]) > 1e-14 else 0.0 for r in range(n)]


def ridge(X, y, wt, lam):
    """Ağırlıklı ridge: kesişim cezasız. X: n×p (standartlaştırılmış), döner (b0, b)."""
    n, pp = len(X), len(X[0]) if X else 0
    Z = [[1.0] + X[i] for i in range(n)]
    A = [[sum(wt[i] * Z[i][a] * Z[i][b] for i in range(n)) for b in range(pp + 1)] for a in range(pp + 1)]
    sw = sum(wt)
    for a in range(1, pp + 1):
        A[a][a] += lam * sw
    rhs = [sum(wt[i] * Z[i][a] * y[i] for i in range(n)) for a in range(pp + 1)]
    beta = coz(A, rhs)
    return beta[0], beta[1:]
