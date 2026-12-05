# Yerel seçim meclis oyu, bölge coğrafyasının değişimini öngörür mü? (2019 ve 2014 geri testi)

Soru: Bir yerel seçimin **meclis** (parti listesi) oyu, iki genel seçim arasında bir partinin bölge coğrafyasının nasıl değişeceğini önceden söyler mi? Söylüyorsa 31 Mart 2024 meclis oyuyla 2023 tabanlı bölge coğrafyasını güncelleyebiliriz. Şu an 2024 verisi yalnız TİP ve Zafer'in 2023'te liste vermediği bölgelerdeki gizli oyu için kullanılıyor.

Önceki çalışma (`demografik-model-raporu.md` §4) "yerel seçim hatayı büyütüyor" sonucuna varmıştı. O çalışmanın 2019 ve 2014 dosyaları meclis oyu değil, **il düzeyi belediye başkanlığı** oyuydu (§1.3). Bu rapor testi resmî ilçe düzeyi **meclis** oyuyla yeniden yapıyor.

## 0. Özet

- **Veri.** 31 Mart 2019 ve 30 Mart 2014 yerel seçimleri YSK API'sinden ilçe düzeyinde, dört seçim türüyle indirildi.
  - 2019'da 973 ilçenin tamamı 2023 tanımıyla 87 bölgeye eşlendi.
  - 2019 belediye meclisi ve il genel meclisi Türkiye toplamları, Resmî Gazete'deki YSK kesin sonuç kararıyla geçerli oyda ve 14 kalemin her birinde **birebir** tuttu.
- **Ana sonuç: hayır.** Genel bir "meclis oyuna doğru eğ" düzeltmesi işe yaramıyor.
  - Bütün ana partilere ortak bir β ile ortalama hata en iyi durumda 1,50'den 1,49'a iniyor. Bu, gürültü düzeyinde.
  - CHP ve İYİ'de her varyant hatayı büyütüyor. AKP'de küçük kazanç 2014 testinde zarara dönüyor. MHP'nin kazancı kapsama yapaylığı.
- **İstisna 1: HDP → YSP/DEM.** Oran karışımı (V3) YSP bölge MAE'sini 1,83'ten 0,85–0,90 puana indiriyor. 2014 testinde de küçük ama aynı yönlü bir kazanç var.
  - Kazancın neredeyse tamamı 15 doğu ve güneydoğu bölgesinden geliyor. Bugünkü yöntem orada YSP'yi ortalama 6,4 puan eksik tahmin ediyordu.
- **İstisna 2: önceki genel seçimde kendi listesi olmayan parti.** BBP'nin 2023 profili için 2019 BBP meclis coğrafyası kullanılınca BBP MAE'si 0,57'den 0,43'e iniyor, tahmin–gerçek korelasyonu 0,24'ten 0,77'ye çıkıyor.
- **Öneri:**
  - 2024 meclis oyuyla taban eğimini yalnız DEM'e uygulayın: V3 oran karışımı, eşleşik ilçe kümesiyle, λ = 0,3 (MC'de 0–0,5).
  - 2023'te kendi listesi olmayan ama 2024'te meclis listesi veren partilerin (Saadet, DEVA, Gelecek) profilini "½ düz + ½ 2024 meclis" yapın.
  - AKP, CHP, MHP, İYİ ve YRP'ye eğim uygulamayın.
  - Ayrıntı ve belirsizlik §5'te.

## 1. Veri

### 1.1 Kaynak ve betikler

| Ne | Nereden | Nereye |
|---|---|---|
| 31 Mart 2019 Mahalli İdareler Genel Seçimi (secim_ID 16400), dört tür, il başına ilçe ve belde satırları | YSK Sonuç Bilgi Sistemi API, `https://sonuc.ysk.gov.tr/api/` | `data/raw/yerel2019/ham/ysk/` (739 dosya; 2014 için de 739) |
| 30 Mart 2014 (secim_ID 11979), aynı yapı | aynı | `data/raw/yerel2014/ham/ysk/` |
| YSK kesin sonuç kararları, Türkiye geneli | Resmî Gazete 22.05.2019, sayı 30781 (mükerrer) ve 06.05.2014, sayı 28992 (mükerrer). Taranmış PDF | `data/raw/yerel20xx/ham/resmi_gazete/` → `resmi_ulusal.csv` |

Betikler `docs/arastirma/scripts-yerel2019/` altında. 2024 betiklerinin seçim kimliği ve parti listesi parametreli kopyaları:

