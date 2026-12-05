# Seçmen ve oy sayısı verisi: araştırma raporu

Tarih: 5 Aralık 2026. Kapsam: 87 seçim bölgesinde kayıtlı seçmen, oy kullanan, geçerli ve geçersiz oy (2023); güncel seçmen sayıları; milletvekili sayısının illere dağılımı; katılımın kalıcılığı; bir sonraki seçim için seçmen tahmini.
Betikler: `docs/arastirma/scripts-secmen/` (yeniden üretim: `calistir.sh`). Üretilen tablolar: `docs/arastirma/scripts-secmen/cikti/`.

## Özet

1. **2023'ün 87 bölgesi için resmî ve eksiksiz bir tablo çıkarıldı.** Kaynak, YSK'nın 2023/1255 sayılı kesin sonuç kararı (Resmî Gazete, 30.05.2023, 32206 mükerrer). Bu karar her seçim çevresi için ayrı bir sayfa içeriyor: kayıtlı seçmen, oy kullanan, katılım, geçerli oy, yurt dışı payı, yansımış toplam, milletvekili sayısı ve 24 parti ile bağımsızların çevre oyu ve yurt dışı oyu. PDF taranmış görüntü olduğu için macOS Vision ile OCR yapıldı. Sonuçlar birkaç yoldan sınandı:
   - Oy kullanan, geçerli, yurt dışı payı ve toplam sütunlarının toplamları resmî ulusal toplamlarla birebir aynı.
   - 87 çevrenin hepsinde "geçerli + yurt dışı payı = toplam" tutuyor.
   - Katılım, oy kullanan / kayıtlı oranıyla ±0,01 puan içinde tutuyor.
   - 87 bölgenin toplam geçerli oyu Vikipedi bölge tablosuyla birebir aynı.
   - Parti tablosu 87 × 25 hücrede satır, sütun ve ulusal toplamların hepsiyle tutarlı.
   - Bu tablodan D'Hondt 87/87 bölgede resmî sandalyeleri veriyor.
2. **Yurt içi kayıtlı seçmen iki farklı tanımla açıklanıyor.**
   - Ulusal kesinleşmiş kütük: **60.721.745**.
   - Çevre tutanaklarının toplamı: **60.774.566**, yani +52.821 (%0,087). İlçe CSV'sinin toplamı (60.774.565) bu ikinciyle aynı.
   - Fark 81 ilin hiçbirinde negatif değil. Nedenini belgeyle doğrulayamadım; aşağıda bir varsayım var.
   - Kullanıcının beklediği "~60,7 milyon" doğru, ama bölge katılımını hesaplarken çevre tutanaklarındaki sayıyı payda olarak kullanmak tutarlı olur.
3. **Yurt dışı oyları çevrelere repodaki kuralla dağıtılmıyor.** Kural 298 sayılı Kanun md. 94/B'de yazılı ve OCR verisiyle 1.526 hücrede ±0,55 oy içinde doğrulandı:
   - Önce her çevrenin toplam oyu aynı oranda büyütülüyor (1.814.406 / 52.628.182 ≈ %3,448). Ölçü, çevrenin kendi yurt içi geçerli oyu.
   - Bu ek pay partilere, partilerin **yurt dışı oyundaki payları** oranında bölünüyor. Yani `yd[p, c] = YD[p] × geçerli[c] / 52.628.182`.
   - `data/raw/KAYNAKLAR.md`'de yazan "partinin yurt içi bölge oylarıyla orantılı" kuralı yanlış.
   - Sandalyeler iki kuralla da 600/600 tuttuğu için hata şimdiye kadar fark edilmedi. Ancak `bolgeler.json`'daki yurt içi parti oyları bölge başına sapıyor: YSP'de 18 bine, AKP ve CHP'de 7–8 bine kadar.
4. **`bolgeler.json` `oy` toplamları ile YSK çevre geçerli oyu 87 bölgenin 87'sinde farklı.** Fark −2.982 ile +3.508 arasında, toplamda +15. Nedeni 3. maddedeki ters dağıtım. Bölge başına tam liste aşağıda.
5. **Ulusal geçerli oy ilçe CSV'sinde yanlış.** `gecerli_oy_sayisi_2023` sütunu milletvekili geçerli oyu değil (toplamı 52.972.392, YSK'da 52.628.182). Muhtemelen cumhurbaşkanı 1. tur geçerli oyu, ama bunu doğrulamadım. Kayıtlı seçmen ve katılım sütunları ise doğru (katılım ±0,1 puan içinde).
6. **Bir sonraki seçimin sandalye dağılımı resmî olarak belli.**
   - YSK 2026/109 (27.02.2026) kararı 31.12.2025 ADNKS nüfusunu kullanıyor.
   - 2023'e göre değişim: İstanbul 98→96; Ankara, Antalya, Bursa, Eskişehir, Muğla, Şanlıurfa ve Tunceli +1; Erzurum, Hatay, Kütahya, Yozgat ve Karabük −1.
   - Kanun md. 4'ün yöntemi (her ile 1 sandalye, kalan 519 sandalye Hare kotası ve en büyük kalanla) ADNKS 2025 ile çalıştırıldığında 81/81 il birebir çıkıyor. ADNKS 2021 ile de YSK 2022/124 kararı birebir çıkıyor.
   - YSK artık dağılımı **her yıl** yeniliyor: 2023, 2024, 2025 ve 2026'da yeni karar çıktı.
7. **Bölge katılımı kalıcı.** 2018 ile 2023 arasında bölge katılımlarının korelasyonu r = 0,90; deprem bölgesindeki 11 il hariç r = 0,94.
   - "2023 bölge sapması sabit, ulusal düzey değişir" varsayımının geriye dönük hatası RMSE 1,95 puan (deprem illeri hariç 1,66).
   - Sapmalar 2018'den 2023'e genişledi: eğim 1,24.
   - Bölge katılımını sabit varsaymak makul. Ama belirsizlik için bölge başına ±2 puanlık bir oynama eklenmeli.
8. **7 Mayıs 2028 için tahmini kayıtlı seçmen:**
   - Yurt içi ≈ **65,1 milyon** (aralık 64,7–65,4 M).
   - Yurt dışı ≈ **3,8 milyon** (aralık 3,65–3,95 M).
   - Yöntem 2011–2024 kütük serisine doğrusal trend. Aynı yöntemin geriye dönük hatası %−0,17 ile %+0,48 arasında.

---

## 0. Kaynaklar ve güvenilirlik

