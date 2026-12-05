"""YSK çevre × parti tablosundan (parti_tamamla.py çıktısı) 2023 sandalyelerini D'Hondt ile
yeniden üretir ve public/data/bolgeler.json'daki resmî sonuçla karşılaştırır. Ayrıca
bolgeler.json'daki yurt içi parti oylarının YSK'nın gerçek çevre oylarından ne kadar saptığını ölçer.

Kullanım: python3 -I dhondt_dogrula.py <repo_kökü> <ysk2023_cevre_parti_tam.csv>
"""
import csv
import json
import pathlib
import sys

ITTIFAK = [['akp', 'mhp', 'yrp', 'bbp'], ['chp', 'iyi'], ['ysp', 'tip'], ['zafer']]


def dhondt(oy: dict, n: int) -> dict:
    s = {p: 0 for p in oy}
    for _ in range(n):
        p = max(oy, key=lambda k: (oy[k] / (s[k] + 1), oy[k]))
        s[p] += 1
    return s


def main() -> None:
    root = pathlib.Path(sys.argv[1])
    tab: dict = {}
    for r in csv.DictReader(open(sys.argv[2], encoding='utf-8')):
        tab.setdefault(r['id'], {})[r['parti']] = (int(r['cevre_oyu']), int(r['yurtdisi_oyu']))
    bj = json.loads((root / 'public' / 'data' / 'bolgeler.json').read_text(encoding='utf-8'))
    P = bj['partiler']
    genel = {}
    for t in tab.values():
        for p, (c, d) in t.items():
            genel[p] = genel.get(p, 0) + c + d
    G = sum(genel.values())
    gecen = set()
    for itt in ITTIFAK:
        if sum(genel[p] for p in itt) / G >= 0.07:
            gecen |= set(itt)
    print('Barajı geçen:', sorted(gecen), 'G =', G)
    tutan, ulusal = 0, {}
    sapma = {p: [] for p in P if p != 'diger'}
    for b in bj['bolgeler']:
        t = tab[b['id']]
        mv = dhondt({p: sum(t[p]) for p in gecen}, b['sandalye'])
        for p, v in mv.items():
            ulusal[p] = ulusal.get(p, 0) + v
        resmi = dict(zip(['akp', 'chp', 'mhp', 'iyi', 'ysp'], b['mv2023']))
        ok = all(mv[p] == resmi[p] for p in resmi) and mv['yrp'] + mv['tip'] == b['digerMv2023']
        tutan += ok
        if not ok:
            print('FARK', b['id'], mv, resmi)
        for i, p in enumerate(P):
            if p in sapma:
                sapma[p].append(b['oy'][i] - t[p][0])
    print(f'D\'Hondt: {tutan}/87 bölge resmî sonuçla aynı; ulusal {dict(sorted(ulusal.items()))}')
    # 2023 oylarıyla YSK 2026/109 sandalye dağılımı (Güdül'ün Ankara 2→3 geçişi oy düzeyinde ihmal edildi)
    s26 = {b['id']: b['sandalye'] for b in bj['bolgeler']}
    s26.update({'ankara3': 13, 'bursa1': 11, 'istanbul2': 25, 'antalya': 18, 'karabuk': 2, 'erzurum': 5,
                'hatay': 10, 'kutahya': 4, 'yozgat': 3, 'eskisehir': 7, 'mugla': 8, 'tunceli': 2,
                'sanliurfa': 15})
    assert sum(s26.values()) == 600
    u26 = {}
    for b in bj['bolgeler']:
        t = tab[b['id']]
        for p, v in dhondt({p: sum(t[p]) for p in gecen}, s26[b['id']]).items():
            u26[p] = u26.get(p, 0) + v
    print('2023 oyları + 2026/109 dağılımı:', {p: f'{u26[p]} ({u26[p] - ulusal[p]:+d})' for p in sorted(u26)})
    print('bolgeler.json yurt içi oy − YSK çevre oyu (bölge başına):')
    for p, d in sapma.items():
        print(f'  {p:9} ort |fark| {sum(abs(x) for x in d) / len(d):8.0f}  en büyük {max(d, key=abs):+8d}')


if __name__ == '__main__':
    main()