```
python3 -I docs/arastirma/scripts-yerel2019/ysk_indir.py data/raw/yerel2019/ham/ysk 16400
python3 -I docs/arastirma/scripts-yerel2019/ysk_ayristir.py data/raw/yerel2019/ham/ysk data/raw/yerel2019 \
    pipeline/secim_bolgeleri.json public/data/bolgeler.json 2019
python3 -I docs/arastirma/scripts-yerel2019/ysk_kontrol.py data/raw/yerel2019/ham/ysk data/raw/yerel2019 \
    public/data/bolgeler.json data/raw/yerel2024/ilce.csv data/raw/secim_sonuclari_2023_2018.csv 2019
```

2014 için aynı komutlar `yerel2014`, `11979` ve `2014` ile çalıştırılır.

Çıktılar `data/raw/yerel2019/` ve `data/raw/yerel2014/` altında: `ilce.csv`, `ilce_tam.csv`, `bolge.csv`, `kapsam_parti.csv`, `resmi_ulusal.csv`.

- Biçim `yerel2024/` ile aynı.
- `meclis`, büyükşehirde belediye meclisi, öteki illerde il genel meclisi oyudur. İGM seçimi olmayan Gökçeada ve Bozcaada'da yedek olarak belediye meclisi kullanıldı.
- Parti kimlikleri:
  - 2019: akp, chp, mhp, iyi, hdp, saadet, bbp, vatan, dp, dsp, tkp, btp, bagimsiz, diger.
  - 2014: akp, chp, mhp, bdp, hdp, saadet, bbp, dp, dsp, tkp, btp, hudapar, bagimsiz, diger.

İstanbul'un 23 Haziran 2019 yenilemesi (secim_ID 16643) yalnız büyükşehir başkanlığı için yapıldı ve indirilmedi. Meclis oyları 31 Mart sayımından.

Resmî Gazete ekleri taranmış görüntü olduğundan Türkiye geneli sayılar görüntüden elle okundu ve macOS Vision OCR çıktısıyla karşılaştırıldı. Her türde parti oylarının toplamı, belgedeki geçerli oya eşit çıktı.

### 1.2 Kontroller

**2019, doğrulanmış (`ysk_kontrol.py`, 0 hata):**

- **İlçe toplamları API toplamlarıyla birebir.** Dört türde de ilçe toplamı, API'nin il toplamına (81, 81, 51 ve 30 il) ve Türkiye toplamına eşit: geçerli oy, oy kullanan ve açılan sandıktaki kayıtlı seçmen.
- **Σ parti oyu = geçerli oy:** 5.836 ilçe × tür satırının hepsinde tutuyor.
- **İlçe kümesi:** 973 ilçe. Küme, 2024 YSK ilçe kümesiyle (2023 tanımı) aynı; takma adlar Eyüp → Eyüpsultan, Kazan → Kahramankazan. 87 bölgenin tamamı kapsanıyor, eşlenemeyen ilçe yok.
- **Kesin sonuçla karşılaştırma:**
  - Belediye meclisi (geçerli oy 42.998.754) ve il genel meclisi (10.505.314): geçerli oy, oy kullanan ve 14 kalemin (13 parti ve bağımsız) hepsi **sıfır farkla** aynı.
  - Belediye başkanlığında API kesin sonuçtan 29.544 geçerli oy fazla. Kararın notuna göre seçimi iptal edilen birimler (Keskin, Yusufeli, Honaz ve başkaları) kesin sonuca dahil edilmemiş. Bu testte başkanlık oyu kullanılmıyor.
- **2018 genel seçim CSV'siyle eşleşme:** 2018 CSV'sinde il merkezleri "MERKEZ" diye geçiyor; eşlemede düzeltildi. Eşleşmeyen yalnız Derecik (2018 verisi yok) ve Samsun 19 Mayıs (2018 satırı bozuk) kaldı.

**2014:**

- API il ve Türkiye toplamları ile Σ parti = geçerli kontrolleri geçti. 2014'te 970 ilçe var.
  - Sultanhanı, Kemalpaşa (Artvin) ve Derecik sonradan kuruldu.
  - Kontrol betiğinde bu yüzden iki madde "KALDI" görünüyor (973 ilçe ve ilçe kümesi). Bu beklenen bir durum: üç ilçe de bölünmemiş illerde.
- Kesin sonuçla farklar:
  - API geçerli oyu, belediye meclisinde kesin sonuçtan 47.653, il genel meclisinde 66.880 fazla.
  - Kararın notuna göre "yenileme seçimi yapılmasına karar verilen yerlere ilişkin bilgiler sonuçlara dahil edilmemiştir".
  - HDP, DP, DSP, BTP gibi kalemler birebir tutuyor. AKP (+21.245) ve BDP (+19.921) gibi kalemlerdeki farklar bu birimlerden.
  - İptal listesini ayrıştırmadığım için kalem kalem uzlaştırma **doğrulanmadı**. Fark il genel meclisinde %0,65, belediye meclisinde %0,11.

