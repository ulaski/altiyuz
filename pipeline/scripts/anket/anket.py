"""Anket hattı: (isteğe bağlı) ham veriyi çek → ayrıştır → birleştir → ortala → JSON yaz.

    python3 -I pipeline/scripts/anket/anket.py            # yerel ham veriden yeniden hesapla
    python3 -I pipeline/scripts/anket/anket.py --cek      # önce kaynakları indir
    python3 -I pipeline/scripts/anket/anket.py --ozet ozet.md   # PR açıklaması için özet yaz
    python3 -I pipeline/scripts/anket/anket.py --cek --yalniz-degisirse   # GitHub Action: yeni anket yoksa dokunma

Çıktılar:
  public/data/anketler.json   eğilim serisi, anket listesi, ev etkileri (arayüz)
  data/anketler/ozet.json     güncel ortalama ve tarih (projeksiyon girdisi, derlemeye gömülü)
Doğrulama hatası olursa hiçbir dosya yazılmaz ve çıkış kodu 1 olur.
"""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ayristir as A  # noqa: E402
import cek  # noqa: E402
from birlestir import birlestir, kimlik  # noqa: E402
from ortala import ortala  # noqa: E402

KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
HAM = os.path.join(KOK, 'data', 'raw', 'anketler')
AYAR = os.path.join(KOK, 'data', 'anketler')
CIKTI = os.path.join(KOK, 'public', 'data', 'anketler.json')
OZET = os.path.join(AYAR, 'ozet.json')
SIRA = ['akp', 'yep', 'chp', 'dem', 'mhp', 'iyi', 'zafer', 'anahtar', 'yrp', 'tip', 'bbp']


def oku(yol, varsayilan=None):
    if not os.path.exists(yol):
        return varsayilan
    with open(yol, encoding='utf-8') as f:
        return json.load(f)


def yaz(yol, veri, girinti=None):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    with open(yol, 'w', encoding='utf-8') as f:
        json.dump(veri, f, ensure_ascii=False, indent=girinti, separators=None if girinti else (',', ':'))
        f.write('\n')


def kirilma_tarihi() -> dt.date:
    v = oku(os.path.join(KOK, 'data', 'varsayimlar', 'varsayimlar.json'))
    tarihler = [o['tarih'] for o in v.get('olaylar', []) if o.get('tur') == 'kirilma']
    # Kırılma günü kendisi dahil edilmez: ertesi gün başlar
    return dt.date.fromisoformat(max(tarihler)) + dt.timedelta(days=1)


def puanlar() -> tuple[dict[str, float], dict[str, str]]:
    p, ad = {}, {}
    with open(os.path.join(AYAR, 'sirket_puanlari.csv'), encoding='utf-8') as f:
        for r in csv.DictReader(f):
            p[r['firm']] = float(r['rating_weight'])
            ad[r['firm']] = r['label']
    return p, ad


