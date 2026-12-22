"""Anket ortalaması: şirket puanı × örneklem × aynı şirket cezası ağırlıkları, ev etkisi düzeltmesi,
yerel düzey Kalman filtresi + RTS düzleştiricisi. Yöntem ve parametreler: docs/arastirma/anket-raporu.md §4.
"""
import datetime as dt
import math
import statistics as st

from birlestir import orta_tarih
from sirketler import IC_ANKET

PARAMETRE = dict(
    yari_omur=21,          # yedek yöntem (üstel ağırlıklı ortalama) yarı ömrü, gün
    pencere=120,           # yedek yöntem geriye bakış, gün
    n_ref=1500, n_tavan=5000, n_eksik=1200,
    deff=1.5,              # örnekleme varyansı için tasarım etkisi
    puansiz=0.79,          # 2023 puanı olmayan şirketin puanı
    puan_ussu=0.5,         # çarpan = puan^0,5: puan tek seçime dayandığı için şirket farkları daraltılır (v2.3)
    ic_anket=0.5,          # parti iç anketi / toplayıcının kendi anketi
    ay_cezasi=0.8,         # yalnızca ayı bilinen anket
    p0_sd=5.0,             # kırılmadaki durum SD'si
    cift_pencere=30,       # aynı şirket cezası penceresi, gün
    tur=4,                 # ev etkisi yinelemesi
    en_az_anket=5,
)


def ev_onsel_sd(m: float) -> float:
    return 0.5 + 0.12 * m


def gunluk_sd(m: float) -> float:
    # Eğilimin günlük oynama payı. Katsayı 0,20: kırılma sonrası anketlerde bir sonraki anketi en iyi öngören
    # değer (öngörü olabilirliği 0,5–6 aralığında en yüksek 2 katta). Araştırmadaki 0,10, CHP'nin
    # Temmuz–Ekim 2026 düşüşünü 1–1,5 ay geriden izliyordu.
    return 0.20 * math.sqrt(max(m, 1.0) / 25.0)


def hazirla(anketler: list[dict], puanlar: dict[str, float], partiler: list[str], bugun: dt.date, kirilma: dt.date):
    hazir = []
    for a in anketler:
        t = orta_tarih(a)
        if t < kirilma or t > bugun or a['sirket'] == 'CHP_IC':
            continue
        oy = {p: a['oylar'].get(p) for p in partiler + ['diger']}
        toplam = sum(v for v in oy.values() if v is not None)
        if toplam <= 0:
            continue
        if abs(toplam - 100) > 0.5:
            oy = {p: (v * 100 / toplam if v is not None else None) for p, v in oy.items()}
        rw = puanlar.get(a['sirket'], PARAMETRE['puansiz']) ** PARAMETRE['puan_ussu']
        if a['sirket'] in IC_ANKET:
            rw = min(rw, PARAMETRE['ic_anket'])
        if a['hassasiyet'] == 'month':
            rw *= PARAMETRE['ay_cezasi']
        n = min(a.get('orneklem') or PARAMETRE['n_eksik'], PARAMETRE['n_tavan'])
        hazir.append({'a': a, 'firma': a['sirket'], 't': t, 'n': n, 'rw': rw, 'oy': oy,
                      'sw': math.sqrt(n / PARAMETRE['n_ref'])})
    hazir.sort(key=lambda q: q['t'])
    for q in hazir:
        q['k'] = sum(1 for o in hazir if o['firma'] == q['firma'] and abs((o['t'] - q['t']).days) <= PARAMETRE['cift_pencere'])
    return hazir


def gozlem_varyansi(m: float, q: dict, ns_var: float) -> float:
    """Gözlem varyansı R = (örnekleme varyansı + örneklem dışı varyans) × √k / şirket puanı
    (docs/arastirma/anket-raporu.md §4). Puan ve aynı şirket cezası (k: 30 gün içinde aynı şirketin anket sayısı)
    toplam varyansı ölçekler; yalnızca örnekleme kısmını ölçeklemek, örneklem dışı varyansı büyük partilerde
    şirket puanının etkisini sulandırırdı."""
    orn = max(m, 0.5) * (100 - m) / q['n'] * PARAMETRE['deff']
    return (orn + ns_var) * math.sqrt(q['k']) / q['rw']


def kalman_rts(gozlem, bas: dt.date, son: dt.date, m: float):
    gun = (son - bas).days + 1
    q = gunluk_sd(m) ** 2
    gune = {}
    for d, y, R in gozlem:
        gune.setdefault((d - bas).days, []).append((y, R))
    ilk = [y for d, y, _ in gozlem if (d - bas).days <= 14] or [y for _, y, _ in gozlem]
    x, P = st.mean(ilk), PARAMETRE['p0_sd'] ** 2
    xf, Pf, xp, Pp = [], [], [], []
    for i in range(gun):
        if i > 0:
            P += q
        xp.append(x)
        Pp.append(P)
        for y, R in gune.get(i, []):
            K = P / (P + R)
            x += K * (y - x)
            P *= 1 - K
        xf.append(x)
        Pf.append(P)
    xs, Ps = xf[:], Pf[:]
    for i in range(gun - 2, -1, -1):
        C = Pf[i] / Pp[i + 1]
        xs[i] = xf[i] + C * (xs[i + 1] - xp[i + 1])
        Ps[i] = Pf[i] + C * C * (Ps[i + 1] - Pp[i + 1])
    return xs, Ps, xf, Pf


