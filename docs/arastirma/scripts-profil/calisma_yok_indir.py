"""istatistik.yok.gov.tr (ZK uygulamasi) uzerinden 'OGRENIM GORDUGU IL VE ILCELERE GORE OGRENCI SAYILARI'
xls dosyasini tarayicisiz indirir (menu tiklamasi + xls simgesi tiklamasi zkau POST olarak taklit edilir).

  python3 -I calisma_yok_indir.py CIKTI_DIZINI "2018-2019" ["2023-2024" ...]
Elle: istatistik.yok.gov.tr > Yuksekogretim Istatistikleri > <yil> Ogretim Yili > OGRENCI SAYILARI sekmesi >
      'OGRENIM GORDUGU IL VE ILCELERE GORE OGRENCI SAYILARI' satirindaki xls simgesi.
"""
import sys, os, re, json, urllib.request, urllib.parse, http.cookiejar

BASE = 'https://istatistik.yok.gov.tr'
UA = 'Mozilla/5.0 (research script)'
HEDEF = 'ÖĞRENİM GÖRDÜĞÜ İL VE İLÇELERE GÖRE ÖĞRENCİ SAYILARI'

def unesc(t):
    t = re.sub(r'\\u([0-9A-Fa-f]{4})', lambda m: chr(int(m.group(1), 16)), t)
    return re.sub(r'\\x([0-9A-Fa-f]{2})', lambda m: chr(int(m.group(1), 16)), t)

def indir(yil, outdir):
    cj = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    def get(u):
        return op.open(urllib.request.Request(BASE + u, headers={'User-Agent': UA}), timeout=120).read()
    sid = [0]
    def click(dtid, uuid):
        sid[0] += 1
        data = urllib.parse.urlencode({'dtid': dtid, 'cmd_0': 'onClick', 'uuid_0': uuid,
                                       'data_0': json.dumps({'pageX': 100, 'pageY': 100, 'which': 1, 'x': 10, 'y': 10})}).encode()
        req = urllib.request.Request(BASE + '/zkau', data=data, headers={
            'User-Agent': UA, 'ZK-SID': str(sid[0]), 'Content-Type': 'application/x-www-form-urlencoded;charset=UTF-8'})
        return unesc(op.open(req, timeout=120).read().decode('utf-8'))
    page = unesc(get('/').decode('utf-8'))
    dtid = re.search(r"dt:'([^']+)'", page).group(1)
    m = re.search(r"\['zul\.menu\.Menuitem','([^']+)',\{\$onClick:true,label:'" + re.escape(yil) + r" Öğretim Yılı'", page)
    if not m: raise SystemExit(f'{yil}: menu bulunamadi')
    r1 = click(dtid, m.group(1))
    m2 = re.search(r"value:'" + re.escape(HEDEF) + r"'\},\{\},\[\]\],\s*\['zul\.wgt\.Image','([^']+)'[^\]]*pdf\.png'\},\{\},\[\]\],\s*\['zul\.wgt\.Image','([^']+)'[^\]]*xls\.png'", r1)
    if not m2: raise SystemExit(f'{yil}: tablo bulunamadi')
    r2 = click(dtid, m2.group(2))
    url = json.loads(r2)['rs'][0][1][0]
    blob = get(url)
    name = f'yok_il_ilce_ogrenci_{yil}.xls'
    with open(os.path.join(outdir, name), 'wb') as f: f.write(blob)
    print(yil, url, len(blob))

if __name__ == '__main__':
    for y in sys.argv[2:]:
        indir(y, sys.argv[1])