### 1.3 Önceki çalışmanın verisi: doğrulandı

`scripts-model/veri/turkeyelections/yerel_secim_2019_il.csv`, YSK API'deki 2019 **belediye başkanlığı** (tür 2) il toplamlarıyla birebir aynı: 81 il × AKP, CHP, MHP, İYİ, HDP = 405/405 hücre. Ulusal payları (AKP 42,56, CHP 29,82, MHP 7,44, İYİ 7,76, HDP 4,52) da Resmî Gazete'deki başkanlık listesiyle aynı. Meclis listesi farklı: CHP 29,36, İYİ 7,31, HDP 5,60.

`yerel_secim_2014_il.csv` de 2014 belediye başkanlığıdır (405/405).

Yani önceki §4 testleri il düzeyi başkanlık oyuyla yapılmıştı.

### 1.4 2019 ve 2024 meclis listesi kapsaması: ittifak etkisi

Meclis listesi veren ilçe sayısı. İlk sayı büyükşehir ilçesi (519 ilçe), ikincisi öteki iller (454 ilçe):

| Parti | 2014 | 2019 | 2024 |
|---|---|---|---|
| AKP | 519 / 451 | 431 / 452 | 416 / 452 |
| MHP | 509 / 430 | **88** / 427 | **105** / 432 |
| CHP | 510 / 423 | 365 / 412 | 477 / 432 |
| İYİ | – | 240 / 371 | 465 / 382 |
| HDP / DEM | 278 / 183 (HDP) + 82 / 92 (BDP) | 246 / 148 | 242 / 150 |

Görevde "meclis listeleri büyük ölçüde ayrıydı, sıfırlara bakın" deniyordu. Bakıldı ve 2019'da öyle değil:

- MHP büyükşehirlerde ilçelerin yalnız %17'sinde meclis listesi verdi. AKP 88 büyükşehir ilçesinde liste vermedi.
- 2019'da Millet İttifakı (CHP–İYİ) da meclis listelerini koordine etti.
- 2024, AKP, MHP ve DEM için 2019'a çok benziyor. CHP ve İYİ için ise 2014'e benziyor (neredeyse tam kapsama).

Bu yüzden 2019 testi AKP, MHP ve DEM için 2024 uygulamasının iyi bir analoğu. CHP ve İYİ için 2014 testi daha yakın.

## 2. Geri test tasarımı

Betik: `docs/arastirma/scripts-model/yerel_geri_test.py`. Kullanım:

```
python3 -I docs/arastirma/scripts-model/yerel_geri_test.py data/raw/yerel2019 data/raw/yerel2014
```

Tam çıktı `scripts-model/cikti/yerel_geri_test_cikti.md` ve `yerel_geri_test.json` dosyalarında. Betik `geri_test.py` ve `motor.py`'yi içe aktarıyor:

- **Aynı bağlam:** 2018 ilçe sonucu 87 bölgeye toplanıyor, 2023 YSK bölge sonucu, 2023 yurt içi ulusal paylar girdi.
- **Aynı eşleme:** AKP ← AKP18 + HÜDA PAR18, CHP ← CHP18 + SP18, YSP ← HDP18. YRP, Zafer, TİP, BBP ve Memleket "yeni" (½ düz + ½ önsel donör).
- **Aynı yöntem:** yapısal adım + akış + liste koordinasyonu.
- **Aynı ölçüler:** parti başına bölge MAE (geri_test maskesiyle), 11 partinin ortalaması, ve 2023 kurallarıyla D'Hondt yanlış sandalye sayısı.
- **Ek ölçü:** "ağırlıklı ort. MAE". Parti başına 2023 geçerli oy ağırlıklı MAE hesaplanıp 11 parti üzerinden ortalanıyor.
- **Taban, önceki raporla aynı:** Ort. MAE 1,50, yanlış sandalye 37.

Yalnız **taban** değişiyor. 2019 meclis payları (y) 2018 kolonlarına eşleniyor (akp, mhp, chp, iyi, sp ← saadet, hdp, vp ← vatan) ve şu varyantlar deneniyor:

