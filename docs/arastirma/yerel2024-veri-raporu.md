# 31 Mart 2024 yerel seçimi: ilçe düzeyi veri raporu

Amaç: 2023 genel seçiminde liste vermeyen ya da zayıf görünen küçük partilerin (TİP, Zafer, DEM, YRP, İYİ, BBP vb.) coğrafyasını 2024 yerel seçiminden okumak. Bunun için 973 ilçenin tamamı, dört seçim türünde, parti parti indirildi ve 87 seçim bölgesine toplandı.

## 1. Kaynaklar

| Kaynak | Ne | Lisans / koşul | Erişim |
|---|---|---|---|
| YSK Sonuç Bilgi Sistemi API, `https://sonuc.ysk.gov.tr/api/` (`ham/ysk/`, 740 JSON) | 31 Mart 2024 seçimi (secim_ID 20260), türler: 2 belediye başkanlığı, 3 belediye meclis üyeliği, 4 il genel meclis üyeliği, 6 büyükşehir belediye başkanlığı. İl başına ilçe merkezi ve belde satırları; kayıtlı seçmen, oy kullanan, geçerli oy, parti ve bağımsız oyları. İl ve Türkiye toplam satırları da indirildi | Resmî seçim sonucu. Sitede açık lisans ya da kullanım koşulu beyanı bulamadım. Yalnız sayılar kullanılıyor | 2026-12-05 |
| YSK kesin sonuç PDF'leri (`ham/ysk_kesin_pdf/`) | Türkiye geneli, tür başına parti oyları ve özet sayılar (yalnız ulusal düzey) | Resmî belge | 2026-12-05 |
| tr.wikipedia "2024 Türkiye yerel seçimleri", rev. 38677355 (`ham/wikipedia/`) | "Türkiye geneli" tablosu (30 büyükşehrin belediye meclisi + 51 ilin il genel meclisi) | CC BY-SA 4.0 | 2026-12-05 |

API uç noktaları sitenin `main-es2015.js` dosyasından okundu. `secimId` parametresi sitedeki `hashData` dönüşümüyle gönderiliyor (3 × id + 102). İstekler genel bir User-Agent ile, aralarında 0,6 sn beklenerek, sırayla atıldı. GitHub'da ilçe düzeyi hazır bir veri seti aramadım: resmî kaynak tam veriyi verdi. `ozancanozdemir/turkeyelections` deposunda ise yalnız il düzeyi var.

## 2. Yöntem

Betikler `docs/arastirma/scripts-yerel2024/` altında. Hepsi `python3 -I` ile ve veri yolları argüman olarak verilerek çalışıyor.

1. `ysk_indir.py <ham/ysk>`: ham JSON'ları indirir. Önbellek gibi çalışır, var olan dosyaları yeniden indirmez.
2. `kesin_pdf_ayristir.py <ham/ysk_kesin_pdf> <resmi_ulusal.csv>`: PDF'leri okur, pypdf ister. Ben bir venv içinde çalıştırdım. Dört PDF'te de parti oylarının toplamı, PDF'teki geçerli oy toplamına eşit çıktı.
3. `ysk_ayristir.py <ham/ysk> <çıktı> pipeline/secim_bolgeleri.json public/data/bolgeler.json`: `ilce.csv`, `ilce_tam.csv` ve `bolge.csv` dosyalarını üretir.
4. `ysk_kontrol.py <ham/ysk> <çıktı> public/data/bolgeler.json`: kontrolleri yapar ve kapsama tablolarını (`kapsam_parti.csv`, `kucuk_parti_bolge.csv`) yazar.

**İlçe toplaması.** YSK il sorgusu, her ilçe için merkez belediyesi satırını ve beldeleri ayrı satır olarak veriyor. Aynı `ilce_ID` taşıyan satırlar toplanıyor.

**İlçeden bölgeye eşleme.** Büyükşehir olup bölünmüş illerde (İstanbul 3, Ankara 3, İzmir 2, Bursa 2) `pipeline/secim_bolgeleri.json` kullanıldı. Bu, `profil_bolge.py` içindeki 2023 tanımının aynısı; Güdül Ankara 2'de, takma adlar Eyüp → Eyüpsultan ve Kazan → Kahramankazan. Öteki illerde bölge, ilin kendisi. Eşlenemeyen ilçe kalmadı.

