"""2019 / 2014 yerel seçim tabloları için tutarlılık kontrolleri (scripts-yerel2024/ysk_kontrol.py'nin uyarlaması).

  python3 -I docs/arastirma/scripts-yerel2019/ysk_kontrol.py data/raw/yerel2019/ham/ysk data/raw/yerel2019 \
      public/data/bolgeler.json data/raw/yerel2024/ilce.csv data/raw/secim_sonuclari_2023_2018.csv 2019
Okur: <out>/ilce.csv, ilce_tam.csv, bolge.csv, (varsa) resmi_ulusal.csv. Yazar: <out>/kapsam_parti.csv; özet stdout'a.
"""
import csv, collections, json, os, sys, unicodedata

HAM, OUT, BOLGE_F, ILCE24_F, ILCE18_F, YIL = sys.argv[1:7]
TUR = {2: 'bb', 3: 'bm', 4: 'igm', 6: 'bsb'}
oku = lambda f: list(csv.DictReader(open(os.path.join(OUT, f), encoding='utf-8')))
ilce, tam, bolge = oku('ilce.csv'), oku('ilce_tam.csv'), oku('bolge.csv')
B = json.load(open(BOLGE_F, encoding='utf-8'))
hata = 0


def nrm(x):
    x = x.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    return ''.join(c for c in unicodedata.normalize('NFKD', x) if c.isascii() and c.isalnum())


def kontrol(ad, ok, ayrinti=''):
    global hata
    hata += (not ok)
    print(f"- [{'GEÇTİ' if ok else 'KALDI'}] {ad}{(': ' + ayrinti) if ayrinti else ''}")


print(f'## Kontroller ({YIL})\n')
for t, kod in TUR.items():
    if not os.path.exists(os.path.join(HAM, f'tur{t}_ulusal.json')):
        continue
    ul = json.load(open(os.path.join(HAM, f'tur{t}_ulusal.json'), encoding='utf-8'))[0]
    s = collections.Counter(); seen = set()
    for r in ilce:
        if r['tur'] == kod and (r['il'], r['ilce_id']) not in seen:
            seen.add((r['il'], r['ilce_id']))
            s['g'] += int(r['gecerli']); s['k'] += int(r['kayitli']); s['u'] += int(r['kullanan'])
    kontrol(f'{kod}: ilçe toplamı = YSK API Türkiye toplamı (geçerli/açılan sandık kayıtlı/kullanan)',
            (s['g'], s['k'], s['u']) == (ul['gecerli_OY_TOPLAMI'], ul['acilan_SECMEN_SAYISI'], ul['oy_KULLANAN_SECMEN_SAYISI']),
            f"{s['g']:,} / {s['k']:,} / {s['u']:,} vs {ul['gecerli_OY_TOPLAMI']:,} / {ul['acilan_SECMEN_SAYISI']:,} / "
            f"{ul['oy_KULLANAN_SECMEN_SAYISI']:,} (secmen_SAYISI alanı {ul['secmen_SAYISI']:,})")
    iller = json.load(open(os.path.join(HAM, f'tur{t}_iller.json'), encoding='utf-8'))
    kotu = []
    for il in iller:
        i = il['il_ID']
        top = json.load(open(os.path.join(HAM, f'tur{t}_il{i:02d}_toplam.json'), encoding='utf-8'))[0]
        g = sum(int(r['gecerli']) for r in ilce if r['tur'] == kod and int(r['il_id']) == i and r['parti'] == 'akp')
        if g != top['gecerli_OY_TOPLAMI']:
            kotu.append((i, g, top['gecerli_OY_TOPLAMI']))
    kontrol(f'{kod}: ilçe toplamı = YSK API il toplamı ({len(iller)} il)', not kotu, str(kotu[:5]))

ss = collections.Counter(); gg = {}
for r in ilce:
    k = (r['il'], r['ilce_id'], r['tur']); ss[k] += int(r['oy']); gg[k] = int(r['gecerli'])
