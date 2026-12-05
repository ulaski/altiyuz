"""MEDAS indirmelerini uzun biçimli temiz CSV'lere çevirir (cikti/adnks_*.csv, cikti/egitim25_*.csv).
Kullanım: python3 -I profil_medas_temiz.py <medas_indirme_dizini> <cikti_dizini>"""
import csv, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profil_medas_oku import oku
from profil_bolge_ortak import PLAKA, norm  # noqa

MED, OUT = sys.argv[1], sys.argv[2]
def yaz(ad, bas, satirlar):
    with open(os.path.join(OUT, ad), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(bas); w.writerows(satirlar)
    print(ad, len(satirlar))
def yer(r):
    il = PLAKA[r['kod']] if r['ilce_ad'] is None else norm(r['il_ad'])
    return il, (r['ilce_ad'] or ''), r['kod']

s = []
for ad in ('yas_il', 'yas_ilce'):
    for r in oku(os.path.join(MED, ad + '.csv')):
        s.append([*yer(r), r['yil'], r['etiket'], '' if r['deger'] is None else int(r['deger'])])
yaz('adnks_yas.csv', ['il', 'ilce', 'tuik_kod', 'yil', 'yas_grubu', 'nufus'], s)
s = []
for ad in ('egitim_il', 'egitim_ilce'):
    for r in oku(os.path.join(MED, ad + '.csv')):
        yas, egt = r['etiket'].split(' ve ', 1)
        s.append([*yer(r), r['yil'], yas, egt, '' if r['deger'] is None else int(r['deger'])])
yaz('egitim25.csv', ['il', 'ilce', 'tuik_kod', 'yil', 'yas_grubu', 'bitirilen_egitim', 'kisi'], s)
s = []
for ad in ('hane_il', 'hane_ilce'):
    for r in oku(os.path.join(MED, ad + '.csv')):
        s.append([*yer(r), r['yil'], r['deger']])
yaz('adnks_hane.csv', ['il', 'ilce', 'tuik_kod', 'yil', 'ort_hanehalki_buyuklugu'], s)
s = []
for r in oku(os.path.join(MED, 'nufus_ilce_tum.csv')):
    s.append([*yer(r), r['yil'], '' if r['deger'] is None else int(r['deger'])])
yaz('adnks_nufus_ilce_tum.csv', ['il', 'ilce', 'tuik_kod', 'yil', 'nufus'], s)
s = []
for r in oku(os.path.join(MED, 'koysehir_il.csv')):
    s.append([*yer(r), r['yil'], r['etiket'], '' if r['deger'] is None else int(r['deger'])])
yaz('adnks_koysehir_il.csv', ['il', 'ilce', 'tuik_kod', 'yil', 'yerlesim', 'nufus'], s)
# nüfusa kayıtlı olunan il: tam matris (ikamet → kayıt)
s = []
for r in oku(os.path.join(MED, 'kayit_il.csv')):   # satır = kayıtlı il, etiket = ikamet il
    s.append(['il', norm(r['etiket'].split(':')[-1]), '', r['yil'], PLAKA[r['kod']], '' if r['deger'] is None else int(r['deger'])])
for r in oku(os.path.join(MED, 'kayit_ilce.csv')):  # satır = ikamet ilçe, etiket = kayıtlı il
    s.append(['ilce', norm(r['il_ad']), r['ilce_ad'], r['yil'], norm(r['etiket'].split(':')[-1]), '' if r['deger'] is None else int(r['deger'])])
yaz('adnks_kayitli_il.csv', ['duzey', 'ikamet_il', 'ikamet_ilce', 'yil', 'nufusa_kayitli_il', 'kisi'], s)
