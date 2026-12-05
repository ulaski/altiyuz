"""YSK ham JSON'larından ilçe ve seçim bölgesi tabloları üretir (2019 ve 2014 yerel seçimleri).
docs/arastirma/scripts-yerel2024/ysk_ayristir.py'nin yıl parametreli kopyası; çıktı biçimi aynı.

  python3 -I docs/arastirma/scripts-yerel2019/ysk_ayristir.py data/raw/yerel2019/ham/ysk data/raw/yerel2019 \
      pipeline/secim_bolgeleri.json public/data/bolgeler.json 2019
  python3 -I docs/arastirma/scripts-yerel2019/ysk_ayristir.py data/raw/yerel2014/ham/ysk data/raw/yerel2014 \
      pipeline/secim_bolgeleri.json public/data/bolgeler.json 2014

İlçeler 87 bölgeye 2023 tanımıyla (pipeline/secim_bolgeleri.json) eşlenir.

Çıktılar (ikinci argümandaki dizine):
  ilce_tam.csv : il, ilce, ilce_id, tur, parti_ysk, oy           (YSK'daki tüm partiler, bağımsızlar toplam)
  ilce.csv     : il, il_id, ilce, ilce_id, bolge_id, tur, parti, oy, gecerli, kayitli, kullanan, birim_sayisi
  bolge.csv    : bolge_id, tur, parti, oy, gecerli, pay
Tür kodları:
  bb   belediye başkanlığı (il/ilçe/belde belediyeleri; büyükşehirde ilçe belediyeleri)   [YSK tür 2]
  bm   belediye meclis üyeliği                                                         [YSK tür 3]
  igm  il genel meclis üyeliği (yalnız 51 büyükşehir olmayan il)                        [YSK tür 4]
  bsb  büyükşehir belediye başkanlığı (30 il), ilçe kırılımı                            [YSK tür 6]
  meclis = igm (51 il) + bm (30 büyükşehir): her seçmeni kapsayan parti listesi oyu (türetilmiş)
  baskan = bsb (30 büyükşehir) + bb (51 il): türetilmiş; 51 ilde köy seçmenini kapsamaz
  bsb_igm = bsb (30 büyükşehir) + igm (51 il): basında 'Türkiye geneli' diye verilen karışım (CHP 37,8 / AKP 35,5)
  İGM seçimi yapılmayan Gökçeada ve Bozcaada'da meclis ve bsb_igm için belediye meclisi oyu kullanılır.
"""
import csv, collections, json, os, sys, unicodedata

HAM, OUT, TANIM_F, BOLGE_F, YIL = sys.argv[1:6]

def norm(s):
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    return ''.join(ch for ch in s if ch.isascii() and ch.isalnum())

PLAKA = dict(enumerate("""adana adiyaman afyonkarahisar agri amasya ankara antalya artvin aydin balikesir
bilecik bingol bitlis bolu burdur bursa canakkale cankiri corum denizli diyarbakir edirne elazig erzincan
erzurum eskisehir gaziantep giresun gumushane hakkari hatay isparta mersin istanbul izmir kars kastamonu
kayseri kirklareli kirsehir kocaeli konya kutahya malatya manisa kahramanmaras mardin mugla mus nevsehir
nigde ordu rize sakarya samsun siirt sinop sivas tekirdag tokat trabzon tunceli sanliurfa usak van yozgat
zonguldak aksaray bayburt karaman kirikkale batman sirnak bartin ardahan igdir yalova karabuk kilis
osmaniye duzce""".split(), start=1))

TANIM = json.load(open(TANIM_F, encoding='utf-8'))['bolunmus']
I2B = {(il, norm(a)): il + no for il, d in TANIM.items() for no, adlar in d.items() for a in adlar}
TAKMA = {'eyup': 'eyupsultan', 'kazan': 'kahramankazan'}
BOLGELER = [b['id'] for b in json.load(open(BOLGE_F, encoding='utf-8'))['bolgeler']]