def ortala(anketler, puanlar, partiler, bugun: dt.date, kirilma: dt.date) -> dict:
    hazir = hazirla(anketler, puanlar, partiler, bugun, kirilma)
    firmalar = sorted({q['firma'] for q in hazir})
    ev = {f: {p: 0.0 for p in partiler} for f in firmalar}
    ns_var = {p: 1.0 for p in partiler}

    def egilim_hesapla():
        sonuc = {}
        for p in partiler:
            degerler = [q['oy'][p] for q in hazir if q['oy'][p] is not None]
            if len(degerler) < PARAMETRE['en_az_anket']:
                continue
            m = st.mean(degerler)
            gozlem = [(q['t'], q['oy'][p] - ev[q['firma']][p], gozlem_varyansi(m, q, ns_var[p]))
                      for q in hazir if q['oy'][p] is not None]
            sonuc[p] = (*kalman_rts(gozlem, kirilma, bugun, m), m)
        return sonuc

    for _ in range(PARAMETRE['tur']):
        egilim = egilim_hesapla()
        yeni = {f: {} for f in firmalar}
        for p, (xs, _Ps, _xf, _Pf, m) in egilim.items():
            tau2 = ev_onsel_sd(m) ** 2
            pay = {f: 0.0 for f in firmalar}
            payda = {f: 1 / tau2 for f in firmalar}
            kare, orn_top, say = 0.0, 0.0, 0
            for q in hazir:
                y = q['oy'][p]
                if y is None:
                    continue
                mu = xs[(q['t'] - kirilma).days]
                orn = max(m, 0.5) * (100 - m) / q['n'] * PARAMETRE['deff']
                R = gozlem_varyansi(m, q, ns_var[p])
                pay[q['firma']] += (y - mu) / R
                payda[q['firma']] += 1 / R
                e = y - mu - ev[q['firma']][p]
                kare += e * e
                orn_top += orn
                say += 1
            h = {f: pay[f] / payda[f] for f in firmalar}
            # Merkezleme (tüm şirketler çapası): puan × min(anket sayısı, 3) ağırlıklı ortalama 0
            w = {f: max(q['rw'] for q in hazir if q['firma'] == f)
                 * min(3, sum(1 for q in hazir if q['firma'] == f and q['oy'][p] is not None)) for f in firmalar}
            c = sum(h[f] * w[f] for f in firmalar) / sum(w.values())
            for f in firmalar:
                yeni[f][p] = h[f] - c
            if say > 5:
                ns_var[p] = max(0.25, kare / say - orn_top / say)
        ev = {f: {p: yeni[f].get(p, 0.0) for p in partiler} for f in firmalar}
    # Son eğilim, yayımlanan (son yinelemenin) ev etkileriyle
    egilim = egilim_hesapla()

    T = (bugun - kirilma).days
    sonuc = {}
    uyarilar = []
    for p, (xs, Ps, xf, Pf, m) in egilim.items():
        # Yedek yöntem (sağlama): üstel ağırlıklı ortalama
        pay = payda = 0.0
        for q in hazir:
            y = q['oy'][p]
            yas = (bugun - q['t']).days
            if y is None or yas > PARAMETRE['pencere']:
                continue
            w = q['rw'] * q['sw'] * 0.5 ** (yas / PARAMETRE['yari_omur']) / math.sqrt(q['k'])
            pay += w * (y - ev[q['firma']][p])
            payda += w
        yedek = pay / payda if payda else float('nan')
        hv = [ev[f][p] for f in firmalar if any(q['firma'] == f and q['oy'][p] is not None for q in hazir)]
        capa_sd = st.pstdev(hv) / math.sqrt(len(hv)) if len(hv) > 1 else 0.0
        sonuc[p] = {
            'ort': xf[T],
            'sd': math.sqrt(Pf[T] + capa_sd ** 2),
            'otuzGunOnce': xs[T - 30] if T >= 30 else None,
            'seri': [(xs[i], math.sqrt(Ps[i])) for i in range(T + 1)],
            'yedek': yedek,
        }
        if abs(yedek - xf[T]) > 1:
            uyarilar.append(f'{p}: Kalman ({xf[T]:.1f}) ile yedek yöntem ({yedek:.1f}) arasında 1 puandan fazla fark')
    return {
        'partiler': sonuc,
        'ev': ev,
        'anketSayisi': {f: sum(1 for q in hazir if q['firma'] == f) for f in firmalar},
        'puan': {f: max(q['rw'] for q in hazir if q['firma'] == f) for f in firmalar},
        'kullanilan': hazir,
        'uyarilar': uyarilar,
    }