| # | Kaynak | URL | Tarih | Güvenilirlik |
|---|---|---|---|---|
| K1 | YSK 2023/1255 kesin sonuç kararı, Resmî Gazete 32206 (mük.) | https://www.resmigazete.gov.tr/eskiler/2023/05/20230530M1-1.pdf | 30.05.2023 | Birincil, resmî. Taranmış PDF; OCR hataları tutarlılık testleriyle ayıklandı (bkz. §1.1) |
| K2 | YSK Seçmen Kütüğü Genel Müdürlüğü, "Seçim İstatistikleri (2020-2024)" | https://www.ysk.gov.tr/doc/dosyalar/docs/SE%C3%87%C4%B0M-%C4%B0STAT%C4%B0ST%C4%B0K-2020_2024-TR-11-11-2025.pdf | Ağustos 2025 (dosya 11.11.2025) | Birincil, resmî. Metin katmanı var; 2018 tablosunda iki kesik hücre (Sinop, Aksaray) |
| K3 | YSK 2026/109 kararı (milletvekili dağılımı, ADNKS 31.12.2025) | https://www.ysk.gov.tr/doc/karar/dosya/58015403/2026-109.pdf | 27.02.2026 | Birincil, resmî |
| K4 | YSK 2022/124 kararı, RG 31800 | https://www.resmigazete.gov.tr/eskiler/2022/04/20220405-5.pdf | 24.03.2022 (RG 05.04.2022) | Birincil, resmî (taranmış; cetvel görsel olarak okundu) |
| K5 | 2839 sayılı Milletvekili Seçimi Kanunu (güncel metin) | https://www.mevzuat.gov.tr/MevzuatMetin/1.5.2839.pdf | indirildi 05.12.2026 | Birincil |
| K6 | 298 sayılı Seçimlerin Temel Hükümleri ve Seçmen Kütükleri Hk. Kanun | https://www.mevzuat.gov.tr/MevzuatMetin/1.4.298.pdf | indirildi 05.12.2026 | Birincil |
| K7 | YSK CB yurt dışı sandık sonucu (2023) | https://www.ysk.gov.tr/doc/dosyalar/docs/14Mayis2023/KesinSecimSonuclari/2023CB-YurtdisiSecimSonucu.pdf | 19.05.2023 | Birincil |
| K8 | Vikipedi "Türkiye'nin illeri" (ADNKS 2025 il nüfusu; kaynak TÜİK veriportali press/53899), revid 38611846 | https://tr.wikipedia.org/wiki/Türkiye'nin_illeri | rev. 16.11.2026 | İkincil; 4 büyükşehir YSK 2026/109 ile birebir ve Hare sonucu 81/81 tuttuğu için güvenilir |
| K9 | Vikipedi "Provinces of Turkey" (ADNKS 2021), revid 1374534964 | https://en.wikipedia.org/wiki/Provinces_of_Turkey | rev. 12.09.2026 | İkincil; Ankara/Bursa/İstanbul/İzmir YSK 2022/124 cetveliyle aynı, Hare sonucu 81/81 tutuyor |
| K10 | Haberler: 2023 (RG 03.03.2023), 2024 ve 2025 dağılım kararları | https://haber.sol.org.tr/haber/ysknin-milletvekili-sayisi-karari-resmi-gazetede-367540 · https://bianet.org/haber/istanbul-hatay-kutahya-da-milletvekili-sayisi-dustu-296879 · https://www.ntv.com.tr/turkiye/600-milletvekili-dagilimi-degisti-istanbulun-milletvekili-azaldi,nieLIjyn7kCwv4r6SF3uaw · https://medyascope.tv/2025/02/26/6-sehrin-milletvekili-sayisi-degisti/ | 2023–2025 | İkincil; karar metinlerini görmedim, artış ve azalışlar K3 ve K4 ile çapraz tutarlı |
| K11 | Repo: `data/raw/secim_sonuclari_2023_2018.csv` (liberbey), `data/raw/wiki/tr_2023_genel_secim.wiki` | — | — | İkincil; kayıtlı seçmen ve katılım doğru, geçerli oy sütunu milletvekili değil |
| K12 | Vikipedi "Kasım 2015 Türkiye genel seçimleri" (yurt dışı kayıtlı 2.899.069) | https://tr.wikipedia.org/wiki/Kasım_2015_Türkiye_genel_seçimleri | rev. 38703667 | İkincil; yalnızca yurt dışı trendinde kullanıldı |

İndirilen her dosya scratchpad'de ayrı ve boş bir dizine kondu. İçerik yalnızca ayrıştırıldı.

---

## 1. 2023 milletvekili seçimi: 87 bölge

### 1.1 Yöntem ve doğrulama

- **K1** (105 sayfa) şöyle düzenlenmiş:
  - s.1–4: ulusal tablolar (A yurt içi, B yurt dışı ve gümrük, C toplam, D sandalyeler).
  - s.5–104: her çevre için bir sayfa. Uzun çevrelerde ikinci sayfa da var ve üst tabloyu tekrarlıyor; bu tekrar çapraz kontrol için kullanıldı.
- **Akış:** pypdf ile sayfa görüntüleri çıkarıldı, `ocr.swift` (macOS Vision) ile okundu, ardından `parse_rg2023.py` ve `parti_tamamla.py` çalıştırıldı.
- Tek haneli hücrelerin bir kısmını OCR okuyamadı; çoğu "0" değerleri. Bunlar satır toplamı (çevre + yurt dışı = toplam), sütun toplamı ve yurt dışı dağıtım kuralı ile dolduruldu. Dört sayfada 9 hücre görüntüye bakılarak elle girildi (Ağrı, Nevşehir, Niğde, Siirt; liste `parti_tamamla.py` içindeki `ELLE`).
- **Sonuç** (`cikti/ysk2023_cevre.csv`, `cikti/ysk2023_cevre_parti_tam.csv`):
  - Oy kullanan 53.994.049, geçerli 52.628.182, geçersiz 1.365.867, yurt dışı payı 1.814.406 ve toplam 54.442.588. Hepsi resmî ulusal sayıyla birebir aynı.
  - Katılım 87/87 çevrede ±0,01 puan içinde tutuyor.
  - Vikipedi'nin bölge geçerli oyu 87/87 bölgede YSK yansımış toplamıyla aynı.
  - Parti tablosunda 25 partinin ulusal yurt içi ve yurt dışı toplamları K1 s.5 ile birebir aynı.
  - D'Hondt 87/87 bölgede ve 600/600 sandalyede tutuyor (`dhondt_dogrula.py`).
  - Konya'nın kayıtlı seçmeninde CSV ile RG arasında 1 fark var (1.630.437 / 1.630.438). Görüntüde 1.630.438 yazıyor.

### 1.2 Ulusal toplamlar (K1, K2)

| | Yurt içi | Yurt dışı + gümrük | Toplam |
|---|--:|--:|--:|
| Kayıtlı seçmen (kesinleşmiş kütük) | 60.721.745 | 3.423.759 | 64.145.504 |
| Kayıtlı seçmen (87 çevre tutanağı toplamı) | 60.774.566 | — | — |
| Oy kullanan | 53.994.049 | 1.841.846 | 55.835.895 |
| Geçerli oy | 52.628.182 | 1.814.406 | 54.442.588 |
| Geçersiz oy | 1.365.867 | 27.440 | 1.393.307 |
| Katılım (kütük paydası) | %88,92 | %53,80 | %87,05 |

Yurt dışı ve gümrük için bilinenler:
- **Ayrı kütük yok.** Gümrük seçmeni aynı yurt dışı kütüğünden (3.423.759) oy kullanıyor. K2 cumhurbaşkanı tablosunda gümrüğün "kayıtlı seçmen"i de 3.423.759.
- **Milletvekili geçerli oyu kırılımı** (K1 s.4): temsilcilik 1.660.928, gümrük 144.811, ittifak ortak oyu dağıtımı 8.667.
- **Milletvekili oy kullanan sayısının temsilcilik/gümrük kırılımı yayımlanmamış**, bulamadım. Yaklaşık ölçü olarak 2023 cumhurbaşkanı 1. tur verisi (K2, K7):
  - Temsilcilik: kullanan 1.691.287, geçerli 1.676.268, geçersiz 15.019, katılım %49,40.
  - Gümrük: kullanan 148.183, geçerli 146.847.
  - Toplam 1.839.470; milletvekili seçiminde 1.841.846.
- **Kütüğe ilişkin diğer sayılar:**
  - Askı öncesi sayılar (K2): yurt içi 60.904.499, yurt dışı 3.286.786.
  - Seçim öncesi YSK duyurusu (17.04.2023, Sözcü haberi): yurt içi 60.697.843, yurt dışı 3.416.498.
  - Kesinleşme tarihi 12.04.2023.

### 1.3 Çevre tutanağındaki "kayıtlı seçmen" kütükten neden büyük?

- K2'de il bazında kesinleşmiş kütük var (s.29, s.54). K1'in çevre sayıları ile il il karşılaştırıldı:
  - Fark her ilde ≥ 0; Adıyaman'da tam 0.
  - Toplam +52.821. En büyükleri: İstanbul +9.515, İzmir +3.081, Ankara +2.926, Diyarbakır +2.481, Gaziantep +2.439, Adana +1.992.
- K2'nin il katılım tablosu kütüğü payda olarak kullanıyor (Adana %87,70). K1'in çevre sayfası ise tutanaktaki kayıtlıyı kullanıyor (Adana %87,59).
- **Varsayım (doğrulanmadı):** Fark, kesinleşmeden sonra sandık listelerine eklenen seçmenlerden geliyor olabilir. Örneğin görevli oldukları sandıkta oy kullanan sandık kurulu üyeleri, ya da 2839'daki, kütük kesinleştikten sonra tahliye edilenlerin sandık listesine eklenmesine ilişkin geçici hüküm türünden kayıtlar. Bunu açıklayan bir YSK belgesi bulamadım.
- **Model için öneri:**
  - Bölge katılımı = oy kullanan / **çevre tutanağındaki kayıtlı** (K1). Bu, CSV ile de tutarlı.
  - İleri tahminde büyüme oranı kütük serisinden alınmalı.
  - İki tanım arasındaki %0,09'luk fark modelde ihmal edilebilir.

