# Bölge tahmin yöntemi: demografik + tarihsel karma model, geri test ve yerel seçimlerin bilgi değeri

*Araştırma raporu, 5 Aralık 2026. Uygulama kodu (src/) değiştirilmedi. Betikler `docs/arastirma/scripts-model/`, tam çıktı `scripts-model/cikti/geri_test_cikti.md`.*

---

## 0. Özet

1. **Bugünkü yöntemin hatası ölçüldü.** Test: 2018 bölge sonuçları ve gerçek 2023 ulusal payları verilip 2023'ün 87 bölgesi tahmin ediliyor. Sonuç:
   - 11 partinin ortalama bölge hatası (MAE) **1,50 puan**. 600 sandalyeden **37'si** yanlış partiye gidiyor.
   - Köklü büyük partilerde hata ulusal payın %8'i kadar (AKP, CHP).
   - 2018'de olmayan partilerde hata ulusal payın **%23–90'ı** kadar: TİP 0,90, BBP 0,57, YRP 0,42, Zafer 0,37, Memleket 0,23.
   - Yani profili 2018'den gelmeyen partide göreli hata 3–10 kat büyük.
2. **YENİ/CHP bölünmesinin en yakın örneği 2018'deki İYİ–MHP ayrılığı.** Test: 2015 Kasım il sonuçlarından 2018'i tahmin etmek (81 il).
   - İYİ'nin hatası düz dağıtımda 3,69 puan. MHP profilinden bölünme kuralıyla (uygulamadaki YEP/CHP kuralı) 2,40–2,45 puan.
   - **Asıl ders kalan partide: bölünme sonrası MHP en kötü tahmin edilen parti oldu.** Hatası 3,56–4,06 puan, yani ulusal payının %32–37'si.
   - Kalan CHP için de benzer büyüklükte (%30 ve üstü) göreli hata beklenmeli. MC'deki coğrafi gürültü bu partide "küçük/yeni" sınıfında olmalı. Bugün CHP %6,4 ile "orta" sınıfta.
