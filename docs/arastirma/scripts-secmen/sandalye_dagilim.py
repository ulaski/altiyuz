"""2839 sayılı Kanun md. 4'e göre 600 milletvekilinin illere dağılımı (her ile 1 + kalan 519
Hare kotası / en büyük kalan) ve resmî YSK cetvelleriyle karşılaştırma.

Girdi:
  - en.wikipedia "Provinces of Turkey" API JSON'u (ADNKS 31.12.2021 sütunu)
  - tr.wikipedia "Türkiye'nin illeri" API JSON'u (ADNKS 31.12.2025 sütunu; kaynak TÜİK veriportali press/53899)
  - public/data/bolgeler.json (2023 seçiminde uygulanan dağılım)
Kullanım: python3 -I sandalye_dagilim.py <repo_kökü> <en-iller.json> <tr-iller.json>
"""
import json
import math
import pathlib
import re
import sys
import unicodedata

# YSK 2026/109 (27.02.2026) Ek (I) cetveli — ADNKS 31.12.2025
YSK_2026 = {
    'adana': 15, 'adiyaman': 5, 'afyonkarahisar': 6, 'agri': 4, 'amasya': 3, 'ankara': 37,
    'antalya': 18, 'artvin': 2, 'aydin': 8, 'balikesir': 9, 'bilecik': 2, 'bingol': 3, 'bitlis': 3,
    'bolu': 3, 'burdur': 3, 'bursa': 21, 'canakkale': 4, 'cankiri': 2, 'corum': 4, 'denizli': 7,
    'diyarbakir': 12, 'edirne': 4, 'elazig': 5, 'erzincan': 2, 'erzurum': 5, 'eskisehir': 7,
    'gaziantep': 14, 'giresun': 4, 'gumushane': 2, 'hakkari': 3, 'hatay': 10, 'isparta': 4,
    'mersin': 13, 'istanbul': 96, 'izmir': 28, 'kars': 3, 'kastamonu': 3, 'kayseri': 10,
    'kirklareli': 3, 'kirsehir': 2, 'kocaeli': 14, 'konya': 15, 'kutahya': 4, 'malatya': 6,
    'manisa': 10, 'kahramanmaras': 8, 'mardin': 6, 'mugla': 8, 'mus': 3, 'nevsehir': 3, 'nigde': 3,
    'ordu': 6, 'rize': 3, 'sakarya': 8, 'samsun': 9, 'siirt': 3, 'sinop': 2, 'sivas': 5,
    'tekirdag': 8, 'tokat': 5, 'trabzon': 6, 'tunceli': 2, 'sanliurfa': 15, 'usak': 3, 'van': 8,
    'yozgat': 3, 'zonguldak': 5, 'aksaray': 4, 'bayburt': 1, 'karaman': 3, 'kirikkale': 3,
    'batman': 5, 'sirnak': 4, 'bartin': 2, 'ardahan': 2, 'igdir': 2, 'yalova': 3, 'karabuk': 2,
    'kilis': 2, 'osmaniye': 4, 'duzce': 3,
}
assert sum(YSK_2026.values()) == 600 and len(YSK_2026) == 81
# YSK 2026/109 Ek (II) cetvellerindeki il nüfusları (çapraz kontrol)
YSK_2026_NUFUS = {'ankara': 5910320, 'bursa': 3263011, 'istanbul': 15754053, 'izmir': 4504185}


def norm(s: str) -> str:
    s = s.strip().replace('İ', 'i').replace('I', 'ı').lower().replace('ı', 'i')
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]', '', s)


def wikitext(path: str) -> str:
    d = json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
    p = next(iter(d['query']['pages'].values()))
    r = p['revisions'][0]
    print(f'  {p["title"]}: revid {r["revid"]} ({r["timestamp"]})')
    return r['slots']['main']['*']


def satirlar(t: str):
    tablo = t[t.find('{|'):]
    for blok in tablo.split('\n|-')[1:]:
        hucre = [h.strip() for h in blok.split('\n') if h.startswith('|') and not h.startswith('|}')]
        yield [re.sub(r'^\|\s*(style="[^"]*"\s*\|)?\s*', '', h) for h in hucre]


def nufus_2021(path: str) -> dict:
    out = {}
    t = wikitext(path)
    i = t.find('Population <br>estimate')
    t = t[t.rfind('{|', 0, i):]
    for h in satirlar(t):
        if len(h) < 7:
            continue
        m = re.search(r'\[\[(?:[^|\]]+\|)?([^\]]+)\]\]', h[1])
        if not m:
            continue
        k = 5 if 'colspan' in h[1] else 6   # İstanbul satırında ad ve merkez birleşik hücre
        try:
            out[norm(m.group(1))] = int(h[k].replace(',', ''))
        except ValueError:
            pass
    return out