### 1.4 Yurt dışı oylarının çevrelere dağıtımı: düzeltme

- **Kanun:** 298 sayılı Kanun md. 94/B (son fıkralar, K6):
  > "Her seçim çevresinde geçerli toplam oy, Yurt Dışı İlçe Seçim Kurulundan Ankara İl Seçim Kuruluna gelen toplam oyun diğer seçim kurullarından gelen oylara bölünmesiyle elde edilen oranda artırılır. O seçim çevresinde kullanılan toplam oylarla bu şekilde hesaplanan toplam oy arasındaki fark partilere, Ankara İl Seçim Kurulundan gelen oydaki hisseleri oranında taksim edilir…"
- **Formül olarak:**
  - Her çevrenin yurt dışı payı: `YDpay[c] = 1.814.406 × geçerli[c] / 52.628.182`, yani her çevrede %3,4476.
  - Parti başına yurt dışı oyu: `yd[p, c] = YD[p] × geçerli[c] / 52.628.182`, parti başına yuvarlanmış.
- **Doğrulama:**
  - OCR'da üç sütunu da okunan 1.526 satırın hepsinde fark ≤ 1 oy; 1.495'inde ≤ 0,5 oy.
  - Repodaki kuralla (`YD[p] × partinin çevre oyu / partinin yurt içi oyu`) ortalama sapma 364 oy.
- **Pratik sonuç:**
  - Bir partinin yurt dışı oyu, partinin güçlü olduğu yerlere değil, büyük çevrelere gidiyor. AKP'nin yurt dışı oylarının bir kısmı Diyarbakır'a, YSP'ninkilerin bir kısmı Konya'ya ekleniyor.
  - `build_bolgeler.py` yurt içi oyu `toplam / (1 + yd_p/ic_p)` ile geri çıkarıyor. Bu yüzden `bolgeler.json` bölge yurt içi oyları sapıyor (`dhondt_dogrula.py`):

| Parti | Bölge başına ort. \|fark\| | En büyük fark |
|---|--:|--:|
| AKP | 1.543 | −7.510 |
| CHP | 1.472 | −7.854 |
| MHP | 900 | +5.544 |
| İYİ | 236 | +923 |
| YSP | 1.763 | −18.061 |
| YRP | 256 | −5.609 |
| Zafer | 206 | −2.779 |
| TİP | 90 | −1.428 |
| BBP | 103 | −1.789 |
| Memleket | 94 | −1.361 |

- **Ek fayda:** `cikti/ysk2023_cevre_parti_tam.csv` küçük partilerin (YRP, Zafer, TİP, BBP, Memleket ve diğerleri) bölge oylarını **kesin** olarak veriyor. `build_bolgeler.py`'deki IPF kalibrasyonuna gerek kalmıyor. Kod değiştirilmedi; bu yalnızca öneri.

### 1.5 87 bölge tablosu

Sütunlar:
- **Kayıtlı / Oy kullanan / Geçerli / Geçersiz / Yurt dışı payı / Toplam:** K1 çevre sayfası. Geçersiz = oy kullanan − geçerli.
- **MV 2026:** K3.
- **bolgeler.json oy − geçerli:** `sum(bolgeler[].oy)` eksi YSK çevre yurt içi geçerli oyu.
- **Katılım 2018:** ilçe CSV'sinden, seçmen ağırlıklı.
- **Tahmin 2028:** §5'teki yöntemle 7 Mayıs 2028 için, kütük tanımında. Ankara'da Güdül 2. bölgeden 3. bölgeye taşınmış haliyle.