**Parti kimlikleri.** akp, chp, mhp, iyi, dem (2023'teki `ysp` karşılığı), yrp, zafer, tip, bbp, saadet, deva, gelecek, memleket, bagimsiz, diger. HÜDA PAR, BTP, DP, TKP, SOL ve öteki partiler `diger` altında. Tam liste `ilce_tam.csv` dosyasında. Büyükşehir başkanlığında bağımsız adaylar API'de adlarıyla geliyor. Hepsi `bagimsiz` altında toplandı, aday adları tutulmadı.

**Tür kodları** (`tur` sütunu):

| kod | anlamı | kapsam |
|---|---|---|
| `bm` | belediye meclis üyeliği | 973 ilçe. 51 ilde köy seçmeni oy vermez, yalnız belediye sınırı içi |
| `igm` | il genel meclis üyeliği | 51 ilin 452 ilçesi. Gökçeada ve Bozcaada'da İGM seçimi yok |
| `bb` | belediye başkanlığı (ilçe ve il merkezi belediyesi ile beldeler) | 973 ilçe. 51 ilde köy seçmeni yok |
| `bsb` | büyükşehir belediye başkanlığı, ilçe kırılımı | 30 il, 519 ilçe |
| **`meclis`** (türetilmiş) | büyükşehirde `bm`, öteki 51 ilde `igm` | Her seçmeni kapsayan parti listesi oyu, **önerilen ölçü**. Gökçeada ve Bozcaada'da yedek olarak `bm` |
| `baskan` (türetilmiş) | büyükşehirde `bsb`, öteki illerde `bb` | |
| `bsb_igm` (türetilmiş) | büyükşehirde `bsb`, öteki illerde `igm` | Basında "Türkiye geneli" diye verilen karışım |

`ilce.csv` sütunları: il, il_id, ilce, ilce_id, bolge_id, tur, parti, oy, gecerli, kayitli, kullanan, birim_sayisi (toplanan belediye ya da satır sayısı).
`bolge.csv` sütunları: bolge_id, tur, parti, oy, gecerli, pay.

## 3. Kontroller

### Doğrulanmış

- **Σ parti oyu = geçerli oy:** 4.863 ilçe × tür satırının tamamında tutuyor.
- **İlçe toplamları API toplamlarıyla birebir.** İlçe toplamı, API'nin il toplamına (81, 81, 51 ve 30 il) ve Türkiye toplamına eşit: geçerli oy, oy kullanan ve kayıtlı seçmen. Kayıtlı seçmen için not: ilçe satırlarındaki `secmen_SAYISI` toplandığında Türkiye satırının `acilan_SECMEN_SAYISI` alanını veriyor (57.801.470), aynı satırın `secmen_SAYISI` alanını değil (57.766.800). Fark 34.670 ve nedenini çözemedim. `kayitli` sütununu yaklaşık kabul edin.
- **İlçe sayısı:** 973. `meclis`, `baskan` ve `bsb_igm` 973 ilçenin tamamında dolu, 87 bölgenin tamamı kapsanıyor.
- **YSK kesin sonuç PDF'leriyle karşılaştırma (Türkiye geneli):**
  - `igm` ve `bsb`: geçerli oy ve 15 kalemin (13 parti, HÜDA PAR, bağımsız) tamamı birebir aynı.
  - `bb` ve `bm`: API toplamı kesin sonuçtan 45.725 ve 37.880 geçerli oy fazla. Bu fark tam olarak iptal edilen seçimler kadar. PDF notlarındaki birimler düşülünce geçerli oy ve 15 kalemin hepsi sıfır farkla tutuyor:
    - bb (7 birim): Güzelyurt, Pınarbaşı, Hilvan ve Güneykaya, Akpazar, Büyükkarıştıran, Sağlık beldeleri.
    - bm (4 birim): Güzelyurt, Pınarbaşı, Hilvan, Güneykaya.

  Yani API'deki ilçe verisi 31 Mart sayımıdır: iptal edilen seçimlerin 31 Mart sonuçları da içinde. 2 Haziran 2024 yenileme seçimi (secim_ID 20273) indirilmedi.
- **Vikipedi "Türkiye geneli" karşılaştırması.** `meclis` ölçüsünden Pınarbaşı ve Hilvan belediye meclisleri ile İGM seçimi olmayan Gökçeada ve Bozcaada çıkarıldı. Geçerli oy (45.772.262) ve 14 kalemin 13'ü birebir tuttu. Yalnız CHP'de 364 oy fark var: biz 15.804.959 buluyoruz, Vikipedi 15.804.595 yazıyor. Toplam tuttuğuna göre bu büyük olasılıkla Vikipedi'de rakam yer değiştirmesi. Kontrol betiği bunu "KALDI" diye raporluyor, betikteki tek kalan hata bu.
- **Depodaki il dosyası.** `scripts-model/veri/turkeyelections/yerel_secim_2024_il.csv` **belediye başkanlığı (tür 2)** oyudur, meclis oyu değil: 81 il × 11 parti = 891 hücre bizim `bb` il toplamlarıyla birebir aynı. Bu dosyayı "yerel seçim parti oyu" diye kullanan model varsa dikkat.
- **Oy pusulasında ittifak oyu yok.** API'deki `ittifak*` sütunları 4 türün tamamında sıfır. Ortak adaylık, partilerin aday çıkarmamasıyla yapılmış.

### Türkiye geneli paylar (API, iptaller dahil, %)

| tür | geçerli | AKP | CHP | MHP | İYİ | DEM | YRP | Zafer | TİP | BBP | SP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| meclis | 45.814.174 | 32,42 | 34,52 | 6,60 | 4,58 | 5,79 | 6,97 | 2,44 | 0,61 | 1,28 | 1,30 |
| bsb_igm | 46.054.468 | **35,49** | **37,81** | 5,00 | 3,77 | 5,71 | 6,20 | 1,74 | 0,15 | 0,44 | 1,09 |
| baskan | 43.187.351 | 35,78 | 38,92 | 4,14 | 3,73 | 5,51 | 6,09 | 1,74 | 0,11 | 0,33 | 1,06 |
| bm | 42.886.573 | 32,37 | 35,46 | 5,86 | 4,59 | 5,63 | 6,99 | 2,57 | 0,61 | 1,23 | 1,31 |
| bb | 43.082.663 | 33,04 | 35,78 | 5,96 | 4,61 | 5,42 | 6,79 | 1,90 | 0,44 | 1,20 | 1,20 |
| igm (51 il) | 10.274.330 | 32,16 | 23,21 | 16,64 | 5,08 | 7,89 | 6,50 | 1,09 | 0,32 | 1,96 | 1,36 |
| bsb (30 il) | 35.773.821 | 36,44 | 42,00 | 1,65 | 3,39 | 5,08 | 6,11 | 1,93 | 0,11 | 0,00 | 1,02 |

Çok aktarılan "CHP 37,8, AKP 35,5" rakamı `bsb_igm` karışımıdır: büyükşehir başkanlığı ile il genel meclisinin toplamı. Bu karışımda MHP, TİP ve BBP gibi büyükşehir başkanlığında aday çıkarmayan partiler eksik görünür. Parti gücü için `meclis` kullanılmalı.

## 4. Küçük partilerin kapsaması

Bir partinin bir birimde "aday ya da liste çıkardığı", o birimde oyu > 0 olmasından anlaşılıyor (aday yoksa pusulada da yoktur, oy 0 olur). Kaynak: `kapsam_parti.csv`.

| parti | meclis listesi: ilçe /973 | meclis: bölge /87 | belediye meclisi: ilçe /973 | İGM: ilçe /452 | ilçe ya da il merkezi başkan adayı: ilçe /973 | büyükşehir başkan adayı: il /30 | 2023 MV listesi: bölge /87 |
|---|---:|---:|---:|---:|---:|---:|---:|
| TİP | 753 | 74 | 456 | 331 | 134 | 10 | 54 |
| Zafer | 607 | 82 | 628 | 185 | 685 | 30 | 75 |
| DEM | 392 | 83 | 354 | 149 | 413 | 28 | 87 (YSP) |
| YRP | 886 | 87 | 863 | 388 | 925 | 29 | 87 |
| İYİ | 847 | 86 | 761 | 380 | 801 | 30 | 78 |
| BBP | 686 | 84 | 468 | 353 | 322 | 0 | 87 |
| Saadet | 881 | 87 | 837 | 424 | 887 | 23 | – |
| DEVA | 697 | 86 | 529 | 284 | 503 | 26 | – |
| Memleket | 172 | 44 | 170 | 27 | 169 | 19 | 87 |
| Gelecek | 135 | 51 | 117 | 53 | 114 | 7 | – |

DEVA, Saadet ve Gelecek 2023'te CHP listelerinden girdi, ayrı satırları yok. İlçe ya da il merkezi belediye başkanlığında aday çıkarmayan parti sayıları: AKP 115 ilçede, MHP 499, CHP 87, İYİ 172, DEM 560. AKP ve MHP'nin ikisinin de aday çıkardığı ilçe 360. Büyükşehir başkanlığı: DEM Manisa ve Mersin dışındaki 28 ilde, YRP Erzurum dışındaki 29 ilde aday çıkardı. TİP'in aday çıkardığı 10 büyükşehir: Denizli, Gaziantep, Hatay, Kayseri, Kocaeli, Konya, Malatya, Ordu, Sakarya, Trabzon.

### Odak bölgeler ve TİP'in 2023'te liste vermediği 33 bölge (pay %)

Sütunlar: "23" = 2023 milletvekili seçimi, "meclis" = 2024 parti listesi oyu, "başkan" = büyükşehirde büyükşehir başkanlığı, öteki illerde belediye başkanlığı, "bb" = ilçe ya da il merkezi ve belde belediye başkanlığı. 33 bölge, `bolgeler.json` içinde `tip` oyu 0 olanlar. Tablonun tamamı ve ek sütunlar `kucuk_parti_bolge.csv` dosyasında.

| bölge | TİP 23 | TİP meclis | TİP başkan | TİP bb | Zafer 23 | Zafer meclis | DEM(YSP) 23 | DEM meclis | YRP 23 | YRP meclis | İYİ 23 | İYİ meclis |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **ankara1** | 0 | 1,74 | 0 | 2,96 | 3,03 | 3,95 | 3,96 | 1,13 | 1,97 | 2,85 | 13,26 | 2,08 |
| **izmir1** | 0 | 1,22 | 0 | 0,77 | 2,35 | 3,49 | 9,05 | 5,56 | 0,83 | 1,10 | 12,15 | 4,19 |
| **aydin** | 0 | 0,68 | 0 | 0,33 | 2,26 | 1,81 | 7,22 | 3,42 | 0,73 | 1,10 | 13,26 | 8,52 |
| **kocaeli** | 0 | 1,90 | 1,18 | 3,74 | 3,18 | 3,85 | 5,67 | 2,73 | 5,89 | 9,06 | 9,70 | 6,71 |
| adiyaman | 0 | 0,30 | 0,28 | 0,28 | 0,62 | 0,14 | 12,08 | 5,97 | 4,85 | 13,19 | 0,00 | 1,51 |
| agri | 0 | 0 | 0 | 0 | 0 | 0,52 | 55,92 | 46,16 | 1,99 | 8,46 | 1,64 | 1,89 |
| ardahan | 0 | 0,72 | 0,43 | 0,43 | 1,07 | 0 | 21,79 | 11,89 | 0,99 | 5,56 | 4,92 | 2,71 |
| bartin | 0 | 0,33 | 0 | 0 | 1,47 | 1,99 | 0,32 | 0,18 | 1,79 | 9,34 | 0,00 | 1,80 |
| batman | 0 | 0 | 0 | 0 | 0 | 0,42 | 59,29 | 56,00 | 1,07 | 3,94 | 0,00 | 0,53 |
| bingol | 0 | 0 | 0 | 0 | 0 | 0,43 | 24,41 | 19,83 | 10,26 | 17,19 | 1,96 | 1,08 |
| bitlis | 0 | 0 | 0 | 0 | 0 | 0,21 | 40,84 | 35,34 | 2,11 | 13,06 | 13,21 | 2,62 |
| burdur | 0 | 0,33 | 0 | 0 | 1,45 | 1,04 | 0,62 | 0,13 | 1,22 | 2,04 | 11,64 | 4,73 |
| bursa2 | 0 | 0,12 | 0 | 0 | 3,57 | 3,76 | 5,58 | 2,93 | 4,11 | 8,73 | 10,33 | 4,78 |
| diyarbakir | 0 | 0 | 0 | 0 | 0 | 0,26 | 62,60 | 62,84 | 1,57 | 4,05 | 2,23 | 0,34 |
| elazig | 0 | 0,17 | 0 | 0 | 0,55 | 1,03 | 7,03 | 4,58 | 3,70 | 18,79 | 2,37 | 1,18 |
| erzurum | 0 | 0,09 | 0 | 0 | 2,40 | 3,66 | 9,89 | 6,85 | 5,04 | 17,42 | 9,69 | 12,15 |
| gaziantep | 0 | 0,21 | 0,17 | 0,15 | 3,32 | 2,56 | 9,09 | 5,54 | 4,18 | 16,64 | 5,47 | 2,23 |
| hakkari | 0 | 0 | 0 | 0 | 0 | 0,88 | 64,10 | 54,11 | 1,99 | 8,09 | 0,00 | 0,19 |
| igdir | 0 | 0 | 0 | 0 | 0 | 0,74 | 44,66 | 45,03 | 0,45 | 3,78 | 6,68 | 2,94 |
| kahramanmaras | 0 | 0,13 | 0 | 0,01 | 1,73 | 1,61 | 1,16 | 0,46 | 5,56 | 33,72 | 7,16 | 4,81 |
| kars | 0 | 0 | 0 | 0 | 0 | 0 | 28,49 | 24,57 | 1,98 | 4,36 | 15,26 | 7,28 |
| kastamonu | 0 | 0,06 | 0 | 0 | 1,77 | 0,81 | 0,22 | 0,04 | 4,14 | 5,54 | 7,75 | 2,45 |
| kilis | 0 | 0,15 | 0 | 0 | 1,91 | 1,31 | 0,86 | 0,33 | 2,38 | 3,65 | 5,82 | 4,06 |
| kirikkale | 0 | 0,10 | 0 | 0 | 1,55 | 0,95 | 0,30 | 0,11 | 1,85 | 6,63 | 10,32 | 2,69 |
| malatya | 0 | 0,45 | 0,14 | 0,10 | 1,13 | 0,78 | 2,99 | 0,88 | 9,47 | 15,00 | 3,94 | 1,35 |
| manisa | 0 | 0,25 | 0 | 0,02 | 2,25 | 1,71 | 5,64 | 1,68 | 1,57 | 4,63 | 11,31 | 6,16 |
| mardin | 0 | 0 | 0 | 0 | 0,48 | 0,23 | 56,12 | 53,89 | 1,12 | 6,32 | 1,12 | 0,75 |
| mus | 0 | 0 | 0 | 0 | 0 | 0,26 | 51,53 | 43,18 | 2,89 | 9,07 | 5,59 | 3,60 |
| sanliurfa | 0 | 0,13 | 0 | 0,03 | 0 | 0 | 25,33 | 24,07 | 2,99 | 29,90 | 4,59 | 0,78 |
| siirt | 0 | 0 | 0 | 0 | 0 | 0,83 | 47,89 | 42,82 | 1,18 | 2,50 | 1,43 | 0,94 |
| sirnak | 0 | 0 | 0 | 0 | 1,14 | 1,84 | 64,43 | 55,52 | 0,58 | 1,90 | 1,08 | 0,00 |
| tunceli | 0 | 1,72 | 1,37 | 1,37 | 0 | 0,47 | 43,87 | 13,75 | 0,98 | 1,18 | 2,21 | 0,79 |
| van | 0 | 0 | 0 | 0 | 0,77 | 0,71 | 54,27 | 55,17 | 3,20 | 6,27 | 0,00 | 0,56 |

Örnek: Çankaya'da TİP'in belediye başkanı adayı 34.176 oy aldı (bb, geçerli oyun %6,1'i). TİP'in Çankaya belediye meclisi listesi 18.626 oy aldı (%3,3). TİP Ankara büyükşehir başkanlığında aday çıkarmadı, bu yüzden Ankara 1'in "başkan" sütunu 0.

Kabaca okuma: TİP, 2023'te liste vermediği 33 bölgenin yalnız birkaçında %1'i geçiyor (Ankara 1, İzmir 1, Kocaeli, Tunceli). 12 doğu ve güneydoğu ilinin çoğunda TİP ya hiç liste çıkarmamış ya da çok zayıf. Zafer 2023'te bulunmadığı 12 ilin 10'unda 2024'te listeyle girdi ve %0,2–0,9 aldı. Kars ve Şanlıurfa'da `meclis` oyu 0; 2023'te liste verdiği Ardahan'da da 2024'te 0.

## 5. Uyarılar

1. **Stratejik aday çıkarmama 2024'te çok yaygın.**
   - DEM, batıda ilçe ve büyükşehir başkanlıklarının çoğunda aday çıkarmadı (560 ilçede başkan adayı yok). Meclis listesi de yalnız 392 ilçede var.
   - Bu yüzden DEM'in batı bölgelerindeki 2024 payı (Ankara 1 %1,1; Aydın %3,4), 2023 YSP payının (%4,0 ve %7,2) belirgin altında. Bu, DEM tabanını değil aday stratejisini yansıtıyor.
   - MHP 499 ilçede ve neredeyse bütün büyükşehirlerde başkan adayı çıkarmadı (bsb %1,65). AKP 115 ilçede aday çıkarmadı.
   - Başkan oyları parti gücü olarak okunmamalı. Meclis oyunda da etki var: aday çıkarmayan partinin seçmeni meclis oyunda da kayabiliyor.
2. **Pusulada ittifak yok, ama fiilî ortak adaylar var.** İttifak sütunları sıfır, oylar partilere ayrık. Fiilî ortak adaylar (AKP–MHP, yer yer YRP ya da DEM'in çekilmesi) yalnızca "aday yok" (oy = 0) olarak görülebiliyor.
3. **Aday etkisi.** Başkanlık oyları kişiye bağlı (Çankaya'da TİP başkan oyu, meclis oyunun yaklaşık 1,8 katı). Yerel ağırlıklı partiler de yerelde güçlü görünebilir: TKP Tunceli'de (`diger` içinde), YRP Kahramanmaraş ve Şanlıurfa'da. Parti gücü için önerilen ölçü `meclis`.
4. **`meclis` iki farklı seçimin birleşimi.** Büyükşehirde belediye meclisi, öteki illerde il genel meclisi. İGM'de MHP ve AKP daha güçlü, CHP daha zayıf görünüyor (Türkiye geneli igm: MHP %16,6). Bu, kırsal seçmen yapısını ve ilçe seçim çevresi etkisini yansıtıyor. Bölgeler arası karşılaştırmada bu tür farkı akılda tutulmalı. 51 ilde `bm` ve `bb` köy seçmenini kapsamaz.
5. **Yerel ve genel seçim farkı.** Katılım, seçmen davranışı, YRP ve İYİ'deki 2024'e özgü dalgalanmalar ve 2024 sonrası gelişmeler (ör. DEM ve İYİ'nin durumu) bu verinin dışında. Bu veri bir "coğrafi iz" verir, 2028 tahmini değildir.
6. **İptal edilen seçimler** (Güzelyurt, Pınarbaşı, Hilvan ve 4 belde) 31 Mart sayımıyla veride duruyor. Kesin sonuçlara uymak için düşülmeleri gerekir; 2 Haziran yenileme sonuçları alınmadı.
7. **Kayıtlı seçmen** ilçe satırlarında "açılan sandık" bazlı görünüyor (bkz. §3). Türkiye geneli YSK "kayıtlı seçmen" rakamından küçük farkla ayrılıyor.
8. **Bölge tanımı 2023'tür.** 2028 için bölge sınırları değişirse eşleme yenilenmeli.

## 6. Doğrulanan ve doğrulanamayanlar

- **Doğrulandı:**
  - İlçe → il → Türkiye toplamları API içinde tutarlı.
  - Türkiye geneli, 4 türün hepsinde YSK kesin sonuç PDF'leriyle birebir (bb ve bm için iptaller düşülerek).
  - Vikipedi Türkiye geneli tablosuyla birebir (CHP'deki 364 oyluk yazım hatası dışında).
  - Depodaki il dosyasıyla 891 hücre birebir.
- **Bağımsız kaynakla doğrulanamadı:**
  - İlçe düzeyindeki rakamlar yalnız YSK API'sinden geliyor. Toplamları tutuyor, ama ilçe ilçe ikinci bir kaynakla (YSK il kesin sonuç tutanakları, Vikipedi il sayfaları) karşılaştırılmadı.
  - Gökçeada ve Bozcaada'da İGM seçimi olmamasının yasal dayanağını kontrol etmedim; yalnız YSK verisinde İGM satırları yok.
  - `kayitli` farkının (34.670) nedeni çözülmedi.