kotu = [k for k in ss if ss[k] != gg[k]]
kontrol('her ilçe × tür satırında Σ parti oyu = geçerli oy', not kotu, f'{len(ss)} satır, {len(kotu)} hatalı')

ilceler = {(r['il'], r['ilce_id']) for r in ilce}
kontrol('ilçe sayısı = 973', len(ilceler) == 973, str(len(ilceler)))
n = len({r['il'] + r['ilce_id'] for r in ilce if r['tur'] == 'meclis'})
kontrol('meclis: tüm ilçelerde değer var', n == len(ilceler), f'{n}/{len(ilceler)}')
ids = [b['id'] for b in B['bolgeler']]
for kod in ['meclis', 'bm']:
    nn = {r['bolge_id'] for r in bolge if r['tur'] == kod}
    kontrol(f'{kod}: 87 bölgenin tümü kapsandı', set(ids) <= nn, f'{len(nn & set(ids))}/87')

# ilçe kümesi: 2023 tanımı (2024 YSK ilçe listesi) ve 2018 genel seçim ilçe satırları
TAKMA = {'eyup': 'eyupsultan', 'kazan': 'kahramankazan'}
k_y = {(r['il'], TAKMA.get(nrm(r['ilce']), nrm(r['ilce']))) for r in ilce}
k_24 = {(r['il'], nrm(r['ilce'])) for r in csv.DictReader(open(ILCE24_F, encoding='utf-8'))}
k_18 = {(r['sehir'].strip(), TAKMA.get(nrm(r['ilce']), nrm(r['ilce']))) for r in csv.DictReader(open(ILCE18_F, encoding='utf-8'))}
kontrol(f'{YIL} ilçe kümesi = 2024 YSK ilçe kümesi (2023 tanımı; takma adlar Eyüp→Eyüpsultan, Kazan→Kahramankazan)',
        k_y == k_24, f'yalnız {YIL}: {sorted(k_y - k_24)}; yalnız 2024: {sorted(k_24 - k_y)}')
print(f'  bilgi: 2018 genel seçim CSV ilçe kümesiyle fark — yalnız {YIL}: {sorted(k_y - k_18)}; yalnız 2018 CSV: {sorted(k_18 - k_y)}')

# resmî Türkiye geneli (Resmî Gazete'deki YSK kesin sonuç kararı)
if os.path.exists(os.path.join(OUT, 'resmi_ulusal.csv')):
    resmi = oku('resmi_ulusal.csv')
    AD = {'ADALET VE KALKINMA PARTİSİ': 'AK PARTİ', 'CUMHURİYET HALK PARTİSİ': 'CHP', 'MİLLİYETÇİ HAREKET PARTİSİ': 'MHP',
          'İYİ PARTİ': 'İYİ PARTİ', 'HALKLARIN DEMOKRATİK PARTİSİ': 'HDP', 'SAADET PARTİSİ': 'SAADET',
          'BÜYÜK BİRLİK PARTİSİ': 'BBP', 'VATAN PARTİSİ': 'VATAN PARTİSİ', 'DEMOKRAT PARTİ': 'DP',
          'DEMOKRATİK SOL PARTİ': 'DSP', 'TÜRKİYE KOMÜNİST PARTİSİ': 'TKP', 'BAĞIMSIZ TÜRKİYE PARTİSİ': 'BTP',
          'BAĞIMSIZ': 'BAĞIMSIZ TOPLAM OY', 'BARIŞ VE DEMOKRASİ PARTİSİ': 'BDP', 'HÜR DAVA PARTİSİ': 'HÜDA PAR',
          'DOĞRU YOL PARTİSİ': 'DYP', 'İŞÇİ PARTİSİ': 'İP', 'MİLLET PARTİSİ': 'MİLLET', 'EMEK PARTİSİ': 'EMEP',
          'ÖZGÜRLÜK VE DAYANIŞMA PARTİSİ': 'ÖDP', 'HAK VE ÖZGÜRLÜKLER PARTİSİ': 'HAK-PAR', 'LİBERAL DEMOKRAT PARTİ': 'LDP',
          'HAK VE EŞİTLİK PARTİSİ': 'HEPAR', 'YURT PARTİSİ': 'YURT-P', 'HALKIN KURTULUŞ PARTİSİ': 'HKP',
          'TOPLUMSAL UZLAŞMA REFORM VE KALKINMA PARTİSİ': 'TURK PARTİ'}
    api = collections.Counter()
    for r in tam:
        api[(r['tur'], r['parti_ysk'])] += int(r['oy'])
    print('\n## YSK API (seçim gecesi sayımı) ile YSK kesin sonuç kararı (Resmî Gazete) karşılaştırması, Türkiye geneli\n')
    print('| tür | kalem | API | kesin sonuç | fark |\n|---|---|---:|---:|---:|')
    for t, kod in TUR.items():
        R = {r['kalem']: int(r['oy']) for r in resmi if r['tur'] == kod}
        if not R:
            continue
        ul = json.load(open(os.path.join(HAM, f'tur{t}_ulusal.json'), encoding='utf-8'))[0]
        for ad, api_v in (('_gecerli', ul['gecerli_OY_TOPLAMI']), ('_kullanan', ul['oy_KULLANAN_SECMEN_SAYISI'])):
            print(f'| {kod} | {ad} | {api_v:,} | {R[ad]:,} | {api_v - R[ad]:+,} |')
        for uzun, kisa in AD.items():
            if uzun in R:
                a = api[(kod, kisa)]
                print(f'| {kod} | {kisa} | {a:,} | {R[uzun]:,} | {a - R[uzun]:+,} |')

