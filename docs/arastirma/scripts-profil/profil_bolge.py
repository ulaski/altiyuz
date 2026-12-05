"""87 seçim bölgesi × demografik değişken tablosunu üretir (cikti/bolge_profili.csv) ve
korelasyon tablolarını yazar (cikti/korelasyon_degiskenler.csv, cikti/korelasyon_parti2023.csv).

Kullanım (repo kökünden):
  python3 -I docs/arastirma/scripts-profil/profil_bolge.py <medas_indirme_dizini>

Bölge tanımı: pipeline/secim_bolgeleri.json (2023 seçimi; Güdül Ankara 2'de). Büyükşehirlerde
(İstanbul, Ankara, İzmir, Bursa) değişkenler ilçe toplamlarından, öteki illerde il değerlerinden
gelir. İlçe verisi olmayan kaynaklar (SGK, işgücü, tarım, doğurganlık, kimlik) büyükşehirlerde
il değerini tüm bölgelere yazar; bunlar profil_meta.csv'de 'il_degeri' olarak işaretlidir."""
import csv, json, math, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profil_medas_oku import oku

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
C = os.path.join(REPO, 'docs/arastirma/scripts-profil/cikti')
MED = sys.argv[1]
YILLAR = [2025, 2023, 2018]

from profil_bolge_ortak import PLAKA, norm
SLUG2PLAKA = {v: k for k, v in PLAKA.items()}

B = json.load(open(os.path.join(REPO, 'public/data/bolgeler.json'), encoding='utf-8'))
BOLGELER = B['bolgeler']
TANIM = json.load(open(os.path.join(REPO, 'pipeline/secim_bolgeleri.json'), encoding='utf-8'))['bolunmus']
ILCE2BOLGE = {}
for il, d in TANIM.items():
    for no, adlar in d.items():
        for a in adlar:
            ILCE2BOLGE[(il, norm(a))] = il + no
TAKMA = {'eyup': 'eyupsultan', 'kazan': 'kahramankazan'}
METRO = set(TANIM)

def bolge_of(il_slug, ilce_ad):
    if il_slug not in METRO:
        return il_slug
    k = norm(ilce_ad); k = TAKMA.get(k, k)
    b = ILCE2BOLGE.get((il_slug, k))
    if b is None:
        raise KeyError(f'eşlenmeyen ilçe {il_slug}/{ilce_ad}')
    return b

def medas(ad):
    """MEDAS dosyasını {(birim, yil, etiket): deger} olarak döndürür. birim = bölge id'si (ilçe → bölge toplanmış)
    ya da il slug'ı (il dosyası)."""
    yol = os.path.join(MED, ad + '.csv')
    if not os.path.exists(yol):
        print('YOK:', yol); return None
    t = collections.defaultdict(float); say = collections.Counter()
    for r in oku(yol):
        if r['ilce_ad'] is None:
            birim = PLAKA[r['kod']]
        else:
            il = PLAKA.get(SLUG2PLAKA.get(norm(r['il_ad'])), None) or norm(r['il_ad'])
            birim = bolge_of(il, r['ilce_ad'])
        t[(birim, r['yil'], r['etiket'])] += r['deger'] or 0.0
        say[(birim, r['yil'], r['etiket'])] += 1
    return t

profil = collections.defaultdict(dict)   # bolge -> {degisken: deger}
meta = {}                                # degisken -> (kaynak, duzey_metro, aciklama)
def yaz(deg, kaynak, metro_duzey, aciklama):
    meta[deg] = (kaynak, metro_duzey, aciklama)

def birimler(b):
    """bölge -> (ilçe tabanlı mı, il slug)"""
    return b['il'] in METRO, b['il']

# ---------- Yaş (ADNKS, MEDAS) ----------
yi, yl = medas('yas_ilce'), medas('yas_il')
YAS5 = ['0-4', '5-9', '10-14', '15-19', '20-24', '25-29', '30-34', '35-39', '40-44', '45-49', '50-54', '55-59',
        '60-64', '65-69', '70-74', '75-79', '80-84', '85-89', '90+']