- **V1, şekil eğimi:** `logit q'ᵢₖ = logit q18ᵢₖ + β·[(logit yᵢₖ − logit q18ᵢₖ) − mₖ]`.
  - mₖ, farkın 2023 oy ağırlıklı ulusal ortalaması. Böylece yalnız şekil değişiyor, düzey ulusal kalibrasyona kalıyor.
  - Eğim yalnız y > 0 ve q > 0 olan bölgelere uygulanıyor. Satır yeniden normalleştiriliyor, sonra bugünkü yöntem çalışıyor.
  - β ızgarası: 0, 0,1, 0,2, 0,3, 0,5, 0,75, 1.
- **V2:** V1'in yalnız tek partiye uygulanması.
- **V3, oran karışımı:** `q' = (1−λ)·q18 + λ·ρₖ·y*`. ρₖ = Σw·q18 / Σw·y*, yani düzey farkı siliniyor.
- **İki kip:**
  - **basit:** bölge düzeyi y (y* = y).
  - **eşleşik:** farklar ve oranlar yalnız partinin 2019'da meclis listesi verdiği ilçelerden hesaplanıyor. 2018 payı da aynı ilçe kümesinden alınıyor. Bu kip stratejik aday çıkarmamayı ayıklıyor.
  - Eşleşik kipte listeli ilçeler bölgenin 2018 oyunun en az %50'sini kapsamıyorsa eğim uygulanmıyor. Eşiğin 0, 0,3 ve 0,8 değerlerinde sonuç niteliksel olarak değişmedi.
- **"Tür merkezli":** mₖ büyükşehir ve öteki iller için ayrı hesaplanıyor (il genel meclisi ile belediye meclisi farkı için).
- **Yeni parti profili:** BBP 2018'de genel seçime girmedi, 2019'da meclis listesi verdi. Profili olarak 2019 meclis coğrafyası deneniyor.

**Test B, ikinci örnek (81 il):** 2011 genel + 2014 meclis → 2015 Haziran genel.

- Önceki E4b testiyle aynı il tabloları ve aynı beş grup kullanılıyor: AKP, CHP, MHP, HDP (2011'de bağımsızlar, 2014'te BDP + HDP) ve diğer.
- 2014 meclis oyu ilçeden ile toplanıyor.
- İl düzeyinde ve 85 seçim bölgesine bölünmeden yapıldığı için sandalye ölçüsü yok.

**Örneklem içi ve dışı.** β ve λ 2019 testinde seçiliyor; Test A'nın sayıları bu yüzden **örneklem içi** ve iyimser. Örneklem dışı kanıt §4'teki çapraz değerlendirme: bir testte seçilen β öbür testte değerlendiriliyor.

## 3. Sonuçlar: Test A (2018 + 2019 meclis → 2023, 87 bölge)

### 3.1 Tanı: bugünkü yöntemin artığı yerel sapmayla ilişkili mi?

Artık = 2023 gerçek − bugünkü yöntem. Sapma = 2019 meclis − 2018 genel. Logit sapma, ulusal ortalamadan farkı. Logit eğimi, örneklem içi en iyi β'nın kabaca karşılığı.

| Parti | Bölge | r (puan) | r (logit, basit) | Eğim (logit, basit) | r (logit, eşleşik) | Eğim (logit, eşleşik) |
|---|---|---|---|---|---|---|
| AKP | 87 | 0,22 | 0,19 | 0,11 | 0,24 | 0,15 |
| MHP | 80 / 49 | 0,35 | 0,32 | 0,12 | 0,25 | 0,31 |
| CHP | 71 | 0,00 | −0,19 | −0,11 | −0,17 | −0,09 |
| İYİ | 68 / 47 | 0,02 | −0,11 | −0,05 | −0,01 | 0,00 |
| HDP → YSP | 66 / 52 | −0,34 | **0,80** | 0,46 | **0,76** | 0,53 |
| SP → CHP | 71 | −0,19 | −0,33 | −0,12 | −0,33 | −0,12 |

Önceki çalışmada başkanlık oyuyla, il düzeyinde, puan ölçeğinde r şöyleydi: Cumhur −0,05, CHP −0,09, İYİ 0,02, HDP −0,51.

Meclis oyuyla AKP ve MHP'de zayıf pozitif bir ilişki çıkıyor. CHP, İYİ ve SP'de ilişki ya sıfır ya negatif, yani yerel sapma tersine işaret ediyor. HDP'de logit ölçeğinde güçlü bir ilişki var (puan ölçeğinde negatif; doğu–batı ölçek farkı).

### 3.2 V1: ortak β (AKP, MHP, CHP, İYİ, SP, HDP)

