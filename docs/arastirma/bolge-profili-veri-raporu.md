# Seçim bölgesi demografik profil verisi: araştırma raporu

Tarih: 5 Aralık 2026. Kapsam: 87 seçim bölgesi (2023 tanımı, `pipeline/secim_bolgeleri.json`). Kod değiştirilmedi.

## 1. Özet

- **TÜİK MEDAS'a erişim sağlandı.** `biruni.tuik.gov.tr/medas` bir ZK (JavaScript) uygulaması. curl ile veri gelmiyor ama başsız Chrome ile sorgu kurulup CSV indirilebiliyor. Betik: `scripts-profil/medas_cek.mjs`. Yaş, eğitim, hane büyüklüğü ve "nüfusa kayıtlı olunan il" verileri buradan il ve ilçe düzeyinde, 2018, 2023 ve 2025 için çekildi.
  - Yeni TÜİK veri portalının SDMX servisi (`nsiws.tuik.gov.tr`) kayıtlı kullanıcı jetonu istiyor (401). Denenmedi, hesap gerekiyor.
- **Tek tablo üretildi:** `scripts-profil/cikti/bolge_profili.csv`, 87 satır, 102 sütun. `id` sütunu `public/data/bolgeler.json` ile aynı.
  - Değişkenlerin çoğu üç yıl için var: `_2025` (en güncel), `_2023` (seçime yakın) ve `_2018` (geriye dönük test için).
  - Sütun açıklamaları: `cikti/profil_meta.csv`.
- **Büyükşehirlerde (İstanbul 3, Ankara 3, İzmir 2, Bursa 2) ilçe düzeyinden toplananlar:** yaş, eğitim, hane, göç (kayıt ili), yoğunluk, ilçe SEGE ve öğrenci sayısı.
  - SGK, işgücü, tarım katma değeri, doğurganlık ve kimlik tahminleri yalnız il ya da bölge düzeyinde var. Bunlar büyükşehirin bütün bölgelerine aynı değer olarak yazıldı; meta dosyasında `il_degeri` ya da `nuts2`/`nuts1` olarak işaretli.
- **Kimlik eksenleri:**
  - Kürt payı için kaynağı açık sayısal tahminler var: KONDA 2006 (NUTS-1), Mutlu 1996 (il) ve 1965 sayımı ana dil (il). Hepsi 2008 ve öncesine ait.
  - **Alevi için il ya da bölge düzeyinde kaynağı açık bir nüfus payı tahmini bulunamadı.**
- **İlk izlenim:** Bölge düzeyindeki bütün değişkenler, Kürt nüfus payıyla birlikte değişen bir "doğu–batı" eksenine güçlü biçimde yükleniyor. YSP–Kürt payı korelasyonu 0,92. Bu yüzden 87 bölgelik ham korelasyonlar yanıltıcı olabiliyor; YSP'nin %15'in altında kaldığı 71 bölge için ayrı bir tablo da verildi (§7).

## 2. Değişken bazında durum

Durum: **E** = elde edildi, **K** = kısmen, **M** = elle indirilmeli, **B** = bulunamadı.

