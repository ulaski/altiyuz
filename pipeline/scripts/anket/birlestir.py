"""Wikipedia ve siyasetmarkt anketlerini birleştirir, elle düzeltmeleri uygular ve doğrular.

- Çift kayıt: aynı şirket ve siyasetmarkt tarihi Wikipedia saha bitişinin −3 … +10 günü içinde.
  Wikipedia değerleri öncelikli (saha tarihi ve kararsız bilgisi var); siyasetmarkt'tan yalnızca bağlantı alınır.
- `data/anketler/elle.json`: dışlamalar, düzeltmeler ve elle eklenen anketler en son uygulanır.
- Doğrulama hataları birleştirmeyi durdurur; uyarılar PR açıklamasına yazılır.
"""
import datetime as dt

from sirketler import BILINEN, anahtar

CIFT_GUN = 10
# AKP değerleri bu kadar puandan çok ayrışıyorsa kayıtlardan biri kararsız dağıtılmadan yazılmış olabilir; küçük fark
# yuvarlamadan ya da 'diğer'in hesaba katılıp katılmamasından gelir (İm Global, Kasım 2026: 28,6 / 28,09)
TABAN_FARKI = 1
# 'Diğer' bundan büyükse kaynakta eksik parti ya da dağıtılmamış kararsız olabilir
DIGER_ESIK = 8


def _gun(s: str) -> dt.date:
    return dt.date.fromisoformat(s)


def orta_tarih(a: dict) -> dt.date:
    """Anketin temsil ettiği gün: saha ortası; yalnızca ay biliniyorsa 15'i; yalnızca yayın tarihi varsa −3 gün."""
    e = _gun(a['bitis'])
    if a['hassasiyet'] == 'day' and a.get('baslangic'):
        s = _gun(a['baslangic'])
        return s + (e - s) / 2
    if a['hassasiyet'] == 'month':
        return e.replace(day=15)
    return e - dt.timedelta(days=3)


def kimlik(a: dict) -> str:
    return f"{a['sirket']}|{a['bitis']}"


