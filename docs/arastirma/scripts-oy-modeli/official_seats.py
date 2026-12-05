"""Parse elected-party per district from tr.wikipedia 'TBMM 28. dönem milletvekilleri listesi' wikitext.
Usage: python3 -I official_seats.py /path/tbmm28.txt  -> prints {district: {party: seats}} as TSV"""
import re, sys, collections
t = open(sys.argv[1], encoding='utf-8').read()
s = t.index('== Milletvekilleri ==', 0); e = t.index('== Kaynakça ==')
tab = t[s:e]
chunks = tab.split('\n|-')
cur = None; remaining = 0; party = None
res = collections.OrderedDict()
link = re.compile(r'\[\[([^\]|]+)(?:\|([^\]]*))?\]\]')
for ch in chunks:
    toks = [(m.group(1), m.group(2), m.start()) for m in link.finditer(ch)]
    hdr = [x for x in toks if 'milletvekilleri listesi' in x[0]]
    if hdr:
        cur = (hdr[0][1] or hdr[0][0]).strip(); remaining = 0
        toks = [x for x in toks if 'milletvekilleri listesi' not in x[0]]
    if not toks or cur is None: continue
    if ch.strip().startswith('!'): continue
    mp = toks[0]
    if remaining == 0:
        if len(toks) < 2: continue
        p = toks[1]
        pre = ch[:p[2]]
        m = re.findall(r'rowspan="?(\d+)"?\s*\|\s*$', pre)
        n = int(m[-1]) if m else 1
        party = p[0]; remaining = n
    res.setdefault(cur, collections.Counter())[party] += 1
    remaining -= 1
ab = {'Adalet ve Kalkınma Partisi': 'AKP', 'Cumhuriyet Halk Partisi': 'CHP', 'Milliyetçi Hareket Partisi': 'MHP',
      'İYİ Parti': 'İYİ', 'Halkların Eşitlik ve Demokrasi Partisi': 'YSP', 'Yeşil Sol Parti': 'YSP',
      'Yeniden Refah Partisi': 'YRP', 'Türkiye İşçi Partisi (2017)': 'TİP'}
tot = collections.Counter()
for d, c in res.items():
    cc = collections.Counter({ab.get(k, k): v for k, v in c.items()})
    tot.update(cc)
    print(d, sum(cc.values()), dict(cc), sep='\t')
print('TOPLAM', sum(tot.values()), dict(tot), sep='\t')