def yas_tablo(t, birim, yil):
    return {a: t.get((birim, yil, a), 0.0) for a in YAS5}
for b in BOLGELER:
    metro, il = birimler(b)
    for yil in YILLAR:
        n = yas_tablo(yi if metro else yl, b['id'] if metro else il, yil)
        top = sum(n.values())
        a18 = sum(n[a] for a in YAS5[4:]) + 0.4 * n['15-19']
        g = lambda *k: sum(n[x] for x in k)
        p = profil[b['id']]
        p[f'nufus_{yil}'] = round(top)
        p[f'nufus18_{yil}'] = round(a18)
        p[f'p18_24_{yil}'] = (0.4 * n['15-19'] + n['20-24']) / a18
        p[f'p25_34_{yil}'] = g('25-29', '30-34') / a18
        p[f'p35_44_{yil}'] = g('35-39', '40-44') / a18
        p[f'p45_54_{yil}'] = g('45-49', '50-54') / a18
        p[f'p55_64_{yil}'] = g('55-59', '60-64') / a18
        p[f'p65_{yil}'] = g(*YAS5[13:]) / a18
        p[f'p0_14_nufus_{yil}'] = g('0-4', '5-9', '10-14') / top
for k, a in [('nufus', 'ADNKS toplam nüfus (31.12)'), ('nufus18', '18+ nüfus tahmini = 20+ + 0,4×(15-19)'),
             ('p18_24', '18-24 / 18+ (18-19 = 0,4×15-19 varsayımı)'), ('p25_34', '25-34 / 18+'), ('p35_44', '35-44 / 18+'),
             ('p45_54', '45-54 / 18+'), ('p55_64', '55-64 / 18+'), ('p65', '65+ / 18+'), ('p0_14_nufus', '0-14 / toplam nüfus')]:
    yaz(k, 'TÜİK ADNKS (MEDAS)', 'ilçe', a)

# kontrol: büyükşehir ilçe toplamı = il toplamı
for il in METRO:
    for yil in YILLAR:
        s1 = sum(profil[b['id']][f'nufus_{yil}'] for b in BOLGELER if b['il'] == il)
        s2 = sum(yas_tablo(yl, il, yil).values())
        assert abs(s1 - s2) < 1, (il, yil, s1, s2)

# ---------- Eğitim (25+, Ulusal Eğitim İstatistikleri, MEDAS) ----------
ei, el = medas('egitim_ilce'), medas('egitim_il')
GRUP = {'univ': ['Yüksekokul Veya Fakülte', 'Yüksek Lisans (5 Veya 6 Yıllık Fakülteler Dahil)', 'Doktora'],
        'lise': ['Lise Ve Dengi Meslek Okulu'],
        'ortaokul': ['İlköğretim', 'Ortaokul Veya Dengi Meslek Ortaokul'],
        'ilkokul_alti': ['Okuma Yazma Bilmeyen', 'Okuma Yazma Bilen Fakat Bir Okul Bitirmeyen', 'İlkokul'],
        'okumayazma_yok': ['Okuma Yazma Bilmeyen']}
def egt(t, birim, yil):
    s = collections.defaultdict(float)
    for (bb, yy, et), v in t.items():
        if bb == birim and yy == yil:
            yas, duz = et.split(' ve ', 1)
            s[duz] += v
    return s
for b in BOLGELER:
    metro, il = birimler(b)
    for yil in YILLAR:
        s = egt(ei if metro else el, b['id'] if metro else il, yil)
        bilinen = sum(v for k, v in s.items() if k != 'Bilinmeyen')
        for g, lst in GRUP.items():
            profil[b['id']][f'egt_{g}_{yil}'] = sum(s[x] for x in lst) / bilinen
        profil[b['id']][f'egt_bilinmeyen_{yil}'] = s['Bilinmeyen'] / (bilinen + s['Bilinmeyen'])
