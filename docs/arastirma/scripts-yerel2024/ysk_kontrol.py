"""Tutarlılık kontrolleri ve küçük parti kapsama tabloları.

  python3 -I docs/arastirma/scripts-yerel2024/ysk_kontrol.py data/raw/yerel2024/ham/ysk data/raw/yerel2024 \
      public/data/bolgeler.json
Okur: <out>/ilce.csv, <out>/ilce_tam.csv, <out>/bolge.csv, <out>/resmi_ulusal.csv
Yazar: <out>/kapsam_parti.csv, <out>/kucuk_parti_bolge.csv ; özet stdout'a (markdown)
"""
import csv, collections, json, os, sys

HAM, OUT, BOLGE_F = sys.argv[1:4]
TUR = {2: 'bb', 3: 'bm', 4: 'igm', 6: 'bsb'}
oku = lambda f: list(csv.DictReader(open(os.path.join(OUT, f), encoding='utf-8')))
ilce, tam, bolge = oku('ilce.csv'), oku('ilce_tam.csv'), oku('bolge.csv')
resmi = oku('resmi_ulusal.csv')
B = json.load(open(BOLGE_F, encoding='utf-8'))
P23 = B['partiler']
hata = 0
def kontrol(ad, ok, ayrinti=''):
    global hata
    hata += (not ok)
    print(f"- [{'GEÇTİ' if ok else 'KALDI'}] {ad}{(': ' + ayrinti) if ayrinti else ''}")

print('## Kontroller\n')
# 1) ilçe/il/ulusal toplamları: API ilçe satırları toplamı = API il toplamı = API ulusal toplamı
for t, kod in TUR.items():
    ul = json.load(open(os.path.join(HAM, f'tur{t}_ulusal.json'), encoding='utf-8'))[0]
    s = collections.Counter()
    seen = set()
    for r in ilce:
        if r['tur'] == kod and (r['il'], r['ilce_id']) not in seen:
            seen.add((r['il'], r['ilce_id']))
            s['g'] += int(r['gecerli']); s['k'] += int(r['kayitli']); s['u'] += int(r['kullanan'])
    kontrol(f'{kod}: ilçe toplamı = YSK API Türkiye toplamı (geçerli/açılan sandık kayıtlı seçmeni/kullanan)',
            (s['g'], s['k'], s['u']) == (ul['gecerli_OY_TOPLAMI'], ul['acilan_SECMEN_SAYISI'], ul['oy_KULLANAN_SECMEN_SAYISI']),
            f"{s['g']:,} / {s['k']:,} / {s['u']:,} vs {ul['gecerli_OY_TOPLAMI']:,} / {ul['acilan_SECMEN_SAYISI']:,} / "
            f"{ul['oy_KULLANAN_SECMEN_SAYISI']:,} (Türkiye satırının secmen_SAYISI alanı: {ul['secmen_SAYISI']:,})")
    iller = json.load(open(os.path.join(HAM, f'tur{t}_iller.json'), encoding='utf-8'))
    kotu = []
    for il in iller:
        i = il['il_ID']
        top = json.load(open(os.path.join(HAM, f'tur{t}_il{i:02d}_toplam.json'), encoding='utf-8'))[0]
        g = sum(int(r['gecerli']) for r in ilce if r['tur'] == kod and int(r['il_id']) == i and r['parti'] == 'akp')
        if g != top['gecerli_OY_TOPLAMI']: kotu.append((i, g, top['gecerli_OY_TOPLAMI']))
    kontrol(f'{kod}: ilçe toplamı = YSK API il toplamı ({len(iller)} il)', not kotu, str(kotu[:5]))

# 2) her ilçe satırında parti oyları toplamı = geçerli oy
ss = collections.Counter(); gg = {}
for r in ilce:
    k = (r['il'], r['ilce_id'], r['tur']); ss[k] += int(r['oy']); gg[k] = int(r['gecerli'])
kotu = [k for k in ss if ss[k] != gg[k]]
kontrol('her ilçe × tür satırında Σ parti oyu = geçerli oy', not kotu, f'{len(ss)} satır, {len(kotu)} hatalı')

# 3) ilçe sayısı, bölge kapsaması
ilceler = {(r['il'], r['ilce_id']) for r in ilce}
kontrol('ilçe sayısı = 973', len(ilceler) == 973, str(len(ilceler)))
for kod in ['meclis', 'baskan', 'bsb_igm']:
    n = len({r['il'] + r['ilce_id'] for r in ilce if r['tur'] == kod})
    kontrol(f'{kod}: 973 ilçenin tümünde değer var', n == 973, str(n))