| Varyant | AKP | MHP | CHP | İYİ | YSP | Ort. MAE (11) | Ağırlıklı ort. | Yanlış sandalye |
|---|---|---|---|---|---|---|---|---|
| Taban | 2,79 | 2,79 | 2,10 | 1,77 | 1,83 | 1,50 | 1,11 | 37 |
| basit β=0,1 | 2,73 | 2,56 | 2,26 | 1,85 | 1,74 | 1,50 | 1,11 | 39 |
| basit β=0,3 | 3,01 | 2,92 | 2,78 | 2,30 | 1,70 | 1,65 | 1,32 | 42 |
| basit β=1 | 6,74 | 6,68 | 4,66 | 4,60 | 2,13 | 2,81 | 2,45 | 90 |
| eşleşik β=0,2 | 2,72 | 2,67 | 2,27 | 1,84 | 1,59 | 1,49 | 1,09 | 38 |
| eşleşik β=0,5 | 2,92 | 2,61 | 2,74 | 2,25 | 1,55 | 1,58 | 1,18 | 38 |
| eşleşik, tür merkezli β=0,2 | 2,66 | 2,71 | 2,25 | 1,83 | 1,69 | 1,49 | 1,09 | 37 |
| V3 basit λ=0,2 (6 parti) | 2,67 | 2,49 | 2,29 | 1,97 | 1,29 | 1,46 | 1,11 | 35 |
| V3 eşleşik λ=0,2 (6 parti) | 2,66 | 2,70 | 2,12 | 1,80 | 1,35 | 1,44 | 1,07 | 39 |

Ortak eğim en iyi durumda ortalama hatayı 0,01–0,06 puan düşürüyor. O küçük kazancın da çoğu YSP'den geliyor; CHP ve İYİ her durumda kötüleşiyor. Tek tek parti sonuçları aşağıda.

### 3.3 V2 / V3: tek partiye uygulama (hedef 2023 partisinin MAE'si)

| 2018 kolonu → 2023 | Taban | V1 basit en iyi (β) | V1 eşleşik en iyi (β) | V3 basit en iyi (λ) | V3 eşleşik en iyi (λ) | Yön |
|---|---|---|---|---|---|---|
| AKP → AKP | 2,79 | 2,73 (0,2) | 2,64 (0,3) | 2,71 (0,2) | 2,63 (0,3) | küçük kazanç |
| MHP → MHP | 2,79 | 2,58 (0,1–0,2) | 2,79 (0,1; daha büyük β zarar) | 2,49 (0,2) | 2,78 (0,1) | yalnız basit kipte |
| CHP → CHP | 2,10 | zarar (β=0,1: 2,14) | zarar (2,16) | zarar (2,13) | zarar (2,14) | zarar |
| İYİ → İYİ | 1,77 | zarar (1,86) | zarar (1,80) | zarar (1,84) | zarar (1,79) | zarar |
| SP → CHP | 2,10 | zarar (2,11) | zarar | zarar | zarar | zarar |
| HDP → YSP | 1,83 | 1,58 (0,3) | 1,49 (0,5) | **0,90 (0,5)** | **0,85 (0,5)** | büyük kazanç |

**Bölge bootstrap.** 87 bölge yeniden örneklendi, 2000 tekrar. Δ = varyant MAE − taban MAE; β ve λ aynı veride seçildi.

| Varyant | Taban → varyant MAE | Δ %90 aralığı | P(Δ<0) | Ort. MAE (11) | Yanlış sandalye |
|---|---|---|---|---|---|
| AKP V1 eşleşik β=0,3 | 2,79 → 2,64 | [−0,35; +0,05] | 0,88 | 1,49 | 37 |
| MHP V1 basit β=0,1 | 2,79 → 2,58 | [−0,39; −0,04] | 0,97 | 1,50 | 36 |
| MHP V1 eşleşik β=0,1 | 2,79 → 2,79 | [−0,05; +0,04] | 0,56 | 1,50 | 39 |
| CHP V1 basit β=0,2 | 2,10 → 2,22 | [−0,02; +0,25] | 0,08 | 1,52 | 36 |
| İYİ V1 basit β=0,2 | 1,77 → 2,01 | [+0,07; +0,43] | 0,01 | 1,53 | 41 |
| HDP V1 eşleşik β=0,5 | 1,83 → 1,49 | [−0,50; −0,19] | 1,00 | 1,48 | 39 |
| HDP V3 basit λ=0,5 | 1,83 → 0,90 | [−1,36; −0,54] | 1,00 | 1,39 | 35 |
| HDP V3 eşleşik λ=0,5 | 1,83 → 0,85 | [−1,43; −0,56] | 1,00 | 1,38 | 33 |