3. **Kopan küçük parti, ana partinin profilinden daha düz dağılıyor.** Üç örnekte de en iyi bölünme eğimi negatif çıktı:
   - Memleket (CHP'den): η* ≈ −0,3
   - Zafer (İYİ'den): η* ≈ −1
   - İYİ (MHP'den): η* ≈ −0,45

   Kazanç küçük (0,03–0,1 puan) ama yön tutarlı. Kalan CHP'ye bu örneklerdeki "kopan parça" gibi davranırsak varsayılan eğim η_CHP ≈ −0,4 olur. Bugün η = 0, MC'de N(0; 0,3).

   2026 senaryosunda İzmir I'de kalan CHP'nin payı η = 0'da %9,6, −0,6'da %8,0, −1'de %7,0. Her durumda ulusal ortalamanın (%6,4) üstünde kalıyor. Bu eğim tek başına kullanıcının itirazını çözmüyor; demografik bileşen gerekiyor (madde 6).
4. **Yerel seçimin bilgi değeri sıfır ya da negatif.**
   - 2018 genel + 2019 yerel → 2023 genel testinde 2019 yerelin her kullanımı hatayı artırdı:
     - Ham parti oyları (α = 0,25): 1,50 → 1,59 puan; sandalye 37 → 41.
     - Blok dengesi (α = 0,25): 1,54 puan, 39 sandalye. Daha yüksek α'da daha da kötü.
   - Bugünkü yöntemin 2023 il artıkları ile 2019 yerel sapması arasında ilişki yok: Cumhur r = −0,05, CHP −0,09, İYİ 0,02. HDP'de r = −0,51, ama işaret ters; bu, HDP'nin 2019'da batıda aday göstermemesinin izi.
   - Bağımsız ikinci örnekte (2011 genel + 2014 yerel → 2015 Haziran) α = 0,25 ham düzeltme küçük bir kazanç verdi (3,44 → 3,34). Kazancın hepsi MHP'den geliyor; blok düzeltmesi etkisiz.
   - **Öneri: 2024 yereli tabana katılmamalı.** En fazla "YEP profil eğimi" için isteğe bağlı bir senaryo girdisi olabilir (§4.4).
5. **Demografik bileşen: ön sonuç.** Asıl profil henüz hazır değil. Yalnız SEGE gelişmişlik değişkenleriyle kurulan geçici profil ve "tavan" katsayılarla (2023'ten çapraz doğrulama) denendi:
   - **Tek bir genel karışım ağırlığı zararlı.** λ = 0,25'te ortalama MAE 1,50 → 1,72, sandalye hatası 37 → 46. YSP'nin hatası 1,8 → 3,6 puan. Kimlik değişkeni yokken demografi, köklü partilerin tarihsel profilini (r = 0,90–1,00) yenemiyor.
   - **Yalnız yeni partilere λ = 0,5 uygulanınca toplam hata düştü** (1,50 → 1,45; sandalye 36). Zafer 0,85 → 0,38, TİP 1,55 → 1,19; YRP ise kötüleşti (1,19 → 1,37).
   - Sonuç: karışım ağırlığı parti başına olmalı. Kendi tarihi olan partide ≈ 0, yeni ya da bölünen partide 0,3–0,5.
6. **Önerilen tasarım (§5): bölgeye özgü geçiş matrisi.** Demografik bileşeni bir partinin mutlak payına değil, **bölünme oranına (ve yeni partinin donör profiline)** uygulamak. Formül:

   `φ_i = expit(logit φ̄ + η·log(q_i,CHP/B_CHP) + Σ_v γ_v z_iv)`

   - γ katsayıları anket kırılımlarından gelir: "2023 CHP seçmeni içinde YEP/CHP tercihi × yaş/eğitim/kimlik". Ulusal φ korunacak şekilde yeniden ölçeklenir.
   - Bu yapı Lauderdale/YouGov MRP'deki "geçmiş oy × demografi" etkileşiminin hafif bir karşılığı.
   - Ekolojik yanılgıyı sınırlar: grup davranışı bireysel anket verisinden, bölge toplamı 2023 sonucundan gelir.
   - Mevcut koda küçük bir değişiklikle oturur: `yapisal`'daki eğimli bölünme döngüsü genelleşir.
   - MC'de γ her turda örneklenir.

---

## 1. Literatür ve uygulama taraması

Kaynakları bir araştırma alt ajanı açıp okudu. "Doğrulandı" diye işaretlenmeyenler yalnız özet ya da arama parçacığından geliyor.

| Yöntem / kim | Nasıl çalışıyor | Doğruluk | Bizim için değerlendirme |
|---|---|---|---|
| **Electoral Calculus "regression-based" / MRP** | Anket yanıtı yaş, cinsiyet, eğitim, konum, **geçmiş oy** ve "bölgenin siyasi eğilimi" üzerine regresyonla açıklanıyor, sonra her bölgenin nüfusuna uygulanıyor. Geçmiş oy hem bireyde hem bölgede yordayıcı. Ağırlık ayrıntısı yayımlanmamış. [Hizmet sayfası](https://www.electoralcalculus.co.uk/services_polling.html) (doğrulandı) | 2017: gerçek Muh. 318 / İşç. 262; klasik yöntem 371/208, regresyon 321/250 ([blog](https://www.electoralcalculus.co.uk/blogs/pseph_logreg.html), doğrulandı). 2024'te 93 bölgede yanlış kazanan ([karşılaştırma](https://rosenbaum.org.uk/tag/2024/)) | Demografi tarihsel bileşenin **yerine** değil, **yanına** konuyor; geçmiş oy hep modelde. Strong Transition Model sayfası artık 404 veriyor. |
| **YouGov MRP** (Lauderdale, Bailey, Blumenau & Rivers 2020, [IJF](https://discovery.ucl.ac.uk/10074013/1/ijf_final_submission.pdf)) | Çok düzeyli multinomial oy modeli, ayrı katılım modeli ve post-stratifikasyon çerçevesi (nüfus sayımı ortak dağılımları + atanmış geçmiş oy). **Bireyin 2015 oyu, bölgenin 2015 payıyla etkileşimde.** Aday göstermeyen parti 0 alıyor. | 2017'de sandalyelerin %92,9'u doğru; parti RMSE'leri Muh. 4,4, İşç. 4,7 ([YouGov 2024 değerlendirmesi](https://yougov.com/en-gb/articles/49968-how-yougovs-seat-and-vote-projections-fared-at-the-2024-uk-general-election)). 2024'te %92 doğru, İşçi oyunu 4 puan fazla tahmin etti. | Demografiyi geçmiş sonuçla birleştirmenin standart yolu bu etkileşim. Bizim önerimiz (§5) bunun hafif sürümü: geçiş oranı ~ demografi. |
| **2024 Britanya MRP'leri: düzleşme sorunu** | Survation (Hanretty, [BPC ölüm sonrası raporu](https://britishpollingcouncil.org/wordpress/wp-content/uploads/2025/04/ge24-survation-mrp-postmortem.pdf)): parti zayıf olduğu yerde fazla, güçlü olduğu yerde az tahmin edildi (attenuation). Focaldata dağılımı "regradienting" ile düzeltti ([blog](https://www.focaldata.com/blog/review-into-our-performance-at-the-2024-uk-general-election)); YouGov "unwinding" adımı ekledi. | Survation %83,8, Focaldata %87,3 doğru sandalye | **Demografik modeller dağılımı düzleştirir.** E5'te aynısını gördük: YSP'nin hatası 1,8 → 11 puan. Karışım ağırlığı küçük tutulmalı; geri testte eğim (gradyan) ayrıca kontrol edilmeli. |
| **Hanretty, Lauderdale & Vivyan** 2016 ([Electoral Studies](https://chrishanretty.co.uk/pubs/10.1016_j.electstud.2015.11.019/index.html)), 2018 ([PSRM](https://researchonline.lse.ac.uk/id/eprint/90020)) | 2016: ulusal ve bölge anketlerini negatif pay üretmeyen bir salınım modeliyle birleştiriyor. 2018: bölge görüşü tahmininde **kazancın çoğu bölge düzeyi yordayıcılardan** geliyor; birey düzeyi post-stratifikasyon esas olarak temsili olmayan örneklemde işe yarıyor. | 2016: toplam sandalye hatası 110 (yazarların kabulü) | Bizde bölge düzeyi değişken az (87 bölge) ve en güçlüsü geçmiş oy. Demografi ikinci planda kalmalı. |
| **The Economist (ABD)** — Heidemanns, Gelman & Morris 2020 ([HDSR](https://sites.stat.columbia.edu/gelman/research/published/hdsr_forecasting.pdf), doğrulandı) | "Temel değişkenler" önseli, önceki sonuç + ekonomi ve siyaset değişkenleriyle **düzenlileştirilmiş (regularized) doğrusal model**. Eyaletler arası korelasyon geçmiş sonuçlar ve demografiden (eğitim vb.) kuruluyor; yazarlar sonucun bu seçimlere duyarlı olduğunu söylüyor. | — | Demografiyi **korelasyon yapısında** kullanmak MC için uygun: benzer bölgeler birlikte salınır (§5.5). |
| **538** (CANTOR, 2024 korelasyon modeli) | Anket olmayan bölgeyi demografik ve siyasi olarak benzer bölgelerden çıkarıyor (k-en yakın komşu benzeri). Sayfalar ABC'ye yönleniyor; **doğrulanamadı**. [Silver Bulletin 2024](https://www.natesilver.net/p/model-methodology-2024) "benzer eyaletler birlikte hareket eder" ilkesini sürdürüyor. | — | Aynı fikir: demografik benzerlik → hata korelasyonu. |
| **Almanya: Zweitstimme** — Stoetzer ve ark. 2019 ([Political Analysis](https://www.cambridge.org/core/product/CA929544F672A09A0E34C5529EBFA482/core-reader)); bölge modeli Erfort ve ark. 2025 ([PS](https://www.cambridge.org/core/product/9DD258D89C69F73D1AFC284B0CDBE54D/core-reader)) | Ulusal: anketler ALR (log-oran) dönüşümüyle, temel değişkenler Dirichlet regresyonuyla modelleniyor. Bölge: ulusal tahmin bölgelere **oransal salınımla** indiriliyor, sonra 4 değişkenli doğrusal regresyon (tahmini pay, önceki aday payı, önceki kazanan, **önceki seçimde aday var mıydı**). | Ulusal RMSE 1,88 (2017). Bölge kazananlarının ~%90'ı doğru (2009–2017), 2021'de ~%80 (beklenmedik AfD kazanımları). | Yeni partiyi yalnızca "önceden aday yoktu" kuklasıyla ele alıyorlar. Demografiyle yeni parti coğrafyası tahmini yapan yaygın bir Alman yöntemi bulunamadı. election.de ve wahlkreisprognose.de yöntem yayımlamıyor. |
| **Kompozisyonel modeller** | Katz & King 1999 (APSR): log-oran dağılımı, 3'ten fazla partide ağır. Tomz, Tucker & Wittenberg 2002: log-oranlar üzerinde SUR, EKK kadar kolay. Jackson 2002: az bölgede küçük örneklem özellikleri, SUR yeterli. Dirichlet regresyonu (Stoetzer; Hanretty 2021 ara seçimler). Yalnız özetler doğrulandı. | Hanretty 2021: 468 ara seçimde çapraz doğrulama MAE 4,0 | 87 bölge × 11 parti için parti başına **logit-pay ridge** (E5'te kullanıldı) ya da ALR + ridge yeterli. Ulusal tutarlılığı sonradan çarpımsal kalibrasyon sağlıyor. Tam Dirichlet/Katz–King gereksiz karmaşık. |
| **Ekolojik çıkarım** | Goodman regresyonu, Duncan–Davis sınırları, King 1997. Rosen, Jiang, King & Tanner 2001: R×C hiyerarşik model ([RePEc](https://ideas.repec.org/a/bla/stanee/v55y2001i2p134-156.html)). Greiner & Quinn 2010: bölge toplamlarını sandık çıkışı (bireysel) veriyle birleştiren karma tahmin edici, saf ekolojik ve saf anket tahmin edicilerinden belirgin biçimde iyi ([arXiv](https://arxiv.org/abs/1101.0985)). | Freedman ve ark.: King yöntemi test verisinde gerçekten uzak düşebiliyor | **Grup davranışı (γ) anketten, bölge toplamı sonuçtan gelmeli.** Bölge sonuçlarını demografiye regresyonla bağlamak (ekolojik regresyon) yalnız yardımcı ve güçlü büzülmeyle kullanılmalı. |
| **Türkiye ekolojik çalışmaları** | Başlevent 2013 ([ERF WP 799](https://erf.org.eg/app/uploads/2014/03/799.pdf), doğrulandı): 2011 AKP payı, 81 ilde R² = 0,55; kentleşme, kayıtlı istihdam, eğitim (U biçimli), yaş. İstanbul'un 39 ilçesinde R² = 0,87. Aynı değişken il ve ilçe düzeyinde **işaret değiştiriyor** (ekolojik yanılgı örneği). Gündem 2023 ([HSSC](https://www.nature.com/articles/s41599-023-01584-3)): dindar muhafazakârlık ve etnik kimlik, AKP ve Kürt siyasi oyunu ekonomik değişkenlerden iyi açıklıyor; gecikmeli oy eklenince diğer etkileri soğuruyor. Yıldırım 2025 ([DergiPark](https://dergipark.org.tr/en/download/article-file/4672111)): ilçe SEGE-2022 ile 2023 CB 2. tur arasında ρ = −0,25, doğrusal değil. | — | (1) Kimlik değişkenleri (Kürt, Alevi tahmini) şart; gelişmişlik tek başına zayıf (E5a ile tutarlı). (2) Geçmiş oy varken demografinin ek katkısı küçük. (3) Demografiyle seçim projeksiyonu yapan kamuya açık bir Türk çalışması bulunamadı. Çarkoğlu & Hinich 2006 ekolojik değil, anket tabanlı. |
| **Yerel seçim → genel seçim** | Prosser 2016 (Electoral Studies): yerel seçimden tahmin edilen ulusal pay sonraki genel seçimi "bir ölçüde" öngörüyor. Ham hata ~4–5 puan; iktidar genel seçimde ~5–6 puan daha iyi, ana muhalefet ~2–3 puan daha kötü (yalnız özet doğrulandı). Türkiye için bir çalışma bulunamadı. | — | Literatür yerel seçimi **ulusal düzey** sinyali olarak tartışıyor, bölge coğrafyası için değil. E4 bölge düzeyinde bilgi değerini sıfır buldu. |

**Az bölgede aşırı uyumu önleme: öneriler.**

- **Değişken sayısı ≤ 5–6.** Seçim ölçütleri: anket kırılımında karşılığı olan değişkenler, birbiriyle az korelasyonlu olanlar ve kimlik değişkenleri öncelikli.
- **Ridge ya da hiyerarşik büzülme**, ceza katsayısı çapraz doğrulamayla seçilir. Kesişim cezasız kalır; ulusal tutarlılığı kalibrasyon sağlar.
- **Logit ölçeği.** Küçük partilerde doğrusal payda negatif değer ve aşırı uç çıkar.
- **Parti başına ayrı karışım ağırlığı ve "tarihsel önsel"e büzülme.** Demografik bileşen yalnız tarihsel bilginin olmadığı yerde (yeni parti, bölünme oranı) ağırlık almalı.
- **Ekolojik yanılgıya karşı:** grup davranışı bireysel anketten gelmeli (post-stratifikasyon). Ekolojik regresyon yalnız "tavan" ya da tanı aracı olarak kullanılmalı. Sonuç bölge toplamına (2023 kaynak parti payı) zorla bağlanmalı. Katsayıların zaman içinde kararlılığı test edilmeli (E5'teki "2018-katsayı" kipi).

---

## 2. Geri test tasarımı ve altyapı

### 2.1 Çerçeve

- **Girdi:**
  - 2018 ilçe sonuçları, 2023 bölge sınırlarına toplanmış (`data/raw/secim_sonuclari_2023_2018.csv`).
  - Gerçek 2023 **yurt içi** ulusal paylar (YSK).
  - Ağırlık olarak 2023 bölge yurt içi geçerli oyu. Böylece yalnız coğrafi dağıtım hatası ölçülür; katılım ayrıca modelleniyor.
- **Gerçek:** YSK 2023 bölge kesin sonuçları (`data/raw/ysk2023/`, 25 parti).
- **Liste koordinasyonu (seçimden önce bilinen bilgi):** bir partinin aday göstermediği bölgede payı müttefikine aktarılır, ardından ulusal hedefe çarpımsal olarak yeniden merkezlenir (sıfırlar korunur). Aktarımlar:
  - İYİ → CHP (9 bölge)
  - CHP → İYİ (7 ortak liste ili)
  - TİP → YSP (33 bölge)
  - Zafer (12 bölge): orantılı olarak diğer partilere
- **Sandalye:** 2023 kuralı uygulanır.
  - Yurt dışı oyu `yd[k]·geçerli[i]/Σgeçerli` ile eklenir.
  - Baraj ittifak toplamıyla değerlendirilir; Cumhur, Millet ve Emek geçti.
  - D'Hondt parti düzeyinde.
  - **Kontrol:** gerçek paylarla 600/600 resmî sonuç yeniden üretiliyor (AKP 268, CHP 169, YSP 61, MHP 50, İYİ 43, YRP 5, TİP 4).
- **Ölçüler:**
  - Parti başına bölge MAE ve RMSE (puan, ağırlıksız).
  - **Göreli MAE** (MAE / ulusal pay): küçük ve büyük partileri karşılaştırmak için.
  - Tahmin ile gerçek arasındaki korelasyon r (profil biçiminin doğruluğu).
  - Yanlış sandalye = Σ|Δ|/2 ve ulusal sandalye farkı.
  - Bir partinin aday göstermediği bölgeler ve CHP/İYİ ortak liste bölgeleri o partinin pay ölçüsünden çıkarılır; sandalye hesabına girer.

### 2.2 Eşleme kararları (2018 → 2023)

| 2023 partisi | 2018 tabanı | Gerekçe |
|---|---|---|
| AKP | AKP + HÜDA PAR | HÜDA PAR 2023'te AKP listesinden girdi |
| MHP, İYİ | aynı adlı parti | İYİ 2018'de ilk seçimine giriyordu ama 2023 için tabanı var |
| CHP | CHP + SP | Saadet, DEVA, Gelecek ve DP 2023'te CHP listesindeydi; SP 2018'de ayrı girmişti |
| YSP | HDP | Devam partisi |
| TİP, YRP, Zafer, BBP, Memleket | **yok (yeni)** | TİP ve BBP 2018 milletvekili seçimine girmedi; YRP, Zafer ve Memleket 2018'den sonra kuruldu |
| Diğer | Vatan + diğer küçük partiler + bağımsızlar | |

Yeni partilerin **önsel** donörleri, sonuca bakılmadan, 2023 öncesi bir modelcinin makul seçimi olarak belirlendi:

- TİP ← HDP + CHP
- YRP ← AKP + SP
- Zafer ← İYİ + MHP
- BBP ← MHP
- Memleket ← CHP

Bugünkü yöntem (uygulama varsayılanı) bu donörleri ½ düz + ½ donör olarak karıştırır.

**Veri temizliği:**

- Samsun 19 Mayıs'ın bozuk 2018 satırı atıldı (geçerli oy 50 milyon).
- Derecik'in 2018 verisi yok.
- EYÜP (2018) ile EYÜPSULTAN (2023) birleştirildi.

### 2.3 Betikler

| Dosya | İçerik |
|---|---|
| `scripts-model/motor.py` | `akis`, `yenidenMerkezle`, `yapisal` (η'li bölünme dahil) TS motorunun satır satır Python kopyası. Ayrıca D'Hondt (2023 kuralı) ve küçük bir ridge çözücü. |
| `scripts-model/veri.py` | Veri yükleyiciler: 2018 ilçe → bölge, YSK 2023, turkeyelections il tabloları. |
| `scripts-model/geri_test.py` | E1–E5 deneyleri. `python3 -I docs/arastirma/scripts-model/geri_test.py [--profil P.csv] [--deney E1,E5]`. Saf standart kütüphane, <2 sn. |
| `scripts-model/gecici_profil.py` | Asıl profil gelene kadar geçici profil: SEGE-2022 ilçe endeksi (oy ağırlıklı bölge ortalaması) ve SEGE-2017 il alt endeks sıraları. |
| `scripts-model/rd2csv.py` | turkeyelections `.RData` → CSV (scratchpad sanal ortamında `rdata` paketiyle çalıştırıldı). |
| `scripts-model/veri/turkeyelections/*.csv` | Dönüştürülmüş il tabloları: 2011, 2015 Haziran ve Kasım, 2018 genel; 2014, 2019, 2024 yerel. Kaynak [ozancanozdemir/turkeyelections](https://github.com/ozancanozdemir/turkeyelections) (MIT; paket belgesine göre veri YSK'dan). |
| `scripts-model/cikti/geri_test_cikti.md`, `geri_test_sonuc.json` | Tam çıktı (geçici profille E5 dahil). |

**Demografik bileşeni eklemek:**

1. `--profil docs/arastirma/scripts-profil/cikti/bolge_profili.csv` verin. Biçim: ilk kolon (ya da `bolge`/`id` kolonu) bölge kimliği (`istanbul1`, `adana`…), diğer kolonlar sayısal. İl düzeyi satırlar bölünmüş illerin bölgelerine kopyalanır.
2. E5 iki demografik bileşeni karıştırma ağırlığı λ ile tarar: **tavan-CV** (katsayılar 2023'ten, 10 katlı çapraz doğrulama) ve **2018-katsayı** (katsayılar 2018 tabanından).
3. Anket kırılımından katsayı üreten "üretim" bileşeni için `demo_bilesen()`'e bir kip daha eklemek yeterli. Grup × parti payları ve profil grup oranları gerekir (§5.2).

---

## 3. Geri test sonuçları

### 3.1 E1: bugünkü yöntem ve varyantları (2018 → 2023, 87 bölge)

Tablo: parti başına bölge MAE (puan), ortalama MAE ve RMSE, sandalye hatası.

| Yöntem | AKP | MHP | CHP | İYİ | YSP | TİP | YRP | Zafer | BBP | Memleket | Diğer | Ort. MAE | Ort. RMSE | Yanlış sandalye |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sabit (2018 aynen, yeni = 0) | 5,06 | 2,98 | 3,25 | 2,06 | 1,31 | 1,29 | 2,80 | 1,97 | 1,00 | 0,81 | 1,26 | 2,16 | 3,11 | 38 |
| Düz | 7,04 | 5,71 | 8,02 | 3,53 | 11,70 | 1,89 | 1,38 | 0,76 | 0,60 | 0,30 | 0,74 | 3,79 | 5,12 | 120 |
| **Akış θ=0, yeni = ½ düz + ½ donör (bugünkü)** | 2,79 | 2,79 | 2,10 | 1,77 | 1,83 | 1,55 | 1,19 | 0,85 | 0,57 | 0,22 | 0,88 | **1,50** | **2,24** | **37** |
| Akış, yeni = düz | 2,78 | 2,80 | 2,09 | 1,76 | 2,04 | 1,88 | 1,39 | 0,76 | 0,60 | 0,31 | 0,88 | 1,57 | 2,32 | 38 |
| Akış, yeni = yalnız donör | 2,82 | 2,78 | 2,12 | 1,77 | 1,63 | 1,16 | 1,04 | 0,99 | 0,58 | 0,29 | 0,88 | 1,46 | 2,20 | 37 |
| Akış, yeni = 0 tabandan akış | 2,78 | 2,81 | 2,10 | 1,71 | 1,79 | 1,93 | 1,50 | 0,89 | 0,68 | 0,48 | 0,85 | 1,59 | 2,39 | 35 |

Bugünkü yöntemin ayrıntısı:

| Parti | Ulusal % | MAE | RMSE | **Göreli MAE** | r |
|---|---|---|---|---|---|
| AKP | 35,3 | 2,79 | 4,15 | 0,08 | 0,90 |
| CHP | 25,4 | 2,10 | 2,77 | 0,08 | 0,96 |
| MHP | 10,0 | 2,79 | 4,41 | 0,28 | 0,79 |
| İYİ | 9,9 | 1,77 | 2,51 | 0,18 | 0,82 |
| YSP | 8,8 | 1,83 | 3,09 | 0,21 | 1,00 |
| YRP (yeni) | 2,9 | 1,19 | 1,67 | **0,42** | 0,58 |
| Zafer (yeni) | 2,3 | 0,85 | 0,98 | **0,37** | 0,12 |
| TİP (yeni) | 1,7 | 1,55 | 1,71 | **0,90** | 0,72 |
| BBP (yeni) | 1,0 | 0,57 | 1,17 | **0,57** | 0,24 |
| Memleket (yeni) | 0,9 | 0,22 | 0,31 | 0,23 | 0,56 |

Notlar:

- Yeni partilerin göreli hatası köklü partilerin 3–10 katı. Zafer'in profil korelasyonu neredeyse sıfır (r = 0,12): önsel donör (İYİ + MHP) coğrafyayı yakalamıyor.
- 2023'te bu partiler küçük olduğu için sandalyeye etkisi sınırlı kaldı (YRP −3, TİP −2). **2026'da aynı göreli hata YEP (%23,5) ve CHP (%6,4, baraj kıyısında) için onlarca sandalye eder.**
- θ = 0,5 (uygulamada DEM ve TİP için) bu testte etkisiz. YSP 2023'te kaybeden taraftaydı; TİP ise yapısal adımda hedefine zaten ulaşıyor.
- Eski raporda (oy-modeli §5.1) "TİP ← HDP donörü kötü (2,08)" bulgusu vardı. Bu, TİP'in aday göstermediği 33 bölgenin hesaba katılmamasından kaynaklanıyordu. Liste koordinasyonu ve maske uygulanınca HDP en iyi tek donör çıktı (½ düz + ½ HDP 1,36; HDP + CHP önsel donörü 1,16).

### 3.2 E2: yeni partilerin profil seçenekleri (tam tablo çıktıda)

| Parti | Düz | ½ düz + ½ önsel donör | Yalnız önsel donör | 0 tabandan akış | Sonradan bakışla en iyi ½ + ½ tek donör |
|---|---|---|---|---|---|
| YRP | 1,39 | 1,19 | **1,04** | 1,56 | AKP 1,20 / SP 1,21 |
| Zafer | 0,77 | 0,85 | 0,99 | 0,88 | **CHP 0,69**, İYİ 0,76 |
| TİP | 1,88 | 1,55 | **1,16** | 1,82 | HDP 1,36 |
| BBP | 0,60 | 0,57 | 0,58 | 0,73 | AKP 0,56 |
| Memleket | 0,31 | **0,22** | 0,29 | 0,51 | CHP 0,22 |

- "0 tabandan akış", yani yeni partiyi kaybedenlerin yerel havuzundan büyütmek, her zaman en kötü ya da en kötüye yakın. Ulusal akış coğrafyası yeni partinin coğrafyası değil.
- Önsel donör çoğunlukla düzden iyi. Ama Zafer'de "ideolojik akraba" donörü (MHP) yanlış: Zafer'in coğrafyası CHP'ye benziyor (batı, kent, sahil). İdeolojiden çıkarılan donör seçimi güvenilmez; demografik profil burada daha iyi (§3.5).

**Bölünme kuralı ve eğim η (E2b, E3).** Kaynak kolon φ = hedef oranında paylaşılıyor. Eğim tanımı: `φ_i ∝ φ·((q_i+0,02)/(B+0,02))^η`. η > 0 ise yeni parça kaynağın kalelerinde görece güçlü.

| Vaka | η = −1 | −0,6 | −0,3 | 0 | +0,3 | +0,6 | +1 | En iyi η |
|---|---|---|---|---|---|---|---|---|
| CHP18 → CHP + Memleket (Memleket MAE) | 0,27 | 0,22 | **0,21** | 0,24 | 0,27 | 0,30 | 0,34 | ≈ −0,3 |
| İYİ18 → İYİ + Zafer (Zafer MAE) | **0,73** | 0,74 | 0,75 | 0,78 | 0,81 | 0,85 | 0,92 | ≈ −1 (−1,5'te 0,74) |
| MHP15 → MHP + İYİ (İYİ MAE, 81 il) | 2,42 | **2,40** | 2,41 | 2,45 | 2,52 | 2,58 | 2,69 | ≈ −0,45 |
| aynı vaka, MHP MAE | 3,61 | 3,58 | 3,57 | **3,56** | 3,58 | 3,62 | 3,67 | ≈ 0 |

### 3.3 E3: 2015 Kasım → 2018 (81 il), İYİ'nin doğuşu

| İYİ profili | AKP | CHP | MHP | HDP | **İYİ** | İYİ r | Ort. MAE |
|---|---|---|---|---|---|---|---|
| Düz | 3,13 | 1,53 | 4,01 | 1,50 | 3,69 | 0,00 | 2,52 |
| ½ düz + ½ MHP | 3,02 | 1,60 | 3,95 | 1,70 | 2,68 | 0,74 | 2,37 |
| ½ düz + ¼ MHP + ¼ CHP | 3,35 | 1,43 | 3,88 | 1,81 | 2,33 | 0,86 | 2,34 |
| ½ MHP + ½ CHP | 3,60 | 1,37 | 3,75 | 2,22 | **1,77** | 0,86 | 2,32 |
| 0 tabandan akış | 3,13 | 1,53 | 4,06 | 1,82 | 2,94 | 0,60 | 2,48 |
| Bölünme MHP → MHP + İYİ, η = 0 (uygulamadaki YEP/CHP kuralı) | 3,13 | 1,53 | **3,56** | 1,81 | 2,45 | 0,76 | 2,31 |

YENİ/CHP için çıkarımlar:

1. **Bölünme kuralı makul.** Bölünen partinin hatası düz dağıtımın üçte ikisi; ortalama hatada en iyiler arasında.
2. **Kalan parti en zor kısım.** MHP'nin hatası 3,56 puan (ulusal payın %32'si); İYİ'nin göreli hatası %24. İkisi de köklü partilerin %8'inin çok üstünde. YEP ve kalan CHP için MC'deki seçim bölgesi gürültüsü (σ_dist) "küçük/yeni" sınıfında olmalı (0,50); bugün YEP "büyük", CHP "orta".
3. **İki kaynaklı donör (MHP + CHP) daha iyi.** İYİ hem MHP'den hem CHP'den oy aldı. YEP için de tek kaynak (CHP-2023) yerine "CHP-2023 + başka kaynaklar" (ör. 2023'te İYİ'ye ya da DEVA/Gelecek'e oy verenler) gerekebilir. Bunun ağırlığı **geçiş matrisinden**, yani anket sorusundaki "2023'te kime oy verdiniz × bugün" kırılımından gelmeli (§5.3).

### 3.4 Bu testlerin sınırı

- Tek seçim çifti, il düzeyinde bir ek örnek ve 5 yeni parti var; η ve λ gibi parametrelerin standart hatası büyük. Bulgulara "yön" olarak bakılmalı.
- 2023'ün yeni partileri küçüktü. %20'yi aşan bir bölünme yalnız MHP–İYİ (2018) örneğinde var, o da il düzeyinde.

---

## 4. Yerel seçimlerin bilgi değeri

### 4.1 Veri

- 2014, 2019 ve 2024 yerel seçimlerinin il düzeyi parti oyları turkeyelections paketinden alındı (`veri/turkeyelections/`).
- 2019 tablosunun ulusal toplamı AKP 42,6, CHP 29,8, MHP 7,4, İYİ 7,8, HDP 4,5. Bu, **meclis üyeliği (belediye/il genel meclisi) oyu** ile tutarlı. Paket belgesi seçim türünü açıkça belirtmiyor; tür yalnız bu toplamlardan çıkarılabildi, **doğrulanamadı**.
- 2019'da HDP birçok batı ilçesinde aday göstermedi (İstanbul'da %2,1); meclis oyu bile stratejik davranış içeriyor.

### 4.2 Sonuçlar

**(1) 2018 genel + 2019 yerel → 2023 genel (87 bölge).** Bugünkü yöntem kullanıldı; yerel düzeltme il düzeyinde çarpımsal ve α ağırlıklı uygulandı.

| Yerel kipi | α | AKP | MHP | CHP | İYİ | YSP | Ort. MAE | Yanlış sandalye |
|---|---|---|---|---|---|---|---|---|
| (c) yok | 0 | 2,79 | 2,79 | 2,10 | 1,77 | 1,83 | **1,50** | **37** |
| (a) ham parti oyları | 0,25 | 2,97 | 2,73 | 3,01 | 2,23 | 1,13 | 1,59 | 41 |
| (a) ham | 0,5 | 3,92 | 3,64 | 4,19 | 3,08 | 2,06 | 2,05 | 56 |
| (a) ham | 1 | 6,43 | 6,42 | 5,67 | 4,59 | 3,28 | 2,96 | 91 |
| (b) blok (Cumhur / muhalefet) | 0,25 | 2,90 | 2,76 | 2,30 | 1,72 | 2,04 | 1,54 | 39 |
| (b) blok | 0,5 | 3,47 | 2,81 | 2,59 | 1,75 | 2,28 | 1,65 | 39 |
| (b) blok | 1 | 5,23 | 3,03 | 3,58 | 2,11 | 2,80 | 2,01 | 57 |

Tanı: bugünkü yöntemin 2023 il artığı (gerçek − tahmin) ile (2019 yerel − 2018 genel) sapması arasındaki ilişki.

| Grup | r | Eğim |
|---|---|---|
| Cumhur (AKP + MHP + YRP + BBP) | −0,05 | −0,02 |
| CHP | −0,09 | −0,03 |
| İYİ | 0,02 | 0,01 |
| YSP + TİP / HDP | −0,51 | −0,28 |
| Muhalefet toplamı | −0,05 | −0,02 |

**2019'da yerel olarak "fazla" ya da "eksik" alan yerler, 2023'te bugünkü yöntemin tahmininden sistematik olarak sapmadı.** HDP'deki güçlü negatif ilişkinin nedeni aday göstermeme: yerel oyu düşük görünen yerde 2023 artığı pozitif. Ham kullanılırsa hatayı büyüten bir sinyal.

**(2) 2011 genel + 2014 yerel → 2015 Haziran genel (81 il; bağımsız ikinci örnek).** 2011 bağımsızları HDP öncülü sayıldı; iktidar bloğu = AKP.

| Yerel kipi | α | AKP | CHP | MHP | HDP | Ort. MAE |
|---|---|---|---|---|---|---|
| yok | 0 | 4,02 | 2,58 | 3,11 | 6,16 | 3,44 |
| ham | 0,25 | 4,20 | 2,59 | **2,54** | 6,08 | **3,34** |
| ham | 0,5 | 4,56 | 2,93 | 2,55 | 6,01 | 3,49 |
| blok | 0,25 | 4,27 | 2,68 | 2,92 | 5,93 | 3,43 |
| blok | 1 | 5,77 | 3,39 | 2,59 | 5,47 | 3,74 |

Burada yerel seçim genel seçimden yalnız 15 ay önceydi (2019 yereli 2023 genelden 4 yıl önce) ve küçük bir kazanç var. Kazanç tamamen MHP'den geliyor; AKP ve CHP'de hata artıyor. Bu iki örnekten çıkan sonuç: yerel seçimin coğrafi bilgisi **en iyi ihtimalle küçük ve kararsız, zamanla hızla eskiyor.**

### 4.3 Kullanıcının endişesi doğru mu?

"Muhalefet oyu CHP'de konsolide oldu, yanıltıcı olabilir" endişesi veriyle uyumlu:

- 2024 yerel il toplamı (aynı paket): CHP 35,8, AKP 33,0, YRP 6,8, MHP 6,0, DEM 5,4, İYİ 4,6, Zafer 1,9. Bunu doğrulamadım; seçim türü 2019'daki gibi meclis oyu olarak varsayıldı.
- CHP'nin 2023 genelden 2024 yerele il düzeyi artışı ortalama +5,3 puan. Artış CHP'nin 2023 gücüyle orantılıdan dik: eğim 0,41, r = 0,46, 74 il. Orantılı büyüme eğimi ≈ 0,2 olurdu.
- Yani 2024'teki CHP oyu başka partilerin seçmenlerini (İYİ, DEM, YRP'nin bir kısmı) **kalelerde yoğunlaşarak** içeriyor. Bu oyu taban kabul etmek CHP/YEP'i kalelerde aşırı, İYİ/DEM'i eksik gösterir.

### 4.4 Öneri: 2024 yereli

1. **Tabana katmayın.** Ne ham ne blok düzeltmesi olarak: 2019 testinde ikisi de zarar verdi.
2. İsteğe bağlı **senaryo girdisi** olarak tek bir yerde kullanılabilir: YEP/CHP bölünme eğimi.
   - Hipotez: YEP "2024 CHP'si"ne benziyor. 2024 CHP büyümesinin kalelerde yoğunlaşması (eğim 0,41) YEP için η_YEP > 0, dolayısıyla kalan CHP için η < 0 yönünü destekliyor. Bu, kopan parça analoglarıyla (§3.2) aynı yön.
   - Kanıt değil; MC'deki η dağılımının merkezini (ör. η_CHP ~ N(−0,4; 0,4)) gerekçelendiren zayıf bir destek.
3. **2024 yerel ilçe ve il verisinin kaynakları:**
   - Resmî: YSK sonuç portalı (sonuc.ysk.gov.tr) ve YSK seçim arşivi kararları. API ya da toplu indirme yolunu **doğrulamadım**.
   - İl düzeyi: turkeyelections R paketi `yerel_secim_2024_il` (indirildi: `veri/turkeyelections/yerel_secim_2024_il.csv`).
   - İlçe düzeyi: Yeni Şafak ve Daily Sabah seçim sayfaları ilçe düzeyinde meclis ve başkanlık sonuçları veriyor (kazınması gerekir). Hazır bir ilçe CSV'si bulunamadı.

---

## 5. Önerilen model tasarımı

### 5.1 İlke

Tarihsel bileşen (2023 bölge sonucu + akış) köklü partilerde yenilmesi zor bir taban: r = 0,90–1,00, göreli hata %8–28. Demografi iki yerde kullanılmalı:

- **(a)** 2023 tabanı olmayan ya da bölünen partilerin **bölge içi payı**. Bunlar bölünme oranı φ_i ve yeni partinin donör profili.
- **(b)** MC'de bölgeler arası hata korelasyonu.

Köklü partilerin mutlak payını demografiye çekmek, düzleşme (attenuation) yüzünden zararlı (E5).

### 5.2 Değişken seçimi

Değişken, anket kırılımında karşılığı olmalı; olmayan değişken yalnız ekolojik regresyonla ve güçlü büzülmeyle kullanılabilir. Öncelik sırası:

1. **Kimlik:** Kürt nüfus payı tahmini (KONDA 2006–08, Sirkeci, TNSA; profil ajanı topluyor) ve Alevi nüfus payı tahmini. Kalan CHP / YEP ayrımında Alevi değişkeninin önemli olması beklenir; Tunceli ve Kılıçdaroğlu etkisi bir hipotez.
2. **Yaş:** 18–29 ve 65+ payları. YEP ve CHP'nin genç/yaşlı ayrışması anketlerde sık raporlanıyor; profil ve kırılım ajanlarının verisiyle doğrulanmalı.
3. **Eğitim:** üniversite mezunu payı.
4. **Gelişmişlik / kentlilik:** SEGE-2022 ilçe endeksinin bölge ortalaması. Eğitimle korelasyonu yüksek; ikisinden biri yeterli olabilir.
5. **Çalışma durumu:** emekli payı (SGK), tarım payı. Yaşla örtüşür; ancak kırılımda "emekli" varsa kullanılmalı.

En fazla 5–6 değişken; z-skor; ridge. Korelasyonlu değişkenlerin (eğitim–SEGE, yaş–emekli) çoklu sayımı aşağıdaki γ_ölçek büzülmesiyle bastırılır.

### 5.3 Bölünen parti: geçiş matrisi + demografik bileşen

Bugün `yapisal`'daki kural `p_i,YEP = φ_i·q_i,CHP23`, φ_i = φ̄ (η ile eğimli). Öneri:

```
logit φ_i = logit φ̄ + η·log((q_i,CHP + κ)/(B_CHP + κ)) + γ_ölçek · Σ_v γ_v (x_iv − x̄_v)
φ_i  →  Σ_i w_i q_i,CHP φ_i / W = φ̄ B_CHP olacak şekilde logit kaymasıyla yeniden ölçeklenir
p_i,YEP = φ_i q_i,CHP ;  p_i,CHP' = (1 − φ_i) q_i,CHP
```

- **γ_v anketten gelir:** "2023'te CHP'ye oy verenler" içinde YEP/(YEP+CHP) oranının grup kırılımı. Bu, bireysel düzeyde bir geçiş matrisi satırı.
  - Örnek: 18–29 yaşta φ = 0,85, 65+'da 0,65 ise γ_yaş ≈ logit farkı / grup payı farkı.
  - Bu kırılım yoksa genel YEP/CHP yaş kırılımı ve CHP-2023'ün yaş kırılımı (KONDA 2023 seçmen profili) bölünerek yaklaşık olarak türetilir. Kırılım ajanının çıktısına bağlı.
- **Post-stratifikasyon biçimi** (değişkenlerin ortak dağılımı olmadığı için marjinallerle):
  `φ_i ∝ Π_v (Σ_g π_ivg · r_vg)^{γ_ölçek}`, burada r_vg = φ_vg / φ̄ (grubun göreli bölünme eğilimi), π_ivg bölgede grubun payı. Aynı formül CHP-2023 seçmenlerinin bölgedeki grup bileşimiyle ağırlıklandırılırsa (π_ivg yerine π_ivg·s_CHP,g / Σ) ekolojik hata daha da azalır.
  - γ_ölçek ∈ (0, 1] çoklu sayım ve kırılım gürültüsü için büzülme katsayısıdır. Geri testte seçilir; önsel 0,5.
- **Neden ekolojik yanılgıyı sınırlıyor:** grup davranışı bireysel anketten geliyor; bölge düzeyinde yalnız grup bileşimi kullanılıyor; sonuç bölgedeki 2023 CHP oyuyla (q_i,CHP) zorunlu olarak sınırlı. Kalan CHP hiçbir bölgede 2023 CHP oyunu aşamaz.
- **Donör genişletme (İYİ dersi, §3.3):** anketteki geçiş matrisi YEP'in 2023 İYİ ya da diğer seçmenlerinden de oy aldığını gösteriyorsa, `yapisal`'ın "yeni" mekanizması zaten donör ağırlıklarını taşıyor. Matrisin ilgili satırları (ör. İYİ23 → YEP) aynı demografik eğimle donör profili olarak eklenir. Sonra akış ulusal hedefi tutturur.
- **η'nin varsayılanı:** analoglar kalan CHP için negatif η'yi destekliyor (η_CHP ≈ −0,4). Demografik terim geldiğinde η ve γ birlikte kullanılır: η "kalelerde yoğunlaşma", γ "kimin gittiği".

### 5.4 Yeni parti (Anahtar, Saadet vb.)

Bugünkü profil `T_N·[ω₀ + Σ ωⱼ q_ij/B_j]/Σω`. Öneri: profili demografik eğimle çarpmak, `prof_i ← prof_i · exp(λ_N · Σ_v β_Nv (x_iv − x̄_v))`, ardından ulusal T_N'ye ölçeklemek.

- β_Nv, partinin anket kırılımından gelir: göreli eğilim r_Nvg = s_Nvg / T_N ve yukarıdaki marjinal formül.
- E5'e göre λ_N ≈ 0,5: tavan katsayılarla Zafer 0,85 → 0,38, TİP 1,55 → 1,19. YRP'de demografi (kimliksiz profille) zarar verdi; asıl profille yeniden ölçülmeli.
- Ideolojik "donör" tahmini yerine demografik eğilim (Zafer örneği) daha güvenilir. Donör ağırlıkları yine anketteki geçiş matrisinden alınmalı (Anahtar: 2023 İYİ/Zafer/MHP seçmeni payları).

### 5.5 Karışım ağırlığının seçimi

- Parti başına ağırlık şöyle tanımlanır: bölünen ya da yeni partide γ_ölçek ve λ_N; köklü partide 0.
- Seçim yöntemi, ayrıntı düzeyine göre:
  1. Asıl profil ve **2023 öncesi** anket kırılımlarıyla (kırılım ajanı; ör. KONDA 2023 seçim öncesi raporları) E2/E3'ün analog partileri için "üretim" bileşenini kurmak.
  2. γ_ölçek ve λ'yı {0; 0,25; 0,5; 0,75; 1} ızgarasında seçmek.
  3. Ölçüt: analog partilerin göreli MAE'si + sandalye hatası, birini dışarıda bırakarak (leave-one-party-out).
  4. Analog sayısı az (5–6 parti) olduğu için en iyi değerin yarısına doğru büzmek. Önsel tercih λ ≤ 0,5.
- Tavan-CV satırları üst sınırdır. Anket kırılımı tavanın altında kalacaktır; λ büyük seçilmemeli.

### 5.6 Monte Carlo'da belirsizlik

Her tur s için:

1. **Demografik katsayı belirsizliği:** `γ_v,s = γ̂_v + SE_v·z` (SE: kırılımın örneklem hatası × 1,5 tasarım etkisi) ve `γ_ölçek,s ~ U(0,25; 0,75)`. Bölünme eğimi `η_s ~ N(−0,4; 0,4)`; bugün N(0; 0,3).
2. **Kaynağın belirsizliği:** demografik terim her turda yeniden hesaplanır. Maliyeti O(I·V), ihmal edilebilir.
3. **Coğrafi gürültü sınıfı:** bölünen partiler (YEP ve kalan CHP) için "küçük/yeni" sınıfı (σ_reg 0,30, σ_dist 0,50). Gerekçe: §3.3'teki MHP ve İYİ göreli hatası %24–32.
4. **Korelasyon (isteğe bağlı, The Economist / 538 fikri):** seçim bölgesi şoku `u_i = σ_dist·(√ρ·L z_V + √(1−ρ)·ε_i)`. L·z_V demografik benzerlikten kurulan ortak faktörler, ör. 3 faktör: Kürt, Alevi, kentli-eğitimli; ρ ≈ 0,3. 2018 → 2023 TM artıklarının demografik değişkenlerle korelasyonundan kalibre edilebilir. Bunu bu çalışmada ölçmedim.

### 5.7 Mevcut koda oturması

- **Veri:** `pipeline/scripts/build_profil.py` → `public/data/bolgeler.json`'a `profil: {degiskenler: [...], z: number[I][V]}`. Ya da ayrı `bolge_profili.json`.
- **Varsayımlar (`varsayimlar.json`):**
  - Parti tanımına isteğe bağlı `demografik: {katsayilar: {v: γ}, olcek: 0.5, sigma: {v: SE}}`.
  - Bölünme için ek `egim: -0.4`.
  - Katsayıların kaynağı (anket, tarih) `DEGISIKLIKLER.md`'de.
- **`taban.ts` / `yapisal`:** `bolunmeEgimi: Record<string, number>` imzası `bolgeKaymasi: Record<string, Float64Array>` olarak genelleşir. Her bölge için logit kayması `η·log(...) + γ_ölçek·Σγ·z`.
  - Eğimli bölünme döngüsü bunu kullanır: `g = φ·exp(kayma_i)`, sonra mevcut yeniden ölçekleme.
  - "Yeni" kuralında profil `exp(kayma_i)` ile çarpılır.
- **`projeksiyon.ts`:** merkez kayma, γ̂ ve η̂ ile bir kez hesaplanır.
- **`montecarlo.ts`:** adım 2 (bölünme eğimi) genişler; γ_s, η_s örneklenir, kayma yeniden hesaplanır. `sinif()`: `bolunme` partileri sınıf 2.
- **`akis.ts` değişmez:** ulusal tutarlılık ve kaybeden → kazanan akışı aynen kalır. Demografi yalnız yapısal adımın girdisini değiştirir.
- **Test:** `akis.test.ts` benzeri bir test. γ = 0 ve η = 0 iken eski sonuç birebir korunur. Python `motor.py` ile TS çıktısı 87 bölgede ±1e-9 karşılaştırılır.

### 5.8 Uygulama planı

1. Profil ajanının `bolge_profili.csv`'si gelince `geri_test.py --profil ...` çalıştırılır.
   - E5a/E5b'ye bakılır, özellikle kimlik değişkeniyle YSP ve YRP satırları.
   - Değişken listesi 5–6'ya indirilir.
2. Kırılım ajanının verisinden "üretim" bileşeni (`demo_bilesen` içinde marjinal post-stratifikasyon kipi) eklenir.
   - 2023 öncesi kırılımlarla E2 analogları üzerinde γ_ölçek ve λ seçilir.
   - E3 (İYİ) için 2018 öncesi kırılım yoksa yalnız tavan raporlanır.
3. Güncel anket kırılımlarından YEP/CHP için γ_v ve SE_v tahmin edilir (2023 oyu × bugünkü oy × grup). Yoksa genel kırılımlardan yaklaşık türetilir; açıkça "yaklaşık" etiketlenir.
4. TS'de `bolgeKaymasi` genelleştirmesi, varsayımlar şeması ve MC örneklemesi yapılır; geriye uyumluluk testi yazılır.
5. Arayüze bir anahtar ve bir kaydırıcı: "Bölünme profili: yalnız 2023 / + demografi" ve "demografi ağırlığı". Varsayılan, geri testten seçilen değer.
6. Kalibrasyon kontrolü: 2023 tabanından 2023 ulusal payıyla yeniden üretim (γ etkisiz olmalı) ve MC %80 aralık kapsaması.

---

## 6. Doğrulanamayanlar ve sınırlamalar

- **Asıl demografik profil ve anket kırılımları bu rapor yazılırken hazır değildi.** E5'teki sayılar yalnız gelişmişlik değişkenleri (SEGE) ve tavan katsayılarla elde edildi. Demografinin "gerçek" katkısı ölçülmedi; altyapı hazır.
- turkeyelections paketindeki il tablolarının seçim türünü (yerellerde meclis mi, başkanlık mı) paket belgesi açıkça söylemiyor. 2019 toplamları meclis oyuyla uyumlu görünüyor. 2024 toplamlarını (CHP 35,8, AKP 33,0) resmî bir kaynakla **karşılaştırmadım**.
- 2015 Kasım ve 2018 il tablolarında yalnız büyük partiler var, gerisi "diğer". E3 il düzeyinde (81) yapıldı: büyükşehirlerin bölgeleri ayrışmıyor ve sandalye hatası hesaplanmadı.
- Liste koordinasyonu düzeltmesi, gerçek sonuçtan okunan "aday yok" bilgisini kullanıyor. Bu bilgi seçimden önce bilinir ama 2026 için bugün bilinmiyor; 2026 projeksiyonunda bir varsayım olarak girilmeli.
- Literatür satırlarının bir kısmı (538 yöntemi, Prosser 2016 ayrıntıları, Katz–King/Jackson ayrıntıları) yalnız özet ya da arama parçacığından geliyor; tabloda işaretlendi.
- 2026 bağlamı (YEP, mutlak butlan, anket ortalaması) önceki rapordan alındı; bağımsız doğrulanmadı.
- η ve λ tahminleri 3–5 analoga dayanıyor; standart hataları büyük.

---

## 7. Kaynaklar

- Electoral Calculus: [polling/regression hizmeti](https://www.electoralcalculus.co.uk/services_polling.html), [2017 logit regresyon geri testi](https://www.electoralcalculus.co.uk/blogs/pseph_logreg.html), [Wikipedia: Electoral Calculus](https://en.wikipedia.org/wiki/Electoral_Calculus)
- Lauderdale, Bailey, Blumenau & Rivers (2020), *IJF* 36(2): [tam metin](https://discovery.ucl.ac.uk/10074013/1/ijf_final_submission.pdf); [YouGov 2024 değerlendirmesi](https://yougov.com/en-gb/articles/49968-how-yougovs-seat-and-vote-projections-fared-at-the-2024-uk-general-election)
- Hanretty, Survation 2024 MRP ölüm sonrası raporu: [BPC PDF](https://britishpollingcouncil.org/wordpress/wp-content/uploads/2025/04/ge24-survation-mrp-postmortem.pdf); [Focaldata 2024](https://www.focaldata.com/blog/review-into-our-performance-at-the-2024-uk-general-election); [2024 karşılaştırma](https://rosenbaum.org.uk/tag/2024/)
- Hanretty, Lauderdale & Vivyan (2016) [Electoral Studies 41](https://chrishanretty.co.uk/pubs/10.1016_j.electstud.2015.11.019/index.html); (2018) [PSRM](https://researchonline.lse.ac.uk/id/eprint/90020); Hanretty (2021) [IJF](https://chrishanretty.co.uk/pubs/10.1016_j.ijforecast.2021.03.007/index.html)
- Heidemanns, Gelman & Morris (2020), [HDSR](https://sites.stat.columbia.edu/gelman/research/published/hdsr_forecasting.pdf); [Silver Bulletin 2024 yöntemi](https://www.natesilver.net/p/model-methodology-2024)
- Stoetzer ve ark. (2019), [Political Analysis](https://www.cambridge.org/core/product/CA929544F672A09A0E34C5529EBFA482/core-reader); Erfort ve ark. (2025), [PS](https://www.cambridge.org/core/product/9DD258D89C69F73D1AFC284B0CDBE54D/core-reader)
- Katz & King (1999), [APSR](https://gking.harvard.edu/publication/a-statistical-model-for-multiparty-electoral-data/); Jackson (2002), [Political Analysis](https://www.cambridge.org/core/journals/political-analysis/article/seemingly-unrelated-regression-model-for-analyzing-multiparty-elections/0026730C72C1D884A9C1530057CA55F5); Tomz, Tucker & Wittenberg (2002), Political Analysis 10:66–83; Dirichlet ve sıfırlar: [arXiv 1410.5011](https://arxiv.org/pdf/1410.5011)
- King (1997), [Princeton UP](https://press.princeton.edu/node/25983); Rosen, Jiang, King & Tanner (2001), [Statistica Neerlandica](https://ideas.repec.org/a/bla/stanee/v55y2001i2p134-156.html); Greiner & Quinn (2010), [AoAS / arXiv](https://arxiv.org/abs/1101.0985)
- Başlevent (2013), [ERF WP 799](https://erf.org.eg/app/uploads/2014/03/799.pdf); Gündem (2023), [HSSC](https://www.nature.com/articles/s41599-023-01584-3); Yıldırım (2025), [DergiPark](https://dergipark.org.tr/en/download/article-file/4672111); Akarca & Başlevent (2011), [EURS](https://openaccess.bilgi.edu.tr/items/786e3a6d-a6b9-4f6c-a364-4ab8f14bcacd); Çarkoğlu & Hinich (2006), [Sabancı](https://research.sabanciuniv.edu/248)
- Prosser (2016), [Electoral Studies 41](https://pure.royalholloway.ac.uk/en/publications/do-local-elections-predict-the-outcome-of-the-next-general-electi)
- Veri: YSK 2023/1255 kesin sonuçları (`data/raw/ysk2023/`); [liberbey/secim-sonuclari](https://github.com/liberbey/secim-sonuclari) (2018/2023 ilçe); [ozancanozdemir/turkeyelections](https://github.com/ozancanozdemir/turkeyelections) (il tabloları, MIT); SEGE 2017/2022 (profil ajanının çıktıları, `docs/arastirma/scripts-profil/cikti/`)