def birlestir(
    wiki: list[dict], sm: list[dict], elle: dict, baslangic: dt.date
) -> tuple[list[dict], list[str], list[str]]:
    """baslangic: son yapısal kırılma; daha eski anketler ortalamaya girmediği için atılır."""
    hatalar: list[str] = []
    uyarilar: list[str] = []
    for a in wiki + sm:
        a['sirket'] = anahtar(a['sirketAd'])
    anketler = [dict(a) for a in wiki]
    for x in sm:
        # siyasetmarkt aynı anketi farklı haber bağlantılarıyla birden çok kez listeleyebiliyor: aynı şirket ve
        # yayın günü tek anket sayılır, ilk kayıt kalır
        if any(a['kaynak'] == 'siyasetmarkt' and kimlik(a) == kimlik(x) for a in anketler):
            continue
        d = _gun(x['bitis'])
        es = None
        for a in anketler:
            if a['kaynak'] != 'wikipedia' or a['sirket'] != x['sirket']:
                continue
            e = _gun(a['bitis'])
            if -3 <= (d - e).days <= CIFT_GUN or (a['hassasiyet'] == 'month' and a['bitis'][:7] == x['bitis'][:7]):
                es = a
                break
        if es:
            ak, bk = es['oylar'].get('akp'), x['oylar'].get('akp')
            if ak is not None and bk is not None and abs(ak - bk) > 0.25 and orta_tarih(es) >= baslangic:
                uyarilar.append(f"{x['sirketAd']} ({x['bitis']}): Wikipedia ile siyasetmarkt AKP değeri farklı ({ak} / {bk})")
            es['url'] = es.get('url') or x['url']
            # Vikipedi'de sütunu olmayan parti (BBP) orada 'diğer'in içinde; siyasetmarkt'ta ayrı ölçülmüşse oradan
            # alınıp 'diğer'den düşülür. AKP değerleri uzaksa iki kayıt aynı tabanda değildir, dokunulmaz
            if ak is not None and bk is not None and abs(ak - bk) <= TABAN_FARKI:
                for p, v in x['oylar'].items():
                    if es['oylar'].get(p) is None and v is not None and v <= (es['oylar'].get('diger') or 0):
                        es['oylar'][p] = v
                        es['oylar']['diger'] = round(es['oylar']['diger'] - v, 2)
            # Vikipedi'de yalnız ay yazıyorsa (ör. "Aralık") siyasetmarkt'ın yayın günü daha kesin; ay sonu
            # varsaymak içinde bulunulan ayın anketini geleceğe tarihliyordu. Ertesi ay yayımlanan anket kendi ayında kalır
            if es['hassasiyet'] == 'month' and es['bitis'][:7] == x['bitis'][:7]:
                es.update(baslangic=None, bitis=x['bitis'], hassasiyet=x['hassasiyet'])
            continue
        anketler.append(dict(x))

    # Elle düzeltmeler
    dislama = {d['kimlik']: d.get('neden', '') for d in elle.get('dislamalar', [])}
    duzeltme = {d['kimlik']: d for d in elle.get('duzeltmeler', [])}
    sonuc = []
    for a in anketler:
        k = kimlik(a)
        if k in dislama:
            continue
        if k in duzeltme:
            a['oylar'].update(duzeltme[k].get('oylar', {}))
            for alan in ('orneklem', 'url', 'baslangic', 'bitis'):
                if alan in duzeltme[k]:
                    a[alan] = duzeltme[k][alan]
        sonuc.append(a)
    for e in elle.get('eklemeler', []):
        a = {'kaynak': 'elle', 'yakinlik': None, 'kararsizDagitildi': False, 'hassasiyet': 'day', **e}
        a['sirket'] = anahtar(a['sirketAd'])
        # Aynı anket sonradan Vikipedi ya da siyasetmarkt'a girdiyse iki kez sayılmasın: kaynaktaki kayıt kalır
        d = _gun(a['bitis'])
        es = next(
            (x for x in anketler if x['sirket'] == a['sirket'] and -CIFT_GUN <= (d - _gun(x['bitis'])).days <= CIFT_GUN),
            None,
        )
        if es:
            uyarilar.append(
                f"{a['sirketAd']} ({a['bitis']}): elle eklenen anket {es['kaynak']} kaynağında da var ({es['bitis']}); "
                "kaynaktaki kullanıldı, elle.json'dan silinebilir"
            )
            continue
        sonuc.append(a)

    # Kırılmadan önceki anketler (ör. "Özel parti kurarsa" senaryo anketleri) kullanılmaz
    sonuc = [a for a in sonuc if orta_tarih(a) >= baslangic]

    # Doğrulama
    bugun = dt.date.today()
    for a in sonuc:
        ad = f"{a['sirketAd']} ({a['bitis']})"
        try:
            if _gun(a['bitis']) > bugun + dt.timedelta(days=1):
                hatalar.append(f'{ad}: tarih gelecekte')
        except ValueError:
            hatalar.append(f'{ad}: tarih okunamadı')
            continue
        for p, v in a['oylar'].items():
            if not 0 <= v <= 60:
                hatalar.append(f'{ad}: {p} değeri aralık dışında ({v})')
        toplam = sum(a['oylar'].values())
        if a['oylar'] and not 85 <= toplam <= 103:
            uyarilar.append(f'{ad}: toplam {toplam:.1f}, 100\'e ölçeklenecek')
        diger = a['oylar'].get('diger') or 0
        if diger > DIGER_ESIK and orta_tarih(a) >= baslangic:
            uyarilar.append(f"{ad}: 'diğer' %{diger:.1f}; kaynakta eksik parti ya da dağıtılmamış kararsız olabilir")
        if a['sirket'] not in BILINEN:
            uyarilar.append(f"{ad}: tanınmayan şirket adı \"{a['sirketAd']}\" (takma ad tablosuna eklenmeli mi?)")
    sonuc.sort(key=lambda a: (a['bitis'], a['sirket']), reverse=True)
    return sonuc, hatalar, sorted(set(uyarilar))