**MHP'nin kazancı kapsama yapaylığı.** MHP büyükşehir ilçelerinin %83'ünde meclis listesi vermedi. Basit kipte bu ilçelerin oyu MHP'siz sayılıyor ve bölge payı düşük görünüyor; kazanç bu ölçümden geliyor. Yalnız listeli ilçelere bakan eşleşik kipte kazanç kayboluyor.

**YSP kazancı nereden geliyor?** İki bölge grubunda YSP hatası (scripts çıktısı A9). Eşleşik oran = 2019 meclis / 2018 genel, listeli ilçelerde.

| Grup | Bölge | Ort. eşleşik oran | Taban MAE / ort. hata | V3 eşleşik λ=0,5 | V1 eşleşik β=0,5 |
|---|---|---|---|---|---|
| HDP 2018 ≥ %25 | 15 | 0,81 | 6,40 / **−6,40** | 1,08 / 0,04 | 5,19 / −4,41 |
| HDP 2018 < %25 | 72 | 0,27 | 0,88 / +0,62 | 0,80 / +0,25 | 0,73 / +0,45 |

HDP 2018'den 2023'e %11,6'dan %8,8'e geriledi. Bugünkü akış bu kaybı her bölgede orantılı dağıtıyor ve kalelerde YSP'yi 6,4 puan eksik tahmin ediyor. Gerçekte kayıp batıdaydı.

2019 meclis oyu bu ayrımı önceden gösteriyordu. Listeli ilçelerde HDP batıda 2018 oyunun yalnız %27'sini aldı, doğuda %81'ini.

Bu batı zayıflığının iki olası kaynağı var:
- 2018'de barajı geçsin diye HDP'ye "emanet" oy veren CHP'li seçmenin geri dönmesi.
- 2019'daki stratejik aday çıkarmama.

İki kaynak da 2023'teki batı kaybıyla aynı yönde. Hangisinin ne kadar katkı yaptığı bu veriden **ayrılamıyor**.

**Başkan adayı çıkarmamanın meclis oyuna etkisi (A8).** Partinin ilçedeki hiçbir belediyede başkan adayı olmadığında meclis oyu da belirgin düşüyor: logit(2019 meclis) − logit(2018 genel) farkı, adaylı ilçelere göre şöyle.

| Parti | Fark | Adaysız ilçe sayısı |
|---|---|---|
| AKP | −0,69 | 4 |
| MHP | −0,79 | 27 |
| CHP | −0,78 | 114 |
| İYİ | −1,04 | 164 |
| HDP | −0,78 | 212 |

Yani meclis oyu da ortak adaylık stratejisinden etkileniyor. Liste olsa bile parti gücünü saf ölçmüyor.

### 3.4 Önceki genel seçimde listesi olmayan parti: BBP

| BBP 2023 profili | MAE | RMSE | r | Ort. MAE (11) | Yanlış sandalye |
|---|---|---|---|---|---|
| ½ düz + ½ MHP18 (bugünkü) | 0,57 | 1,17 | 0,24 | 1,50 | 37 |
| düz | 0,60 | 1,21 | −0,27 | 1,51 | 37 |
| **½ düz + ½ BBP19 meclis** | **0,43** | 0,80 | **0,77** | 1,48 | 38 |
| yalnız BBP19 meclis | 0,57 | 0,93 | 0,77 | 1,50 | 39 |
| ¼ düz + ¼ MHP18 + ½ BBP19 | 0,43 | 0,79 | 0,76 | 1,48 | 38 |
| YRP: ½ düz + ½ SP19 meclis (karşılaştırma) | 1,28 (bugünkü 1,19) | 1,90 | 0,31 | 1,51 | 39 |

BBP'nin kendi 2019 meclis coğrafyası, 2023 coğrafyasını güçlü biçimde öngörüyor (r = 0,77). Başka bir partinin coğrafyası ise işe yaramıyor: YRP için SP19 kötüleştiriyor.

Yanlış sandalye sayısı bütün varyantlarda 33 ile 42 arasında oynuyor. Tek seçimde bu kadar fark gürültü düzeyinde, sandalye ölçüsü varyantları ayırt etmiyor.

## 4. Sonuçlar: Test B (2011 + 2014 meclis → 2015 Haziran, 81 il) ve örneklem dışı

Taban önceki E4b ile aynı: AKP 4,02, CHP 2,58, MHP 3,11, HDP 6,16, Ort. 3,44.