for g, a in [('univ', 'yükseköğretim (yüksekokul/fakülte, yüksek lisans, doktora)'), ('lise', 'lise ve dengi'),
             ('ortaokul', 'ilköğretim + ortaokul ve dengi'), ('ilkokul_alti', 'ilkokul, okul bitirmeyen, okuma yazma bilmeyen'),
             ('okumayazma_yok', 'okuma yazma bilmeyen')]:
    yaz('egt_' + g, 'TÜİK Ulusal Eğitim İstatistikleri (MEDAS)', 'ilçe', f'25+ nüfusta {a} payı (bilinmeyen hariç payda)')
yaz('egt_bilinmeyen', 'TÜİK Ulusal Eğitim İstatistikleri (MEDAS)', 'ilçe', '25+ nüfusta eğitim durumu bilinmeyenlerin payı (payda tüm 25+)')

# ---------- Hane büyüklüğü ----------
hi, hl = medas('hane_ilce'), medas('hane_il')
if hl:
    nut = medas('nufus_ilce_tum')
    # ilçe hane büyüklüğü ilçe nüfusuyla hane sayısına çevrilip toplanır
    for b in BOLGELER:
        metro, il = birimler(b)
        for yil in YILLAR:
            if metro and hi:
                # hi ilçe→bölge toplanmış değer anlamsız (ortalama toplanır); ilçe bazında ayrıca okunur
                pass
            if not metro:
                v = [x for (bb, yy, et), x in hl.items() if bb == il and yy == yil]
                if v: profil[b['id']][f'hane_buyuklugu_{yil}'] = v[0]
    if hi:
        ham = oku(os.path.join(MED, 'hane_ilce.csv'))
        nn = oku(os.path.join(MED, 'nufus_ilce_tum.csv'))
        pop = {(r['kod'], r['yil']): r['deger'] for r in nn}
        hane = collections.defaultdict(float); kisi = collections.defaultdict(float)
        for r in ham:
            if not r['deger']: continue
            il = norm(r['il_ad'])
            b = bolge_of(il, r['ilce_ad'])
            if il not in METRO: continue
            n = pop.get((r['kod'], r['yil']))
            if not n: continue
            hane[(b, r['yil'])] += n / r['deger']; kisi[(b, r['yil'])] += n
        for (b, yil), h in hane.items():
            profil[b][f'hane_buyuklugu_{yil}'] = kisi[(b, yil)] / h
    yaz('hane_buyuklugu', 'TÜİK ADNKS (MEDAS)', 'ilçe' if hi else 'il', 'ortalama hanehalkı büyüklüğü (büyükşehirde ilçe nüfus/hane sayısıyla birleştirildi)')

# ---------- Nüfusa kayıtlı olunan il (göç göstergesi) ----------
ki, kl = medas('kayit_ilce'), medas('kayit_il')
# kayit_ilce: birim = ikamet bölgesi (ilçelerden), etiket = 'Nüfusa Kayıtlı Olunan İl:X'
# kayit_il : MEDAS il düzeyinde yön ters: birim (satır) = nüfusa kayıtlı il, etiket = 'İkamet Edilen İl:X'
#            (doğrulama: Ankara sütun toplamı = Ankara ilçelerinde ikamet edenlerin toplamı)
kil = collections.defaultdict(float); kil_ayni = {}
if kl:
    for (kayit, yil, et), v in kl.items():
        ikamet = norm(et.split(':')[-1])
        kil[(ikamet, yil)] += v
        if ikamet == kayit: kil_ayni[(ikamet, yil)] = v
for b in BOLGELER:
    metro, il = birimler(b)
    for yil in YILLAR:
        if metro and ki:
            tum = sum(v for (bb, yy, et), v in ki.items() if bb == b['id'] and yy == yil)
            ayni = sum(v for (bb, yy, et), v in ki.items() if bb == b['id'] and yy == yil and norm(et.split(':')[-1]) == il)
        elif not metro and kl:
            tum = kil.get((il, yil), 0); ayni = kil_ayni.get((il, yil), 0)
        else:
            continue
        if tum:
            profil[b['id']][f'kayit_ayni_il_{yil}'] = ayni / tum
            profil[b['id']][f'kayitli_nufus_{yil}'] = round(tum)