ids = [b['id'] for b in B['bolgeler']]
for kod in ['meclis', 'baskan', 'bm', 'bb']:
    n = {r['bolge_id'] for r in bolge if r['tur'] == kod}
    kontrol(f'{kod}: 87 bölgenin tümü kapsandı', set(ids) <= n, f'{len(n & set(ids))}/87')

# 4) resmi kesin sonuç (Türkiye geneli PDF) ile karşılaştırma
AD = {'ADALET VE KALKINMA PARTİSİ': 'AK PARTİ', 'CUMHURİYET HALK PARTİSİ': 'CHP', 'MİLLİYETÇİ HAREKET PARTİSİ': 'MHP',
      'İYİ PARTİ': 'İYİ PARTİ', 'HALKLARIN EŞİTLİK VE DEMOKRASİ PARTİSİ': 'DEM Parti', 'YENİDEN REFAH PARTİSİ': 'YENİDEN REFAH',
      'ZAFER PARTİSİ': 'ZAFER PARTİSİ', 'TÜRKİYE İŞÇİ PARTİSİ': 'TİP', 'BÜYÜK BİRLİK PARTİSİ': 'BÜYÜK BİRLİK',
      'SAADET PARTİSİ': 'SAADET', 'DEMOKRASİ VE ATILIM PARTİSİ': 'DEVA PARTİSİ', 'GELECEK PARTİSİ': 'GELECEK PARTİSİ',
      'MEMLEKET PARTİSİ': 'MEMLEKET', 'BAĞIMSIZ': 'BAĞIMSIZ TOPLAM OY', 'HÜR DAVA PARTİSİ': 'HÜDA PAR'}
api = collections.Counter()
for r in tam: api[(r['tur'], r['parti_ysk'])] += int(r['oy'])
print('\n## YSK API (31 Mart sayımı) ile YSK kesin sonuç PDF karşılaştırması (Türkiye geneli)\n')
print('| tür | kalem | API | kesin sonuç | fark |\n|---|---|---:|---:|---:|')
for t, kod in TUR.items():
    ul = json.load(open(os.path.join(HAM, f'tur{t}_ulusal.json'), encoding='utf-8'))[0]
    R = {r['kalem']: int(r['oy']) for r in resmi if r['tur'] == kod}
    print(f"| {kod} | geçerli | {ul['gecerli_OY_TOPLAMI']:,} | {R['_gecerli']:,} | {ul['gecerli_OY_TOPLAMI'] - R['_gecerli']:+,} |")
    for uzun, kisa in AD.items():
        if uzun in R:
            a = api[(kod, kisa)]
            print(f'| {kod} | {kisa} | {a:,} | {R[uzun]:,} | {a - R[uzun]:+,} |')

# 4b) API − iptal edilen seçimler (kesin sonuç PDF notlarındaki liste) = kesin sonuç ?
import unicodedata
def nrm(x):
    x = x.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    return ''.join(c for c in unicodedata.normalize('NFKD', x) if c.isascii() and c.isalnum())
IPTAL = {'bb': [(68, 'guzelyurt'), (38, 'pinarbasi'), (63, 'hilvan'), (58, 'yildizeliguneykaya'), (62, 'mazgirtakpazar'),
                (39, 'luleburgazbuyukkaristiran'), (68, 'aksaraymerkezsaglik')],
         'bm': [(68, 'guzelyurt'), (38, 'pinarbasi'), (63, 'hilvan'), (58, 'yildizeliguneykaya')]}
print('\n## İptal edilen seçimler düşülerek kesin sonuçla uzlaştırma\n')
for kod, liste in IPTAL.items():
    t = {v: k for k, v in TUR.items()}[kod]
    R = {r['kalem']: int(r['oy']) for r in resmi if r['tur'] == kod}
    ul = json.load(open(os.path.join(HAM, f'tur{t}_ulusal.json'), encoding='utf-8'))[0]
    dus = collections.Counter(); bulunan = []
    for i, ad in liste:
        kol = {b['column_NAME']: ('BAĞIMSIZ TOPLAM OY' if b['column_NAME'].startswith('bagimsiz') else b['ad'])
               for b in json.load(open(os.path.join(HAM, f'tur{t}_il{i:02d}_baslik.json'), encoding='utf-8'))}
        for r in json.load(open(os.path.join(HAM, f'tur{t}_il{i:02d}.json'), encoding='utf-8')):
            if nrm(r['ilce_ADI']) == ad:
                bulunan.append(r['ilce_ADI']); dus['_gecerli'] += r['gecerli_OY_TOPLAMI']
                for c, a in kol.items(): dus[a] += r.get(c) or 0
    fark = [(uzun, api[(kod, kisa)] - dus[kisa] - R[uzun]) for uzun, kisa in AD.items() if uzun in R]
    fark = [x for x in fark if x[1]]
    gfark = ul['gecerli_OY_TOPLAMI'] - dus['_gecerli'] - R['_gecerli']
    kontrol(f'{kod}: API − iptal edilen {len(bulunan)} birim = kesin sonuç (geçerli oy ve {len(AD)} parti/bağımsız)',
            not fark and gfark == 0 and len(bulunan) == len(liste), f'düşülen geçerli {dus["_gecerli"]:,}; geçerli farkı {gfark}; parti farkları {fark}')

