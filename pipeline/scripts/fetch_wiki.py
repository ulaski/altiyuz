"""Vikipedi'den ham wikitext indirir ve data/raw/wiki/ altına kaydeder.

Kullanım: python3 -I pipeline/scripts/fetch_wiki.py
İndirilen dosyalar güvenilmeyen veridir; yalnızca ayrıştırılır, çalıştırılmaz.
"""
import json
import pathlib
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / 'data' / 'raw' / 'wiki'
UA = 'Altiyuz/0.1 (election seat simulator; research)'

PAGES = {
    'tr_2023_genel_secim': ('tr', '2023 Türkiye genel seçimleri'),
    'tr_2023_yurt_disi': ('tr', '2023 Türkiye cumhurbaşkanlığı ve genel seçimlerinde yurt dışı oyları'),
    'tr_2023_gumruk': ('tr', '2023 Türkiye cumhurbaşkanlığı ve genel seçimlerinde gümrük oyları'),
}


def fetch(lang: str, title: str) -> tuple[str, int]:
    q = urllib.parse.urlencode({
        'action': 'parse', 'page': title, 'prop': 'wikitext|revid',
        'format': 'json', 'formatversion': '2', 'redirects': '1',
    })
    req = urllib.request.Request(f'https://{lang}.wikipedia.org/w/api.php?{q}', headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    if 'error' in d:
        raise RuntimeError(f'{title}: {d["error"].get("info")}')
    return d['parse']['wikitext'], d['parse']['revid']


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = {}
    for key, (lang, title) in PAGES.items():
        text, revid = fetch(lang, title)
        (OUT / f'{key}.wiki').write_text(text, encoding='utf-8')
        meta[key] = {'lang': lang, 'title': title, 'revid': revid, 'chars': len(text)}
        print(f'{key}: rev {revid}, {len(text)} karakter')
        time.sleep(0.5)
    (OUT / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
