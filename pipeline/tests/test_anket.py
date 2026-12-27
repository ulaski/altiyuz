"""Anket hattı testleri (standart kütüphane unittest).

    python3 -I pipeline/tests/test_anket.py
"""
import datetime as dt
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts', 'anket'))

import ayristir as A  # noqa: E402
from birlestir import birlestir, orta_tarih  # noqa: E402
from ortala import hazirla, ortala  # noqa: E402
from sirketler import anahtar  # noqa: E402

BASLIK = """=== 2026 ===
{| class="wikitable"
|-
! rowspan="2" |Tarih
! rowspan="2" |Anket şirketi
! rowspan="2" |Örneklem
! |[[Adalet ve Kalkınma Partisi|AKP]]
! |[[Cumhuriyet Halk Partisi|CHP]]
! |[[Yeni Parti (2026)|YEP]]
! rowspan="2" |Diğer
! rowspan="2" |Fark
|-
! style="background: x" |
! style="background: x" |
! style="background: x" |
"""
SATIRLAR = """|-
|8-14 Eyl
|style="background:#FFF1C4" |[https://ornek.org/a Özdemir]
|2.020
|style="background:#FFF1C4" |'''35,4'''
|5,8
|24,0
|34,8
|11,4
|-
|EKİM
|GENAR
|
|33,5
|6,9
|23,7
|35,9
|9,8
|}
"""


def anket(sirket, bitis, oylar, kaynak='wikipedia', baslangic=None, hassasiyet='day', orneklem=1500):
    return {'kaynak': kaynak, 'sirketAd': sirket, 'baslangic': baslangic or bitis, 'bitis': bitis,
            'hassasiyet': hassasiyet, 'orneklem': orneklem, 'yakinlik': None,
            'kararsizDagitildi': False, 'oylar': dict(oylar), 'url': None}


class Ayristirma(unittest.TestCase):
    def test_satirlar_ve_tarihler(self):
        a = A.ayristir(BASLIK + SATIRLAR)
        self.assertEqual(len(a), 2)
        oz = a[0]
        self.assertEqual(oz['sirketAd'], 'Özdemir')
        self.assertEqual((oz['baslangic'], oz['bitis']), ('2026-09-08', '2026-09-14'))
        self.assertEqual(oz['orneklem'], 2020)
        self.assertEqual(oz['oylar'], {'akp': 35.4, 'chp': 5.8, 'yep': 24.0, 'diger': 34.8})
        self.assertEqual(oz['yakinlik'], 'akp')
        self.assertEqual(oz['url'], 'https://ornek.org/a')
        self.assertEqual(a[1]['hassasiyet'], 'month')
        self.assertIsNone(a[1]['orneklem'])

    def test_cok_satirli_kaynak_sablonu(self):
        # Vikipedi'de şirket hücresine eklenen çok satırlı {{Web kaynağı}}: "|url=" satırları hücre sayılmamalı
        satir = """|-
|28-31 Ekim
|Gündemar <ref>{{Web kaynağı
 |url=https://ornek.org/ekim
 |başlık=Ekim anketi
 |erişimtarihi=9 Aralık 2026
}}</ref>
|2370
|28,21
|8,18
|30,29
|33,32
|2,08
"""
        a = A.ayristir(BASLIK + satir + SATIRLAR)
        self.assertEqual(len(a), 3)
        g = a[0]
        self.assertEqual(g['sirketAd'], 'Gündemar')
        self.assertEqual(g['orneklem'], 2370)
        self.assertEqual(g['oylar'], {'akp': 28.21, 'chp': 8.18, 'yep': 30.29, 'diger': 33.32})
        self.assertEqual(g['url'], 'https://ornek.org/ekim')
        self.assertEqual(a[1]['sirketAd'], 'Özdemir')

    def test_taninmayan_baslik_hata_verir(self):
        with self.assertRaises(A.BicimHatasi):
            A.ayristir(BASLIK.replace('|YEP]]', '|DEVA]]') + SATIRLAR)

    def test_yeni_parti_iki_kisaltmayla_taninir(self):
        a = A.ayristir(BASLIK.replace('|YEP]]', '|YP]]') + SATIRLAR)
        self.assertEqual(a[0]['oylar']['yep'], 24.0)

    def test_bos_sayfa_hata_verir(self):
        with self.assertRaises(A.BicimHatasi):
            A.ayristir('== Başka bir şey ==')

    def test_sirket_anahtari(self):
        self.assertEqual(anahtar('Özdemir Araştırma'), anahtar('Özdemir'))
        self.assertEqual(anahtar('İvem'), 'IVEM')
        self.assertEqual(anahtar('ANK-AR'), 'ANKAR')
        self.assertEqual(anahtar('OCR Araştırma'), anahtar('ORC Araştırma'))