# 4c) Vikipedi 'Türkiye geneli' (30 BŞ belediye meclisi + 51 il genel meclisi; Pınarbaşı ve Hilvan BM hariç)
VIKI = {'_gecerli': 45772262, 'chp': 15804595, 'akp': 14846630, 'yrp': 3187112, 'mhp': 3016739, 'dem': 2645951,
        'iyi': 2098700, 'zafer': 1118900, 'saadet': 594020, 'bbp': 585701, 'tip': 280991, 'deva': 206026,
        'bagimsiz': 152353, 'memleket': 116104, 'gelecek': 50336}
haric = {(r['il'], r['ilce']) for r in ilce if (r['il'], r['ilce']) in
         {('kayseri', 'PINARBAŞI'), ('sanliurfa', 'HİLVAN'), ('canakkale', 'GÖKÇEADA'), ('canakkale', 'BOZCAADA')}}
m = collections.Counter()
for r in ilce:
    if r['tur'] == 'meclis' and (r['il'], r['ilce']) not in haric:
        m[r['parti']] += int(r['oy'])
        if r['parti'] == 'akp': m['_gecerli'] += int(r['gecerli'])
fark = {k: m[k] - v for k, v in VIKI.items() if m[k] != v}
kontrol("meclis (Pınarbaşı, Hilvan ve İGM'siz Gökçeada/Bozcaada hariç) = Vikipedi 'Türkiye geneli' tablosu",
        not fark, f'geçerli {m["_gecerli"]:,}; farklar {fark}')

# 5) Türkiye geneli paylar (API), türetilmiş türler dahil
print('\n## Türkiye geneli paylar (API, %)\n')
SIRA = ['akp', 'chp', 'mhp', 'iyi', 'dem', 'yrp', 'zafer', 'tip', 'bbp', 'saadet', 'deva', 'gelecek', 'memleket', 'bagimsiz', 'diger']
TURLER = ['meclis', 'baskan', 'bsb_igm', 'bm', 'igm', 'bb', 'bsb']
ul = collections.Counter(); ug = collections.Counter()
for r in bolge:
    ul[(r['tur'], r['parti'])] += int(r['oy'])
    if r['parti'] == 'akp': ug[r['tur']] += int(r['gecerli'])
print('| tür | geçerli | ' + ' | '.join(SIRA) + ' |\n|---|---:|' + '---:|' * len(SIRA))
for kod in TURLER:
    print(f'| {kod} | {ug[kod]:,} | ' + ' | '.join(f'{100 * ul[(kod, p)] / ug[kod]:.2f}' for p in SIRA) + ' |')

# 6) küçük parti kapsaması
KUCUK = ['tip', 'zafer', 'dem', 'yrp', 'iyi', 'bbp', 'saadet', 'deva', 'memleket', 'gelecek']
# ilçe belediye başkanı adayı: tür 2'de belde_ID==0 satırı (ilçe/il merkez belediyesi); büyükşehirde bsb ayrı
bb_merkez = collections.defaultdict(dict)    # (il, ilce_id) -> {parti: oy}
PARTI = {'AK PARTİ': 'akp', 'CHP': 'chp', 'MHP': 'mhp', 'İYİ PARTİ': 'iyi', 'DEM Parti': 'dem', 'YENİDEN REFAH': 'yrp',
         'ZAFER PARTİSİ': 'zafer', 'TİP': 'tip', 'BÜYÜK BİRLİK': 'bbp', 'SAADET': 'saadet', 'DEVA PARTİSİ': 'deva',
         'GELECEK PARTİSİ': 'gelecek', 'MEMLEKET': 'memleket'}
for il in json.load(open(os.path.join(HAM, 'tur2_iller.json'), encoding='utf-8')):
    i = il['il_ID']
    kol = {b['column_NAME']: b['ad'] for b in json.load(open(os.path.join(HAM, f'tur2_il{i:02d}_baslik.json'), encoding='utf-8'))}
    for r in json.load(open(os.path.join(HAM, f'tur2_il{i:02d}.json'), encoding='utf-8')):
        if r['belde_ID'] == 0:
            bb_merkez[(i, r['ilce_ID'])] = {PARTI[a]: r.get(c) or 0 for c, a in kol.items() if a in PARTI}