def bolge_of(il, ilce):
    if il not in TANIM:
        return il
    k = norm(ilce); k = TAKMA.get(k, k)
    return I2B[(il, k)]

PARTI_YIL = {
    '2019': {'AK PARTİ': 'akp', 'CHP': 'chp', 'MHP': 'mhp', 'İYİ PARTİ': 'iyi', 'HDP': 'hdp', 'SAADET': 'saadet',
             'BBP': 'bbp', 'VATAN PARTİSİ': 'vatan', 'DP': 'dp', 'DSP': 'dsp', 'TKP': 'tkp', 'BTP': 'btp',
             'BAĞIMSIZ TOPLAM OY': 'bagimsiz'},
    '2014': {'AK PARTİ': 'akp', 'CHP': 'chp', 'MHP': 'mhp', 'BDP': 'bdp', 'HDP': 'hdp', 'SAADET': 'saadet',
             'BBP': 'bbp', 'DP': 'dp', 'DSP': 'dsp', 'TKP': 'tkp', 'BTP': 'btp', 'HÜDA PAR': 'hudapar',
             'BAĞIMSIZ TOPLAM OY': 'bagimsiz'},
}
PARTI = PARTI_YIL[YIL]
SIRA = list(dict.fromkeys(PARTI.values())) + ['diger']
TUR = {2: 'bb', 3: 'bm', 4: 'igm', 6: 'bsb'}

tam = collections.defaultdict(int)               # (il, ilce_id, tur, parti_ysk) -> oy
oy = collections.defaultdict(int)                # (il, ilce_id, tur, parti) -> oy
top = collections.defaultdict(lambda: [0, 0, 0, 0])  # (il, ilce_id, tur) -> gecerli, kayitli, kullanan, birim
ad = {}                                          # (il, ilce_id) -> ilce adı (merkez satırından)
ilid = {}
uyari = []
TUR = {t: k for t, k in TUR.items() if os.path.exists(os.path.join(HAM, f'tur{t}_iller.json'))}
for t, kod in TUR.items():
    iller = json.load(open(os.path.join(HAM, f'tur{t}_iller.json'), encoding='utf-8'))
    for il in iller:
        i = il['il_ID']; slug = PLAKA[i]; ilid[slug] = i
        satir = json.load(open(os.path.join(HAM, f'tur{t}_il{i:02d}.json'), encoding='utf-8'))
        bas = json.load(open(os.path.join(HAM, f'tur{t}_il{i:02d}_baslik.json'), encoding='utf-8'))
        # büyükşehir başkanlığında bağımsız adaylar 'bagimsizN_ALDIGI_OY' sütunlarında adlarıyla gelir:
        # hepsi 'BAĞIMSIZ TOPLAM OY' altında toplanır (aday adları tutulmaz)
        kolon = {b['column_NAME']: ('BAĞIMSIZ TOPLAM OY' if b['column_NAME'].startswith('bagimsiz') else b['ad'])
                 for b in bas}
        for r in satir:
            k = (slug, r['ilce_ID'])
            if r['belde_ID'] == 0:
                ad[k] = r['ilce_ADI']
            elif k not in ad:
                ad.setdefault(k, r['ilce_ADI'].split(' - ')[0])
            # partiN / bagimsiz_TOPLAM dışında oy taşıyan sütun var mı?
            for c, v in r.items():
                if v and c.endswith('_ALDIGI_OY') and not c.startswith(('parti', 'bagimsiz')):
                    uyari.append(f'beklenmeyen sütun {kod} {slug} {r["ilce_ADI"]} {c}={v}')
                if v and c.endswith('_ALDIGI_OY') and c.startswith('parti') and c not in kolon:
                    uyari.append(f'başlıksız sütun {kod} {slug} {r["ilce_ADI"]} {c}={v}')
            s = 0
            for c, p in kolon.items():
                v = r.get(c) or 0
                tam[(slug, r['ilce_ID'], kod, p)] += v
                oy[(slug, r['ilce_ID'], kod, PARTI.get(p, 'diger'))] += v
                s += v
            g = r['gecerli_OY_TOPLAMI']
            if s != g:
                uyari.append(f'toplam≠geçerli {kod} {slug} {r["ilce_ADI"]} {s} {g}')
            tt = top[(slug, r['ilce_ID'], kod)]
            tt[0] += g; tt[1] += r['secmen_SAYISI']; tt[2] += r['oy_KULLANAN_SECMEN_SAYISI']; tt[3] += 1