def r1(x):
    return None if x is None else round(x, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--cek', action='store_true', help='kaynakları indir')
    ap.add_argument('--bugun', help='hesap günü (YYYY-AA-GG), varsayılan bugün')
    ap.add_argument('--ozet', help='PR açıklaması için markdown özetin yazılacağı dosya')
    ap.add_argument('--yalniz-degisirse', action='store_true',
                    help='anket listesi öncekiyle aynıysa hiçbir dosya yazma (zamanlanmış güncelleme için)')
    arg = ap.parse_args()
    bugun = dt.date.fromisoformat(arg.bugun) if arg.bugun else dt.date.today()
    kirilma = kirilma_tarihi()

    wiki_yol = os.path.join(HAM, 'wikipedia.wiki')
    meta_yol = os.path.join(HAM, 'wikipedia.json')
    sm_yol = os.path.join(HAM, 'siyasetmarkt.json')
    cek_uyarilari: list[str] = []
    if arg.cek:
        metin, meta = cek.wikipedia()
        with open(wiki_yol, 'w', encoding='utf-8') as f:
            f.write(metin)
        yaz(meta_yol, meta, 1)
        # İkincil kaynak: indirilemezse son anlık görüntüyle devam edilir
        try:
            yaz(sm_yol, cek.siyasetmarkt(), 1)
        except Exception as e:  # noqa: BLE001
            cek_uyarilari.append(f'İkincil kaynak indirilemedi, önceki anlık görüntü kullanıldı: {e}')

    with open(wiki_yol, encoding='utf-8') as f:
        wikitext = f.read()
    try:
        wiki = A.ayristir(wikitext)
    except A.BicimHatasi as e:
        print(f'HATA (Wikipedia biçimi): {e}', file=sys.stderr)
        sys.exit(1)
    sm = A.siyasetmarkt(oku(sm_yol, {'data': []}))
    elle = oku(os.path.join(AYAR, 'elle.json'), {})
    anketler, hatalar, uyarilar = birlestir(wiki, sm, elle, kirilma)
    uyarilar = cek_uyarilari + uyarilar
    if hatalar:
        print('HATA (doğrulama):\n- ' + '\n- '.join(hatalar), file=sys.stderr)
        sys.exit(1)

    pn, adlar = puanlar()
    partiler = [p for p in SIRA if sum(1 for a in anketler if p in a['oylar']) >= 5]
    o = ortala(anketler, pn, partiler, bugun, kirilma)
    uyarilar += o['uyarilar']

    # Görünen şirket adı: puan tablosundaki etiket, yoksa en son kullanılan yazım
    for a in anketler:
        adlar.setdefault(a['sirket'], a['sirketAd'])

    ort = {p: v['ort'] for p, v in o['partiler'].items()}
    diger = 100 - sum(ort.values())
    if diger < 0:
        ort = {p: v * 100 / sum(ort.values()) for p, v in ort.items()}
        diger = 0.0

    # Projeksiyon girdisi: onda bire yuvarlanmış, toplam tam 100
    yuvarlak = {p: round(v, 1) for p, v in ort.items()}
    yuvarlak['diger'] = round(100 - sum(yuvarlak.values()), 1)

    onceki = oku(OZET, {})
    onceki_cikti = oku(CIKTI, {})
    eski_kimlikler = set(onceki_cikti.get('kimlikler', []))

    meta = oku(meta_yol, {})
    cikti = {
        'tarih': bugun.isoformat(),
        'kirilma': kirilma.isoformat(),
        'anketSayisi': len(o['kullanilan']),
        'sirketSayisi': len(o['anketSayisi']),
        'wikipediaRevizyon': meta.get('revizyon'),
        'partiler': {
            # Projeksiyon girdisiyle birebir aynı (toplamı 100'e tamamlanmış) değerler
            **{p: {'ort': yuvarlak[p], 'sd': round(v['sd'], 2), 'otuzGunOnce': r1(v['otuzGunOnce'])}
               for p, v in o['partiler'].items()},
            'diger': {'ort': yuvarlak['diger']},
        },
        'seri': {
            'baslangic': kirilma.isoformat(),
            'partiler': {p: {'o': [round(x, 2) for x, _ in v['seri']], 's': [round(s, 2) for _, s in v['seri']]}
                         for p, v in o['partiler'].items()},
        },
        'anketler': [
            {
                'sirket': q['firma'],
                'tarih': q['t'].isoformat(),
                'bitis': q['a']['bitis'],
                'orneklem': q['a'].get('orneklem'),
                'url': q['a'].get('url'),
                'oylar': {p: r1(v) for p, v in q['a']['oylar'].items()},
            }
            for q in sorted(o['kullanilan'], key=lambda q: q['t'], reverse=True)
        ],
        'sirketler': {
            f: {
                'ad': adlar.get(f, f),
                'anket': o['anketSayisi'][f],
                'puan': round(o['puan'][f], 2),
                'puanli': f in pn,
                'ev': {p: round(h, 1) for p, h in o['ev'][f].items()},
            }
            for f in sorted(o['anketSayisi'], key=lambda f: -o['anketSayisi'][f])
        },
        'kimlikler': sorted(kimlik(q['a']) for q in o['kullanilan']),
    }
    if arg.yalniz_degisirse and cikti['anketler'] == onceki_cikti.get('anketler'):
        print('Anket listesi değişmedi; dosyalar yazılmadı.')
        return
    yaz(CIKTI, cikti)
    yaz(OZET, {'tarih': bugun.isoformat(), 'ortalama': yuvarlak,
               'sd': {p: round(v['sd'], 2) for p, v in o['partiler'].items()}}, 2)

    # Özet (konsol ve PR açıklaması)
    satirlar = [f"## Anket ortalaması · {bugun.isoformat()}", '',
                f"{len(o['kullanilan'])} anket, {len(o['anketSayisi'])} şirket (kırılma: {kirilma.isoformat()}).", '',
                '| Parti | Ortalama | ±SD | Önceki | Fark |', '|---|---:|---:|---:|---:|']
    for p in list(o['partiler']) + ['diger']:
        yeni = yuvarlak[p]
        eski = onceki.get('ortalama', {}).get(p)
        sd = o['partiler'][p]['sd'] if p in o['partiler'] else None
        fark = '' if eski is None else f'{yeni - eski:+.1f}'
        satirlar.append(f"| {p} | {yeni:.1f} | {'' if sd is None else f'{sd:.1f}'} | {'' if eski is None else f'{eski:.1f}'} | {fark} |")
    yeniler = [q for q in o['kullanilan'] if kimlik(q['a']) not in eski_kimlikler]
    if eski_kimlikler and yeniler:
        satirlar += ['', '### Yeni anketler', '']
        for q in sorted(yeniler, key=lambda q: q['t'], reverse=True):
            a = q['a']
            degerler = ', '.join(f"{p} {a['oylar'][p]:g}" for p in SIRA[:6] if p in a['oylar'])
            url = a.get('url') or ''
            guvenli = re.fullmatch(r'https?://[^\s()<>\[\]]+', url)
            baglanti = f" · [kaynak]({url})" if guvenli else ''
            satirlar.append(f"- **{adlar.get(q['firma'], q['firma'])}** ({a['bitis']}, n={a.get('orneklem') or '?'}): {degerler}{baglanti}")
    silinen = eski_kimlikler - {kimlik(q['a']) for q in o['kullanilan']}
    if silinen:
        uyarilar.append(f"Önceki sürümde olup artık bulunmayan anketler: {', '.join(sorted(silinen))}")
    buyuk = [p for p in yuvarlak if p in onceki.get('ortalama', {}) and abs(yuvarlak[p] - onceki['ortalama'][p]) > 1]
    if buyuk:
        uyarilar.append(f"Ortalaması 1 puandan fazla değişen partiler: {', '.join(buyuk)}")
    if uyarilar:
        satirlar += ['', '### Gözden geçir', ''] + [f'- {u}' for u in uyarilar]
    if meta:
        satirlar += ['', f"Wikipedia revizyonu: {meta.get('revizyon')} ({meta.get('zaman')})"
                     + ('' if meta.get('revizyon') == meta.get('enSonRevizyon') else ' · son 24 saatteki düzenlemeler henüz alınmadı')]
    metin = '\n'.join(satirlar) + '\n'
    print(metin)
    if arg.ozet:
        with open(arg.ozet, 'w', encoding='utf-8') as f:
            f.write(metin)


if __name__ == '__main__':
    main()