| Parti | V1 en iyi β (MAE) | V1 β=0,1 | V3 en iyi λ (MAE, P(Δ<0)) | V3 λ=0,3 | Tanı r (logit) |
|---|---|---|---|---|---|
| AKP | 0 (zarar: 0,1 → 4,04) | +0,02 | 0 (zarar; λ=0,5: 4,08) | +0,02 | −0,13 |
| CHP | 0,3–0,5 (2,49; ağırlıklı MAE +0,24) | −0,04 | 0,3–0,5 (2,49; P=0,83) | −0,09 | 0,64 |
| MHP | 0,75 (2,39) | −0,15 | 1,0 (2,43; P=1,00) | −0,38 | 0,55 |
| HDP | 0 (zarar: 0,1 → 6,19) | +0,02 | 1,0 (5,88; P=0,94) | −0,09 | −0,08 |

Ortak parametreyle en iyi durum V3 λ=0,5 (4 parti): Ort. MAE 3,44'ten 3,27'ye iniyor.

2014'te listeler neredeyse tam kapsamlıydı; MHP 939 ilçede liste verdi. Bu testte MHP güçlü biçimde, CHP zayıf biçimde kazanıyor. AKP'de zarar var. HDP'de V3 küçük bir kazanç veriyor, V1 ise zarar.

**Örneklem dışı: β bir testte seçilir, öbüründe değerlendirilir.** Hedef MAE değişimi:

| Yön | AKP | CHP | MHP | HDP → YSP | Ort. MAE (11) / yanlış sandalye |
|---|---|---|---|---|---|
| A (basit) → B, β = 0,2 / 0 / 0,1 / 0,3 | +0,17 | 0 | −0,19 | +0,10 | – |
| A (eşleşik) → B, β = 0,3 / 0 / 0,1 / 0,5 | +0,26 | 0 | −0,21 | +0,19 | – |
| B → A (basit), β = 0 / 0,3 / 0,75 / 0, birlikte | +1,36 | +0,90 | +2,27 | +0,18 | 1,50 → 1,96 / 37 → 51 |
| B → A (eşleşik), aynı β | +0,31 | +0,31 | +0,27 | −0,06 | 1,50 → 1,58 / 37 → 39 |
| V3 HDP λ=0,5, A'da seçildi → B | – | – | – | −0,15 (P=0,95) | – |
| V3 HDP λ=1, B'de seçildi → A | – | – | – | +0,87 basit / +0,40 eşleşik | – |

B → A satırlarında β'lar birlikte uygulandı. Bu yüzden β'sı 0 olan AKP'nin de MAE'si değişiyor.

İki testte de **tutarlı biçimde** kazanan tek uygulama, HDP için orta düzey λ'lı (0,3–0,5) V3. MHP için küçük β (0,1) A testinin basit kipinde ve B'de kazanç veriyor. Ama A'nın eşleşik kipinde kazanç yok ve B'den taşınan büyük β A'yı bozuyor. AKP'nin A'daki kazancı B'de zarara dönüyor. CHP ve İYİ için kazanç yok.

## 5. Değerlendirme ve öneri

### 5.1 Doğrulanmış

- Kullanılan 2019 ve 2014 verisi meclis oyudur. 2019 Türkiye toplamları YSK kesin sonucuyla birebir. İlçe toplamları API'nin il ve Türkiye toplamlarına eşit. 973 ilçenin tamamı 87 bölgeye eşlendi.
- Önceki çalışmanın 2019 ve 2014 "yerel" dosyaları il düzeyi belediye başkanlığı oyudur.
- 2018 → 2023 testinde, aynı yöntem ve aynı ölçülerle:
  - Ortak bir meclis eğimi ortalama hatayı anlamlı biçimde düşürmüyor (en iyi 1,50 → 1,44–1,49).
  - CHP ve İYİ'de hatayı artırıyor.
  - HDP → YSP'de oran karışımı hatayı yarıya indiriyor (1,83 → 0,85–0,90; bootstrap %90 aralığı tamamen negatif).
  - BBP'de kendi meclis coğrafyası profil olarak hatayı %25 düşürüyor.
- 2019 ve 2024 meclis listesi kapsaması AKP, MHP ve DEM için çok benzer (§1.4).

### 5.2 Doğrulanmamış ve sınırlar

- **Az örnek.** Elde iki örnek var ve ikincisi il düzeyinde. β ve λ seçimi her test içinde örneklem içi. Tek seçimlik bir testte sandalye hatası gürültülü.
- **YSP kazancının nedeni ayrılamıyor.** 2018'e özgü "emanet oy" etkisi mi, stratejik aday çıkarmama mı, yoksa meclis oyunun gerçek bir coğrafi bilgisi mi?
  - Test B'de (2011 → 2015) batıdaki HDP hareketi ters yöndeydi; o dönem batıda CHP'li seçmen HDP'ye oy verdi. Buna rağmen V3 orada da küçük bir kazanç verdi. Bu, sinyalin yalnız 2018'e özgü olmadığına zayıf bir işaret.
  - 2023 → 2028 için de aynı yönde (batıda kayıp, doğuda direnç) çalışacağı **garanti değil**.