yaz('kayit_ayni_il', 'TÜİK ADNKS (MEDAS)', 'ilçe', 'nüfusu ikamet ettiği ilde kayıtlı olanların payı (TC vatandaşı; düşük = göç almış)')

# ---------- Yoğunluk (alan: geoBoundaries ADM2 / OSM) ----------
alan = {r['bolge']: float(r['km2']) for r in csv.DictReader(open(os.path.join(C, 'alan_km2.csv'))) if r['tur'] == 'bolge'}
for b in BOLGELER:
    for yil in YILLAR:
        profil[b['id']][f'yogunluk_{yil}'] = profil[b['id']][f'nufus_{yil}'] / alan[b['id']]
    profil[b['id']]['alan_km2'] = alan[b['id']]
yaz('yogunluk', 'ADNKS nüfus / geoBoundaries ADM2 alanı', 'ilçe', 'kişi/km²')
yaz('alan_km2', 'geoBoundaries ADM2 (OSM, ODbL)', 'ilçe', 'bölge yüzölçümü, km²')

# ---------- SEGE ----------
nut = oku(os.path.join(MED, 'nufus_ilce_tum.csv'))
ilce_pop = {}
for r in nut:
    ilce_pop[(norm(r['il_ad']), norm(r['ilce_ad']), r['yil'])] = r['deger'] or 0
def sege_ilce(dosya, ad_sutun, pop_yil, deg):
    top = collections.defaultdict(float); w = collections.defaultdict(float); eksik = []
    for r in csv.DictReader(open(os.path.join(C, dosya), encoding='utf-8')):
        il = r['il']; ilce = norm(r[ad_sutun]); ilce = TAKMA.get(ilce, ilce)
        if ilce == 'ondokuzmayis': ilce = '19mayis'
        n = ilce_pop.get((il, ilce, pop_yil))
        if n is None:
            # merkez ilçe adları ('Merkez' vs il adı) ve sonradan kurulan ilçeler
            alt = ilce_pop.get((il, il, pop_yil)) if ilce in ('merkez',) else None
            n = alt
        if n is None:
            eksik.append(f"{il}/{r[ad_sutun]}"); continue
        b = bolge_of(il, r[ad_sutun]) if il in METRO else il
        top[b] += n * float(r['endeks']); w[b] += n
    for b in w:
        profil[b][deg] = top[b] / w[b]
    return eksik
eks22 = sege_ilce('sege2022_ilce.csv', 'ilce', 2023, 'sege2022_ilce_ort')
eks17 = sege_ilce('sege2017_ilce.csv', 'ilce_guncel', 2018, 'sege2017_ilce_ort')
print('SEGE ilçe-nüfus eşleşmeyen:', eks22, eks17)
yaz('sege2022_ilce_ort', 'Sanayi ve Teknoloji Bak. İlçe SEGE-2022', 'ilçe', 'ilçe SEGE endeksinin 2023 ilçe nüfusuyla ağırlıklı ortalaması')
yaz('sege2017_ilce_ort', 'Sanayi ve Teknoloji Bak. İlçe SEGE-2017', 'ilçe', 'ilçe SEGE endeksinin 2018 ilçe nüfusuyla ağırlıklı ortalaması')
for dosya, deg in [('sege2025_il.csv', 'sege2025_il'), ('sege2017_il.csv', 'sege2017_il')]:
    d = {r['il']: float(r['endeks']) for r in csv.DictReader(open(os.path.join(C, dosya), encoding='utf-8'))}
    for b in BOLGELER: profil[b['id']][deg] = d[b['il']]
    yaz(deg, 'Sanayi ve Teknoloji Bak. İl SEGE', 'il_degeri', 'il SEGE endeksi (büyükşehir bölgelerinde il değeri)')

