"""Zafer gizli oy: 2024 yerel ağırlığı (ya) ve YSP-yoğun bölgelerde hata. LOO, Zafer'in 2023'te girdiği bölgeler."""
import csv, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]
d = ROOT / 'docs/arastirma/scripts-model'
sys.path.insert(0, str(d))
src = (d / 'gizli_oy_cv.py').read_text(encoding='utf-8').split("print('# Gizli")[0]
g = {'__file__': str(d / 'gizli_oy_cv.py')}
exec(compile(src, 'gizli_oy_cv', 'exec'), g)
M, P, I, pay, w, nuts, B, zskor, lg, DEG = (g[k] for k in ('M','P','I','pay','w','nuts','B','zskor','lg','DEG'))
yerel = {}
for r in csv.DictReader(open(ROOT / 'data/raw/yerel2024/bolge.csv', encoding='utf-8')):
    if r['tur'] == 'meclis': yerel[(r['bolge_id'], r['parti'])] = float(r['pay'])
ids = [b['id'] for b in B]; ad = [b.get('ad', b['id']) for b in B]
Z = zskor(DEG)
k = P.index('zafer'); ky = P.index('ysp')
y24 = [yerel.get((ids[i], 'zafer'), 0.0) for i in range(I)]
girdi = [i for i in range(I) if pay[i][k] > 0]
ikisi = [i for i in girdi if y24[i] > 0]
pr = {}; ye = {}
for i in girdi:
    eg = [j for j in girdi if j != i]
    b0, b = M.ridge([Z[j] for j in eg], [lg(pay[j][k]) for j in eg], [1.0]*len(eg), 0.3)
    pr[i] = M.expit(b0 + sum(x*y for x, y in zip(b, Z[i])))
    if y24[i] > 0:
        egi = [j for j in ikisi if j != i]
        rho = sum(w[j]*pay[j][k] for j in egi) / sum(w[j]*y24[j] for j in egi)
        ye[i] = rho*y24[i]
def hata(kume, ya, oransal=False):
    e = []; ag = []
    for i in kume:
        t = (1-ya)*pr[i] + ya*ye[i] if i in ye else pr[i]
        e.append(abs(t/pay[i][k]-1) if oransal else abs(t-pay[i][k])*100); ag.append(w[i])
    return sum(a*b for a, b in zip(e, ag))/sum(ag)
yogun = [i for i in ikisi if pay[i][ky] >= 0.15]
print(f'Zafer girdi {len(girdi)}, 2024 listeli {len(ikisi)}, YSP>=%15 ve listeli {len(yogun)}:', ', '.join(ad[i] for i in yogun))
print('ya   | tüm MAE | YSP-yoğun MAE | YSP-yoğun oransal | YSP-yoğun ort (tahmin/gerçek)')
for ya in (0, 0.25, 0.5, 0.75, 1.0):
    oran = sum((((1-ya)*pr[i]+ya*ye[i])/pay[i][k]) for i in yogun)/len(yogun)
    print(f'{ya:4.2f} | {hata(ikisi, ya):7.3f} | {hata(yogun, ya):13.3f} | {hata(yogun, ya, True):17.3f} | {oran:.2f}')
print('\nYSP-yoğun ayrıntı: bölge, YSP, gerçek, profil, yerel')
for i in yogun: print(f'  {ad[i]:14s} {pay[i][ky]*100:5.1f} {pay[i][k]*100:5.2f} {pr[i]*100:5.2f} {ye[i]*100:5.2f}')