- **Yapısal alternatif test edilmedi.** Kazancın büyük kısmı "kaybeden partinin kalelerinde orantılı kayıp" varsayımının düzeltilmesinden geliyor. Aynı kazanç, yerel veri kullanmadan akış adımında kaybeden partiye θ benzeri bir eğim konarak da alınabilir; bu denenmedi.
- **2014 kesin sonuç uzlaştırması kalem kalem yapılmadı.** Farklar küçük ve yenilenen seçimler kadar.
- **2024'te yeni durumlar var.** YRP ve Zafer'in yükselişi ve CHP'nin konsolidasyonu bu testlerde yok. CHP için 2014 testi zayıf bir kazanç gösterdi, ama ağırlıklı MAE kötüleşti.

### 5.3 Somut öneri: 2024 meclis oyuyla 2023 tabanının güncellenmesi

| Parti | Öneri | Gerekçe |
|---|---|---|
| **DEM** (2023 YSP tabanı) | **V3 oran karışımı, eşleşik kip** (oran yalnız DEM'in 2024'te meclis listesi verdiği ilçelerden, kapsama ≥ %50). **λ = 0,3** varsayılan, MC'de λ ~ U(0; 0,5) | A'da en iyi λ = 0,5, ama ±0,25 içinde kazanç çok değişiyor (λ=0,75 kazancı büyük ölçüde siliyor). B'de λ=0,3 küçük kazanç. Merkez olarak 0,5 yerine temkinli 0,3; nedeni ayrılamıyor |
| **2023'te kendi listesi olmayan, 2024'te meclis listesi veren partiler** (Saadet, DEVA, Gelecek; 2028'de ayrı girerlerse) | Profil: **½ düz + ½ 2024 meclis coğrafyası** (eşleşik değil, bölge payı) | BBP testi: MAE 0,57 → 0,43, r 0,24 → 0,77. Tek vaka. Gelecek yalnız 135 ilçede listeli: profili zayıf, düz ağırlığı artırılabilir |
| AKP | Eğim yok (β = 0) | A'da küçük kazanç (P=0,88), B'de zarar, örneklem dışı aktarımda zarar |
| MHP | Eğim yok. İstenirse MC'de β ∈ [0; 0,1] | Büyükşehirlerde 2024'te de listesiz (105/519). A'daki kazanç kapsama yapaylığı. Yalnız tam kapsamlı 2014'te gerçek kazanç |
| CHP, İYİ | Eğim yok | A'da her varyant zarar. B'de CHP'de MAE kazancı küçük, ağırlıklı MAE'de zarar |
| YRP, Zafer, TİP, BBP | Bu test kapsamında değil. 2023'te kendi listeleri var. TİP ve Zafer'in gizli oyu için mevcut 2024 kullanımı sürer | YRP 2019'da yoktu, test edilemedi. BBP için yalnız "listesi yokken profil" kanıtı var |

**Uygulama notu.** V3, motorun yapısal adımından önce taban paylarına uygulanır:

`q'ᵢ = (1−λ)·q23ᵢ + λ·ρ·q23ᵢ·rᵢ`, burada `rᵢ = (DEM24 / geçerli24)_S / (YSP23 / geçerli23)_S`.

- S, bölgede DEM'in 2024 listesi olan ilçeler. ρ, ulusal düzeyi koruyan ölçek. Sonra satır normalleştirilir.
- 2023 ilçe sonucu `data/raw/secim_sonuclari_2023_2018.csv` dosyasında var. 2024 ilçe sonucu `data/raw/yerel2024/ilce.csv` dosyasında.
- Bu raporda **uygulama koduna dokunulmadı**.

## 6. Dosyalar

- Veri betikleri: `docs/arastirma/scripts-yerel2019/ysk_indir.py`, `ysk_ayristir.py`, `ysk_kontrol.py`.
- Veri: `data/raw/yerel2019/`, `data/raw/yerel2014/` (ham indirmeler `ham/ysk/` ve `ham/resmi_gazete/` altında).
- Geri test: `docs/arastirma/scripts-model/yerel_geri_test.py`. Çıktı: `docs/arastirma/scripts-model/cikti/yerel_geri_test_cikti.md` ve `yerel_geri_test.json`.
- Kaynak kaydı: `data/raw/KAYNAKLAR.md`, son bölüm.