bsb_il = collections.defaultdict(set)
for il in json.load(open(os.path.join(HAM, 'tur6_iller.json'), encoding='utf-8')):
    i = il['il_ID']
    kol = {b['column_NAME']: b['ad'] for b in json.load(open(os.path.join(HAM, f'tur6_il{i:02d}_baslik.json'), encoding='utf-8'))}
    for r in json.load(open(os.path.join(HAM, f'tur6_il{i:02d}.json'), encoding='utf-8')):
        for c, a in kol.items():
            if a in PARTI and (r.get(c) or 0) > 0: bsb_il[PARTI[a]].add(i)
var = lambda kod, p: {(r['il'], r['ilce_id']) for r in ilce if r['tur'] == kod and r['parti'] == p and int(r['oy']) > 0}
varb = lambda kod, p: {r['bolge_id'] for r in bolge if r['tur'] == kod and r['parti'] == p and int(r['oy']) > 0}
print('\n## Küçük partilerin kapsaması (oy > 0 olan birim sayısı)\n')
print('| parti | meclis listesi: ilçe /973 | meclis: bölge /87 | belediye meclisi (tümü): ilçe | il genel meclisi: ilçe /452 | ilçe/il merkez belediye başkanı adayı: ilçe | büyükşehir başkan adayı: il /30 | 2023 MV listesi: bölge /87 |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
kap = csv.writer(open(os.path.join(OUT, 'kapsam_parti.csv'), 'w', newline='', encoding='utf-8'))
kap.writerow(['parti', 'meclis_ilce', 'meclis_bolge', 'bm_ilce', 'igm_ilce', 'bb_merkez_aday_ilce', 'bsb_il', 'mv2023_bolge'])
n_igm = len({(r['il'], r['ilce_id']) for r in ilce if r['tur'] == 'igm'})
for p in KUCUK:
    p23 = {'dem': 'ysp'}.get(p, p)
    mv = sum(1 for b in B['bolgeler'] if p23 in P23 and b['oy'][P23.index(p23)] > 0) if p23 in P23 else ''
    row = [p, len(var('meclis', p)), len(varb('meclis', p)), len(var('bm', p)), len(var('igm', p)),
           sum(1 for v in bb_merkez.values() if v.get(p, 0) > 0), len(bsb_il[p]), mv]
    kap.writerow(row)
    print('| ' + ' | '.join(map(str, row)) + ' |')
print(f'\n(il genel meclisi olan ilçe sayısı: {n_igm}; merkez belediye satırı sayısı: {len(bb_merkez)})')

# 7) seçili bölgelerde paylar
idx = {b['id']: b for b in B['bolgeler']}
tip0 = [b['id'] for b in B['bolgeler'] if b['oy'][P23.index('tip')] == 0]
odak = ['ankara1', 'izmir1', 'aydin', 'kocaeli']
pay = {(r['bolge_id'], r['tur'], r['parti']): float(r['pay']) for r in bolge}
def p23(b, p):
    p2 = {'dem': 'ysp'}.get(p, p)
    if p2 not in P23: return None
    b = idx[b]; return b['oy'][P23.index(p2)] / sum(b['oy'])
w = csv.writer(open(os.path.join(OUT, 'kucuk_parti_bolge.csv'), 'w', newline='', encoding='utf-8'))
w.writerow(['bolge_id', 'odak', 'tip_2023_yok', 'parti', 'mv2023', 'meclis', 'baskan', 'bm', 'bb'])
for b in ids:
    for p in ['tip', 'zafer', 'dem', 'yrp', 'iyi']:
        v = p23(b, p)
        w.writerow([b, int(b in odak), int(b in tip0), p, '' if v is None else f'{v:.5f}'] +
                   [f"{pay.get((b, k, p), 0):.5f}" for k in ['meclis', 'baskan', 'bm', 'bb']])
f = lambda x: '' if x is None else f'{100 * x:.2f}'
print('\n## Odak bölgeler ve TİP\'in 2023\'te liste vermediği 33 bölge (pay %, 2023 MV / 2024 meclis / 2024 başkan)\n')
print('| bölge | TİP 23 | TİP meclis | TİP başkan | TİP bb | Zafer 23 | Zafer meclis | DEM(YSP) 23 | DEM meclis | YRP 23 | YRP meclis | İYİ 23 | İYİ meclis |')
print('|---|' + '---:|' * 12)
for b in odak + [x for x in tip0 if x not in odak]:
    c = []
    for p in ['tip', 'zafer', 'dem', 'yrp', 'iyi']:
        c += [f(p23(b, p)), f(pay.get((b, 'meclis', p), 0))]
        if p == 'tip': c += [f(pay.get((b, 'baskan', p), 0)), f(pay.get((b, 'bb', p), 0))]
    print(f"| {b}{' *' if b in odak else ''} | " + ' | '.join(c) + ' |')
print(f'\nkontrol hatası: {hata}')