class Birlestirme(unittest.TestCase):
    def test_cift_kayit_tek_sayilir_ve_baglanti_alinir(self):
        w = [anket('ASAL', '2026-11-15', {'akp': 30, 'yep': 24}, baslangic='2026-11-10')]
        s = [anket('ASAL Araştırma', '2026-11-18', {'akp': 30, 'yep': 24}, kaynak='siyasetmarkt', hassasiyet='yayin'),
             anket('ATLAS', '2026-11-20', {'akp': 31, 'yep': 22}, kaynak='siyasetmarkt', hassasiyet='yayin')]
        s[0]['url'] = 'https://ornek.org/asal'
        sonuc, hatalar, _ = birlestir(w, s, {}, dt.date(2026, 7, 25))
        self.assertEqual(hatalar, [])
        self.assertEqual(len(sonuc), 2)
        asal = next(a for a in sonuc if a['sirket'] == 'ASAL')
        self.assertEqual(asal['kaynak'], 'wikipedia')
        self.assertEqual(asal['url'], 'https://ornek.org/asal')

    def test_vikipedide_sutunu_olmayan_parti_siyasetmarkttan_alinir(self):
        def bir(wiki_oy, sm_oy):
            w = [anket('Optimar', '2026-11-24', wiki_oy)]
            s = [anket('Optimar Araştırma', '2026-11-24', sm_oy, kaynak='siyasetmarkt', hassasiyet='yayin')]
            return birlestir(w, s, {}, dt.date(2026, 7, 25))[0][0]['oylar']
        # BBP 'diğer'den ayrılır, toplam değişmez, Vikipedi'deki değerler kalır
        self.assertEqual(bir({'akp': 30.9, 'yep': 19.1, 'diger': 3.9}, {'akp': 30.94, 'yep': 19.2, 'bbp': 1.3, 'diger': 2.6}),
                         {'akp': 30.9, 'yep': 19.1, 'bbp': 1.3, 'diger': 2.6})
        # Küçük taban farkı engel değil; Vikipedi'de boş bırakılan parti (Anahtar) de alınır
        self.assertEqual(bir({'akp': 28.6, 'diger': 6.2}, {'akp': 28.09, 'anahtar': 3.76, 'bbp': 1.21}),
                         {'akp': 28.6, 'anahtar': 3.76, 'bbp': 1.21, 'diger': 1.23})
        # Farklı tabandaki kayıtlar (ör. biri kararsız dağıtılmamış) karıştırılmaz; 'diğer' eksiye düşmez
        self.assertNotIn('bbp', bir({'akp': 25.0, 'diger': 3.9}, {'akp': 30.9, 'bbp': 1.3}))
        self.assertNotIn('bbp', bir({'akp': 30.9, 'diger': 1.0}, {'akp': 30.9, 'bbp': 1.3}))

    def test_yalniz_ay_bilinirse_siyasetmarkt_gunu_kullanilir(self):
        bugun = dt.date.today()
        ay_sonu = (bugun.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        w = [anket('GENAR', ay_sonu.isoformat(), {'akp': 32.8}, baslangic=bugun.replace(day=1).isoformat(),
                   hassasiyet='month')]
        s = [anket('GENAR Araştırma', bugun.isoformat(), {'akp': 32.8}, kaynak='siyasetmarkt', hassasiyet='yayin')]
        sonuc, hatalar, _ = birlestir(w, s, {}, dt.date(2026, 7, 25))
        self.assertEqual(hatalar, [])
        self.assertEqual([(a['kaynak'], a['bitis'], a['hassasiyet']) for a in sonuc],
                         [('wikipedia', bugun.isoformat(), 'yayin')])

    def test_ertesi_ay_yayimlanan_anket_kendi_ayinda_kalir(self):
        # BETİMAR'ın Temmuz anketi 1 Ağustos'ta yayımlandı; kırılma sonrasına kaymamalı
        w = [anket('BETİMAR', '2026-07-31', {'akp': 35.8}, baslangic='2026-07-01', hassasiyet='month')]
        s = [anket('BETİMAR Araştırma', '2026-08-01', {'akp': 35.8}, kaynak='siyasetmarkt', hassasiyet='yayin')]
        sonuc, _, _ = birlestir(w, s, {}, dt.date(2026, 7, 25))
        self.assertEqual(sonuc, [])

    def test_siyasetmarkt_icinde_cift_kayit_tek_sayilir(self):
        # Aynı anket iki haber bağlantısıyla iki kez listelenmiş (HBS, 7 Aralık 2026)
        s = [anket('HBS Araştırma', '2026-12-07', {'akp': 26.1, 'yep': 23.6}, kaynak='siyasetmarkt'),
             anket('HBS Araştırma', '2026-12-07', {'akp': 26.1, 'yep': 23.64}, kaynak='siyasetmarkt'),
             anket('HBS Araştırma', '2026-11-07', {'akp': 27, 'yep': 23}, kaynak='siyasetmarkt')]
        sonuc, hatalar, _ = birlestir([], s, {}, dt.date(2026, 7, 25))
        self.assertEqual(hatalar, [])
        self.assertEqual(sorted(a['bitis'] for a in sonuc), ['2026-11-07', '2026-12-07'])

    def test_elle_eklenen_kaynakta_varsa_tek_sayilir(self):
        w = [anket('ILSA', '2026-12-04', {'akp': 26, 'yep': 25})]
        elle = {'eklemeler': [
            {'sirketAd': 'İLSA', 'bitis': '2026-12-06', 'hassasiyet': 'yayin', 'orneklem': 2000, 'url': None,
             'oylar': {'akp': 25.8, 'yep': 24.8}},
            {'sirketAd': 'Net-Ar', 'baslangic': '2026-12-01', 'bitis': '2026-12-03', 'orneklem': None, 'url': None,
             'oylar': {'akp': 26.2, 'yep': 26.6}},
        ]}
        sonuc, hatalar, uyarilar = birlestir(w, [], elle, dt.date(2026, 7, 25))
        self.assertEqual(hatalar, [])
        self.assertEqual(sorted((a['sirket'], a['kaynak']) for a in sonuc), [('ILSA', 'wikipedia'), ('NETAR', 'elle')])
        self.assertTrue(any('elle eklenen anket' in u for u in uyarilar))
        self.assertFalse(any('tanınmayan' in u for u in uyarilar))

    def test_kirilmadan_onceki_anketler_atilir(self):
        w = [anket('ASAL', '2026-06-15', {'akp': 30}), anket('ASAL', '2026-09-15', {'akp': 30})]
        sonuc, _, _ = birlestir(w, [], {}, dt.date(2026, 7, 25))
        self.assertEqual([a['bitis'] for a in sonuc], ['2026-09-15'])

    def test_elle_dislama_ve_hata(self):
        w = [anket('ASAL', '2026-09-15', {'akp': 30}), anket('TEAM', '2026-09-20', {'akp': 75})]
        sonuc, hatalar, _ = birlestir(w, [], {'dislamalar': [{'kimlik': 'ASAL|2026-09-15'}]}, dt.date(2026, 7, 25))
        self.assertEqual([a['sirket'] for a in sonuc], ['TEAM'])
        self.assertTrue(any('aralık dışında' in h for h in hatalar))

    def test_buyuk_diger_uyarisi(self):
        w = [anket('YÖN', '2026-12-12', {'akp': 27.4, 'yep': 26.1, 'diger': 15.8}),
             anket('ASAL', '2026-12-18', {'akp': 30.5, 'yep': 24.3, 'diger': 3.2})]
        _, hatalar, uyarilar = birlestir(w, [], {}, dt.date(2026, 7, 25))
        self.assertEqual(hatalar, [])
        self.assertEqual([u for u in uyarilar if 'diğer' in u and 'ASAL' in u], [])
        self.assertTrue(any('YÖN' in u and "'diğer' %15.8" in u for u in uyarilar))

    def test_orta_tarih(self):
        self.assertEqual(orta_tarih(anket('X', '2026-09-14', {}, baslangic='2026-09-08')), dt.date(2026, 9, 11))
        self.assertEqual(orta_tarih(anket('X', '2026-10-31', {}, hassasiyet='month')), dt.date(2026, 10, 15))
        self.assertEqual(orta_tarih(anket('X', '2026-10-20', {}, hassasiyet='yayin')), dt.date(2026, 10, 17))


class Ortalama(unittest.TestCase):
    def sentetik(self, sapma_firma='EGRI', sapma=3.0):
        """Gerçek değer AKP 30, YEP 24 sabit; EGRI şirketi YEP'i sürekli +sapma ölçer."""
        r = random.Random(7)
        firmalar = ['ASAL', 'TEAM', 'GENAR', 'AREA', 'ALF', sapma_firma]
        anketler = []
        gun = dt.date(2026, 8, 1)
        i = 0
        while gun < dt.date(2026, 12, 1):
            f = firmalar[i % len(firmalar)]
            yep = 24 + r.gauss(0, 1.0) + (sapma if f == sapma_firma else 0)
            akp = 30 + r.gauss(0, 1.0)
            anketler.append(anket(f, gun.isoformat(), {'akp': akp, 'yep': yep, 'diger': 100 - akp - yep}))
            gun += dt.timedelta(days=3)
            i += 1
        for a in anketler:
            a['sirket'] = anahtar(a['sirketAd'])
        return anketler

    def test_ortalama_ve_ev_etkisi(self):
        anketler = self.sentetik()
        o = ortala(anketler, {}, ['akp', 'yep'], dt.date(2026, 12, 1), dt.date(2026, 7, 25))
        self.assertAlmostEqual(o['partiler']['akp']['ort'], 30, delta=0.8)
        self.assertAlmostEqual(o['partiler']['yep']['ort'], 24.5, delta=0.8)  # çapa: sektör ortalaması
        h = o['ev']
        self.assertGreater(h['EGRI']['yep'] - h['ASAL']['yep'], 1.8)
        self.assertEqual(len(o['partiler']['akp']['seri']), (dt.date(2026, 12, 1) - dt.date(2026, 7, 25)).days + 1)

    def test_belirsizlik_pozitif_ve_makul(self):
        o = ortala(self.sentetik(sapma=0), {}, ['akp', 'yep'], dt.date(2026, 12, 1), dt.date(2026, 7, 25))
        for p in ('akp', 'yep'):
            self.assertGreater(o['partiler'][p]['sd'], 0.05)
            self.assertLess(o['partiler'][p]['sd'], 1.5)


    def test_puan_farki_daraltilir(self):
        a = [anket('ASAL', '2026-09-01', {'akp': 30}), anket('TEAM', '2026-09-01', {'akp': 30}),
             anket('SiyasetMarkt', '2026-09-01', {'akp': 30})]
        for x in a:
            x['sirket'] = anahtar(x['sirketAd'])
        q = {h['firma']: h['rw'] for h in hazirla(a, {'ASAL': 1.44}, ['akp'], dt.date(2026, 9, 2), dt.date(2026, 7, 25))}
        self.assertAlmostEqual(q['ASAL'], 1.2)
        self.assertAlmostEqual(q['TEAM'], 0.79 ** 0.5)
        self.assertEqual(q['SIYASETMARKT'], 0.5)


if __name__ == '__main__':
    unittest.main(verbosity=1)