# Türkiye geneli paylar
SIRA = list(dict.fromkeys(r['parti'] for r in bolge))
TURLER = list(dict.fromkeys(r['tur'] for r in bolge))
ul = collections.Counter(); ug = collections.Counter()
for r in bolge:
    ul[(r['tur'], r['parti'])] += int(r['oy'])
    if r['parti'] == 'akp':
        ug[r['tur']] += int(r['gecerli'])
print('\n## Türkiye geneli paylar (API, %)\n')
print('| tür | geçerli | ' + ' | '.join(SIRA) + ' |\n|---|---:|' + '---:|' * len(SIRA))
for kod in TURLER:
    print(f'| {kod} | {ug[kod]:,} | ' + ' | '.join(f'{100 * ul[(kod, p)] / ug[kod]:.2f}' for p in SIRA) + ' |')

# parti kapsaması: liste verilen ilçe sayısı, meclis
var = lambda kod, p: {(r['il'], r['ilce_id']) for r in ilce if r['tur'] == kod and r['parti'] == p and int(r['oy']) > 0}
varb = lambda kod, p: {r['bolge_id'] for r in bolge if r['tur'] == kod and r['parti'] == p and int(r['oy']) > 0}
n_igm = len({(r['il'], r['ilce_id']) for r in ilce if r['tur'] == 'igm'})
print(f'\n## Parti kapsaması (oy > 0 olan birim sayısı; il genel meclisi olan ilçe: {n_igm})\n')
print('| parti | meclis: ilçe | meclis: bölge /87 | bm: ilçe | igm: ilçe | bb (merkez+belde toplamı > 0): ilçe |')
print('|---|---:|---:|---:|---:|---:|')
kap = csv.writer(open(os.path.join(OUT, 'kapsam_parti.csv'), 'w', newline='', encoding='utf-8'))
kap.writerow(['parti', 'meclis_ilce', 'meclis_bolge', 'bm_ilce', 'igm_ilce', 'bb_ilce'])
for p in SIRA:
    if p in ('bagimsiz', 'diger'):
        continue
    row = [p, len(var('meclis', p)), len(varb('meclis', p)), len(var('bm', p)), len(var('igm', p)), len(var('bb', p))]
    kap.writerow(row)
    print('| ' + ' | '.join(map(str, row)) + ' |')
print(f'\nkontrol hatası: {hata}')