# ---------- SGK (il) ----------
sgk = {(r['il'], int(r['yil'])): r for r in csv.DictReader(open(os.path.join(C, 'calisma_sgk_il.csv'), encoding='utf-8'))}
def il18(il, yil):
    return sum(profil[b['id']][f'nufus18_{yil}'] for b in BOLGELER if b['il'] == il)
for b in BOLGELER:
    for yil in YILLAR:
        r = sgk.get((b['il'], yil))
        if not r: continue
        a = il18(b['il'], yil)
        for s in ['sgk_4a', 'sgk_4b_tarim_haric', 'sgk_4b_tarim', 'sgk_4c', 'emekli_toplam']:
            profil[b['id']][f'{s}_pay_{yil}'] = float(r[s]) / a
for s, a in [('sgk_4a', '4/a hizmet akdiyle çalışan'), ('sgk_4b_tarim_haric', '4/b esnaf (tarım hariç)'), ('sgk_4b_tarim', '4/b tarım'),
             ('sgk_4c', '4/c kamu görevlisi'), ('emekli_toplam', 'yaşlılık aylığı alan (4a+4b+4c)')]:
    yaz(s + '_pay', 'SGK İstatistik Yıllığı', 'il_degeri', f'{a} sayısı / il 18+ nüfusu')

# ---------- YÖK (ilçe; kampüs konumu) ----------
yok_il = collections.defaultdict(float); yok_disi = collections.defaultdict(float)
for r in csv.DictReader(open(os.path.join(C, 'calisma_yok_ilce.csv'), encoding='utf-8')):
    yil = int(r['yil'])
    if yil not in YILLAR: continue
    il = r['il']
    if il in METRO:
        if r['ilce'] in ('(Boş)', '(Belirtilmemiş)'): continue
        try:
            b = bolge_of(il, r['ilce'])
        except KeyError:
            yok_disi[(il, r['ilce'], yil)] += float(r['ogrenci_yuzyuze'] or 0); continue
    else:
        b = il
    yok_il[(b, yil)] += float(r['ogrenci_yuzyuze'] or 0)
for b in BOLGELER:
    for yil in YILLAR:
        profil[b['id']][f'ogrenci_pay_{yil}'] = yok_il.get((b['id'], yil), 0.0) / profil[b['id']][f'nufus18_{yil}']
print('YÖK: büyükşehir üniversitelerinin il dışı ilçe satırları (atlandı):', dict(yok_disi))
yaz('ogrenci_pay', 'YÖK Tablo 102 (öğrenim görülen il/ilçe)', 'ilçe', 'yüz yüze (örgün+ikinci öğretim) yükseköğretim öğrencisi / 18+ nüfus; kampüs ilçesine göre; yil = öğretim yılının başladığı yıl')

# ---------- İşgücü NUTS-2, tarım BKD (il), doğurganlık (il) ----------
isg = {(r['il'], int(r['yil'])): r for r in csv.DictReader(open(os.path.join(C, 'calisma_isgucu_nuts2.csv'), encoding='utf-8'))}
tar = {(r['il'], int(r['yil'])): r for r in csv.DictReader(open(os.path.join(C, 'calisma_tarim_il.csv'), encoding='utf-8'))}
eur = {(r['il'], int(r['yil'])): r for r in csv.DictReader(open(os.path.join(C, 'eurostat_il.csv'), encoding='utf-8'))}
def f(x):
    return float(x) if x not in ('', None) else None
