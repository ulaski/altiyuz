"""YSK Sonuç Bilgi Sistemi (sonuc.ysk.gov.tr) herkese açık API'sinden bir mahalli idareler seçiminin sonuçlarını
il bazında (satırlar: ilçe merkezi + belde) indirir. Ham JSON'lar olduğu gibi yazılır.
docs/arastirma/scripts-yerel2024/ysk_indir.py'nin seçim kimliği parametreli kopyası.

  python3 -I docs/arastirma/scripts-yerel2019/ysk_indir.py data/raw/yerel2019/ham/ysk 16400   # 31 Mart 2019
  python3 -I docs/arastirma/scripts-yerel2019/ysk_indir.py data/raw/yerel2014/ham/ysk 11979   # 30 Mart 2014

Seçim kimlikleri getSecimList yanıtından (data/raw/yerel2024/ham/ysk/secim_listesi.json):
  20260 31 Mart 2024, 16400 31 Mart 2019, 16643 23 Haziran 2019 İstanbul BŞB yenileme (yalnız büyükşehir başkanlığı;
  indirilmez), 11979 30 Mart 2014.
secimId parametresi sitedeki hashData() dönüşümüyle gönderilir: 3*secim_ID+102.
Seçim türleri: 2 belediye başkanlığı, 3 belediye meclis üyeliği, 4 il genel meclis üyeliği,
6 büyükşehir belediye başkanlığı.
Önbellek gibi çalışır: var olan dosyalar yeniden indirilmez.
"""
import json, os, sys, time, urllib.request

OUT = sys.argv[1]
SECIM_ID = int(sys.argv[2])
API = 'https://sonuc.ysk.gov.tr/api/'
UA = 'Mozilla/5.0 (compatible; research-script)'
SID = SECIM_ID * 3 + 102
BOS = ('&beldeId=&birimId=&muhtarlikId=&cezaeviId=&sandikTuru=&sandikNoIlk=&sandikNoSon=&ulkeId='
       '&disTemsilcilikId=&gumrukId=&yurtIciDisi=1&sandikRumuzIlk=&sandikRumuzSon=&secimCevresiId=&sandikId=')
os.makedirs(OUT, exist_ok=True)


def get(yol, dosya):
    hedef = os.path.join(OUT, dosya)
    if os.path.exists(hedef) and os.path.getsize(hedef) > 2:
        return json.load(open(hedef, encoding='utf-8'))
    for deneme in range(4):
        try:
            req = urllib.request.Request(API + yol, headers={'User-Agent': UA, 'Accept': 'application/json'})
            with urllib.request.urlopen(req, timeout=90) as r:
                ham = r.read()
            veri = json.loads(ham)
            open(hedef, 'wb').write(ham)
            time.sleep(0.6)
            return veri
        except Exception as e:
            print('hata', yol, e, file=sys.stderr)
            time.sleep(5 * (deneme + 1))
    raise SystemExit(f'indirilemedi: {yol}')


detay = get(f'getSecimDetayList?secimId={SID}', 'secim_detay.json')
meta = {'kaynak': 'https://sonuc.ysk.gov.tr/api/', 'secim_ID': SECIM_ID,
        'indirme': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'turler': {}}
for d in detay:
    t = d['secim_TURU_KODU']
    meta['turler'][t] = d['secim_TURU_ADI']
    get(f'getSecimSonucList?secimId={SID}&secimTuru={t}&ilId=&ilceId={BOS}', f'tur{t}_ulusal.json')
    iller = get(f'getIlList?secimId={SID}&secimTuru={t}&sandikTuru=-1&yurtIciDisi=1', f'tur{t}_iller.json')
    for il in iller:
        i = il['il_ID']
        get(f'getSecimSandikSonucList?secimId={SID}&secimTuru={t}&ilId={i}&ilceId={BOS}&sorguTuru=2',
            f'tur{t}_il{i:02d}.json')
        get(f'getSandikSecimSonucBaslikList?secimId={SID}&secimCevresiId=&ilId={i}&bagimsiz=1&secimTuru={t}&yurtIciDisi=1',
            f'tur{t}_il{i:02d}_baslik.json')
        get(f'getSecimSonucList?secimId={SID}&secimTuru={t}&ilId={i}&ilceId={BOS}', f'tur{t}_il{i:02d}_toplam.json')
    print('tur', t, len(iller), 'il', file=sys.stderr)
json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