def nufus_2025(path: str) -> dict:
    out = {}
    t = wikitext(path)
    t = t[t.find("== Türkiye'deki illerin listesi"):]
    for h in satirlar(t):
        if len(h) < 6:
            continue
        m = re.search(r'\[\[(?:[^|\]]+\|)?([^\]]+)\]\]', h[0])
        if not m:
            continue
        try:
            out[norm(m.group(1))] = int(h[5].replace('.', ''))
        except ValueError:
            pass
    return out


def hare(nufus: dict, toplam: int = 600) -> tuple[dict, dict, float]:
    """Her ile 1 + kalan sandalyeler Türkiye nüfusu / kalan kotasıyla, artıklar büyükten küçüğe."""
    kalan = toplam - len(nufus)
    T = sum(nufus.values())
    q = T / kalan
    tam = {il: math.floor(n / q) for il, n in nufus.items()}
    artik = {il: n - tam[il] * q for il, n in nufus.items()}
    eksik = kalan - sum(tam.values())
    sira = sorted(artik, key=lambda il: artik[il], reverse=True)
    for il in sira[:eksik]:
        tam[il] += 1
    son_artik = artik[sira[eksik - 1]]   # son sandalyeyi alan ilin artığı
    ilk_alamayan = artik[sira[eksik]]
    sandalye = {il: 1 + tam[il] for il in nufus}
    # Marj: kazanmak için gereken ek nüfus / kaybetmeden önceki tampon (diğer iller sabitken, yaklaşık)
    marj = {}
    for il in nufus:
        if il in sira[:eksik]:
            marj[il] = ('tampon', artik[il] - ilk_alamayan)
        else:
            marj[il] = ('gerekli', son_artik - artik[il])
    return sandalye, marj, q


def main() -> None:
    root = pathlib.Path(sys.argv[1])
    print('Kaynak revizyonlar:')
    n21 = nufus_2021(sys.argv[2])
    n25 = nufus_2025(sys.argv[3])
    assert len(n21) == 81 and len(n25) == 81, (len(n21), len(n25), set(YSK_2026) ^ set(n25))
    for il, v in YSK_2026_NUFUS.items():
        assert n25[il] == v, (il, n25[il], v)
    print(f'ADNKS 2021 toplam {sum(n21.values()):,}; ADNKS 2025 toplam {sum(n25.values()):,} '
          f'(4 büyükşehir YSK cetveliyle birebir aynı)')

    bj = json.loads((root / 'public' / 'data' / 'bolgeler.json').read_text(encoding='utf-8'))
    s23 = {}
    for b in bj['bolgeler']:
        s23[b['il']] = s23.get(b['il'], 0) + b['sandalye']

    h21, _, q21 = hare(n21)
    h25, marj25, q25 = hare(n25)
    print(f'\nKota 2021: {q21:,.1f} kişi/sandalye; kota 2025: {q25:,.1f}')
    f21 = {il: (h21[il], s23[il]) for il in s23 if h21[il] != s23[il]}
    print(f'Hare(ADNKS 2021) vs 2023 seçimi: {81 - len(f21)}/81 il aynı; farklar: {f21}')
    f25 = {il: (h25[il], YSK_2026[il]) for il in YSK_2026 if h25[il] != YSK_2026[il]}
    print(f'Hare(ADNKS 2025) vs YSK 2026/109: {81 - len(f25)}/81 il aynı; farklar: {f25}')

    print('\n2023 seçimi → YSK 2026/109 değişimi:')
    for il in sorted(YSK_2026, key=lambda k: YSK_2026[k] - s23[k]):
        d = YSK_2026[il] - s23[il]
        if d:
            print(f'  {il:15} {s23[il]:3} → {YSK_2026[il]:3} ({d:+d})')

    print('\nEn kırılgan iller (ADNKS 2025, diğer iller sabitken yaklaşık nüfus marjı):')
    kazan = sorted([(v, il) for il, (t, v) in marj25.items() if t == 'gerekli'])[:10]
    kaybet = sorted([(v, il) for il, (t, v) in marj25.items() if t == 'tampon'])[:10]
    print('  sandalye kazanmaya en yakın:', [(il, f'{v:,.0f}', f'%{100 * v / n25[il]:.2f}') for v, il in kazan])
    print('  sandalye kaybetmeye en yakın:', [(il, f'{v:,.0f}', f'%{100 * v / n25[il]:.2f}') for v, il in kaybet])
    print('\nil,nufus2021,nufus2025,mv2023,hare2025,ysk2026,marj_turu,marj_kisi')
    for il in sorted(n25):
        t, v = marj25[il]
        print(f'{il},{n21[il]},{n25[il]},{s23[il]},{h25[il]},{YSK_2026[il]},{t},{v:.0f}')


if __name__ == '__main__':
    main()