for b in BOLGELER:
    p = profil[b['id']]; il = b['il']
    for yil in YILLAR:
        r = isg.get((il, yil))
        if r:
            p[f'issizlik_{yil}'] = f(r['issizlik_15plus']); p[f'kadin_katilim_{yil}'] = f(r['katilim_15plus_kadin'])
            p[f'istihdam_tarim_payi_{yil}'] = f(r['pay_tarim'])
        for yy in (yil, yil - 1):
            r = tar.get((il, yy))
            if r and f(r['bkd_pay_tarim']) is not None:
                p[f'bkd_tarim_payi_{yil}'] = f(r['bkd_pay_tarim']); break
        for yy in (yil, yil - 1, yil + 1):
            r = eur.get((il, yy))
            if r and f(r['tdh']) is not None:
                p[f'tdh_{yil}'] = f(r['tdh']); break
yaz('issizlik', 'TÜİK HİA via Eurostat lfst_r_lfu3rt', 'nuts2', 'işsizlik oranı 15+ (%) — NUTS-2 bölge değeri')
yaz('kadin_katilim', 'TÜİK HİA via Eurostat lfst_r_lfp2actrt', 'nuts2', 'kadın işgücüne katılım 15+ (%) — NUTS-2')
yaz('istihdam_tarim_payi', 'TÜİK HİA via Eurostat lfst_r_lfe2en2', 'nuts2', 'tarım istihdam payı (%) — NUTS-2')
yaz('bkd_tarim_payi', 'TÜİK il GSYH via Eurostat nama_10r_3gva', 'il_degeri', 'tarımın brüt katma değer payı (%); yıl yoksa bir önceki yıl')
yaz('tdh', 'TÜİK doğum ist. via Eurostat demo_r_find3', 'il_degeri', 'toplam doğurganlık hızı; Eurostat serisinde 2021 ve 2023 yok: yıl yoksa bir önceki, o da yoksa bir sonraki yıl (2023 → 2022, 2025 → 2024)')

# ---------- Kimlik eksenleri (tarihî tahminler; il / NUTS-1) ----------
mut = {r['il']: f(r['kurt_pay_1965_1990_ort']) for r in csv.DictReader(open(os.path.join(C, 'kimlik_kurt_mutlu1996_hazama2003_il81.csv'), encoding='utf-8'))}
d65 = {r['il']: f(r['kurtce_zazaca_pay']) for r in csv.DictReader(open(os.path.join(C, 'kimlik_anadil1965_il81.csv'), encoding='utf-8'))}
kon = {r['nuts1']: f(r['kurt_pay_bolge_ici']) for r in csv.DictReader(open(os.path.join(C, 'kimlik_kurt_konda2006_2008_bolge.csv'), encoding='utf-8'))}
for b in BOLGELER:
    p = profil[b['id']]
    p['kurt_mutlu_1965_1990'] = mut.get(b['il']); p['kurtce_zazaca_anadil_1965'] = d65.get(b['il']); p['kurt_konda2006_nuts1'] = kon.get(b['nuts1'])
yaz('kurt_mutlu_1965_1990', 'Mutlu 1996 (Hazama 2003 Ek I), 1965 ve 1990 ortalaması', 'il_degeri', 'Kürt nüfus payı tahmini (%); 1965 sonrası kurulan iller ebeveyn ilin değeri')
yaz('kurtce_zazaca_anadil_1965', '1965 sayımı ana dil (Buran 2012 / Vikipedi)', 'il_degeri', 'ana dili Kürtçe veya Zazaca olanların payı (%), 1965')
yaz('kurt_konda2006_nuts1', 'KONDA Biz Kimiz 2006 (Ağırdır 2008)', 'nuts1', 'Kürt+Zaza payı (%) — NUTS-1 bölge değeri')

# ---------- 2023 parti oyları ----------
PART = B['partiler']
for b in BOLGELER:
    t = sum(b['oy'])
    for i, pa in enumerate(PART):
        # aday göstermediği / başka listeden girdiği bölgelerde (oy = 0) eksik sayılır
        profil[b['id']][f'oy2023_{pa}'] = b['oy'][i] / t if b['oy'][i] else None
    profil[b['id']]['oy2023_chp_iyi'] = (b['oy'][PART.index('chp')] + b['oy'][PART.index('iyi')]) / t
PART = PART + ['chp_iyi']