# türetilmiş türler
bsb_iller = {PLAKA[x['il_ID']] for x in json.load(open(os.path.join(HAM, 'tur6_iller.json'), encoding='utf-8'))}
for (il, iid, kod), v in list(top.items()):
    metro = il in bsb_iller
    for hedef, kosul in (('meclis', (kod == 'igm' and not metro) or (kod == 'bm' and metro)),
                         ('baskan', (kod == 'bb' and not metro) or (kod == 'bsb' and metro)),
                         ('bsb_igm', (kod == 'igm' and not metro) or (kod == 'bsb' and metro))):
        if kosul:
            top[(il, iid, hedef)] = list(v)
            for p in SIRA: oy[(il, iid, hedef, p)] = oy.get((il, iid, kod, p), 0)
# İGM seçimi yapılmayan ilçeler (YSK verisinde Gökçeada ve Bozcaada): meclis = belediye meclisi (yedek)
YEDEK = []
for (il, iid, kod), v in list(top.items()):
    if kod == 'bm' and il not in bsb_iller and (il, iid, 'meclis') not in top:
        YEDEK.append(ad[(il, iid)])
        for hedef in ('meclis', 'bsb_igm'):
            top[(il, iid, hedef)] = list(v)
            for p in SIRA: oy[(il, iid, hedef, p)] = oy.get((il, iid, kod, p), 0)
print('meclis için belediye meclisi yedeği kullanılan ilçeler:', YEDEK)

TURLER = ['meclis', 'baskan', 'bsb_igm', 'bm', 'igm', 'bb', 'bsb']
os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, 'ilce_tam.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['il', 'ilce', 'ilce_id', 'tur', 'parti_ysk', 'oy'])
    for (il, iid, kod, p), v in sorted(tam.items()):
        w.writerow([il, ad[(il, iid)], iid, kod, p, v])

bolge = collections.defaultdict(int); bgec = collections.defaultdict(int)
eksik = set()
with open(os.path.join(OUT, 'ilce.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['il', 'il_id', 'ilce', 'ilce_id', 'bolge_id', 'tur', 'parti', 'oy', 'gecerli', 'kayitli', 'kullanan', 'birim_sayisi'])
    for (il, iid, kod), (g, kay, kul, n) in sorted(top.items(), key=lambda x: (x[0][0], ad[(x[0][0], x[0][1])], TURLER.index(x[0][2]))):
        try:
            b = bolge_of(il, ad[(il, iid)])
        except KeyError:
            eksik.add((il, ad[(il, iid)])); continue
        for p in SIRA:
            v = oy.get((il, iid, kod, p), 0)
            w.writerow([il, ilid[il], ad[(il, iid)], iid, b, kod, p, v, g, kay, kul, n])
            bolge[(b, kod, p)] += v
        bgec[(b, kod)] += g

with open(os.path.join(OUT, 'bolge.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['bolge_id', 'tur', 'parti', 'oy', 'gecerli', 'pay'])
    for b in BOLGELER:
        for kod in TURLER:
            g = bgec.get((b, kod), 0)
            if not g: continue
            for p in SIRA:
                v = bolge[(b, kod, p)]
                w.writerow([b, kod, p, v, g, f'{v / g:.5f}'])

print('ilçe sayısı (tür başına):', {k: len({(il, i) for (il, i, kk) in top if kk == k}) for k in TURLER})
print('eşlenemeyen ilçe:', sorted(eksik))
print('bölge kapsaması:', {k: len({b for (b, kk) in bgec if kk == k}) for k in TURLER})
print('uyarı sayısı:', len(uyari)); [print(' ', u) for u in uyari[:30]]