| Bölge | MV 2023 | MV 2026 | Kayıtlı | Oy kullanan | Katılım % | Geçerli | Geçersiz | Yurt dışı payı | Toplam (yansımış) | bolgeler.json oy − geçerli | Katılım 2018 (CSV) | Tahmin 2028 kayıtlı |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| adana | 15 | 15 | 1.615.326 | 1.414.930 | 87,59 | 1.378.331 | 36.599 | 47.520 | 1.425.851 | +249 | 86,12 | 1.712.587 |
| adiyaman | 5 | 5 | 399.303 | 327.349 | 81,98 | 314.939 | 12.410 | 10.858 | 325.797 | -832 | 86,48 | 410.989 |
| afyonkarahisar | 6 | 6 | 536.910 | 484.075 | 90,16 | 471.248 | 12.827 | 16.247 | 487.495 | +43 | 90,58 | 569.107 |
| agri | 4 | 4 | 307.114 | 223.699 | 72,84 | 212.257 | 11.442 | 7.318 | 219.575 | -681 | 78,68 | 324.766 |
| aksaray | 4 | 4 | 296.546 | 257.662 | 86,89 | 250.917 | 6.745 | 8.651 | 259.568 | +570 | 87,03 | 324.000 |
| amasya | 3 | 3 | 256.705 | 236.644 | 92,19 | 231.003 | 5.641 | 7.964 | 238.967 | -193 | 91,20 | 268.811 |
| ankara1 | 13 | 13 | 1.519.161 | 1.384.165 | 91,11 | 1.361.329 | 22.836 | 46.932 | 1.408.261 | +3508 | 89,16 | 1.641.474 |
| ankara2 | 11 | 11 | 1.293.561 | 1.174.957 | 90,83 | 1.149.060 | 25.897 | 39.615 | 1.188.675 | +530 | 89,62 | 1.389.928 |
| ankara3 | 12 | 13 | 1.472.922 | 1.350.693 | 91,70 | 1.331.171 | 19.522 | 45.893 | 1.377.064 | +2115 | 89,79 | 1.599.295 |
| antalya | 17 | 18 | 1.907.463 | 1.704.358 | 89,35 | 1.661.284 | 43.074 | 57.273 | 1.718.557 | +557 | 87,36 | 2.093.312 |
| ardahan | 2 | 2 | 68.144 | 56.374 | 82,73 | 54.278 | 2.096 | 1.871 | 56.149 | -74 | 83,24 | 69.917 |
| artvin | 2 | 2 | 132.330 | 117.366 | 88,69 | 113.799 | 3.567 | 3.923 | 117.722 | +89 | 88,04 | 135.061 |
| aydin | 8 | 8 | 877.573 | 788.485 | 89,85 | 768.618 | 19.867 | 26.499 | 795.117 | +1261 | 88,15 | 939.614 |
| balikesir | 9 | 9 | 990.379 | 903.269 | 91,20 | 880.004 | 23.265 | 30.339 | 910.343 | +1322 | 89,85 | 1.042.087 |
| bartin | 2 | 2 | 156.059 | 137.941 | 88,39 | 131.686 | 6.255 | 4.540 | 136.226 | -277 | 87,61 | 163.811 |
| batman | 5 | 5 | 400.001 | 339.912 | 84,98 | 325.582 | 14.330 | 11.225 | 336.807 | -1400 | 87,65 | 445.015 |
| bayburt | 1 | 1 | 57.134 | 49.928 | 87,39 | 49.046 | 882 | 1.691 | 50.737 | -52 | 86,51 | 59.399 |
| bilecik | 2 | 2 | 167.132 | 153.699 | 91,96 | 150.264 | 3.435 | 5.181 | 155.445 | +154 | 90,08 | 178.954 |
| bingol | 3 | 3 | 193.573 | 152.261 | 78,66 | 144.717 | 7.544 | 4.989 | 149.706 | -226 | 81,36 | 204.902 |
| bitlis | 3 | 3 | 220.717 | 180.958 | 81,99 | 173.436 | 7.522 | 5.980 | 179.416 | -239 | 83,62 | 238.633 |
| bolu | 3 | 3 | 236.067 | 216.187 | 91,58 | 210.896 | 5.291 | 7.271 | 218.167 | -122 | 90,34 | 247.917 |
| burdur | 3 | 3 | 204.255 | 185.430 | 90,78 | 178.884 | 6.546 | 6.167 | 185.051 | +90 | 90,28 | 210.988 |
| bursa1 | 10 | 11 | 1.221.525 | 1.113.122 | 91,13 | 1.092.375 | 20.747 | 37.661 | 1.130.036 | +1728 | 89,80 | 1.323.148 |
| bursa2 | 10 | 10 | 1.145.887 | 1.039.428 | 90,71 | 1.013.312 | 26.116 | 34.935 | 1.048.247 | +408 | 89,79 | 1.241.217 |
| canakkale | 4 | 4 | 436.260 | 399.816 | 91,65 | 389.149 | 10.667 | 13.416 | 402.565 | +781 | 90,48 | 460.042 |
| cankiri | 2 | 2 | 141.860 | 126.148 | 88,92 | 123.191 | 2.957 | 4.247 | 127.438 | +45 | 89,12 | 150.663 |
| corum | 4 | 4 | 398.638 | 362.480 | 90,93 | 354.060 | 8.420 | 12.207 | 366.267 | -775 | 90,16 | 409.627 |
| denizli | 7 | 7 | 795.099 | 728.905 | 91,67 | 712.287 | 16.618 | 24.557 | 736.844 | +1087 | 90,49 | 840.006 |
| diyarbakir | 12 | 12 | 1.147.014 | 937.335 | 81,72 | 896.596 | 40.739 | 30.911 | 927.507 | -2982 | 84,61 | 1.247.437 |
| duzce | 3 | 3 | 294.627 | 271.845 | 92,27 | 265.751 | 6.094 | 9.162 | 274.913 | -725 | 90,89 | 316.976 |
| edirne | 4 | 4 | 319.956 | 289.264 | 90,41 | 281.574 | 7.690 | 9.708 | 291.282 | +1003 | 89,09 | 330.124 |
| elazig | 5 | 5 | 431.047 | 369.962 | 85,83 | 359.484 | 10.478 | 12.394 | 371.878 | -210 | 86,40 | 446.882 |
| erzincan | 2 | 2 | 169.711 | 153.862 | 90,66 | 151.143 | 2.719 | 5.211 | 156.354 | -381 | 88,93 | 177.785 |
| erzurum | 6 | 5 | 509.959 | 440.156 | 86,31 | 427.785 | 12.371 | 14.749 | 442.534 | -65 | 87,05 | 521.912 |
| eskisehir | 6 | 7 | 689.367 | 626.357 | 90,86 | 614.299 | 12.058 | 21.179 | 635.478 | +937 | 89,74 | 727.264 |
| gaziantep | 14 | 14 | 1.361.806 | 1.166.755 | 85,68 | 1.133.176 | 33.579 | 39.069 | 1.172.245 | -1191 | 86,28 | 1.481.574 |
| giresun | 4 | 4 | 349.319 | 308.630 | 88,35 | 300.312 | 8.318 | 10.354 | 310.666 | +13 | 86,55 | 366.169 |
| gumushane | 2 | 2 | 96.528 | 80.087 | 82,97 | 78.221 | 1.866 | 2.697 | 80.918 | +1 | 83,79 | 96.892 |
| hakkari | 3 | 3 | 186.401 | 155.762 | 83,56 | 148.685 | 7.077 | 5.126 | 153.811 | -501 | 85,82 | 203.148 |
| hatay | 11 | 10 | 1.062.886 | 883.802 | 83,15 | 864.726 | 19.076 | 29.813 | 894.539 | -1778 | 88,92 | 1.104.004 |
| igdir | 2 | 2 | 133.826 | 105.922 | 79,15 | 101.825 | 4.097 | 3.511 | 105.336 | -304 | 80,73 | 145.143 |
| isparta | 4 | 4 | 328.408 | 294.657 | 89,72 | 287.689 | 6.968 | 9.919 | 297.608 | +453 | 88,98 | 343.123 |
| istanbul1 | 35 | 35 | 4.203.519 | 3.838.686 | 91,32 | 3.769.992 | 68.694 | 129.976 | 3.899.968 | -2232 | 89,11 | 4.496.721 |
| istanbul2 | 27 | 25 | 3.114.944 | 2.806.945 | 90,11 | 2.749.298 | 57.647 | 94.786 | 2.844.084 | -1359 | 87,35 | 3.332.216 |
| istanbul3 | 36 | 36 | 4.049.135 | 3.645.354 | 90,03 | 3.556.584 | 88.770 | 122.618 | 3.679.202 | -2566 | 87,71 | 4.331.568 |
| izmir1 | 14 | 14 | 1.694.741 | 1.533.844 | 90,51 | 1.506.296 | 27.548 | 51.932 | 1.558.228 | +2784 | 89,27 | 1.805.143 |
| izmir2 | 14 | 14 | 1.750.764 | 1.576.126 | 90,03 | 1.553.183 | 22.943 | 53.549 | 1.606.732 | +792 | 89,17 | 1.864.816 |
| kahramanmaras | 8 | 8 | 754.230 | 643.623 | 85,34 | 627.003 | 16.620 | 21.617 | 648.620 | -489 | 89,44 | 780.007 |
| karabuk | 3 | 2 | 182.030 | 163.135 | 89,62 | 159.219 | 3.916 | 5.489 | 164.708 | +186 | 88,64 | 187.876 |
| karaman | 3 | 3 | 188.037 | 168.690 | 89,71 | 163.674 | 5.016 | 5.643 | 169.317 | +31 | 89,14 | 202.143 |
| kars | 3 | 3 | 185.127 | 147.343 | 79,59 | 141.217 | 6.126 | 4.869 | 146.086 | +100 | 81,62 | 192.553 |
| kastamonu | 3 | 3 | 295.536 | 260.353 | 88,10 | 252.832 | 7.521 | 8.717 | 261.549 | -156 | 87,53 | 307.920 |
| kayseri | 10 | 10 | 1.027.247 | 934.543 | 90,98 | 915.750 | 18.793 | 31.572 | 947.322 | +247 | 89,50 | 1.109.140 |
| kilis | 2 | 2 | 97.150 | 86.337 | 88,87 | 84.073 | 2.264 | 2.898 | 86.971 | -132 | 88,57 | 104.851 |
| kirikkale | 3 | 3 | 203.068 | 180.995 | 89,13 | 176.696 | 4.299 | 6.092 | 182.788 | +4 | 87,87 | 207.738 |
| kirklareli | 3 | 3 | 291.837 | 265.941 | 91,13 | 260.222 | 5.719 | 8.972 | 269.194 | +620 | 90,08 | 308.637 |
| kirsehir | 2 | 2 | 174.209 | 152.511 | 87,54 | 148.589 | 3.922 | 5.123 | 153.712 | -98 | 86,70 | 181.968 |
| kocaeli | 14 | 14 | 1.516.598 | 1.388.095 | 91,53 | 1.359.568 | 28.527 | 46.873 | 1.406.441 | +1250 | 89,89 | 1.666.982 |
| konya | 15 | 15 | 1.630.438 | 1.453.918 | 89,17 | 1.415.892 | 38.026 | 48.815 | 1.464.707 | -574 | 89,66 | 1.759.290 |
| kutahya | 5 | 4 | 430.415 | 395.958 | 91,99 | 385.562 | 10.396 | 13.293 | 398.855 | +133 | 91,22 | 445.208 |
| malatya | 6 | 6 | 531.371 | 434.168 | 81,71 | 425.215 | 8.953 | 14.660 | 439.875 | -254 | 87,74 | 532.124 |
| manisa | 10 | 10 | 1.107.246 | 1.018.436 | 91,98 | 987.647 | 30.789 | 34.050 | 1.021.697 | +909 | 90,26 | 1.177.208 |
| mardin | 6 | 6 | 542.473 | 448.603 | 82,70 | 428.878 | 19.725 | 14.786 | 443.664 | -1297 | 85,26 | 599.761 |
| mersin | 13 | 13 | 1.380.533 | 1.234.541 | 89,43 | 1.206.319 | 28.222 | 41.590 | 1.247.909 | +655 | 87,89 | 1.482.718 |
| mugla | 7 | 8 | 806.271 | 727.353 | 90,21 | 712.040 | 15.313 | 24.549 | 736.589 | +1152 | 88,72 | 881.919 |
| mus | 3 | 3 | 242.653 | 191.078 | 78,74 | 183.792 | 7.286 | 6.337 | 190.129 | -435 | 82,92 | 255.620 |
| nevsehir | 3 | 3 | 225.497 | 204.104 | 90,51 | 199.220 | 4.884 | 6.868 | 206.088 | +126 | 89,75 | 237.840 |
| nigde | 3 | 3 | 258.183 | 228.063 | 88,33 | 222.259 | 5.804 | 7.663 | 229.922 | +122 | 88,20 | 275.098 |
| ordu | 6 | 6 | 590.672 | 517.740 | 87,65 | 501.979 | 15.761 | 17.307 | 519.286 | -274 | 86,34 | 616.074 |
| osmaniye | 4 | 4 | 386.234 | 339.200 | 87,82 | 331.910 | 7.290 | 11.443 | 343.353 | +46 | 87,93 | 409.983 |
| rize | 3 | 3 | 265.236 | 236.421 | 89,14 | 231.152 | 5.269 | 7.969 | 239.121 | -613 | 86,73 | 275.814 |
| sakarya | 8 | 8 | 784.248 | 718.606 | 91,63 | 703.226 | 15.380 | 24.244 | 727.470 | +19 | 90,15 | 853.646 |
| samsun | 9 | 9 | 1.024.653 | 915.707 | 89,37 | 891.297 | 24.410 | 30.729 | 922.026 | +444 | 88,10 | 1.081.112 |
| sanliurfa | 14 | 15 | 1.223.164 | 999.527 | 81,72 | 956.187 | 43.340 | 32.966 | 989.153 | -2274 | 84,38 | 1.349.221 |
| siirt | 3 | 3 | 201.853 | 168.261 | 83,36 | 160.199 | 8.062 | 5.523 | 165.722 | -649 | 85,02 | 226.050 |
| sinop | 2 | 2 | 171.746 | 150.847 | 87,83 | 144.801 | 6.046 | 4.992 | 149.793 | +59 | 86,56 | 180.707 |
| sirnak | 4 | 4 | 324.277 | 274.516 | 84,65 | 261.791 | 12.725 | 9.026 | 270.817 | -942 | 85,97 | 366.564 |
| sivas | 5 | 5 | 460.753 | 411.022 | 89,21 | 403.906 | 7.116 | 13.925 | 417.831 | +305 | 88,68 | 478.398 |
| tekirdag | 8 | 8 | 858.098 | 777.114 | 90,56 | 758.560 | 18.554 | 26.152 | 784.712 | +750 | 88,20 | 953.718 |
| tokat | 5 | 5 | 439.848 | 398.965 | 90,71 | 390.636 | 8.329 | 13.468 | 404.104 | +87 | 89,25 | 457.025 |
| trabzon | 6 | 6 | 612.160 | 545.689 | 89,14 | 533.167 | 12.522 | 18.382 | 551.549 | +171 | 87,35 | 635.734 |
| tunceli | 1 | 2 | 65.582 | 57.236 | 87,27 | 56.010 | 1.226 | 1.931 | 57.941 | -72 | 85,99 | 68.256 |
| usak | 3 | 3 | 280.574 | 255.490 | 91,06 | 247.618 | 7.872 | 8.537 | 256.155 | +473 | 89,88 | 295.282 |
| van | 8 | 8 | 707.106 | 556.622 | 78,72 | 529.624 | 26.998 | 18.259 | 547.883 | -1702 | 83,18 | 774.244 |
| yalova | 3 | 3 | 204.950 | 178.510 | 87,10 | 173.897 | 4.613 | 5.995 | 179.892 | +51 | 86,94 | 226.635 |
| yozgat | 4 | 3 | 300.068 | 260.376 | 86,77 | 255.131 | 5.245 | 8.796 | 263.927 | +510 | 87,15 | 310.731 |
| zonguldak | 5 | 5 | 457.832 | 408.820 | 89,29 | 392.013 | 16.807 | 13.515 | 405.528 | +171 | 87,92 | 477.386 |
| **Yurt içi toplam** | 600 | 600 | 60.774.566 | 53.994.049 | 88,84 | 52.628.182 | 1.365.867 | 1.814.406 | 54.442.588 | +15 | | 65.088.641 |

