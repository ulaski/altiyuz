"""Ham anket kaynaklarını indirir (yalnızca metin olarak işlenir, hiçbir içerik çalıştırılmaz).

- Wikipedia: MediaWiki API. Vandalizme karşı en az 24 saatlik "olgun" son revizyon kullanılır.
- siyasetmarkt: herkese açık salt-okunur /api/polls ucu (günde birkaç istek).
"""
import datetime as dt
import json
import urllib.parse
import urllib.request

UA = 'Altiyuz-anket/1.0'
WIKI_API = 'https://tr.wikipedia.org/w/api.php'
WIKI_SAYFA = 'Bir sonraki Türkiye genel seçimleri için yapılan anketler'
SM_API = 'https://siyasetmarkt.com/api/polls?limit=1000'
OLGUNLUK = dt.timedelta(hours=24)


def _al(url: str) -> bytes:
    istek = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
    with urllib.request.urlopen(istek, timeout=30) as y:
        return y.read()


def _wiki(params: dict) -> dict:
    q = urllib.parse.urlencode({**params, 'format': 'json', 'formatversion': 2})
    return json.loads(_al(f'{WIKI_API}?{q}'))


def wikipedia(simdi: dt.datetime | None = None) -> tuple[str, dict]:
    """(wikitext, meta). Son düzenleme 24 saatten yeniyse ondan önceki olgun revizyonu döndürür."""
    simdi = simdi or dt.datetime.now(dt.timezone.utc)
    r = _wiki({'action': 'query', 'prop': 'revisions', 'titles': WIKI_SAYFA,
               'rvprop': 'ids|timestamp', 'rvlimit': 50})
    revler = r['query']['pages'][0]['revisions']
    secilen = next(
        (v for v in revler if simdi - dt.datetime.fromisoformat(v['timestamp'].replace('Z', '+00:00')) >= OLGUNLUK),
        revler[-1],
    )
    c = _wiki({'action': 'query', 'prop': 'revisions', 'revids': secilen['revid'],
               'rvprop': 'ids|timestamp|content', 'rvslots': 'main'})
    rev = c['query']['pages'][0]['revisions'][0]
    meta = {'revizyon': rev['revid'], 'zaman': rev['timestamp'], 'enSonRevizyon': revler[0]['revid']}
    return rev['slots']['main']['content'], meta


def siyasetmarkt() -> dict:
    v = json.loads(_al(SM_API))
    if not isinstance(v, dict) or not isinstance(v.get('data'), list):
        raise ValueError('siyasetmarkt yanıtı beklenen biçimde değil')
    v['data'].sort(key=lambda x: (x.get('pollDate', ''), x.get('id', '')), reverse=True)
    return v
