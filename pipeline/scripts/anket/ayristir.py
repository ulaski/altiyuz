"""tr.wikipedia "Bir sonraki Türkiye genel seçimleri için yapılan anketler" wikitext'ini ankete çevirir.

Sütunlar başlık metninden eşlenir; tanınmayan bir başlık çıkarsa (ör. vandalizmle "A" → "DEVA")
sessizce yanlış veri üretmek yerine hata verilir.
"""
import re

import wikitable as W

YAKINLIK = {'FFF1C4': 'akp', 'FFC2C2': 'chp', 'D0EBFF': 'iyi', 'E2D3EE': 'dem'}
SUTUNLAR = {
    'AKP': 'akp', 'CHP': 'chp', 'MHP': 'mhp', 'İYİ': 'iyi', 'DEM': 'dem', 'YRP': 'yrp',
    'ZP': 'zafer', 'TİP': 'tip', 'A': 'anahtar', 'YEP': 'yep', 'YP': 'yep', 'Diğer': 'diger', 'Fark': None,
}
ILK_UC = ['Tarih', 'Anket şirketi', 'Örneklem']


class BicimHatasi(Exception):
    pass


def _yillar(satirlar):
    """Satır numarası → bölüm yılı (=== 2026 === başlıkları)."""
    yil_at, cur = {}, None
    for i, ln in enumerate(satirlar, 1):
        m = re.match(r'^===\s*(20\d\d)\s*===', ln)
        if m:
            cur = int(m.group(1))
        if ln.startswith('== ') and cur and any(k in ln.lower() for k in ('ortalama', 'projeksiyon', 'senaryo')):
            cur = None
        yil_at[i] = cur
    return yil_at


def ayristir(wikitext: str) -> list[dict]:
    yil_at = _yillar(wikitext.split('\n'))
    out = []
    for bas, tablo in W.tables(wikitext):
        yil = yil_at.get(bas)
        if not yil:
            continue
        satirlar = W.table_rows(tablo)
        if not satirlar:
            continue
        basliklar = [c['text'] for c in satirlar[0]['cells']]
        if not basliklar or basliklar[0] != 'Tarih':
            continue  # en yüksek / en düşük özet tabloları
        if basliklar[:3] != ILK_UC:
            raise BicimHatasi(f'{yil} tablosunda beklenmeyen ilk sütunlar: {basliklar[:3]}')
        bilinmeyen = [b for b in basliklar[3:] if b not in SUTUNLAR]
        if bilinmeyen:
            raise BicimHatasi(f'{yil} tablosunda tanınmayan sütun başlığı: {bilinmeyen}')
        sutun = [SUTUNLAR.get(b) for b in basliklar]
        for r in W.grid(satirlar):
            hucre = r['cells']
            if not hucre or (any(c['header'] for c in hucre[:3]) and not hucre[0]['text'][:1].isdigit()):
                continue
            if any(c['colspan'] > 3 for c in hucre) or len(hucre) < len(sutun) - 1:
                continue  # olay satırları
            tarih = hucre[0]['text']
            s, e, hassasiyet = W.parse_date(tarih, yil)
            if e is None:
                continue
            sirket = re.sub(r'\s+', ' ', hucre[1]['text']).strip()
            if sirket in ('Genel seçimler', 'Yerel seçimler'):
                continue
            m = re.search(r'#([0-9A-Fa-f]{6})', hucre[1]['attrs'])
            u = (re.search(r'\[(https?://[^\s\]]+)', hucre[1]['raw']) or re.search(r'\[(https?://[^\s\]]+)', hucre[0]['raw'])
                 # Kaynak şablonu ({{Web kaynağı |url=…}}) içindeki bağlantı
                 or re.search(r'\burl\s*=\s*(https?://[^\s|}]+)', hucre[1]['raw']))
            oylar = {}
            for k in range(3, len(sutun)):
                p = sutun[k]
                if p and k < len(hucre):
                    v = W.num(hucre[k]['text'])
                    if v is not None:
                        oylar[p] = v
            out.append({
                'kaynak': 'wikipedia',
                'sirketAd': sirket,
                'baslangic': s.isoformat() if s else None,
                'bitis': e.isoformat(),
                'hassasiyet': hassasiyet,  # day | month
                'orneklem': W.sample(hucre[2]['text']),
                'yakinlik': YAKINLIK.get(m.group(1).upper()) if m else None,
                'kararsizDagitildi': '(*)' in tarih,
                'oylar': oylar,
                'url': u.group(1) if u else None,
            })
    if not out:
        raise BicimHatasi('Hiç anket ayrıştırılamadı; sayfa biçimi değişmiş olabilir.')
    return out


SM_PARTI = {'akp': 'akp', 'yeni-parti': 'yep', 'chp': 'chp', 'dem-parti': 'dem', 'mhp': 'mhp', 'iyip': 'iyi',
            'zp': 'zafer', 'a-parti': 'anahtar', 'yye': 'yrp', 'tip': 'tip', 'bbp': 'bbp'}


def siyasetmarkt(veri: dict) -> list[dict]:
    """siyasetmarkt /api/polls yanıtı → anket listesi. Tanınmayan partiler 'diger'e eklenir."""
    out = []
    for x in veri['data']:
        oylar, diger = {}, 0.0
        for pp in x['parties']:
            p = SM_PARTI.get(pp['partyId'])
            if p:
                oylar[p] = float(pp['percentage'])
            else:
                diger += float(pp['percentage'])
        toplam = sum(oylar.values()) + diger
        oylar['diger'] = round(max(0.0, 100 - toplam) + diger, 1)
        out.append({
            'kaynak': 'siyasetmarkt',
            'sirketAd': x['source'],
            'baslangic': None,
            'bitis': x['pollDate'][:10],
            'hassasiyet': 'yayin',
            'orneklem': x.get('sampleSize') or None,
            'yakinlik': None,
            'kararsizDagitildi': False,
            'oylar': oylar,
            'url': x.get('sourceUrl') or None,
        })
    return out