# ---------- Yaz ----------
sut = ['id', 'ad', 'il', 'nuts1'] + sorted({k for p in profil.values() for k in p if not k.startswith('oy2023_')})
with open(os.path.join(C, 'bolge_profili.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(sut)
    for b in BOLGELER:
        p = profil[b['id']]
        row = [b['id'], b['ad'], b['il'], b['nuts1']]
        for k in sut[4:]:
            v = p.get(k)
            row.append('' if v is None else (round(v, 6) if isinstance(v, float) else v))
        w.writerow(row)
with open(os.path.join(C, 'profil_meta.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['degisken_koku', 'kaynak', 'buyuksehir_duzeyi', 'aciklama'])
    for k, v in meta.items(): w.writerow([k, *v])

# ---------- Korelasyonlar ----------
def pear(x, y):
    xy = [(a, c) for a, c in zip(x, y) if a is not None and c is not None]
    n = len(xy)
    if n < 10: return None, n
    mx = sum(a for a, _ in xy) / n; my = sum(c for _, c in xy) / n
    sx = math.sqrt(sum((a - mx) ** 2 for a, _ in xy)); sy = math.sqrt(sum((c - my) ** 2 for _, c in xy))
    if sx == 0 or sy == 0: return None, n
    return sum((a - mx) * (c - my) for a, c in xy) / (sx * sy), n
KOR = ['p18_24_2023', 'p25_34_2023', 'p65_2023', 'egt_univ_2023', 'egt_ilkokul_alti_2023', 'hane_buyuklugu_2023',
       'kayit_ayni_il_2023', 'yogunluk_2023', 'sege2022_ilce_ort', 'sgk_4a_pay_2023', 'sgk_4b_tarim_pay_2023', 'sgk_4c_pay_2023',
       'emekli_toplam_pay_2023', 'ogrenci_pay_2023', 'issizlik_2023', 'kadin_katilim_2023', 'bkd_tarim_payi_2023', 'tdh_2023',
       'kurt_mutlu_1965_1990', 'kurtce_zazaca_anadil_1965', 'kurt_konda2006_nuts1']
KOR = [k for k in KOR if any(k in p for p in profil.values())]
ids = [b['id'] for b in BOLGELER]
def kol(k):
    v = [profil[i].get(k) for i in ids]
    if k.startswith('yogunluk'): v = [math.log10(x) if x else None for x in v]
    return v
with open(os.path.join(C, 'korelasyon_degiskenler.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow([''] + KOR)
    for a in KOR:
        w.writerow([a] + [('' if pear(kol(a), kol(c))[0] is None else round(pear(kol(a), kol(c))[0], 3)) for c in KOR])
with open(os.path.join(C, 'korelasyon_parti2023.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['degisken'] + PART)
    for a in KOR:
        w.writerow([a] + [('' if pear(kol(a), kol('oy2023_' + pa))[0] is None else round(pear(kol(a), kol('oy2023_' + pa))[0], 3)) for pa in PART])
print('yazıldı: bolge_profili.csv', len(ids), 'bölge,', len(sut), 'sütun')

# ---------- Ek: YSP payı %15'in altındaki bölgelerde (Kürt seçmen ağırlıklı bölgelerin baskın etkisini ayırmak için) ----------
alt = [i for i in ids if (profil[i].get('oy2023_ysp') or 0) < 0.15]
def kol2(k):
    v = [profil[i].get(k) for i in alt]
    if k.startswith('yogunluk'): v = [math.log10(x) if x else None for x in v]
    return v
with open(os.path.join(C, 'korelasyon_parti2023_ysp15alti.csv'), 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh); w.writerow(['degisken'] + PART)
    for a in KOR:
        w.writerow([a] + [('' if pear(kol2(a), kol2('oy2023_' + pa))[0] is None else round(pear(kol2(a), kol2('oy2023_' + pa))[0], 3)) for pa in PART])
print('YSP<%15 bölge sayısı:', len(alt))