Diğer gözlemler:
- **Geçerli oy / oy kullanan:** 87 bölgede %94,89 (Ağrı) ile %98,35 arasında, standart sapma 0,88 puan. En düşük değerler Ağrı, Bingöl, Van, Siirt, Hakkari ve Bartın'da.
- **İlçe CSV'si** (`bolge_karsilastir.py`):
  - Kayıtlı seçmen 87 bölgenin 86'sında RG ile birebir aynı (Konya'da 1 fark).
  - Katılım RG'ye göre −0,10 ile +0,07 puan arasında.
  - Geçerli oy her bölgede fazla, toplamda +344.210; en çok İstanbul 3'te (+38.168).

---

## 2. Bir sonraki seçim için güncel kayıtlı seçmen

| Tarih (seçim) | Yurt içi kesinleşmiş | Yurt dışı | Kaynak |
|---|--:|--:|---|
| 24.06.2018 genel | 56.322.632 | 3.044.837 | K2 s.17, s.18 (il kırılımı var) |
| 31.03.2019 yerel | 57.058.636 | — | K2 s.87, s.103 (il kırılımı var) |
| 14.05.2023 genel | 60.721.745 | 3.423.759 | K2 s.14, s.18, s.54 (il kırılımı var); K1'de çevre kırılımı |
| 28.05.2023 CB 2. tur | 60.771.236 | 3.426.218 | K2 s.87 ve s.88 |
| 31.03.2024 yerel (kütük 07.02.2024'te kesinleşti) | **61.441.882** | — | K2 s.102–103 (il kırılımı var) |

- **En güncel resmî sayı 31 Mart 2024 yerel seçim kütüğüdür:** 61.441.882; il kırılımı K2 s.103'te.
  - Yerel seçimde yurt dışı seçmen oy kullanmadığı için yurt dışı sayısı yok.
  - 2025 ve 2026'da YSK'nın ilan ettiği bir genel seçmen sayısı bulamadım. Ülke genelinde seçim olmadığı için büyük olasılıkla yayımlanmadı.
  - YSK web sitesinde güncel kütük istatistiği sayfası aradım, bulamadım.
- **Yurt dışı için en güncel sayı 2023 cumhurbaşkanı 2. turudur:** 3.426.218 (1. turda 3.423.759).
- **Seçim bölgesi kırılımı:** K2 yalnızca il düzeyinde. Büyükşehir bölgeleri için en güncel resmî kırılım 2023 çevre tutanaklarıdır (K1).
- **Uyarı: yerel seçim kütüğünün il dağılımı genel seçim için iyi bir taban değil.**
  - Küçük illerde yerel seçim öncesi adres taşıma etkisi büyük. Gümüşhane 2023'te 96.519 iken 2024'te 106.560 (+%10,4); 2018'de 100.675 iken 2019'da 122.436 (+%21,6). Çankırı ve Siirt'te de benzer.
  - "2023 il payı sabit" varsayımıyla 2024 tahmin edildiğinde il başına ortalama hata %1,19; Gümüşhane'de %−8,3, Siirt'te %−6,0.
  - 2018→2019 ile 2023→2024 il büyümeleri arasında korelasyon r = 0,80: aynı iller her yerel seçimde şişiyor. Buna karşılık 2018→2023 genel seçim büyümesi ile 2023→2024 büyümesi arasında korelasyon yok (r = −0,07).
  - Bu yüzden il ve bölge payları için **2023 genel seçim** dağılımı kullanılmalı. 2024 sayısı yalnızca ulusal düzeyde trend noktası olarak işe yarar.

---

## 3. Milletvekili sayısının illere dağılımı

### 3.1 Kanun ve yöntem (K5)

- **Md. 3:** Milletvekili sayısı 600 (7140 sayılı Kanun ile).
- **Md. 4:**
  - Her ile önce 1 milletvekili verilir (81 sandalye).
  - "Son genel nüfus sayımı ile belli olan Türkiye nüfusu, kalan milletvekili sayısına (519) bölünmek suretiyle bir sayı elde edilir. İl nüfusunun bu sayıya bölünmesi ile her ilin ayrıca çıkaracağı milletvekili sayısı tespit olunur."
  - Kalan sandalyeler için: "nüfusu milletvekili çıkarmaya yetmeyen illerin nüfusları ile artık nüfus bırakan illerin artık nüfusları büyüklüklerine göre sıraya konulur ve ilk hesapta iller arasında bölüştürülmemiş bulunan milletvekillikleri bu sıraya göre dağıtılır." Eşitlikte ad çekilir.
  - Yani yöntem **Hare kotası + en büyük kalan**, uygulandığı yer de "1 sandalye garantisinden sonra kalan 519 sandalye".
  - 2009'da eklenen "her ile en az 2 milletvekili" cümlesini Anayasa Mahkemesi iptal etti (E.2009/88, K.2011/39); bugün geçerli değil.
- **Md. 4, büyükşehir bölünmesi:**
  - 18'e kadar milletvekili çıkaran il 1 seçim çevresidir; 19–35 arası 2; 36 ve üstü 3 çevre.
  - Çevreler mümkün olduğunca eşit sayıda milletvekili çıkaracak, ilçe bütünlüğünü koruyacak ve nüfus, coğrafya ve ulaşım yakınlığına göre oluşturulur.
  - Çevrelere dağıtım "nüfusları bakımından illerin milletvekili sayısını tespit etmeye ilişkin esaslara göre" yapılır. Uygulamada bu, il içinde **saf Hare + en büyük kalan** demek (çevre başına garanti sandalye yok). 2026 doğrulaması:
    - İstanbul'da kota 15.754.053 / 96 = 164.105. Çevre başına kesirler 34,72 / 25,52 / 35,76; en büyük kalanlarla 35 / 25 / 36 çıkıyor (resmî sonuçla aynı).
    - Ankara'da kesirler 12,99 / 11,15 / 12,86; sonuç 13 / 11 / 13 (resmî sonuçla aynı).
- **Md. 5:** YSK, "genel nüfus sayımı sonuçlarının açıklanmasından itibaren en geç altı ay içinde" dağılımı Resmî Gazete'de ilan eder. YSK, TÜİK'in her şubat açıkladığı ADNKS'yi bu anlamda "genel nüfus sayımı" sayıyor.
- **Hangi nüfus kullanılıyor:** ADNKS'nin toplam yerleşik nüfusu, yabancılar dahil. 31.12.2025'te 86.092.168 kişi, bunun 1.519.515'i yabancı. Doğrulama: YSK 2026/109 cetvelindeki il nüfusları ADNKS toplamlarıyla birebir aynı (İstanbul 15.754.053).

### 3.2 Kararların kronolojisi

| Karar | Tarih | Nüfus | Uygulandığı seçim / not |
|---|---|---|---|
| YSK 2022/124 | 24.03.2022 (RG 05.04.2022/31800) | ADNKS 31.12.2021 | Uygulanmadı. Kocaeli 13, Sakarya 7, Tunceli 2, Bayburt 2 |
| YSK kararı (numarasını görmedim) | RG 03.03.2023 | ADNKS 31.12.2022 | **14 Mayıs 2023 seçimi.** 2022/124'e göre Kocaeli ve Sakarya +1, Tunceli ve Bayburt −1 (K10; `bolgeler.json` ile tutarlı) |
| YSK kararı (numarasını görmedim) | ~27.06.2024 | ADNKS 31.12.2023 | Bursa, Eskişehir, Tunceli ve Bayburt +1; İstanbul −2; Hatay ve Kütahya −1 (K10) |
| YSK kararı (numarasını görmedim) | ~26.02.2025 | ADNKS 31.12.2024 | Ankara (3. bölge), Muğla ve Şanlıurfa +1; Erzurum, Yozgat ve Bayburt −1 (K10) |
| **YSK 2026/109** | **27.02.2026** (RG ~03.03.2026) | **ADNKS 31.12.2025** | Antalya +1, Karabük −1; İstanbul 1. bölge 34→35, 2. bölge 26→25; Güdül Ankara 2'den 3'e geçti (K3) |

- **Kanun yöntemi iki kez doğrulandı** (`sandalye_dagilim.py`): Hare + en büyük kalan, ADNKS 2021 ile 2022/124 cetvelini (görsel olarak okundu) ve ADNKS 2025 ile 2026/109 cetvelini 81/81 il birebir veriyor. ADNKS 2022'yi elde edemediğim için 2023'te uygulanan dağılımı doğrudan yeniden hesaplayamadım; ama karar zincirinin farkları tutarlı.
- **2023'ten 2026/109'a değişim:**

| İl | 2023 | 2026 | Değişim |
|---|--:|--:|--:|
| İstanbul | 98 (35 / 27 / 36) | 96 (35 / 25 / 36) | −2 (hepsi 2. bölgeden) |
| Ankara | 36 (13 / 11 / 12) | 37 (13 / 11 / 13) | +1 (3. bölge) |
| Bursa | 20 (10 / 10) | 21 (11 / 10) | +1 (1. bölge) |
| Antalya | 17 | 18 | +1 |
| Eskişehir | 6 | 7 | +1 |
| Muğla | 7 | 8 | +1 |
| Şanlıurfa | 14 | 15 | +1 |
| Tunceli | 1 | 2 | +1 |
| Erzurum | 6 | 5 | −1 |
| Hatay | 11 | 10 | −1 |
| Kütahya | 5 | 4 | −1 |
| Yozgat | 4 | 3 | −1 |
| Karabük | 3 | 2 | −1 |

- İzmir 28 (14 / 14) değişmedi.
- **Büyükşehir ilçe listeleri:** 2026/109'un ilçe listeleri `pipeline/secim_bolgeleri.json` ile karşılaştırıldı. Tek fark, Güdül'ün Ankara 2'den 3'e geçmesi. 2023 seçmen sayısıyla bu 7.203 seçmen ediyor.
- **2023 oyları 2026 dağılımıyla sayılırsa** (yurt dışı dağıtımı aynı tutularak; Güdül'ün oy kayması ihmal edildi): AKP −2 (266), MHP −1 (49), CHP +1 (170), İYİ +2 (45). YSP, TİP ve YRP değişmiyor.

### 3.3 Sınırdaki iller (ADNKS 2025)

Kota 165.881 kişi/sandalye. Marj "diğer iller sabitken" yaklaşık bir değer (`cikti/sandalye_2025_marj.csv`).
- **Sandalye kazanmaya en yakın iller:** Hatay +480 kişi (%0,03), Düzce +1.223, Karabük +1.350, Bayburt +2.247, Yozgat +3.637, Kırşehir +8.187, Çanakkale +8.750, Şırnak +9.060.
- **Sandalye kaybetmeye en yakın iller:** Tunceli 480, Zonguldak 2.957, Afyonkarahisar 3.681, Ardahan 5.789, Edirne 6.073, Malatya 7.727, Karaman 11.871, Eskişehir 13.948.
- **Hatay ile Tunceli arasındaki 600. sandalye 480 kişilik farkla Tunceli'ye gitti.** 2026'da Hatay'ın nüfusu Tunceli'den yalnızca yaklaşık 480 kişi daha fazla artarsa (öteki iller sabitken), 2027'deki karar (ADNKS 31.12.2026) bu sandalyeyi Hatay'a verir. Hatay'ın nüfus eğilimini doğrulamadım; bu bir senaryo, tahmin değil.

### 3.4 Bir sonraki seçimde hangi yılın nüfusu kullanılır?

- **Kanunda açık bir "seçimden X ay önce" kuralı yok.**
  - Md. 5 yalnızca "açıklanmadan itibaren en geç 6 ay içinde ilan" diyor.
  - Anayasa md. 67'deki "seçim kanunlarındaki değişiklik bir yıl içinde yapılacak seçimde uygulanmaz" kuralı YSK'nın dağılım kararına uygulanmıyor. Kanıt: 3 Mart 2023 kararı 14 Mayıs 2023 seçiminde uygulandı. 2026/109 da "yapılacak ilk genel seçimde" uygulanacağını belirtiyor (haber metni, K10).
- **Uygulamadan çıkan kural** (kararlar 3 Mart 2023, ~27 Haziran 2024, ~26 Şubat 2025, 27 Şubat 2026 tarihli):
  - TÜİK ADNKS'yi her yıl şubatın ilk haftasında açıklıyor (2025 verisi 9 Şubat 2026'da).
  - YSK, seçim olan ya da seçimin beklendiği yıllarda kararı 3–4 hafta içinde verdi. Seçimin olmadığı 2024'te Haziran'a kaldı.
  - **Formül (D = oy verme günü, Y = D'nin yılı):**
    - D, Y yılında yaklaşık Mart başından sonraysa ve YSK kararı seçim takvimi başlamadan (oy gününden 60 gün önce; 2839 md. 6) yayımlanmışsa: **ADNKS 31.12.(Y−1)**.
    - D, Ocak–Şubat'taysa ya da karar takvimden önce çıkmamışsa: **ADNKS 31.12.(Y−2)**. Bu durumda yürürlükteki dağılım bir önceki YSK kararıdır.
- **Olağan takvim:**
  - 2839 md. 6'ya göre seçim, "bir önceki seçimin yapıldığı tarihten itibaren beş yılın dolmasından önceki son Pazar" günü yapılır. 14.05.2028 Pazar olduğu için bu en geç **7 Mayıs 2028** demek; Vikipedi anket sayfası da "en geç 7 Mayıs 2028" yazıyor.
  - Takvim yaklaşık 8 Mart 2028'de başlar. Muhtemelen **ADNKS 31.12.2027** kullanılır; Şubat 2028'de yeni bir YSK kararı beklenir. O karar çıkmazsa 2027 kararı (ADNKS 2026) geçerli olur.
- **Erken seçim:** 2027'de Mart'tan sonra yapılırsa ADNKS 2026 kullanılır (Şubat 2027 kararı). 2026'nın kalanında yapılırsa yürürlükteki dağılım 2026/109'dur (ADNKS 2025).

---

## 4. Katılım: 2018 ve 2023, bölge bazında

Veri ve yöntem:
- 2023 için K1'in çevre katılımı kullanıldı.
- 2018 için ilçe CSV'sindeki `katilim_orani_2018`, seçmen ağırlıklı alındı. CSV'nin 2023 katılımı RG ile ±0,1 puan içinde tuttuğu için 2018 değerleri de güvenilir sayıldı. 2018 için resmî çevre tablosunu (RG 2018) indirmedim.
- CSV'de Hakkari Derecik'in 2018 verisi yok; Samsun "19-May" satırı dışlandı.
- Tablo §1.5'te; hesap `bolge_karsilastir.py`'de.

| Ölçü | Değer |
|---|---|
| 2023 bölge katılımı | %72,84 (Ağrı) – %92,27 (Düzce); standart sapma 3,98 |
| 2018 bölge katılımı (CSV) | standart sapma 2,94 |
| Ağırlıklı ulusal (87 bölge) | 2018 %88,17 → 2023 %88,84 |
| Korelasyon 2018–2023 (87 bölge) | **r = 0,896** |
| Deprem bölgesindeki 11 il hariç (76 bölge) | **r = 0,940** |
| "2023 sapması = 2018 sapması" varsayımının hatası | RMSE 1,95 puan, MAE 1,22, en büyük 6,7 |
| Aynısı, deprem illeri hariç | RMSE 1,66 puan |
| Eğim (2023 sapması / 2018 sapması) | 1,24: farklar genişledi |
| En çok düşen bölgeler | Malatya −6,0; Ağrı −5,8; Hatay −5,8; Adıyaman −4,5; Van −4,5; Muş −4,2; K.Maraş −4,1 |
| En çok artan bölgeler | İstanbul 2 +2,8; Gümüşhane +2,7; İstanbul 3 +2,3; İstanbul 1 +2,2; Antalya +2,0; Ankara 1 ve 3 +1,9 |

**Yorum:**
- Katılım bölgeler arasında güçlü biçimde kalıcı. "Bölge katılımı = 2023 değeri + ulusal kayma" varsayımı makul.
- Ancak:
  1. Doğu ve Güneydoğu ile deprem bölgesinde katılım 2023'te ayrıca düştü. Batıdaki metropollerde arttı. Yani düşük katılımlı bölgeler daha da düşüyor (eğim > 1).
  2. Bölge başına tipik hata ±2 puan; uç örneklerde 6–7 puan.
- **Monte Carlo için öneri:** Bölge katılımına ulusal ortak bir şok ve bölgeye özgü σ ≈ 1,7–2 puanlık bağımsız bir sapma eklenmeli. 2018→2023 ulusal kayma +0,7 puandı; daha eski seçimlerin resmî yurt içi katılımlarını bu çalışmada doğrulamadım.
- **Geçerli oy oranı** (geçerli / kullanılan) 2023'te %94,9–98,4 arasında ve dar bir bantta. Bölge sabiti olarak kullanılabilir.
- **Uyarı:** Repodaki CSV'nin 2018 geçerli oy sütunu milletvekili mi cumhurbaşkanı mı, doğrulamadım. Bu yüzden 2018–2023 geçerli oran kalıcılığını hesaplamadım.

---

## 5. Bir sonraki seçim için tahmini kayıtlı seçmen

### 5.1 Ulusal yurt içi

- **Seri (K2 s.87):** 2009–2024 arasındaki 12 seçimin yurt içi kesinleşmiş kütüğü. Seçimler arası yıllık artış 0,77–1,03 milyon; 2015'ten beri 0,82–0,96 M/yıl.
- **Yöntem:** 2015-11, 2017, 2018, 2019, 2023 ve 2024 noktalarına doğrusal trend; eğim **883.452 kişi/yıl**.
  > N(t) ≈ 61.465.341 + 883.452 × (t − 31.03.2024) [yıl]
- **Geriye dönük sınama** (aynı yöntemle, yalnızca geçmiş veriyle):

| Kurulum | Tahmin | Gerçek | Hata |
|---|--:|--:|--:|
| 2015-11..2019 → 2023 (4,1 yıl ileri) | 60.640.788 | 60.721.745 | %−0,13 |
| 2011..2018 → 2023 | 60.621.399 | 60.721.745 | %−0,17 |
| Yalnız 2018 + 2019 → 2023 | 61.011.128 | 60.721.745 | %+0,48 |
| 2011..2015-11 → 2018 | 56.387.451 | 56.322.632 | %+0,12 |
| 2014-08..2017 → 2018 | 56.406.565 | 56.322.632 | %+0,15 |
| 2015-11..2023 → 2024 | 61.491.308 | 61.441.882 | %+0,08 |

- **Tahminler:**

| Seçim tarihi | Merkez | Aralık | Not |
|---|--:|---|---|
| 9 Mayıs 2027 (erken senaryo) | 64,21 M | 63,9–64,5 M | 2023→2024 eğimiyle 63,98 M |
| 31 Ekim 2027 | 64,63 M | 64,3–64,9 M | |
| **7 Mayıs 2028 (olağan)** | **65,09 M** | **64,7–65,4 M** | 2023→2024 eğimiyle 64,79 M (alt uç) |

- **Aralığın dayanağı:** Geriye dönük en büyük hata ±%0,5. Buna 2023→2024'teki yavaşlama ve politika riski ekleniyor: vatandaşlık kazanımları (2023 sonrasında Suriyelilerin vatandaşlığa geçişi) ve yurt dışı kütüğe geçişler.
- **Kontrol hesabı:**
  - 2023–2028 arasında 18 yaşa girecek kohortlar 2005–2010 doğumlu; yıllık yaklaşık 1,25–1,3 M kişi.
  - 18 yaş üstü ölümler yılda yaklaşık 0,45–0,5 M.
  - Net artış yılda yaklaşık +0,8–0,85 M, trendle uyumlu.
  - Bu hesaptaki doğum ve ölüm sayıları belleğimdeki yaklaşık değerler. TÜİK'ten doğrulamadım; yalnızca makullük kontrolü olarak kullanın.
- **Kullanmadıklarım:**
  - TÜİK nüfus projeksiyonlarına ve ADNKS'nin 18+ yaş il tablolarına erişemedim. TÜİK veri portalı içerik döndürmedi.
  - 18+ ADNKS ile kütük arasındaki oran, kütükteki yurt dışı ayrımı nedeniyle de doğrudan karşılaştırılamıyor.

### 5.2 İl ve bölge kırılımı

- **Sınama:** 2018 (genel) ve 2019 (yerel) il payları ile 2023 tahmin edildi. 2023 ulusal toplamı bilindiği varsayıldı, 81 il.

| Yöntem | Ortalama mutlak % hata | Seçmen ağırlıklı | En kötü |
|---|--:|--:|---|
| A: 2019 yerel payı sabit | 4,26 | 2,79 | Gümüşhane +35, Çankırı +16, Malatya +13 |
| **B: 2018 genel payı sabit** | **3,61** | **2,53** | Malatya +13, Gümüşhane +12, Şırnak −11 |
| C: 2018→2019 pay trendi uzatılmış | 10,90 | 6,68 | Gümüşhane +156 |

  - Yerel seçim listesi taban ya da trend olarak kötü sonuç veriyor.
  - Genel seçimden genel seçime sabit pay, 5 yıl ileride il başına yaklaşık %3,6 hata veriyor. Deprem göçü (Malatya, Hatay, Adıyaman) ve hızlı büyüyen iller (Şırnak, Tekirdağ) en büyük hataları üretiyor.
- **Önerilen ve uygulanan yöntem** (`secmen_tahmin.py` → `cikti/secmen_tahmin_il.csv`, `cikti/secmen_tahmin.csv`):
  - **İl payı:** 2023 genel seçim payına, 2018→2023 yıllık pay değişiminin **yarısı** ileriye uzatılarak ekleniyor (sönümlü trend). Sonra ulusal tahmine ölçekleniyor.
  - **Bölge payı:** il içinde 2023 çevre tutanaklarının oranı sabit tutuluyor; Güdül düzeltmesi yapılıyor.
  - **Sınırlama:** Sönümlü trendi geriye dönük sınayamadım; il bazında 2013/2015 kütüğü elimde yok. Beklenen hata sabit pay ile trend arasında olmalı; il başına yaklaşık ±%3 belirsizlik varsayın.
  - **İyileştirme:** Büyükşehir çevrelerinin nüfus payı kayıyor (YSK cetvellerinden, 2021→2025):
    - İstanbul 1: 5.616.577 → 5.697.256 (+%1,4)
    - İstanbul 2: 4.353.737 → 4.188.178 (−%3,8)
    - İstanbul 3: ≈5.870.586 → 5.868.619 (≈0)
    - Ankara 3 ve Bursa 1 büyüyor.
    
    Bu nedenle çevre payları ADNKS ilçe nüfus değişimiyle güncellenmeli. Sabit pay, İstanbul 2'yi büyük olasılıkla birkaç puan fazla tahmin ediyor.
- **Örnek tahminler, 7 Mayıs 2028:**
  - İstanbul 12,16 M (çevreler 4,50 / 3,33 / 4,33), Ankara 4,63 M, İzmir 3,67 M, Bursa 2,56 M.
  - En hızlı büyüyen iller (2023→2028): Şırnak +%13, Batman +%11, Tekirdağ +%11, Mardin +%11, Yalova, Şanlıurfa, Kocaeli, Antalya.
  - Neredeyse yerinde sayanlar: Malatya, Gümüşhane, Ardahan, Adıyaman.

### 5.3 Yurt dışı

- **Seri:** 2015-11: 2.899.069 (K12) → 2018: 3.044.837 → 2023: 3.423.759 (K2).
  - 2015–2018 arasında yıllık +55 bin; 2018–2023 arasında yıllık +77,5 bin (%2,4).
  - Askı öncesi sayılar: 2018'de 3.010.725, 2023'te 3.286.786.
- **Tahmin:** 7 Mayıs 2028 için doğrusal ≈ **3,81 M** (aralık 3,65–3,95 M); 9 Mayıs 2027 için ≈ 3,73 M.
- **Katılım:** 2023'te %53,8 (2018 değerini doğrulamadım). Ağırlığı yaklaşık 1,8 M oy, toplam geçerli oyun %3,3'ü.
- **YSK'nın yurt dışı elektronik oy hazırlığı:** YSK Başkanı Mutta'nın açıklaması (NTV, 26.11.2026). Yürürlüğe girerse katılımı yükseltebilir. Sayı vermiyor, yalnızca senaryo notu.

---

## 6. Model için öneriler

1. **Taban (2023):**
   - Kullanılacak dosyalar: `cikti/ysk2023_cevre.csv` (kayıtlı, kullanılan, geçerli, geçersiz) ve `cikti/ysk2023_cevre_parti_tam.csv` (parti × bölge yurt içi oy ve yurt dışı oy, kesin).
   - Böylece bölge parti oyları için IPF ve yaklaşık geri çevirme gereksiz oluyor.
2. **Yurt dışı:**
   - `yd[p, c] = YD[p] × geçerli_yurtiçi[c] / Σ geçerli_yurtiçi` (298 md. 94/B).
   - `KAYNAKLAR.md`'deki kural ve `build_bolgeler.py` bu kurala göre düzeltilmeli. Kodu değiştirmedim.
3. **Oy zinciri:**
   - `oy[p, c] = kayıtlı[c] × katılım[c] × geçerli_oranı[c] × pay[p, c]`.
   - `katılım[c]` 2023 değeri + ulusal kayma + bölge gürültüsü (σ ≈ 2 puan).
   - `geçerli_oranı[c]` 2023 değeri sabit.
   - `kayıtlı[c]` §5'teki tahmin. Seçim tarihi parametre olursa N(t) formülü kullanılır.
4. **Sandalyeler:**
   - Seçim tarihine göre geçerli YSK dağılımı seçilmeli: bugün 2026/109; Mayıs 2028 için büyük olasılıkla Şubat 2028 kararı.
   - Gelecek yıllar için `sandalye_dagilim.py` mantığıyla ADNKS tahmininden Hare dağılımı üretilebilir.
   - Sınır illeri (Hatay, Tunceli, Düzce, Zonguldak, Afyonkarahisar) senaryo olarak gösterilmeli.
5. **D'Hondt bölen tablosu:**
   - Bölge parti oyları (yurt dışı eklenmiş) ve sandalye sayısıyla `oy / 1, 2, …, n` yeterli.
   - Eşitlikte kanun ad çekmeyi öngörüyor (2839 md. 34).

---

## 7. Bulamadıklarım ve doğrulayamadıklarım

- 2023 dağılım kararının (RG 03.03.2023) ve 2024 ile 2025 kararlarının numarası ve tam metni. Değişiklikler haberlerden alındı; zincir 2022/124 ve 2026/109 ile tutarlı.
- ADNKS 2022 il nüfusları. Bu yüzden 2023'te uygulanan dağılımı doğrudan yeniden üretemedim.
- Çevre tutanağındaki "kayıtlı seçmen"in kütükten 52.821 fazla olmasının resmî açıklaması.
- 2023 milletvekili seçiminde temsilcilik ve gümrük ayrı ayrı oy kullanan sayısı. Yalnızca geçerli oy kırılımı var; cumhurbaşkanı 1. tur kırılımı yaklaşık ölçü olarak verildi.
- 2025 ve 2026 tarihli resmî kayıtlı seçmen sayısı (yurt içi veya yurt dışı). Bulamadım, büyük olasılıkla yayımlanmadı.
- TÜİK 18+ yaş il nüfusu ve TÜİK nüfus projeksiyonları. TÜİK veri portalı otomatik istemciye içerik döndürmedi.
- 2018 için resmî çevre tablosu. Katılım için CSV kullanıldı; CSV'nin 2018 geçerli oy sütununun hangi seçime ait olduğu da doğrulanmadı.
- §5.2'deki sönümlü il trendinin geriye dönük doğruluğu.

## Ek: Dosyalar

- `docs/arastirma/scripts-secmen/`:
  - `ocr.swift`: macOS Vision OCR.
  - `parse_rg2023.py`: RG çevre sayfalarının ayrıştırılması.
  - `parti_tamamla.py`: parti tablosunu tamamlama ve yurt dışı kuralı sınaması.
  - `dhondt_dogrula.py`: 87/87 sınaması, 2026 dağılımıyla 2023 sonucu, `bolgeler.json` sapması.
  - `bolge_karsilastir.py`: CSV, RG, Vikipedi ve `bolgeler.json` karşılaştırması; katılım kalıcılığı.
  - `sandalye_dagilim.py`: 2839 md. 4 Hare hesabı ve marjlar.
  - `secmen_tahmin.py`: kütük serileri, sınamalar, 2028 tahmini.
  - `calistir.sh`: tüm akışın yeniden üretimi.
- `docs/arastirma/scripts-secmen/cikti/`:
  - `ysk2023_cevre.csv`. MV sütunu OCR'da çoğunlukla boş kaldı; MV için `bolge_secmen_2023.csv` kullanın.
  - `ysk2023_cevre_parti_tam.csv`
  - `bolge_secmen_2023.csv`
  - `secmen_tahmin.csv`
  - `secmen_tahmin_il.csv`
  - `sandalye_2025_marj.csv`