| # | Değişken | Kaynak / URL | Yıl | Düzey | Erişim | Lisans | Durum |
|---|---|---|---|---|---|---|---|
| 1 | Yaş (5'li gruplar, 0-4 … 90+) | TÜİK ADNKS, MEDAS: Konu "Adrese Dayalı Nüfus Kayıt Sistemi Sonuçları" > "İBBS-Düzey1, İBBS-Düzey2, İl ve İlçe Nüfusları", kırılım "Yaş Grubu" | 2018, 2023, 2025 (31.12) | il (81) + 4 büyükşehirin ilçeleri (111) | başsız Chrome | TÜİK; kaynak gösterilerek (koşullar doğrulanmadı) | **E** |
| 1b | Aynı veri (çapraz kontrol) | Eurostat `demo_r_pjangrp3`, NUTS-3 = il | 2014–2025 | il | açık API | CC BY 4.0 | **E** |
| 2 | Eğitim (25+, bitirilen düzey × yaş) | TÜİK Ulusal Eğitim İstatistikleri, MEDAS: "Bitirilen Eğitim Düzeyi", kırılım Eğitim Düzeyi × Yaş Grubu | 2018, 2023, 2025 | il + büyükşehir ilçeleri | başsız Chrome | TÜİK | **E** |
| 3a | SGK 4/a, 4/b (esnaf, tarım), 4/c, emekli, aylık alan | SGK İstatistik Yıllıkları, https://www.sgk.gov.tr/Istatistik/Yillik/fcd5e59b-6af9-4d90-a451-ee7500eb1cb4/ | 2018, 2023, 2024, 2025 | il | xlsx (zip) | belirtilmemiş, kamu yayını | **E** (il); ilçe **B** |
| 3b | İşgücü (işsizlik, katılım, kadın katılımı, sektör payları) | TÜİK HİA, Eurostat `lfst_r_lfu3rt`, `lfst_r_lfe2emprt`, `lfst_r_lfp2actrt`, `lfst_r_lfe2en2` | 2008–2025 | NUTS-2 (26) | açık API | CC BY 4.0 | **E** (il düzeyi yok) |
| 3c | Tarım: brüt katma değerde tarım payı | TÜİK il GSYH, Eurostat `nama_10r_3gva` | 2015–2024 | il | açık API | CC BY 4.0 | **E** |
| 3d | ÇKS kayıtlı çiftçi sayısı | Tarım ve Orman Bakanlığı | – | il | – | – | **B** (resmî il tablosu yok; TBMM soru yanıtlarında olabilir) |
| 3e | İşlenen tarım alanı | TÜİK Bitkisel Üretim, MEDAS: "Bitkisel Üretim İstatistikleri" | – | il | `medas_cek.mjs` ile çekilebilir | TÜİK | **M** (denenmedi) |
| 3f | Üniversite öğrencisi | YÖK Tablo 102 "Öğrenim gördüğü il ve ilçelere göre öğrenci sayıları", https://istatistik.yok.gov.tr/ | 2017-18 … 2025-26 | il + ilçe (tüm iller) | zkau POST taklidi | belirtilmemiş (RİP) | **E** |
| 4a | SEGE il | Sanayi ve Teknoloji Bak. İl SEGE-2025 (Ekim 2025; "il SEGE-2022" diye bir çalışma yok), SEGE-2017, SEGE-2011 | 2011, 2017, 2025 | il | PDF (kalkınma ajansı kopyaları) | belirtilmemiş, kamu yayını | **E** |
| 4b | SEGE ilçe | İlçe SEGE-2022 (973 ilçe), İlçe SEGE-2017 (970 ilçe) | 2017, 2022 | ilçe | PDF | aynı | **E** |
| 4c | Nüfus yoğunluğu | ADNKS nüfusu / geoBoundaries ADM2 alanı (OSM, ODbL); il için Eurostat `demo_r_d3dens` | 2018, 2023, 2025 | bölge (ilçeden) | hesap | ODbL / CC BY | **E** |
| 4d | Kır/kent (ADNKS il-ilçe merkezi / belde-köy) | MEDAS, kırılım "Köy/Şehir" | 2018–2025 | il | başsız Chrome | TÜİK | **K**. 6360 sayılı Kanun sonrası 30 büyükşehir ilinde köy nüfusu sıfır; ölçü bu illerde anlamsız, profil tablosuna konmadı. Ham veri: `adnks_koysehir_il.csv` |
| 4e | Kent-kır (DEGURBA; yoğun kent / orta yoğun / kır) | TÜİK "Kent-Kır Nüfus İstatistikleri, 2022" bülteni | 2022 | il | yeni portal (SPA) | TÜİK | **M**: veriportali.tuik.gov.tr > Nüfus ve Demografi > "Kent-Kır Nüfus İstatistikleri, 2022" > İstatistiksel Tablolar |
| 5a | Göç: nüfusa kayıtlı il ≠ ikamet ili | MEDAS: "İkamet edilen ile göre nüfusa kayıtlı olunan il" (il) ve "İkamet edilen ilçeye göre nüfusa kayıtlı olunan il" (ilçe) | 2018, 2023, 2025 | il + büyükşehir ilçeleri; tam 81×81 matris | başsız Chrome | TÜİK | **E** |
| 5b | Doğum yeri | MEDAS: "İkamet edilen illere/ilçelere göre doğum yerleri" | – | il/ilçe | aynı betikle çekilebilir | TÜİK | **M** (kayıt ili seçildi, doğum yeri çekilmedi) |
| 5c | Ortalama hane büyüklüğü | MEDAS: "Ortalama hanehalkı büyüklüğü" | 2018, 2023, 2025 | il + büyükşehir ilçeleri | başsız Chrome | TÜİK | **E** |
| 5d | Toplam doğurganlık hızı | TÜİK doğum istatistikleri, Eurostat `demo_r_find3` | 2014–2024 (2021 ve 2023 Eurostat'ta yok) | il | açık API | CC BY 4.0 | **E** (2023 yerine 2022) |
| 6a | Kürt payı | KONDA 2006/2008 (NUTS-1), Mutlu 1996 (Hazama 2003 aktarımı, il), 1965 sayımı ana dil (il), TNSA 1993/2003 (5 bölge), YADA 2015 | 1965–2008 | il / bölge | PDF ve ikincil kaynak | belirtilmemiş | **K** (§6) |
| 6b | Alevi payı | – | – | – | – | – | **B** (yalnızca ulusal oranlar ve Andrews 1989 il bazında Alevi köy sayısı) |

**Erişim yöntemi:**
- MEDAS sorgu adımları: Konu → Gösterge → Kırılım (zorunlu olanlar kırmızı ve önceden seçili) → değerler → "Göstergeleri Ekle" → İleri → yıllar → İleri → Düzey (il seçilip başlıktaki onay kutusuyla tüm ilçeler) → "Rapor Oluştur" → CSV simgesi.
- Bir sorguda gösterge × düzey × zaman çarpımı 50.000'i geçemiyor.
- Kırılımda `<Hepsi>` seçilirse MEDAS değerleri toplayıp tek sütun veriyor. Bu yüzden her kırılım değeri tek tek seçildi.
- İş tanımları: `scripts-profil/medas_isler/*.json`.

## 3. 87 bölgeye çevirme

- **Bölge tanımı:** 2023 (YSK 2023/1255), yani Güdül Ankara 2'de. 2026/109'da Güdül Ankara 3'e geçti. Güdül'ün nüfusu yaklaşık 8 bin; profil oranlarına etkisi ihmal edilebilir. Projeksiyonda 2026 tanımı kullanılacaksa `adnks_*` ilçe tablolarından yeniden toplanabilir.
- **Büyükşehirler:**
  - Sayılar ilçe toplamıyla bölgeye toplandı; oranlar toplanmış pay ve paydalardan yeniden hesaplandı.
  - Hane büyüklüğü için her ilçede hane sayısı nüfus / büyüklük olarak çıkarıldı ve toplandı.
  - SEGE için ilçe endeksleri ilçe nüfusuyla ağırlıklandırıldı (2022 endeksi 2023 nüfusuyla, 2017 endeksi 2018 nüfusuyla). `sege2022_ilce_ort` ve `sege2017_ilce_ort` 87 bölgenin hepsinde aynı yöntemle hesaplandı, bu yüzden bölgeler arası karşılaştırılabilir.
  - Kontrol: büyükşehir ilçe toplamları her yılda il toplamına birebir eşit.
- **18+ nüfus:** ADNKS 5'li gruplarda 18-19 ayrı değil. 18+ = 20+ ve 0,4 × (15-19) olarak tahmin edildi. 18-24 payı da aynı varsayımla hesaplandı. Bu varsayım, kayıtlı seçmen değil, yerleşik nüfus temelli.
- **Eğitim:** 25+ nüfus; payda "bilinmeyen" hariç (bilinmeyen payı en çok %2,6). Gruplar:
  - Yükseköğretim: yüksekokul/fakülte, yüksek lisans, doktora.
  - Lise ve dengi.
  - İlköğretim + ortaokul.
  - İlkokul ve altı.
  - Gruplar toplamı 1 (kontrol edildi).
- **Göç göstergesi (`kayit_ayni_il`):** ikamet edilen ilde nüfusa kayıtlı olanların payı (yalnız TC vatandaşları).
  - MEDAS il düzeyinde matrisi ters yönde veriyor: satır = kayıtlı il, sütun = ikamet ili.
  - Yön Ankara ile doğrulandı: sütun toplamı 5.661.195, Ankara ilçelerinde ikamet eden kayıtlıların toplamıyla aynı.
- **Yoğunluk:** Bölge alanı, geoBoundaries ADM2 poligonlarından mapshaper ile hesaplandı (`profil_alan.mjs`, `cikti/alan_km2.csv`). İlçe→il ataması `build_harita.mjs` ile aynı. Adana 13.717 km² (resmî 13.844), Konya 40.887 km² (resmî 40.838). Korelasyonlarda log10 alındı.
- **Öğrenci payı:** YÖK'te öğrenci, üniversitenin kampüs ilçesine yazılıyor; ikamet yeri değil.
  - Açıköğretim ve uzaktan öğretim hariç: yalnız örgün + ikinci öğretim.
  - Büyükşehir üniversitelerinin il dışındaki kampüsleri atlandı. Örnekler: Ankara üniversitelerinin KKTC ve Kayseri birimleri, bir İstanbul üniversitesinin Keçiören birimi (2023-24'te 8.610 öğrenci).
  - Büyükşehir dışındaki illerde üniversitenin başka ildeki kampüsleri il toplamında kalıyor; ayrıştırılamadı.
- **Yıl eşlemesi:**
  - ADNKS "2018" = 31.12.2018. Eurostat'ın 1 Ocak Y nüfusu ADNKS 31.12.(Y−1) ile birebir aynı; Ankara, Diyarbakır ve Sinop'ta kontrol edildi.
  - SGK yıl etiketi ajanın yazdığı gibi; ay kesimi doğrulanmadı.
  - Doğurganlıkta Eurostat 2021 ve 2023'ü vermiyor: `tdh_2023` 2022 değeri, `tdh_2025` 2024 değeri.
  - Tarım katma değeri 2024'te bitiyor: `bkd_tarim_payi_2025` 2024 değeri.

## 4. Üretilen dosyalar

`docs/arastirma/scripts-profil/cikti/`:

| Dosya | İçerik |
|---|---|
| `bolge_profili.csv` | 87 bölge × 102 sütun (ana çıktı) |
| `profil_meta.csv` | Değişken kökü, kaynak, büyükşehirde hangi düzey, açıklama |
| `korelasyon_degiskenler.csv` | 21 değişken arası Pearson korelasyonu (87 bölge) |
| `korelasyon_parti2023.csv`, `korelasyon_parti2023_ysp15alti.csv` | Değişken × 2023 parti payı korelasyonları |
| `adnks_yas.csv` | Uzun biçim; il ve büyükşehir ilçesi × yıl × 5'li yaş grubu (10.944 satır) |
| `egitim25.csv` | il/ilçe × yıl × yaş × bitirilen eğitim (51.840 satır) |
| `adnks_hane.csv` | Ortalama hane büyüklüğü |
| `adnks_nufus_ilce_tum.csv` | 973 ilçenin toplam nüfusu |
| `adnks_kayitli_il.csv` | İkamet × nüfusa kayıtlı il matrisi: il 81×81, büyükşehir ilçeleri × 81 il |
| `adnks_koysehir_il.csv` | Köy/şehir nüfusu (il) |
| `eurostat_il.csv` | NUTS-3: yaş, TDH, yoğunluk, 2014–2025 |
| `alan_km2.csv` | Bölge ve büyükşehir ilçe alanları |
| `calisma_*.csv` | SGK, YÖK (il ve ilçe), işgücü NUTS-2, tarım; kaynaklar `calisma_kaynaklar.csv` |
| `sege*.csv` | SEGE il 2011/2017/2025, ilçe 2017/2022; kaynaklar `sege_kaynaklar.csv`, kontrol `sege_kontrol_raporu.txt` |
| `kimlik_*.csv` | Kürt payı tahminleri ve eşlemeler; kaynaklar `kimlik_kaynaklar.csv` |

**Betikler:** `docs/arastirma/scripts-profil/`. Yeniden üretim sırası `profil_calistir.sh` içinde.
- `medas_cek.mjs`, `medas_calistir.sh`, `medas_isler_uret.py`: MEDAS sorgu ve indirme.
- `profil_medas_oku.py`: MEDAS pivot CSV ayrıştırıcı.
- `profil_medas_temiz.py`: Temiz uzun biçimli CSV'leri yazar.
- `profil_eurostat.py`, `profil_alan.mjs`: Eurostat verisi ve alan hesabı.
- `profil_bolge.py`: Bölge toplama ve korelasyonlar. Ortak sabitler `profil_bolge_ortak.py` içinde.
- `calisma_*`, `sege_*`, `kimlik_*`: Alt çalışmaların betikleri.

## 5. Sağlamlık kontrolleri

- **ADNKS:** 87 bölge toplamı 2025'te 86.092.168. Bu, YSK 2026/109'da kullanılan ADNKS 31.12.2025 toplamıyla aynı. Büyükşehir ilçe toplamları il toplamlarına eşit.
- **MEDAS ve Eurostat:** il yaş grupları birebir aynı (Ankara, Diyarbakır, Sinop; 2018 ve 2023).
- **SGK, YÖK, Eurostat tabloları:** il toplamları kaynağın Türkiye toplamına eşit (alt ajan kontrolleri; ayrıntı `calisma_kaynaklar.csv`).
- **SEGE:**
  - Satır sayıları tam: 81/81, 973/973, 970/970.
  - Sıralar 1..N; endeks sırayla monoton.
  - Kademe dağılımları raporlarla aynı.
  - Büyükşehir ilçe adları `secim_bolgeleri.json` ile birebir eşleşiyor. SEGE-2017'de Eyüp ve Kazan, `ilce_guncel` sütunuyla eşlendi.
- **Eğitim:** grup payları toplamı 1 ± 1e-6.

## 6. Kimlik eksenleri (Kürt / Alevi)

Bu bölüm yalnız kaynağı açık sayısal tahminleri aktarır; yorum içermez. Kaynaklar farklı şeyleri ölçüyor ve doğrudan karşılaştırılamaz:
- Anket öz-beyanı: KONDA, YADA.
- Ana dil: 1965 sayımı, TNSA.
- Demografik projeksiyon: Mutlu.

Hiçbiri il ya da bölge düzeyinde hata payı vermiyor. Hepsi 2008 ve öncesine ait; sonraki iç göçü ve 2023 depremi sonrası göçü yansıtmıyor.

| Kaynak | Ölçü | Yıl | Düzey | Dosya | Durum |
|---|---|---|---|---|---|
| KONDA / B. Ağırdır, "Kürtler ve Kürt Sorunu" (Kasım 2008), s.5. Veri: Biz Kimiz Eylül 2006 (N=47.958, 79 il, yüz yüze, 18+) ve Hayat Tarzları Nisan 2008 (N=6.482) | "Kendinizi ne olarak hissediyorsunuz" Kürt/Zaza yanıtı ve/veya ana dil Kürtçe/Zazaca (KONDA düzeltmesi) | 2006–2008 | NUTS-1 (12) | `kimlik_kurt_konda2006_2008_bolge.csv` | **E** (üçüncü taraf PDF kopyası). Aynı sayılar KONDA 2010 ve 2011 raporlarında tekrarlanıyor. Bölge paylarının 18+ mı tüm nüfus mu olduğu raporda açık değil. Toplam satırı 15,7 (KONDA'nın çocuklar dahil ulusal tahmini; 18+ 13,4). |
| Mutlu, S. (1996) "Ethnic Kurds in Turkey: A Demographic Study", IJMES 28(4):517-541, doi:10.1017/S0020743800063819; Hazama (2003) Developing Economies 41(3) Ek I aktarımı, https://ir.ide.go.jp/record/28763/files/ZDE200309_005.pdf | 1965 sayımı ana dilinin düzeltilip doğurganlık ve göç varsayımlarıyla 1990'a projekte edilmesi. Hazama'daki sütun **1965 ve 1990 ortalaması** | 1965/1990 | il (67) | `kimlik_kurt_mutlu1996_hazama2003_il67.csv`, `_il81.csv` | **E** (aktarım). Özgün makale ücretli: **M**. Ortalama oluşu, Sirkeci 2000'deki Ankara, İstanbul ve İzmir değerleriyle doğrulandı. |
| 1965 Genel Nüfus Sayımı ana dil tablosu (DİE). Zincir: Buran (2012) → en.wikipedia "1965 Turkish census" | Ana dili Kürtçe / Zazaca olanların payı | 1965 | il (67) | `kimlik_anadil1965_il67.csv`, `_il81.csv` | **E** (ikincil). Birincil DİE yayını ve Dündar (1999) görülmedi. Sayımın Kürtçe konuşanları eksik saydığı literatürde tartışılıyor: Tunceli'de sayım %22,9, Mutlu ortalaması %55,9. |
| Sirkeci (2000) Genus 56(1-2); TNSA 1993 | Hane anketi, Kürt payı | 1993 | 5 bölge | `kimlik_kurt_sirkeci2000_tdhs1993_5bolge.csv` | **E**. Bölge tanımının TNSA 2003 ile aynı olduğu varsayım. |
| BETAM Araştırma Notu 09/49 (2009); TNSA 2003 | Ana dili Kürtçe olanlar | 2003 | 5 bölge (Orta ve Kuzey okunamadı) | `kimlik_kurtce_betam2009_tnsa2003_5bolge.csv` | **K** |
| YADA / M. Yeğen (2015), N=1.918, ±%2,25 | Kentsel TRA2+TRB+TRC: etnik kimlik ve mezhep (Alevi 4,7) | 2014 | Toplu bölge, il kırılımı yok | `kimlik_yada2015_dogu_toplu.csv` | **E** |
| Andrews (1989), Hazama (2003) aktarımı | **Alevi köy sayısı** (nüfus payı değil) | 1980'ler | il (67) | `kimlik_alevi_koy_andrews1989_il67.csv` | **E**; profil tablosuna konmadı |
| Yalnızca ulusal düzeyde | KONDA 2006: Kürt 8,61 + Zaza 0,41, Alevi 5,02; KONDA 2010: Kürt 13,5 + Zaza 1,2; KONDA 2013: %17,7 (aktarım); KONDA 2018: Kürt 16, Alevi 5 (aktarım); KONDA TR100: Alevi 4 (görülmedi) | – | ulusal | `kimlik_kaynaklar.csv` | – |
| MetroPOLL, SAMER, Rawest, Areda | – | – | – | – | **B**: il ya da bölge düzeyinde kaynağı açık tahmin yayımladıklarına rastlanmadı |

- **İl81 dosyaları:** 1965'ten sonra kurulan 14 il ebeveyn ilin değerini alıyor (`sinir_ayni=0`). Bu iller: Aksaray, Ardahan, Bartın, Batman, Bayburt, Düzce, Iğdır, Karabük, Karaman, Kilis, Kırıkkale, Osmaniye, Şırnak, Yalova.
  - Bunlar ölçüm değil.
  - Batman, Şırnak, Düzce ve Karabük birden çok ilden ayrıldığı için atama yaklaşık.
- **Büyükşehirler:** Kimlik değişkenleri il ya da NUTS-1 değeri olduğu için büyükşehir bölgeleri arasında fark göstermiyor (İstanbul 1-2-3 aynı değer).
- **Elle bakılabilecek kaynaklar:**
  - Mutlu (1996) özgün il tabloları (Cambridge/JSTOR).
  - Mutlu (1990) NPT 4.
  - TNSA 2018 ana raporu (Hacettepe; ana dil × NUTS-1 tablosu olabilir, incelenmedi).

## 7. Korelasyonlar (ilk izlenim)

**Yöntem:**
- Pearson korelasyonu; 87 bölge eşit ağırlıklı (nüfus ağırlığı yok); 2023 değişkenleri.
- Yoğunluk için log10 alındı.
- Parti payları `bolgeler.json` yurt içi geçerli oylarından hesaplandı.
- Bir partinin oyu 0 olan bölgeler (aday göstermedi ya da başka listeden girdi) eksik sayıldı: CHP 7, İYİ 9, Zafer 12, TİP 33 bölge. Yani TİP n=54.
- CHP'nin 7 ilde İYİ listesinden girmesi yüzünden `chp+iyi` sütunu ayrıca verildi.
- Bunlar nedensel değil, betimsel ilişkiler. İl düzeyinde ölçülen değişkenler (SGK, NUTS-2, TDH, kimlik) büyükşehir bölgelerinde tekrarlandığı için o değişkenlerde etkin gözlem sayısı daha az.

### 7.1 Değişkenler arası (seçme; tam tablo `korelasyon_degiskenler.csv`)

| | 18-24 | 65+ | yüksekög. | hane | aynı il kayıt | log yoğ. | SEGE ilçe | emekli | 4b tarım | TDH | Kürt (Mutlu) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 18-24 | 1 | -0,746 | -0,286 | 0,892 | 0,361 | -0,188 | -0,523 | -0,889 | -0,106 | 0,81 | 0,781 |
| 65+ | -0,746 | 1 | -0,066 | -0,841 | 0,133 | -0,358 | 0,043 | 0,689 | 0,375 | -0,717 | -0,669 |
| yüksekög. | -0,286 | -0,066 | 1 | -0,314 | -0,765 | 0,474 | 0,826 | 0,361 | -0,374 | -0,394 | -0,226 |
| hane | 0,892 | -0,841 | -0,314 | 1 | 0,299 | 0,017 | -0,47 | -0,868 | -0,229 | 0,909 | 0,842 |
| aynı il kayıt | 0,361 | 0,133 | -0,765 | 0,299 | 1 | -0,739 | -0,83 | -0,455 | 0,412 | 0,411 | 0,331 |
| log yoğ. | -0,188 | -0,358 | 0,474 | 0,017 | -0,739 | 1 | 0,654 | 0,254 | -0,512 | -0,067 | -0,175 |
| SEGE ilçe | -0,523 | 0,043 | 0,826 | -0,47 | -0,83 | 0,654 | 1 | 0,613 | -0,279 | -0,532 | -0,508 |
| emekli | -0,889 | 0,689 | 0,361 | -0,868 | -0,455 | 0,254 | 0,613 | 1 | 0,04 | -0,836 | -0,83 |
| 4b tarım | -0,106 | 0,375 | -0,374 | -0,229 | 0,412 | -0,512 | -0,279 | 0,04 | 1 | -0,067 | -0,266 |
| TDH | 0,81 | -0,717 | -0,394 | 0,909 | 0,411 | -0,067 | -0,532 | -0,836 | -0,067 | 1 | 0,751 |
| Kürt (Mutlu) | 0,781 | -0,669 | -0,226 | 0,842 | 0,331 | -0,175 | -0,508 | -0,83 | -0,266 | 0,751 | 1 |

**Gözlemler:**
- İki güçlü küme var.
  - **(a) Yaş/hane/doğurganlık/Kürt payı.** 18-24 payı, hane büyüklüğü, TDH ve Kürt payı tahmini birbirleriyle 0,75–0,91 arasında ilişkili. Emekli payı ve 65+ ile ters yönde (−0,67 ile −0,89).
  - **(b) Gelişmişlik/göç/kentleşme.** Yükseköğretim payı ile ilçe SEGE arasında 0,83 var. "Aynı ilde kayıtlı" payı SEGE ile −0,83, yükseköğretim ile −0,77; düşük pay göç almış, gelişmiş bölge demek. Log yoğunluk SEGE ile 0,65.
- İki küme arasındaki ilişki orta düzeyde (ör. SEGE ile 18-24 arasında −0,52).
- Bir regresyonda bu değişkenlerin çoğunu birlikte kullanmak ciddi çoklu doğrusallık yaratır. Her kümeden bir iki temsilci seçmek ya da temel bileşenler kullanmak daha güvenli olur.

### 7.2 Değişken × 2023 parti payı, 87 bölge (`korelasyon_parti2023.csv`)

| değişken | akp | chp | mhp | iyi | ysp | yrp | zafer | tip | bbp | memleket | diger | chp+iyi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 18-24 payı | -0,153 | -0,741 | -0,162 | -0,45 | 0,761 | -0,006 | -0,248 | -0,201 | -0,155 | -0,509 | 0,189 | -0,773 |
| 25-34 payı | -0,339 | -0,63 | -0,469 | -0,544 | 0,871 | -0,069 | 0,051 | 0,388 | -0,236 | -0,344 | 0,193 | -0,666 |
| 65+ payı | 0,261 | 0,546 | 0,403 | 0,445 | -0,673 | -0,028 | -0,3 | -0,44 | 0,219 | 0,206 | -0,155 | 0,533 |
| yükseköğretim (25+) | -0,25 | 0,445 | -0,219 | 0,109 | -0,201 | -0,083 | 0,554 | 0,479 | -0,052 | 0,42 | -0,142 | 0,487 |
| ilkokul ve altı (25+) | 0,25 | -0,207 | 0,248 | 0,017 | -0,013 | 0,01 | -0,587 | -0,433 | 0,148 | -0,364 | 0,071 | -0,222 |
| hane büyüklüğü | -0,201 | -0,753 | -0,351 | -0,547 | 0,84 | -0,03 | -0,148 | 0,125 | -0,15 | -0,441 | 0,238 | -0,773 |
| aynı ilde kayıtlı | 0,241 | -0,52 | 0,259 | -0,126 | 0,232 | 0,103 | -0,685 | -0,512 | 0,118 | -0,606 | 0,227 | -0,539 |
| log yoğunluk | -0,048 | 0,179 | -0,301 | -0,074 | -0,102 | 0,026 | 0,567 | 0,548 | -0,137 | 0,436 | -0,114 | 0,243 |
| SEGE-2022 ilçe ort. | -0,058 | 0,548 | -0,11 | 0,251 | -0,462 | 0,013 | 0,754 | 0,485 | 0,062 | 0,527 | -0,21 | 0,62 |
| 4/a (il) | -0,016 | 0,348 | -0,217 | 0,088 | -0,289 | 0,044 | 0,706 | 0,465 | -0,06 | 0,654 | -0,169 | 0,417 |
| 4/b tarım (il) | 0,169 | 0,092 | 0,365 | 0,298 | -0,261 | -0,132 | -0,333 | -0,373 | 0,19 | -0,203 | -0,118 | 0,111 |
| 4/c (il) | -0,279 | -0,186 | -0,05 | -0,259 | 0,408 | -0,071 | -0,291 | -0,349 | -0,098 | -0,368 | 0,115 | -0,269 |
| emekli (il) | 0,15 | 0,752 | 0,14 | 0,556 | -0,78 | -0,046 | 0,388 | 0,08 | 0,156 | 0,61 | -0,285 | 0,823 |
| öğrenci | 0,258 | 0,114 | 0,428 | 0,225 | -0,33 | 0,146 | -0,165 | -0,354 | 0,04 | -0,099 | -0,082 | 0,073 |
| işsizlik (NUTS-2) | -0,344 | -0,315 | -0,221 | -0,247 | 0,568 | -0,121 | -0,072 | 0,384 | -0,172 | -0,226 | 0,024 | -0,382 |
| kadın katılım (NUTS-2) | 0,123 | 0,555 | 0,08 | 0,494 | -0,55 | -0,035 | 0,315 | -0,017 | 0,037 | 0,605 | -0,288 | 0,59 |
| tarım BKD payı (il) | 0,086 | -0,255 | 0,27 | 0,057 | 0,132 | -0,15 | -0,525 | -0,437 | 0,099 | -0,473 | 0,092 | -0,281 |
| TDH (il) | -0,175 | -0,657 | -0,256 | -0,489 | 0,721 | -0,076 | -0,253 | 0,097 | -0,171 | -0,45 | 0,274 | -0,67 |
| Kürt (Mutlu) | -0,397 | -0,625 | -0,445 | -0,655 | 0,923 | -0,033 | -0,41 | 0,099 | -0,211 | -0,479 | 0,386 | -0,702 |
| Kürtçe+Zazaca 1965 | -0,349 | -0,654 | -0,471 | -0,609 | 0,917 | -0,039 | -0,448 | -0,189 | -0,213 | -0,465 | 0,371 | -0,707 |
| Kürt (KONDA NUTS-1) | -0,241 | -0,54 | -0,362 | -0,635 | 0,755 | 0,107 | -0,315 | 0,173 | -0,246 | -0,508 | 0,46 | -0,647 |

### 7.3 Aynı tablo, YSP payı %15'in altındaki 71 bölge (`korelasyon_parti2023_ysp15alti.csv`)

87 bölgelik tabloda YSP'nin %15 ve üzeri oy aldığı 16 bölge, (a) kümesindeki her değişkeni YSP ile birlikte uç noktaya taşıyor. Diğer partilerin işaretleri bu yüzden kısmen bu karşıtlığı yansıtıyor. Aşağıdaki tablo bu bölgeler çıkarıldığında kalan ilişkileri gösteriyor. TİP'in aday gösterdiği 54 bölgenin hepsi bu 71'in içinde; TİP sütunu iki tabloda aynı.

| değişken | akp | chp | mhp | iyi | ysp | yrp | zafer | tip | bbp | memleket | diger | chp+iyi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 18-24 payı | 0,399 | -0,523 | 0,442 | -0,164 | 0,056 | 0,309 | -0,078 | -0,201 | 0,069 | -0,412 | 0,057 | -0,581 |
| 25-34 payı | 0,099 | -0,208 | -0,157 | -0,252 | 0,559 | 0,194 | 0,445 | 0,388 | -0,06 | -0,0 | 0,025 | -0,239 |
| 65+ payı | 0,025 | 0,19 | 0,195 | 0,268 | -0,558 | -0,179 | -0,524 | -0,44 | 0,103 | -0,067 | -0,022 | 0,139 |
| yükseköğretim (25+) | -0,46 | 0,378 | -0,428 | -0,049 | 0,303 | -0,136 | 0,529 | 0,479 | -0,135 | 0,357 | -0,059 | 0,438 |
| ilkokul ve altı (25+) | 0,354 | -0,246 | 0,377 | 0,145 | -0,408 | 0,066 | -0,586 | -0,433 | 0,194 | -0,404 | 0,044 | -0,294 |
| hane büyüklüğü | 0,403 | -0,566 | 0,106 | -0,349 | 0,448 | 0,363 | 0,153 | 0,125 | 0,13 | -0,255 | 0,124 | -0,582 |
| aynı ilde kayıtlı | 0,506 | -0,443 | 0,521 | 0,085 | -0,51 | 0,172 | -0,671 | -0,512 | 0,226 | -0,553 | 0,154 | -0,468 |
| log yoğunluk | -0,245 | 0,16 | -0,503 | -0,261 | 0,522 | 0,009 | 0,576 | 0,548 | -0,215 | 0,419 | -0,09 | 0,232 |
| SEGE-2022 ilçe ort. | -0,454 | 0,357 | -0,526 | -0,054 | 0,384 | -0,1 | 0,724 | 0,485 | -0,099 | 0,4 | -0,104 | 0,445 |
| 4/a (il) | -0,313 | 0,214 | -0,534 | -0,198 | 0,515 | -0,008 | 0,705 | 0,465 | -0,195 | 0,625 | -0,106 | 0,302 |
| 4/b tarım (il) | 0,119 | -0,137 | 0,422 | 0,323 | -0,351 | -0,132 | -0,386 | -0,373 | 0,189 | -0,342 | -0,148 | -0,128 |
| 4/c (il) | 0,144 | -0,11 | 0,356 | 0,031 | -0,336 | 0,046 | -0,228 | -0,349 | 0,043 | -0,343 | 0,076 | -0,164 |
| emekli (il) | -0,446 | 0,582 | -0,49 | 0,268 | -0,16 | -0,325 | 0,239 | 0,08 | -0,086 | 0,502 | -0,161 | 0,693 |
| öğrenci | 0,205 | -0,128 | 0,386 | 0,149 | -0,38 | 0,118 | -0,265 | -0,354 | -0,024 | -0,245 | -0,003 | -0,209 |
| işsizlik (NUTS-2) | -0,158 | -0,008 | 0,046 | -0,159 | 0,186 | 0,012 | 0,099 | 0,384 | -0,069 | -0,039 | -0,1 | 0,003 |
| kadın katılım (NUTS-2) | -0,185 | 0,358 | -0,282 | 0,262 | -0,178 | -0,18 | 0,217 | -0,017 | -0,138 | 0,505 | -0,181 | 0,384 |
| tarım BKD payı (il) | 0,228 | -0,222 | 0,513 | 0,26 | -0,399 | -0,12 | -0,546 | -0,437 | 0,209 | -0,461 | 0,013 | -0,25 |
| TDH (il) | 0,224 | -0,41 | 0,189 | -0,226 | 0,314 | 0,138 | -0,06 | 0,097 | 0,032 | -0,269 | 0,104 | -0,389 |
| Kürt (Mutlu) | 0,198 | -0,248 | -0,06 | -0,519 | 0,46 | 0,241 | -0,263 | 0,099 | 0,061 | -0,364 | 0,686 | -0,346 |
| Kürtçe+Zazaca 1965 | 0,295 | -0,278 | -0,083 | -0,46 | 0,356 | 0,314 | -0,344 | -0,189 | 0,063 | -0,365 | 0,62 | -0,357 |
| Kürt (KONDA NUTS-1) | 0,25 | -0,228 | -0,059 | -0,473 | 0,384 | 0,327 | -0,159 | 0,173 | -0,102 | -0,326 | 0,497 | -0,335 |

**İlk izlenim, parti bazında.** Betimsel; |r| ≥ 0,4 olanlar. İlk sayı 87 bölge, ikinci sayı 71 bölge.

- **YSP:**
  - Kürt payı tahminleri: Mutlu 0,92; 1965 ana dil 0,92; KONDA NUTS-1 0,76.
  - Hane büyüklüğü 0,84; 25-34 payı 0,87; TDH 0,72.
  - Emekli payıyla −0,78.
  - 71 bölgede de Kürt payı (0,46) ve yoğunluk (0,52) ile pozitif. Batı büyükşehirlerindeki YSP oyu bunu taşıyor; 4/a payı 0,52.
- **CHP:**
  - Pozitif: emekli payı 0,75 / 0,58; SEGE 0,55 / 0,36; kadın işgücüne katılımı 0,56 / 0,36; yükseköğretim 0,45 / 0,38; 65+ 0,55 / 0,19.
  - Negatif: hane büyüklüğü −0,75 / −0,57; 18-24 payı −0,74 / −0,52; aynı ilde kayıtlı −0,52 / −0,44.
  - CHP+İYİ birlikte daha belirgin: emekli 0,82 / 0,69.
- **AKP:**
  - 87 bölgede zayıf; en büyüğü Kürt payıyla −0,40.
  - 71 bölgede: aynı ilde kayıtlı 0,51; hane 0,40; 18-24 0,40. Yükseköğretim −0,46; SEGE −0,45; emekli −0,45.
- **MHP:**
  - 87 bölgede: Kürt payıyla −0,45; 25-34 ile −0,47; öğrenci payıyla 0,43; 65+ ile 0,40.
  - 71 bölgede: aynı ilde kayıtlı 0,52; tarım katma değer payı 0,51; 4/b tarım 0,42. SEGE −0,53; 4/a −0,53; log yoğunluk −0,50.
- **İYİ:**
  - Kürt payıyla −0,66 / −0,52 (bu ilişki 71 bölgede de sürüyor).
  - 87 bölgede: emekli 0,56; kadın katılımı 0,49; hane büyüklüğü −0,55; 25-34 payı −0,54.
- **YRP:**
  - 87 bölgede hiçbir değişkenle |r| > 0,15 yok.
  - 71 bölgede: hane 0,36; KONDA Kürt 0,33; 18-24 0,31 (hepsi < 0,4).
- **Zafer:**
  - Pozitif: SEGE 0,75 / 0,72; 4/a 0,71 / 0,71; log yoğunluk 0,57 / 0,58; yükseköğretim 0,55 / 0,53.
  - Negatif: aynı ilde kayıtlı −0,69 / −0,67; ilkokul ve altı −0,59 / −0,59; tarım katma değer −0,53 / −0,55.
  - 71 bölgede ayrıca 65+ ile −0,52.
- **TİP (n=54):**
  - Pozitif: log yoğunluk 0,55; SEGE 0,49; yükseköğretim 0,48; 4/a 0,47.
  - Negatif: aynı ilde kayıtlı −0,51; 65+ −0,44; tarım katma değer −0,44; ilkokul ve altı −0,43.
  - Aday göstermediği 33 bölge örnekte yok. Coğrafyası bu bölgeler için kendi değerinden değil, bu ilişkilerden tahmin edilmek zorunda.
- **Memleket:**
  - Pozitif: 4/a 0,65 / 0,63; emekli 0,61 / 0,50; kadın katılımı 0,61 / 0,51; SEGE 0,53 / 0,40.
  - Aynı ilde kayıtlı −0,61 / −0,55.

**Yeni ve bölünen partiler için not:**
- CHP tabanının coğrafyası iki eksende birden ayrışıyor:
  - Yaşlı/emekli eksenini kıyı ve Batı Anadolu taşıyor.
  - Gelişmiş, göç almış ve yoğun eksenini (SEGE, 4/a, düşük "aynı ilde kayıtlı") büyükşehirler taşıyor.
- Zafer, TİP ve Memleket ikinci eksene daha çok yükleniyor.
- Anket kırılımları yaş, eğitim ve yerleşim türü (kır/kent) için genellikle verildiği için en doğrudan eşleşecek değişkenler şunlar: `p18_24`…`p65`, `egt_*`, yoğunluk (ya da büyükşehir göstergesi) ve gerekirse `kayit_ayni_il`.
- 2018 sütunları aynı tanımlarla hazır. Tek istisna SEGE: 2018 için 2017 çalışmaları var; endeks ölçekleri çalışmalar arasında karşılaştırılamaz, yalnız sıra ve kademe karşılaştırılabilir.

## 8. Bilinen sorunlar ve doğrulayamadıklarım

- **TÜİK kullanım koşulları:** Okunmadı. "Kaynak gösterilerek kullanım" genel uygulama, ama metni görmedim.
- **SGK:**
  - Ay kesimi doğrulanmadı: yıllık stok mu, aralık mı?
  - 4/b tarım tanımı 2019'da değişti: 2018'de toplam, sonrasında yalnız zorunlu.
  - 2025'te Türkiye genelinde 4/b tarımda ani artış var (427 binden 656 bine). Yıllar arası karşılaştırmada dikkat gerekiyor.
  - Yurt dışı ve Kıbrıs aylıkçıları il satırlarına dahil değil.
- **Öğrenci payı:** Kampüs konumuna göre; büyükşehir dışında il dışı kampüsler ayrıştırılamadı. 2024-25 ve 2025-26'da bazı satırlarda ilçe boş; bunlar büyükşehirlerde atlandı.
- **18+ ve 18-24 tahmini:** 0,4 × (15-19) varsayımına dayanıyor. Kayıtlı seçmen sayısı değil. Yabancı uyruklular ADNKS yaş tablolarında var. Eğitim istatistiklerinde ve kayıt ili tablosunda olup olmadıkları doğrulanmadı; kayıt ili tablosu tanımı gereği TC vatandaşlarını kapsıyor.
- **Eğitim 2018 ile 2025:** "İlköğretim" ve "ortaokul" ayrımı dönemler arasında farklılaşıyor; birleştirildi. Yükseköğretim payı 2018'den 2025'e her bölgede arttı (ör. Ankara 1: 0,38 → 0,45). Seriler TÜİK'in idari kayıt güncellemelerini de içeriyor olabilir; bunu ayrıştırmadım.
- **Kır/kent:** ADNKS köy/şehir ayrımı 30 büyükşehir ilinde anlamsız (köy nüfusu yok). DEGURBA tabanlı TÜİK "Kent-Kır" tabloları indirilemedi (§9). Yoğunluk bu boşluğu yalnızca kısmen dolduruyor.
- **Kimlik:**
  - Tüm tahminler 2008 ve öncesine ait.
  - 14 yeni il ebeveyn il değerini taşıyor; büyükşehirlerde ilçe farkı yok.
  - Alevi için bölge düzeyinde tahmin bulunamadı.
  - Kaynakların yöntem farkları §6'da.
- **Güdül:** 2023 tanımı kullanıldı (§3).
- **Korelasyonlar:** Eşit ağırlıklı, ekolojik düzeyde; bireysel davranış hakkında çıkarım yapılamaz (ekolojik yanılgı). Çok değişken aynı eksene yüklendiği için tek tek r değerleri ayrı etkiler olarak okunmamalı.

## 9. Elle indirilmesi ya da ayrıca çekilmesi gerekenler

1. **TÜİK Kent-Kır Nüfus İstatistikleri (DEGURBA), il.** veriportali.tuik.gov.tr > Nüfus ve Demografi > Haber bültenleri > "Kent-Kır Nüfus İstatistikleri, 2022" > İstatistiksel Tablolar (xls). Sonraki yılların sürümleri varsa onlar da. Yeni portal bir SPA; curl ile alınamadı. `medas_cek.mjs` benzeri bir başsız tarayıcı betiğiyle de denenebilir.
2. **TÜİK SDMX servisi (nsiws.tuik.gov.tr).** veriportali.tuik.gov.tr üzerinden ücretsiz kullanıcı kaydıyla jeton alınırsa tüm ADNKS tabloları tarayıcısız çekilebilir. Portalın kendi dokümanında `Authorization: Bearer` örneği var.
3. **MEDAS'tan ek tablolar** (mevcut betikle, yeni bir `medas_isler/*.json` yazarak):
   - "İkamet edilen illere/ilçelere göre doğum yerleri".
   - "Bitkisel Üretim İstatistikleri" (il işlenen tarım alanı).
   - Gerekirse tüm illerin ilçe düzeyi yaş ve eğitim tabloları. 50.000 hücre sınırı yüzünden yıl başına ayrı sorgu gerekir.
4. **Mutlu (1996) IJMES özgün il tabloları** (doi:10.1017/S0020743800063819; Cambridge/JSTOR, ücretli) ve **Dündar (1999)** basılı kitap. 1965 il tablosunun birincil kaynağı DİE Yayın No. 568.
5. **TNSA 2018 ana raporu** (https://openaccess.hacettepe.edu.tr/handle/11655/23345): ana dil × bölge tablosu olup olmadığı incelenmedi.
6. **ÇKS il bazında kayıtlı çiftçi sayısı:** Tarım ve Orman Bakanlığı'nda yayımlanmış il tablosu bulunamadı. TBMM yazılı soru önergesi yanıtları ya da CİMER/bilgi edinme başvurusu gerekebilir.

## 10. Yeniden üretim

- Repo kökünden: `sh docs/arastirma/scripts-profil/profil_calistir.sh`.
- Gerekenler:
  - `PLAYWRIGHT_DIR`: bir playwright paketinin yolu.
  - Google Chrome.
  - Repo `node_modules` içinde mapshaper.
- MEDAS işleri tek akışta yaklaşık 30–40 dakika sürüyor; bu çalışmada üç paralel akışla çalıştırıldı.
- SGK/YÖK (`calisma_indir.sh`), SEGE (`sege_ayristir.py`) ve kimlik (`kimlik_tablolari_uret.py`) tabloları kendi betikleriyle üretilir; `profil_bolge.py` bunların `cikti/` altındaki CSV'lerini okur. xlsx/xls okumak için openpyxl ve xlrd gerekir.
- Bu çalışmada indirilen ham dosyalar repo dışında, geçici scratchpad dizinindeydi. Kalıcı değil; gerekirse betikle yeniden indirilir.
