# TBMM sandalye simülatörü: ulusal oy senaryosunu 87 seçim bölgesine indirme yöntemleri

*Araştırma ve geri test raporu, 5 Aralık 2026. Kapsam simülatörün kendisi değil; yöntem seçimi, formüller ve Monte Carlo parametreleri.*

---

## 0. Özet

1. **Seçim kanunu düzeltmesi.** Brifingte ittifak kuralı için "önce ittifak toplamlarına D'Hondt, sonra ittifak içi D'Hondt" deniyor. Bu, **2018'deki** kuraldı. 7393 sayılı Kanun (2022) ile 2839 s.K. m.34/7 değişti: ittifak artık **yalnızca barajda** sayılıyor. Sandalyeler her seçim çevresinde **partilerin kendi oylarına** doğrudan D'Hondt uygulanarak dağıtılıyor. Elimizdeki ilçe verisiyle bunu doğruladım:
   - Parti düzeyinde D'Hondt resmî 2023 dağılımını **597/600** sandalye doğru veriyor. Kalan 3 sandalye son sandalyede ≤0,5 puan fark olan bölgelerde: Batman, Isparta, Kahramanmaraş.
   - Eski ittifak düzeyi kural 581/600 veriyor.
   - Simülatör parti düzeyi kuralla kurulmalı.
2. **Geri test (2018 → 2023, 87 bölge, gerçek 2023 ulusal payları girdi).** Test edilen yöntemler: tekdüze (UNS), oransal, ALR/log-oran, ikili logit, karma, Strong Transition, Transition Model.
   - **Electoral Calculus "Transition Model" (TM)** her şemada en düşük hatayı verdi: CHP/İYİ ayrı 6 blokta MAE 2,13 puan, yanlış dağıtılan sandalye 36.
   - Diğerleri: UNS 2,50 / 43, oransal-ALR 3,02 / 41, logit 2,88 / 44, STM 2,42 / 42.
   - Cumhurbaşkanlığı 1. tur testi de aynı sırayı verdi: TM 1,34, diğerleri 1,55–1,57.
   - Yöntemler arasındaki fark, açıklanamayan bölgesel salınımdan (bölge başına ~2–5 puan) küçük. Yöntem seçiminden çok belirsizlik modeli önemli.
3. **Öneri: "Genelleştirilmiş geçiş (akış) modeli" + log-odds ölçeğinde 3 katmanlı Monte Carlo.**
   - Kaybeden parti her bölgede oyunun aynı oranını kaybeder (oransal kayıp).
   - Kaybedilen oylar kazananlara ulusal kazanç oranında aktarılır. Bu TM'nin kendisi; θ=0 varsayılan.
   - Yeni parti, birleşme, bölünme ve bölgesel parti için aynı çerçeveye "akış matrisi" ve "yakınlık (affinity) profili" eklenir.
   - Ulusal toplamlar kapalı formda **tam** tutar. Pozitiflik garanti. MC turu başına maliyet O(87 × K²); 5.000 tur tarayıcıda ≪1 sn.
4. **Yeni partiler.** Düz dağıtım (her bölgeye ulusal pay; mevcut Türk simülatörlerinin yaptığı) en kötü seçeneklerden biri. Mantıklı bir "donör" partinin profili hatayı %10–30 azaltıyor: YRP ← AKP profili MAE 1,00 (düz 1,37); Zafer ← İYİ/CHP 0,72–0,81 (düz 0,90). Yanlış donör düz dağıtımdan da kötü: YRP ← HÜDA-PAR 2,9; TİP ← HDP 2,1. Varsayılan: **½ düz + ½ donör profili**.
5. **MC hata yapısı (log-odds).** Ulusal seviye t₅ dağılımlı ve şu bileşenlerden oluşuyor:
   - Parti başına σ_k = min(0,6; 0,05/√(T(1−T))). Yaklaşık AKP ±2,9, CHP ±2,3, MHP/İYİ ±1,6 puan.
   - "Hükümet bloğu" ortak faktörü σ_B = 0,08. Sonuçta Cumhur toplamı SD ≈ 3,8 puan; tarihsel anket hatası ortalama mutlak ≈ 3,6.
   - NUTS-1 bölgesel etki σ_reg = 0,08 / 0,15 / 0,30 (büyük / orta / küçük-yeni).
   - Seçim bölgesi etkisi σ_dist = 0,18 / 0,35 / 0,50.
   - Bu değerler 2018→2023 artıklarından ve 2015–2023 anket hatalarından kalibre edildi. Örneklem içi %80 aralık kapsaması %82–85.
6. **2026 durumu (§5.3).**
   - CHP bölünmesinde YEP ve kalan CHP, CHP-2023 coğrafyasını φ oranında paylaşır. Bölgesel kırılım kanıtı bulunamadığı için MC'de profil belirsizliği η ~ N(0; 0,3) olarak taşınır.
   - Anahtar: ½ düz + ½ (İYİ/Zafer/MHP) donör.
   - Yurt dışı oyları sandalyesi 0 olan 88. birim olarak modellenir; baraj toplam üzerinden hesaplanır.
   - 5 Aralık anket ortalamasıyla: P(İYİ ≥ %7) ≈ 0,63, P(CHP ≥ %7) ≈ 0,27, P(AKP+MHP ≥ 301) ≈ 0,55. Çoğunluk büyük ölçüde baraj sonuçlarına bağlı.

---

## 1. Veri incelemesi (`liberbey.csv`)

| Kontrol | Bulgu |
|---|---|
| Satır | 975 ilçe satırı, 81 il. Yurt dışı / gümrük satırı **yok**. |
| 2023 yüzdeleri | 10 parti sütunu, toplam ≤ %99,64. Kalan (≈%0,4–1,8) diğer partiler ve bağımsızlar ("DİĞER" olarak türetildi). |
| 2018 yüzdeleri | 8 parti, toplam çoğunlukla %100 (bazı ilçeler %87–99; diğerleri ve bağımsızlar). |
| Eksik / bozuk | Hakkari **Derecik**: 2018 verisi yok (2018'de kuruldu). Samsun **19 Mayıs**: 2023 satırında parti yüzdesi yok. 2018 satırının adı Excel tarafından "19-May"e çevrilmiş, geçerli oy sayısı **50.059.249** (ülke toplamı gibi, hatalı). Üç satır da analizden çıkarıldı. |
| Ad uyumsuzluğu | 2018 "EYÜP" = 2023 "EYÜPSULTAN" (birleştirildi). |
| Ulusal (yurt içi) | Oy ağırlıklı 2023: AKP 35,27; CHP 25,39; MHP 10,03; İYİ 9,89; YSP 8,81; YRP 2,87; Zafer 2,27; TİP 1,72; BBP 1,01; Memleket 0,93. Resmî *toplam* AKP 35,62, fark yurt dışı oylarından. |
| 2023 tuhaflıkları | CHP adaylarının İYİ listesinden girdiği 7 il veride CHP < %3 olarak görünüyor: **Aksaray, Bayburt, Bitlis, Çankırı, Gümüşhane, Muş, Yozgat**. |
| Sandalye motoru doğrulaması | 2023 bölge paylarıyla parti düzeyi D'Hondt: AKP 266, CHP 168, YSP 62, MHP 51, İYİ 44, YRP 5, TİP 4. Resmî: 268 / 169 / 61 / 50 / 43 / 5 / 4. Bölge bazında 3 sandalye farkı, hepsi ≤0,5 puanlık son sandalye yarışı. Muhtemel sebep: ilçe verisinde bazı sandık türlerinin (cezaevi, seyyar) eksik olması. **Simülatör tabanı için YSK'nın seçim bölgesi toplamları kullanılmalı.** |

Bölünmüş iller (ilçe → bölge eşlemesi, `backtest.py` içinde):

- **İstanbul I** (35): Anadolu yakası, 14 ilçe.
- **İstanbul II** (27): Bayrampaşa, Beşiktaş, Beyoğlu, Esenler, Eyüpsultan, Fatih, Gaziosmanpaşa, Kağıthane, Sarıyer, Sultangazi, Şişli, Zeytinburnu.
- **İstanbul III** (36): kalan 13 Avrupa yakası ilçesi.
- **Ankara I** (13): Bala, Çankaya, Elmadağ, Evren, Gölbaşı, Haymana, Mamak, Polatlı, Şereflikoçhisar.
- **Ankara II** (11): Akyurt, Altındağ, Çamlıdere, Çubuk, Güdül, Kahramankazan, Kalecik, Keçiören, Kızılcahamam, Pursaklar.
- **Ankara III** (12): Ayaş, Beypazarı, Etimesgut, Nallıhan, Sincan, Yenimahalle.
- **İzmir I** (14): Balçova, Buca, Çeşme, Gaziemir, Güzelbahçe, Karabağlar, Karaburun, Konak, Menderes, Narlıdere, Seferihisar, Selçuk, Torbalı, Urla.
- **İzmir II** (14): kalan 16 ilçe, Kemalpaşa dahil.
- **Bursa I** (10): Osmangazi, Nilüfer, Karacabey, Mustafakemalpaşa, Büyükorhan, Orhaneli.
- **Bursa II** (10): kalan 11 ilçe.

Kemalpaşa'yı İzmir II'ye koymak dışlama yoluyla verilmiş bir karar. Sandalye doğrulamasında İzmir'in iki bölgesi de resmî sonuçla birebir tuttu. 87 bölgenin sandalye sayıları Wikipedia / Resmî Gazete 05.04.2022 YSK kararından alındı (toplam 600).

---

## 2. Literatür ve uygulama taraması

| Yöntem | Formül (bölge i, parti k; B = eski ulusal, T = yeni ulusal) | Artı | Eksi | Kim kullanıyor |
|---|---|---|---|---|
| **Tekdüze salınım (UNS)** | p'ᵢₖ = pᵢₖ + (Tₖ − Bₖ) | Basit; İngiltere'de uzun süre "şaşırtıcı derecede iyi" | Negatif pay üretir, küçük partide saçmalar | Klasik İngiliz pratiği ([Wikipedia: Uniform national swing](https://en.wikipedia.org/wiki/Uniform_national_swing)); 2010 retrospektifinde oransal ondan iyi çıkmadı ([538 UK forecasting retrospective](https://fivethirtyeight.com/features/uk-forecasting-retrospective)) |
| **Oransal (ratio) salınım** | p'ᵢₖ ∝ pᵢₖ · Tₖ/Bₖ | Asla negatif değil | Güçlü olduğu yerde çok kaybettirir; sıfırdan büyüyemez | [imer.av.tr simülatörü](https://imer.av.tr/istatistikler/secim-simulatoru) (varsayılan), Çilekağacı 2015 simülatörü; [Mark Pack karşılaştırması](https://markpack.org.uk/7556/uniform-versus-proportional-swing-which-is-best) belirgin üstünlük bulmuyor |
| **ALR / çok terimli log-oran kayması** | log(p'ᵢₖ/p'ᵢᵣ) = log(pᵢₖ/pᵢᵣ) + δₖ, ulusal tutacak şekilde δ | Simpleks içinde kalır, matematiksel olarak temiz; kalibre edilmiş oransal salınımla **aynı şey** | Oransal ile aynı zaaflar | ALR tabanlı İngiliz projeksiyon aracı ([örnek](https://hibasameen.github.io/election-projections/)) |
| **İkili logit kayması** | logit p'ᵢₖ = logit pᵢₖ + δₖ, sonra normalize | Güçlü bölgede de zayıf bölgede de sınırlar içinde | Normalize edince ulusal tutmaz, iterasyon gerekir | Literatürde "logit swing" olarak dağınık |
| **Transition Model (TM)** | Kaybeden: p'ᵢⱼ = pᵢⱼ·Tⱼ/Bⱼ. Kazanan: kaybedilen havuz Lᵢ, kazançlarla orantılı paylaşılır | Pozitif; ulusal tam tutar; seçmen akışı yorumu | Kazananın kendi coğrafyası dikkate alınmaz (bkz. §7.3) | Electoral Calculus 2004–2007 ([yöntem notu](https://www.electoralcalculus.co.uk/blogs/newmodel.html)) |
| **Strong Transition Model (Baxter 2007)** | Her partinin oyu "güçlü" (%α=20 üstü) ve "zayıf" diye ayrılır; önce zayıflar kaçar | Kalelerde çöküşü yumuşatır | Türkiye 2023'te ters yönde çalıştı: AKP kalelerinde *daha çok* kaybetti | Electoral Calculus 2007–2017 ([STM, arşiv](http://web.archive.org/web/20201113232309/https://www.electoralcalculus.co.uk/strongmodel.html)) |
| **Regresyon / MRP / hiyerarşik** | Bölge payı ~ demografi + geçmiş oy + bölge etkisi | Yerel farklılıkları yakalar | Demografik veri, eğitim ve anket mikro verisi gerekir | Electoral Calculus 2017 sonrası "modern regresyon"; İngiltere'de MRP ([Hanretty](https://www.chrishanretty.co.uk/posts/changing_consty_fx/)); ulusal ve bölge anketlerini birleştiren model ([Hanretty, Lauderdale & Vivyan 2016](https://researchonline.lse.ac.uk/id/eprint/65213)) |
| **Ekolojik çıkarım (EI)** | Toplu sonuçlardan j→k geçiş oranları (Rosen ve ark. 2001 hiyerarşik multinomial-Dirichlet) | Akış matrisi üretir; TM'ye doğrudan girdi olabilir | Varsayımlara dayalı | Çilekağacı (bkz. §8) |
| **Korelasyonlu hata yapısı** | Ulusal hata + bölgesel/eyalet korelasyonları, simülasyonla | Kalibre olasılıklar | Parametre seçimi zor | The Economist ABD modeli ([Heidemanns, Gelman & Morris 2020](https://sites.stat.columbia.edu/gelman/research/published/hdsr_forecasting.pdf)) |
| **İspanya (D'Hondt, il bazlı)** | Anket → il payı → D'Hondt; CIS il bazlı tahmin yapıyor | Türkiye ile en benzer sistem | Küçük illerde büyük sapma | [CIS teknik raporu (örnek)](https://www.cis.es/documents/d/guest/3558_informetecnico_estimacionPreAndalucia); [Delicado ve ark. (Redalyc)](https://www.redalyc.org/pdf/997/99717909007.pdf); [Lancaster EPOP 2013 sunumu](https://www.lancaster.ac.uk/fass/events/epop2013/docs/SLIDES.%20A%20statistical%20model%20to%20transform%20election%20poll%20proportions%20into%20representatives.%20The%20Spanish%20case.pdf) |

**Türk uygulamaları:**

- **[imer.av.tr seçim simülatörü](https://imer.av.tr/istatistikler/secim-simulatoru)**
  - 2023 bölge tabanını kullanıyor; oransal (varsayılan) ve tekdüze salınım seçenekleri var.
  - 2023'te verisi olmayan partileri (Yeni Parti, Yeni Yol, HÜDA PAR, Saadet) **her bölgeye eşit** dağıtıyor.
  - Parti düzeyi D'Hondt ve ittifak barajı uyguluyor; baraj taraması var; MC yok.
  - 2023'ü 596/600 doğru üretiyor.
- **Çilekağacı**: ayrıntılar §8'de.
- Anket doğruluğu: [Aydaş 2020, Sabancı Ü. tezi](https://research.sabanciuniv.edu/id/eprint/41396/) 2011–2019 arası 374 anketi inceliyor. Hataların sık sık beyan edilen marjları aştığını ve ağırlıklı toplulaştırmanın yardımcı olduğunu buluyor.
- Uluslararası referans: [Jennings & Wlezien 2018](https://eprints.soton.ac.uk/421260/1/JenningsWlezien_PollingErrors.pdf), 45 ülke, 351 seçim, anket hatası zamanla artmıyor.

**Not (bağlam).** tr.wikipedia "TBMM 28. dönem milletvekilleri listesi" sayfasında 2026 itibarıyla bazı değişiklikler görünüyor: "Yeni Parti (2026)" 90 milletvekiliyle ana muhalefet, CHP 43, "Yeni Yol" 20. Koordinatör de mutlak butlan kararı sonrası YEP'in kurulduğunu bildirdi. Simülatörün *2023'te hiç olmayan büyük partilerle* çalışması gerekiyor. Yeni parti ve bölünme mekanizması (§5.2–5.3, §7) bu yüzden kritik. Bu gelişmeleri bağımsız olarak doğrulamadım.

---

## 3. Geri test tasarımı

- **Girdi:** 2018 ilçe sonuçları (2018 geçerli oy ağırlıkları) ve **gerçek 2023 ulusal payları** (aynı veriden, yurt içi). Böylece yalnızca *coğrafi dağıtım hatası* ölçülüyor.
- **Çıktı:** 87 bölge (ve 81 il) için 2023 payları; MAE / RMSE (puan, ağırlıksız). Sandalye karşılaştırması: aynı kurallarla gerçek 2023 bölge paylarından hesaplanan sandalyelere göre "yanlış dağıtılan sandalye" = Σ|Δ|/2, %7 baraj, parti düzeyi D'Hondt.
- **Kalibrasyon:** UNS ve logit gibi doğrusal olmayan yöntemler, kırpma ve normalizasyon sonrası ulusal tutacak şekilde iteratif kalibre edildi. "Naif" sürümler de raporlandı.
- **Blok şemaları:**
  - **A (5 blok):** AKP, MHP, MİLLET (2018: CHP+İYİ+SP; 2023: CHP+İYİ), HDP→YSP+TİP, DİĞER (2018: VP, HÜDA-PAR, diğer; 2023: YRP, BBP, Zafer, Memleket, diğer). Brifingteki "CHP+İYİ birleştir" önerisi.
  - **B (6 blok, gerçekçi):** CHP ve İYİ ayrı; SP 2018 → CHP (Saadet 2023'te CHP listesinde). CHP-İYİ listesi olan 7 il pay metriklerinden çıkarıldı.
  - **C (4 blok):** DİĞER çıkarılıp yeniden normalize. Yalnız yerleşik partilerin salınım geometrisi.
  - **P (Cumhurbaşkanlığı 1. tur):** Erdoğan / diğerleri, 2018→2023. İkinci, bağımsız bir veri noktası.
- **Uyarı:** Tek seçim çifti (5 yıl, deprem ve yeni partiler dahil). Sonuçlar yön gösterici, kesin değil.

Betikler: `backtest.py` (ana), `mc_params.py` (MC kalibrasyonu ve referans MC), `scenario_demo.py`, `seats_check.py` + `official_seats.py` + `compare_seats.py` (sandalye motoru doğrulaması). Çıktılar `*_output.txt` dosyalarında.

---

## 4. Geri test sonuçları

### 4.1 Şema B (6 blok, CHP/İYİ ayrı): 87 bölge, MAE/RMSE puan

| Yöntem | AKP | MHP | CHP | İYİ | HDP(YSP+TİP) | DİĞER | **Ort. MAE / RMSE** | **Yanlış sandalye** | Ulusal sandalye farkı |
|---|---|---|---|---|---|---|---|---|---|
| Sabit (2018 aynen) | 7,69 | 2,66 | 2,99 | 2,08 | 1,72 | 7,75 | 4,15 / 5,62 | 56 | AKP +31, CHP −31 |
| Düz (her yere ulusal pay) | 6,63 | 5,13 | 8,16 | 4,20 | 12,04 | 2,62 | 6,46 / 9,73 | 132 | HDP −17 |
| Tekdüze (UNS) | 3,71 | 2,60 | 2,57 | 2,02 | 1,41 | 2,70 | 2,50 / 3,55 | 43 | HDP +5 |
| Oransal (naif) | 3,55 | 2,55 | 2,86 | 2,03 | 1,80 | 4,98 | 2,96 / 5,05 | 39 | MHP −4, HDP +5 |
| Oransal-kalibre = ALR | 3,69 | 2,53 | 2,88 | 2,01 | 1,93 | 5,05 | 3,02 / 5,13 | 41 | MHP −6, HDP +9 |
| İkili logit | 3,87 | 2,54 | 2,84 | 1,99 | 1,54 | 4,48 | 2,88 / 4,51 | 44 | HDP +9 |
| Karma ½UNS + ½oransal | 3,54 | 2,56 | 2,71 | 2,01 | 1,27 | 3,60 | 2,61 / 3,99 | 44 | HDP +8 |
| Strong Transition (α=20%) | 3,67 | 2,48 | 2,54 | 2,01 | 1,15 | 2,68 | 2,42 / 3,50 | 42 | HDP +4 |
| **Transition Model (EC) = Akış θ=0** | **2,58** | **2,45** | **2,48** | 2,01 | **0,98** | **2,25** | **2,13 / 3,15** | **36** | AKP +4, MHP −6 |
| Akış θ=0,5 | 2,67 | 2,46 | 2,65 | 2,01 | 1,04 | 2,53 | 2,23 / 3,31 | 37 | |
| Akış θ=1 | 2,96 | 2,48 | 2,79 | 2,01 | 1,15 | 2,96 | 2,39 / 3,67 | 40 | |

(İYİ'nin ulusal payı neredeyse sabit kaldığı için, 10,1→9,9, tüm yöntemlerde aynı sonucu verdi.)

### 4.2 Diğer şemalar (ortalama MAE / RMSE; yanlış sandalye)

| Yöntem | A (5 blok, bölge) | A (il düzeyi) | A (ilçede uygula → bölgeye topla) | C (4 yerleşik blok) | P (CB 1. tur) |
|---|---|---|---|---|---|
| UNS (kalibre) | 2,58 / 3,69; 26 | 2,66 / 3,79 | 2,57 / 3,68 | 2,33 / 3,60; 22 | 1,56 / 1,87 |
| Oransal-ALR | 3,19 / 5,43; 27 | 3,29 / 5,59 | 3,16 / 5,35 | 2,41 / 3,62; 24 | 1,56 / 1,87 |
| İkili logit | 3,03 / 4,78; 27 | 3,12 / 4,91 | 2,99 / 4,71 | 2,39 / 3,62; 24 | 1,56 / 1,87 |
| Karma | 2,70 / 4,18; 26 | 2,78 / 4,30 | 2,69 / 4,16 | 2,34 / 3,58; 23 | 1,55 / 1,86 |
| STM | 2,49 / 3,65; 26 | 2,56 / 3,74 | 2,46 / 3,61 | 2,32 / 3,58; 23 | 1,55 / 1,87 |
| **TM (akış θ=0)** | **2,18 / 3,29; 23** | **2,24 / 3,38** | 2,18 / 3,29 | **2,19 / 3,45**; 23 | **1,34 / 1,62** |

Çıkarımlar:

1. **TM her şemada pay hatasında birinci.** Sandalyede birinci ya da birinciyle berabere (C'de UNS 22, TM 23).
2. Oransal ve ALR, büyüyen küçük blokta (DİĞER %0,7 → %8,9) çöküyor; sıfıra yakın tabandan büyüyemiyor. Bu bir gerçek dünya senaryosu: YRP ve Zafer 2023'te yeniydi.
3. **İlçe düzeyinde uygulamak kazandırmıyor** (2,18 → 2,18). Simülatör doğrudan 87 bölge düzeyinde çalışabilir.
4. **Salınım şekli** (Δpay = a + b·baz). Gözlenen eğimler:

   | Parti | b (gözlenen) | b (oransal beklentisi) |
   |---|---|---|
   | AKP | −0,31 | −0,17 |
   | MİLLET | −0,10 | +0,03 |
   | HDP | −0,08 | −0,09 |

   - AKP güçlü olduğu yerde oransaldan **da** fazla kaybetti. YRP ve deprem bölgesi bunu açıklıyor ve TM'nin "kayıp oransal, kazanç kaybedenin olduğu yere" yapısıyla örtüşüyor.
   - MİLLET zayıf olduğu yerde daha çok kazandı (ortalamaya dönüş).
   - HDP oransal kaybetti.
   - STM (kalede korunma) Türkiye'de ters çalıştı.
5. **Sandalye farkları yöntemler arasında dar** (B'de 36–44, C'de 22–24). Pay hatasının çoğu, hiçbir deterministik yöntemin yakalayamadığı bölgesel ve yerel şoklardan geliyor; MHP'de tüm yöntemler ~2,5 puan hata verdi. Bu yüzden **MC katmanı yöntem seçiminden daha önemli.**

---

## 5. Yeni, birleşen, bölünen ve küçük partiler

### 5.1 Ampirik deney: 2023'ün yeni partilerini 2018 "donör" profillerinden tahmin

87 bölge MAE (puan); düz = her bölgede ulusal pay.

| Parti (ulusal) | Düz | En iyi donör profili | Kök-büzülmüş / ½ düz + ½ profil | Kötü donör |
|---|---|---|---|---|
| YRP (2,87) | 1,37 | AKP-logit **1,00**; AKP-oransal 1,06; SP 1,12 | 1,18–1,19 | HÜDA-PAR 2,92 |
| Zafer (2,28) | 0,90 | İYİ-oransal 0,81 | CHP-kök **0,72**; İYİ-kök 0,77 | MHP 1,30 |
| Memleket (0,93) | 0,30 | CHP-oransal 0,32 | ½ düz + ½ CHP **0,21** | – |
| BBP (1,00) | 0,59 | AKP-oransal **0,52** | 0,54 | – |
| TİP (1,72) | 1,52 | CHP-logit **1,07** | 1,27 | HDP 2,08 (ittifak içi liste koordinasyonu) |

**Sonuç.** Düz dağıtım güvenli ama zayıf. Doğru donör %10–35 kazandırıyor; yanlış donör düz dağıtımdan da kötü. Simülatör varsayılanı **½ düz + ½ donör profili** olmalı (karışım ağırlığı kullanıcı ayarlı). Bu karışım hiçbir testte düzden belirgin şekilde kötü çıkmadı ve çoğunda daha iyi oldu.

### 5.2 Akış çerçevesinde uygulama (formüller §7'de)

- **Yeni parti N:** Kullanıcı ulusal hedef T_N ve "nereden oy alıyor" ağırlıklarını verir: ω₀ (herkesten eşit oranda, yani düz) ve ωⱼ (donör j). N'nin bölge payı:
  `p_iN = T_N · [ω₀ + Σⱼ ωⱼ · p_ij / B_j]`
  Bu oylar donörlerden orantılı olarak düşülür. Ulusal tutarlılık otomatik.
  Önerilen hazır donör listesi (2023 tabanından):
  - Yeni Parti (2026) / CHP kökenli bölünme → CHP
  - DEVA / Gelecek → AKP (+ düz)
  - Saadet → YRP + AKP
  - HÜDA-PAR → 2018 HÜDA-PAR profili
  - Yeni sağ / milliyetçi parti → İYİ + Zafer
- **Birleşme M = j ∪ k:** `p_iM = p_ij + p_ik`, `B_M = B_j + B_k`. Kullanıcı birleşik hedefi toplamdan düşük girerse ikinci aşama (TM) kaybı oransal dağıtır.
- **Bölünme (P → P₁ + P₂, oran φ):** Varsayılan `p_iP₁ = φ · p_iP`, bölgeden bağımsız. İsteğe bağlı bir yakınlık profili a_i ile: `p_iP₁ = p_iP · min(0,98; φ · a_i/ā)`, ulusal φ'ye yeniden ölçeklenir. Örnek: İYİ'den kopan bir partinin MHP 2018 profiline benzemesi.
- **2023'teki ortak listelerin ayrıştırılması (taban temizliği):**
  - 7 ilde İYİ listesi CHP oylarını içeriyor. Öneri: `CHP_i = İYİ_list_i · CHP2018_i / (CHP2018_i + İYİ2018_i)`; kalan İYİ.
  - CHP listesindeki DEVA / Gelecek / Saadet ve AKP listesindeki HÜDA-PAR / DSP ayrı istenirse, yukarıdaki "yeni parti" mekanizmasıyla ilgili listeden donör akışı olarak çıkarılır. Saadet için SP 2018, HÜDA-PAR için HÜDA-PAR 2018 profili.
- **Sıfıra yakın küçük partiler:**
  - Oransal ve ALR sıfırdan büyütemez (geri testte DİĞER bloğunda MAE 5,0 vs TM 2,3).
  - Akış modelinde kazanan parti, kaybedenlerin yerel havuzundan beslendiği için sıfırdan büyüyebilir.
  - Bölgesel olarak yoğun küçük partilerde (CV > 1: YSP/DEM 1,68; TİP 1,86; BBP 1,18) bu, kazancı yanlış coğrafyaya yayabilir. Örnek: DEM +3 puan senaryosunda Rize'de %0,3 → %4,9. Bunun için §7.3'teki yakınlık üssü θ veya açık bir profil kullanılmalı.

### 5.3 2026 durumu: CHP bölünmesi (YEP + CHP), Anahtar Parti, baraj ve yurt dışı oyları

Koordinatörden gelen bağlamı bağımsız olarak doğrulamadım. Mutlak butlan kararı sonrası Özgür Özel 24.07.2026'da Yeni Parti'yi (YEP) kurdu. 5 Aralık 2026 Kalman anket ortalaması (yurt içi): AKP 29,9; YEP 23,5; DEM 9,2; MHP 7,6; İYİ 7,6; CHP (Kılıçdaroğlu) 6,4; Zafer 3,9; Anahtar 3,4; YRP 2,9; TİP 1,6; diğer 4,2. Prototip: `scenario_2026.py`, çıktısı `scenario_2026_output.txt`.

**(a) YEP ve kalan CHP'nin coğrafyası.**

- Kamuya açık, güvenilir bölgesel kırılım bulamadım. Aramada yalnız ulusal anketler ve eski (bölünme öncesi) tek bölgeli tablolar çıktı. Bir anketin "YEP 32 ilde birinci" iddiası tarihsiz ve doğrulanamaz.
- Bu yüzden varsayılan: **ikisi de CHP-2023 coğrafyasını paylaşır.** Bölünme oranı φ = T_YEP/(T_YEP+T_CHP) = 0,786, her bölgede aynı: `p_i,YEP = φ_i · p_i,CHP23` ve `p_i,CHP' = (1−φ_i) · p_i,CHP23`. Bunun üzerine ikinci aşama (akış) ulusal hedefleri tutturur.
- Profil belirsizliği bir **MC parametresi** olarak eklenir: `φ_i ∝ φ · (p_i,CHP23 / B_CHP)^η`, ulusal φ'ye yeniden ölçekli; her turda **η ~ N(0; 0,3)**. η > 0 ise YEP CHP kalelerinde (sahil, metropol) görece güçlü, η < 0 ise tersi.
- Kullanıcıya isteğe bağlı bir "eğim profili" seçeneği de verilmeli. Örnekler:
  - YEP için 2024 yerel seçim CHP büyümesi `CHP2024_i/CHP2023_i` (İmamoğlu/Özel dönemi genişlemesinin göstergesi). Elimizdeki veride yok, YSK'dan alınmalı.
  - Kalan CHP için Alevi nüfus yoğunluğu veya Kılıçdaroğlu'nun memleketi Tunceli.
- Bunlar kanıt değil, hipotez. Anketlerden bölgesel kırılım (NUTS-1 tabloları) geldikçe doğrudan profil olarak kullanılmalı.
- Merkez senaryoda (η = 0), örnek YEP / CHP payları:

  | Bölge | YEP | CHP |
  |---|---|---|
  | İzmir II | 34,0 | 9,3 |
  | Ankara I | 35,5 | 9,7 |
  | İstanbul I | 27,9 | 7,6 |
  | Konya | 15,2 | 4,1 |
  | Tunceli | 26,3 | 7,2 |

**(b) Anahtar Parti (2023'te girmedi).** Yeni parti mekanizması kullanılır: ½ düz + ½ donör, donörler İYİ 0,30, Zafer 0,10, MHP 0,10. Bu, Zafer deneyinde İYİ profilinin işe yaramasına ve partinin İYİ kökenli kadrosuna dayanan bir varsayım. Coğrafi gürültü sınıfı "küçük/yeni" (σ_reg 0,30, σ_dist 0,50). %3,4'te barajın çok altında olduğu için sandalye sonucuna etkisi yalnız ittifaka girerse önemli.

**(c) Barajdaki partiler: MHP, İYİ, CHP (~%6–8).**

- Sandalye dağılımını en çok belirleyen değişken baraj. MC her turda barajı **yeniden** değerlendirir, olasılık doğrudan raporlanır.
- MHP Cumhur ittifakındaysa ittifak toplamıyla her durumda geçer. Tek başına girerse olasılık aşağıdaki gibi ~0,6–0,7.
- Yalnız ulusal katman için P(≥%7, toplam oy üzerinden):

  | a (ulusal σ katsayısı) | σ (%7,6'lık parti için) | P(İYİ ≥ 7) | P(MHP tek başına ≥ 7) | P(CHP ≥ 7) |
  |---|---|---|---|---|
  | 0,035 (düşük) | ≈0,9 puan | 0,68 | 0,72 | 0,21 |
  | **0,05 (önerilen)** | ≈1,3 puan | **0,63** | 0,67 | **0,27** |
  | 0,07 (yüksek) | ≈1,9 puan | 0,57 | 0,62 | 0,31 |

- Tam MC (800 tur; Cumhur = AKP + MHP, diğerleri tek başına):

  | Parti | Medyan sandalye (%5–95) | P(>0 sandalye) |
  |---|---|---|
  | AKP | 260 (215–312) | |
  | YEP | 183 (151–219) | |
  | DEM | 72 (52–92) | 0,95 |
  | MHP | 42 (22–68) | |
  | İYİ | 38 (0–59) | 0,62 |
  | CHP | 0 (0–41) | 0,27 |

  P(AKP+MHP ≥ 301) = 0,55; ≥360 = 0,06; ≥400 = 0,01.
- **Sonuç: bu senaryoda sandalye çoğunluğu neredeyse tamamen İYİ ve CHP'nin barajı geçip geçmemesine bağlı.** Simülatör arayüzünde "baraj olasılıkları" ve "baraja koşullu sandalye" (ör. İYİ geçerse / geçmezse) gösterilmeli.
- Anket hatası tarihçesi (MHP 2018'de −4,2, 2023'te −2,8 eksik ölçüldü) a = 0,05'in barajdaki partiler için **iyimser** olabileceğini gösteriyor. Belirsizlik ayarı bu yüzden önemli.

**(d) Yurt dışı ve gümrük oyları.**

- Geçerli oyun ≈%3,3'ü. Baraja sayılır, **seçim bölgesi sandalyesi seçmez** (2839 s.K.).
- Önerilen işleyiş:
  1. Kullanıcı girdisi varsayılan olarak **yurt içi** paydır, çünkü anketler yurt içi örneklem. "Toplam" seçeneği de sunulur.
  2. Yurt dışı, ağırlığı α ≈ 0,033 ve **sandalyesi 0** olan 88. bir birim olarak taban veride tutulur. Payları YSK'nın 2023 yurt dışı tablosundan alınır; projeksiyonu aynı akış / oransal güncellemeyle yapılır (bölünme, yeni parti adımları dahil).
  3. Baraj **toplam** üzerinden: `T_tot,k = (1−α)·T_dom,k + α·T_abroad,k`. Kullanıcı toplam girerse `T_dom = (T_tot − α·T_abroad)/(1−α)`.
  4. D'Hondt yalnızca 87 yurt içi bölgede.
- 2023 yurt dışı payları elimizdeki CSV'de yok. Prototipte yurt içi ve toplam YSK yüzdelerinden geri çözülmüş **kaba** değerler kullandım (AKP ≈44, CHP ≈24, MHP ≈11, YSP ≈10, İYİ ≈3,5; yuvarlama yüzünden ±birkaç puan belirsiz). Gerçek uygulamada YSK tablosu kullanılmalı.
- Etkisi küçük ama barajda belirleyici olabilir. İYİ'nin yurt dışı payı düşük (~%3) olduğu için yurt içi %7,58 toplamda %7,43'e iniyor. İYİ'nin toplamda %7'yi geçmesi için yurt içinde ≈%7,1–7,15 gerekiyor. Yurt dışında güçlü partilerde (AKP, MHP) ters yönde küçük bir etki var.

---

## 6. Monte Carlo hata yapısı

### 6.1 Türk anket hataları (son 4 hafta anket ortalaması − sonuç, puan)

Kaynak: Wikipedia anket sayfaları ham wikitext; yurt içi YSK sonuçlarına göre; 95 anket. Ayrıntı: `results.txt`, `polls_raw.csv`, `compute_errors.py`.

| Seçim (anket sayısı) | AKP | CHP | MHP | HDP/YSP | İYİ | Küçükler | **Hükümet bloğu** |
|---|---|---|---|---|---|---|---|
| Haz. 2015 (18) | +0,8 | +1,9 | +0,2 | −2,4 | – | – | AKP +0,8 |
| Kas. 2015 (22) | **−6,9** | +1,5 | +2,6 | +2,3 | – | – | **−6,9** |
| Haz. 2018 (12) | 0,0 | +2,7 | **−4,2** | −0,1 | +1,2 | SP +0,7 | Cumhur **−4,1** |
| May. 2023 (43) | +1,6 | **+3,6** | −2,8 | +1,1 | +0,1 | YRP −1,6, Zafer −1,0, Memleket +1,1 | Cumhur **−3,2** |

Özet istatistikler:

- ≥%5 partilerde ortalama mutlak hata 2,0 puan, RMS 2,6. Logit ölçeğinde ortalama mutlak 0,15, RMS 0,20.
- Küçük partilerde logit hatası 0,6–0,8.
- Tek tek anketlerin ortalama etrafındaki SD'si ≈ 1,5–3 puan.
- **CHP 4 seçimin 4'ünde fazla ölçüldü** (+1,5 ile +3,6 arası).
- **Hükümet bloğu 4 seçimin 3'ünde eksik ölçüldü** (3–7 puan). Hatalar partiler arası güçlü korelasyonlu.

### 6.2 Bölgesel salınım varyansı (2018→2023, TM artıkları, logit ölçeği)

| Blok | Toplam SD | NUTS-1 bölge SD | Bölge-içi (seçim bölgesi) SD | Puan SD |
|---|---|---|---|---|
| AKP | 0,19 | 0,06–0,08 | 0,18 | ~4,0 |
| MHP | 0,42 | 0,11–0,13 | 0,40 | ~4,3 |
| MİLLET (CHP+İYİ) | 0,15–0,19 | 0,03–0,10 | 0,15–0,17 | ~2,5 |
| HDP (YSP+TİP) | 0,38 | 0,19 | 0,33 | ~1,6 |
| DİĞER (yeni partiler) | 0,41 | 0,25 | 0,34 | ~3,3 |

ALR artıkları arasındaki korelasyonlar küçük (MHP–MİLLET 0,34, diğerleri < 0,15). Parti başına bağımsız gürültü ve ardından normalizasyon yeterli.

En büyük bölgesel sapmalar (ALR yöntemi, logit; artı = parti beklenenden iyi):

- Güneydoğu (TRC): AKP +0,43, MİLLET +0,57, DİĞER −1,45. HÜDA-PAR'ın AKP listesine geçmesi yansıyor.
- Batı Karadeniz (TR8): HDP −0,76.
- Batı Anadolu (TR5): DİĞER +0,62 (YRP).

Yani **bölgesel şoklar gerçek ve parti bazında farklı.** Bu da 12 bölgelik ortak bir etkiyi haklı çıkarıyor.

### 6.3 Önerilen parametreler (log-odds ölçeği)

| Katman | Dağılım | Parametre |
|---|---|---|
| Ulusal, parti | t₅ (birim varyansa ölçekli) | σ_k = min(0,6; a/√(T_k(1−T_k))), **a = 0,05** |
| Ulusal, blok faktörü | t₅, bütün partilerde ortak z₀ | ε_k += s_k · σ_B · z₀; **σ_B = 0,08**; s_k = +1 hükümet bloğu (kullanıcı etiketler), −1 diğerleri, 0 "Diğer" |
| Bölgesel (NUTS-1, 12 bölge) | Normal | σ_reg = **0,08** (T ≥ %20), **0,15** (%5–20), **0,30** (< %5 veya profili tahmini yeni parti) |
| Seçim bölgesi | Normal | σ_dist = **0,18 / 0,35 / 0,50** (aynı sınıflar) |
| İsteğe bağlı sapma düzeltmesi | Sabit kayma | Varsayılan **kapalı**. "Tarihsel anket sapması" seçeneği: CHP −2, hükümet bloğu +2 puan |
| Belirsizlik çarpanı | Kullanıcı ayarlı | Düşük ×0,5 / Orta ×1 / Yüksek ×1,5. Seçime uzaklık için: anket 1–4 hafta önceyse ×1; 1 yıl önceyse ×1,5–2 |

Bu parametrelerle elde edilen ulusal pay SD'leri: AKP 2,9; CHP 2,3; MHP 1,6; İYİ 1,6; YSP 1,5; YRP 1,2; TİP 0,9 puan. Cumhur toplamı SD 3,8, ortalama mutlak 2,9. Tarihsel blok hatası ortalama mutlak ≈ 3,6 (Haz. 2015 dahil 0,8 / 6,9 / 4,1 / 3,2).

**Kapsama kontrolü** (örneklem içi; ulusal pay doğru varsayılarak bölgesel + seçim bölgesi gürültüsü):

| Şema | %80 aralık kapsaması | %95 aralık kapsaması |
|---|---|---|
| Şema A | %81,8 | %91,5 |
| Şema C | %84,5 | %93,4 |

%95'te hafif dar. Kuyruk için seçim bölgesi katmanında da t₅ kullanmak düşünülebilir.

### 6.4 Referans MC (Python prototipi, 600 tur; 2023 tabanı, girdi = 2023 gerçek yurt içi payları)

| Durum | AKP medyan (%5–95) | CHP | MHP | İYİ | YSP | P(Cumhur ≥301 / 360 / 400) |
|---|---|---|---|---|---|---|
| Tam model | 266 (224–300) | 167 (137–197) | 52 (32–74) | 47 (29–68) | 61 (44–75) | 0,80 / 0,07 / 0,007 |
| Yalnız coğrafi gürültü | 264 (258–269) | 167 (162–171) | 52 (48–56) | 47 (43–51) | 61 (58–65) | 1,00 / 0 / 0 |
| CHP +4, AKP −4 | 233 (193–267) | 198 (166–231) | 53 | 47 | 62 | 0,33 / 0,01 / 0 |

Ulusal belirsizlik coğrafi belirsizliği açık ara domine ediyor: AKP ±40 sandalyeye karşı ±6. Gerçek 2023 sonucu (Cumhur 323) tam modelin dağılımı içinde.

---

## 7. Önerilen yöntem: adım adım formüller

**Gösterim:**

- i = 1..87 seçim bölgesi; k, j partiler (K ≤ ~12, "Diğer" dahil).
- wᵢ = 2023 geçerli oy (taban ağırlığı); W = Σwᵢ.
- pᵢₖ = 2023 taban payı (temizlenmiş); B_k = Σᵢ wᵢ pᵢₖ / W.
- T_k = kullanıcı ulusal hedefi (Σ = 1); r(i) = bölge i'nin NUTS-1 bölgesi.

### 7.1 Taban hazırlığı (bir kez)

1. YSK seçim bölgesi düzeyi 2023 sonuçları alınır. Elimizdeki ilçe CSV'si ilçe → bölge eşlemesiyle toplanabilir, ama YSK toplamları tercih edilmeli (§1).
2. CHP-İYİ ortak listesi olan 7 ilde CHP / İYİ ayrıştırması yapılır (§5.2).
3. İstenen ek partiler (DEVA, Gelecek, Saadet, HÜDA-PAR vb.) ayrıştırılır (§5.2).
4. Taban ulusal B_k hesaplanır. Not: kullanıcı payları "ulusal" ise ve yurt dışı oyları da içeriyorsa fark ≈ 0,3 puan. Ya ihmal edilir ya da yurt içi / yurt dışı ayrımı bir sabitle düzeltilir.

### 7.2 Yapısal adım (yeni / birleşen / bölünen partiler)

§5.2'deki formüllerle p⁽¹⁾ᵢₖ ve B⁽¹⁾_k elde edilir. Yeni parti N bu adımda hedefine (T_N) oturur.

### 7.3 Akış (genelleştirilmiş TM) adımı: deterministik merkez projeksiyon

1. **Kazanç ve kayıplar:**
   - G = {k : T_k > B_k}, L = {j : T_j < B_j}
   - g_k = T_k − B_k
   - Γ = Σ_{k∈G} g_k (= Σ_{j∈L} (B_j − T_j))
2. **Ulusal akış matrisi** (varsayılan TM kuralı veya kullanıcı / EI girdisi):
   `F_jk = (B_j − T_j) · g_k / Γ` (j ∈ L, k ∈ G)
   Kullanıcı isterse F'yi kendisi verebilir. Örnek: "AKP'nin kaybı %60 CHP'ye, %40 YRP'ye". Çilekağacı tarzı EI geçiş matrisleri de doğrudan F olarak kullanılabilir. Tek koşul: her k için Σⱼ F_jk − Σⱼ F_kj = T_k − B_k.
3. **Yakınlık:**
   `a_ik = ((p_ik + κ)/(B_k + κ))^θ_k`, κ = 0,02
   - θ_k = 0: saf TM (varsayılan; geri testte en iyisi).
   - Bölgesel yoğun partiler (bölge payı CV > 1, pratikte DEM/YSP, TİP, HÜDA-PAR): **θ = 0,5**.
   - Profil tabanlı yeni partide a_ik = donör profili.
4. **Bölge düzeyi akış** (kapalı form):
   `f_ijk = F_jk · W · p_ij · a_ik / D_jk`, `D_jk = Σ_i w_i p_ij a_ik`
   D_jk tabana bağlıdır; F değişse de aynı kalır. θ=0 iken f_ijk = p_ij · F_jk / B_j, yani tam TM.
5. **Uygulanabilirlik kırpması:** Σ_k f_ijk > 0,98·p_ij ise j'nin i'deki tüm çıkışları orantılı küçültülür. Çok nadir bağlanır; bağlarsa F'yi 2–5 iterasyonla yeniden ölçekle.
6. **Sonuç:** `p'_ik = p_ik + Σ_j f_ijk − Σ_m f_ikm`. Doğrusal olduğu için Σᵢ wᵢ p'ᵢₖ / W = T_k **tam** tutar ve p' ≥ 0.

### 7.4 Monte Carlo turu s = 1..S (S ≈ 5.000)

1. **Ulusal şok:**
   - z₀, z_k ~ t₅ · √(3/5)
   - ε_k = s_k σ_B z₀ + σ_k z_k
   - T^s_k = expit(logit T_k + ε_k), ardından ΣT^s = 1'e normalize
2. **Merkez projeksiyon** T^s ile (§7.3; F yeniden hesaplanır, D_jk önbellekten): p'ᵢₖ.
3. **Coğrafi şok:**
   - u_{r,k} ~ N(0, σ_reg,k), e_{i,k} ~ N(0, σ_dist,k)
   - q_ik = expit(logit p'_ik + u_{r(i),k} + e_{i,k}); p''_ik = q_ik / Σ_m q_im
4. **Yeniden merkezleme** (önerilir; ulusal sonucu T^s'de tutar):
   - 2–3 kez: N_k = Σᵢ wᵢ p''ᵢₖ / W; p''ᵢₖ ← p''ᵢₖ · T^s_k / N_k; satır normalize.
5. **Baraj (m.33):**
   - k uygun ⇔ T^s_tot,k ≥ 0,07 veya (k ittifak A'da ve Σ_{m∈A} T^s_tot,m ≥ 0,07). "Diğer" hiçbir zaman uygun değil.
   - Toplam pay: T_tot = (1−α)·T_dom + α·T_abroad, α ≈ 0,033. Yurt dışı, sandalyesi 0 olan 88. birim olarak aynı adımlarla projekte edilir (§5.3d).
   - Bölünen veya yeni partilerin profil belirsizliği (η) her turda yeniden çekilir (§5.3a).
6. **D'Hondt (m.34, 7393 sonrası):** Her bölgede uygun partilerin **kendi** oy sayıları vᵢₖ = wᵢ p''ᵢₖ üzerinden Sᵢ sandalye dağıtılır. Eşitlikte kura (rastgele).
7. **Kaydet:** Parti ve ittifak sandalyeleri; bölge bazında kazanan ve sandalye. İsteğe bağlı: bölge × parti sandalye histogramı (harita olasılıkları için).

**Raporlanacaklar:**

- Medyan ve %5–95 aralıkları.
- P(blok ≥ 301 / 360 / 400). Hangi partilerin "blok" sayıldığını kullanıcı tanımlar; ittifaklardan bağımsız olarak, örneğin "Cumhur + YRP".
- P(parti barajı geçer).
- Bölge bazında "son sandalye" marjı.

### 7.5 JavaScript uygulama notları

- Tüm diziler `Float64Array` [87 × K] düz bellek olmalı. K ≤ 12 ise bir turda ≈ 87·K² ≈ 12.500 çarpma (akış) + 87·K logit/expit + 600·K D'Hondt karşılaştırması ≈ 30 bin işlem. 5.000 tur ≈ 150 M basit işlem; modern tarayıcıda **0,2–0,5 sn**, Web Worker içinde.
- RNG: tohumlanabilir xoshiro128** veya mulberry32 + Box–Muller (senaryo karşılaştırmasında aynı tohum = ortak rastgele sayılar, farklar daha az gürültülü).
  - t₅ için: z / √(χ²₅/5), χ²₅ = 5 normalin kareleri toplamı.
- D'Hondt: K ≤ 12, S ≤ 36. Her sandalye için max(v_k/(s_k+1)) taraması yeterli; öncelik kuyruğu gerekmez.
- logit / expit için p ∈ [1e−6, 1−1e−6] kırpması.
- Senaryo karşılaştırması: aynı tohumla iki senaryoyu tur tur çalıştır; Δsandalye dağılımını raporla.

```js
// Çekirdek tur (θ=0 kısayolu; θ>0 için a_ik ve D_jk önceden hesaplanır)
function runOnce(T, base, rng, P) {             // base: {w, p[i*K+k], B[k], region[i], seats[i]}
  const K = T.length, I = base.w.length;
  const z0 = t5(rng), Ts = new Float64Array(K);
  let sum = 0;
  for (let k = 0; k < K; k++) {
    const sd = Math.min(0.6, P.a / Math.sqrt(T[k] * (1 - T[k])));
    Ts[k] = expit(logit(T[k]) + P.sB * P.bloc[k] * z0 + sd * t5(rng));
    sum += Ts[k];
  }
  for (let k = 0; k < K; k++) Ts[k] /= sum;
  const p = flowProject(base, Ts, P.theta);      // §7.3, kapalı form
  // coğrafi şok + normalize + yeniden merkezleme
  geoNoise(p, base, Ts, rng, P);
  const elig = threshold(Ts, P.alliances, 0.07);
  return dhondtAll(p, base, elig);               // parti düzeyi D'Hondt
}
```

### 7.6 Neden bu hibrit?

1. **Ampirik olarak en iyi:** Türk 2018→2023 parti ve CB testlerinde en düşük hata.
2. **Gerçekçi yapı:** "Kaybeden orantılı kaybeder, kazanan kaybedenin olduğu yerden alır" yapısı, Türk siyasetinde oyların büyük bloklar arası değil yakın partiler arası akmasıyla uyumlu.
3. **Tek çerçeve:** Yeni parti, bölünme ve birleşme aynı çerçevede çözülüyor.
4. **EI ile uyumlu:** Çilekağacı'nın EI geçiş matrisleri doğrudan girdi olabilir.
5. **Matematiksel garanti:** Pozitiflik ve tam ulusal tutarlılık; iterasyon gerekmiyor (θ=0'da tamamen kapalı form).

---

## 8. Çilekağacı (cilekagaci.com) incelemesi

Kendini "veriye dayalı mühendislik ve tasarım" grubu olarak tanımlayan site. 2010'dan beri seçim analizleri yayımlıyor.

| İçerik | Ne yapıyor | Bizim için çıkarım |
|---|---|---|
| [Seçim Simülatörü 2015](https://cilekagaci.com/2015/04/23/secim-simulatoru-2015/) (araç: `simulator.cilekagaci.com`, Aralık 2026'da alan adı çözülmüyor) | 4 parti (AKP, CHP, MHP, HDP) ulusal payı girilir. "Her partinin oylarının seçim çevrelerine dağılımı önceki seçimdekiyle aynı kalır" varsayımı, yani **oransal salınım**. Haziran 2015 tabanı; %10 baraj; D'Hondt; tahminler URL parametreleriyle paylaşılabiliyor. Kendi uyarıları: büyük oy kaymalarında gerçekçi değil, kesin sonuç vermez. | Paylaşılabilir URL durumu (senaryonun URL'de kodlanması) çok iyi fikir. Oransal salınımın zaafı (§4) bizim geri testimizde de görüldü. |
| [D'Hondt Yöntemi](https://cilekagaci.com/2015/10/29/dhondt-yontemi/) ([EN](https://cilekagaci.com/2015/10/29/dhondt-method/)) | Görsel D'Hondt anlatımı | Simülatörde "bu bölgede son sandalye nasıl gitti" açıklama paneli için iyi örnek. |
| Oy geçişleri serisi: [2011-1](https://cilekagaci.com/2011/06/17/2011-secim-analizleri-1/), [2011-2](https://cilekagaci.com/2011/06/25/2011-secim-analizleri-2/), [2014 CB](https://cilekagaci.com/2014/08/13/2014-cumhurbaskanligi-seciminde-oy-kaymalari/), [2011–2015](https://cilekagaci.com/2015/06/18/2011-ve-2015-genel-secimleri-karsilastirmasi/), [Kasım 2015](https://cilekagaci.com/2015/11/05/kasim-2015-secim-analizi-ve-oy-gecisleri/), [Haziran 2018](https://cilekagaci.com/2018/06/30/haziran-2018-secim-analizi-ve-oy-gecisleri/), [2019 İstanbul (mahalle)](https://cilekagaci.com/2019/06/27/2019-istanbul-yerel-secimleri/), [2024 yerel](https://cilekagaci.com/2024/04/28/2024-yerel-secimleri-ve-oy-gecisleri/) | İlçe düzeyi (İstanbul'da mahalle) **ekolojik çıkarım**: Rosen ve ark. (2001) hiyerarşik multinomial-Dirichlet. Sağlamlık için il düzeyinde ve il sabit etkili regresyonla kontrol ediyorlar. Bulgu örneği (2018): MHP 2015 seçmeninin ~1/3'ü MHP'de kaldı, >1/2'si İYİ'ye geçti; 2015 AKP seçmeninin ~%15'i MHP'ye geçti. 2024'te AKP+MHP ve (2023'te) CHP+İYİ'yi **blok** olarak ele alıyorlar (ortak listeler yüzünden; bizim Şema A ile aynı mantık). 2024'te payları **kayıtlı seçmene** göre hesaplıyorlar ki katılım değişimi görünsün. Güven aralığını bilinçli olarak vermiyorlar ("yanlış kesinlik hissi"). Veri ve kod: [github.com/cilekagaci/secimverisi](https://github.com/cilekagaci/secimverisi). | (1) **EI geçiş matrisleri = bizim akış matrisimiz F.** Kullanıcıya "Çilekağacı 2023→2024 geçişleri" gibi hazır akış senaryoları sunulabilir. (2) "Sandığa gitmeyen" ayrı bir parti gibi modellenirse katılım senaryoları (ör. AKP seçmeninin %9'u evde kalır) aynı çerçevede çalışır; bunun için taban kayıtlı seçmen olmalı. (3) Belirsizliği gösterirken ne içerdiği net yazılmalı (anket hatası, coğrafi hata); "yanlış kesinlik" uyarısı ciddiye alınmalı. |
| Görselleştirme | 2024'te **koroplet yerine il başına pasta grafikleri, geçerli oyla ölçekli** (koroplet alanı çarpıtır ve kazanmayan seçmeni yok sayar gerekçesiyle). Değişim haritaları, saçılım grafikleri (CHP 2023 vs 2024). [2010 "Üç kutuplu Türkiye haritası"](https://cilekagaci.com/2010/09/20/referandum-2010-uc-kutuplu-turkiye-haritasi/) üçlü renk karışımı. | Harita için: (a) **sandalye kartogramı** (her bölge sandalye sayısı kadar altıgen veya kare; İstanbul 98, Bayburt 1); (b) kazanan + marj yerine **parti payı karışık renk** veya küçük çoklu haritalar; (c) MC olasılık haritası (bölgede parti k'nın ≥1 sandalye olasılığı). Meclis için yarım daire (hemicycle) ve 301 / 360 / 400 çizgileri. |

---

## 9. Sınırlamalar ve açık sorular

1. **Tek geri test çifti** (2018→2023) ve bir CB testi. 2015→2018 ilçe verisiyle ikinci bir parti testi yapılmalı. YSK açık verisi veya Çilekağacı GitHub'ı kullanılabilir.
2. TM'nin üstünlüğünün bir kısmı bu çiftin yapısından gelebilir: ana kaybeden AKP, kazananlar AKP'nin olduğu yerde büyüdü. CHP'nin büyük kazandığı bir senaryoda TM, CHP kazancını AKP'nin güçlü olduğu yerlere yazar (Konya 13,4 → 19,2; UNS ile 18,4, ALR ile 16,7). Makul, ama test edilmedi.
3. **θ (bölgesel yakınlık) seçimi** ampirik olarak desteklenmiyor (geri testte θ=0 en iyi, θ=0,5 maliyeti +0,1 puan). DEM gibi partiler için bu bir güvenlik önlemi.
4. **Taban verisi:** İlçe CSV'si 3 sandalyede resmî sonuçtan sapıyor. YSK bölge toplamları ile değiştirilmeli. 7 ildeki CHP/İYİ ayrıştırması varsayıma dayanıyor.
5. **Katılım ve göç** (deprem bölgesi, 2023'te seçmen kaydı taşıma) modellenmiyor. Taban 2023 geçerli oy ağırlıklarıyla sabit.
6. **Bağımsız adaylar** modellenmiyor (2023'te bağımsız seçilen yok).
7. **MC parametreleri** tek seçim çiftinden ve 4 anket döngüsünden. Kapsama örneklem içi, %95'te hafif dar.
8. **Ulusal blok faktörünün** tanımı (hangi partiler "hükümet bloğu") 2026 siyasi haritasında kullanıcıya bırakılmalı.

**Açık sorular (kullanıcıya):**

- Simülatör tabanı için YSK seçim bölgesi düzeyi resmî 2023 verisi temin edilebilir mi, yoksa ilçe CSV'si mi kullanılacak?
- Yeni partiler (Yeni Parti 2026, Yeni Yol vb.) için hazır donör profilleri sunulsun mu, yoksa tamamen kullanıcıya mı bırakılsın?
- Katılım ("sandığa gitmeyen") ayrı kategori olarak modellensin mi? Taban kayıtlı seçmen olmalı.
- Varsayılan belirsizlik seviyesi ve "tarihsel anket sapması" düzeltmesi açık mı kapalı mı olsun?
- 2015→2018 ilçe verisiyle ikinci geri test yapılsın mı?
- YEP / CHP için bölgesel anket kırılımı (NUTS-1 tabloları) veya 2024 yerel seçim il meclisi sonuçları temin edilebilir mi? η belirsizliğini daraltmanın tek yolu bu.
- 2023 yurt dışı parti payları YSK tablosundan alınmalı. Şu an kaba geri çözülmüş değerler kullanılıyor.
- 2026 ittifak yapısı (Cumhur = AKP + MHP mi; muhalefette ittifak var mı) varsayılan olarak ne olsun? Baraj olasılıkları buna çok duyarlı.

---

## 10. Kaynaklar

**Seçim sistemi ve kanun**
- 7393 s.K. metni: https://www.alomaliye.com/2022/04/06/7393-sayili-milletvekili-secimi-kanunu/
- TBB Dergisi, 2022 değişikliklerinin 2023'e etkisi: https://tbbdergisi.barobirlik.org.tr/ViewPDF-secim-kanununda-2022-yilinda-yapilan-degisikliklerin-2023-yili-milletvekili-secimlerine-etkileri-2139
- Bölge sandalye sayıları: https://en.wikipedia.org/wiki/Electoral_system_of_Turkey (YSK kararı, Resmî Gazete 05.04.2022: https://www.resmigazete.gov.tr/eskiler/2022/04/20220405-5.pdf)
- Bölünmüş bölgelerin ilçeleri:
  - https://en.wikipedia.org/wiki/Istanbul_(1st_electoral_district) (ve 2., 3.)
  - https://en.wikipedia.org/wiki/İzmir_(1st_electoral_district) (ve 2.)
  - https://www.cumhuriyet.com.tr/turkiye/ankara-2-bolge-ilceleri-hangileri-ankara-2-bolgeden-kac-milletvekili-cikiyor-akp-chp-tip-ankara-milletvekili-2073170 ; https://www.cumhuriyet.com.tr/siyaset/ankara-3-bolge-ilceleri-hangileri-ankara-3-bolgeden-kac-milletvekili-cikiyor-akp-chp-tip-ankara-milletvekili-2073180 ; https://www.cumhuriyet.com.tr/siyaset/ankara-1-bolge-ilceleri-hangileri-ankara-1-bolgeden-kac-milletvekili-cikiyor-2072925
  - https://www.ntv.com.tr/2023-secim/bursa-1-ve-2-bolge-neresi-hangi-ilceler-bursa-1-ve-2-bolge-ilceleri,nHruNzn1QkqQymVuIlNQLw
- Resmî 2023 bölge sandalyeleri (doğrulama): https://tr.wikipedia.org/wiki/TBMM_28._dönem_milletvekilleri_listesi

**Yöntem literatürü**
- Electoral Calculus, Strong Transition Model (2007, arşiv): http://web.archive.org/web/20201113232309/https://www.electoralcalculus.co.uk/strongmodel.html
- Electoral Calculus, model tarihçesi ve Transition Model: https://www.electoralcalculus.co.uk/blogs/newmodel.html ; Lib Dem geçiş analizi: https://www.electoralcalculus.co.uk/blogs/libdemtransition.html
- Uniform national swing: https://en.wikipedia.org/wiki/Uniform_national_swing
- Mark Pack, UNS vs oransal: https://markpack.org.uk/7556/uniform-versus-proportional-swing-which-is-best
- FiveThirtyEight, UK 2010 retrospektif: https://fivethirtyeight.com/features/uk-forecasting-retrospective
- Hanretty, MRP ve UNS: https://www.chrishanretty.co.uk/posts/changing_consty_fx/
- Hanretty, Lauderdale & Vivyan (2016), *Electoral Studies*: https://researchonline.lse.ac.uk/id/eprint/65213
- ALR uzayında projeksiyon aracı: https://hibasameen.github.io/election-projections/
- Heidemanns, Gelman & Morris (2020), HDSR: https://sites.stat.columbia.edu/gelman/research/published/hdsr_forecasting.pdf
- Jennings & Wlezien (2018), *Nature Human Behaviour*: https://eprints.soton.ac.uk/421260/1/JenningsWlezien_PollingErrors.pdf
- İspanya: CIS https://www.cis.es/documents/d/guest/3558_informetecnico_estimacionPreAndalucia ; Delicado ve ark. https://www.redalyc.org/pdf/997/99717909007.pdf ; EPOP 2013 https://www.lancaster.ac.uk/fass/events/epop2013/docs/

**Türkiye anket verisi ve analizler**
- https://en.wikipedia.org/wiki/Opinion_polling_for_the_June_2015_Turkish_general_election
- https://en.wikipedia.org/wiki/Opinion_polling_for_the_November_2015_Turkish_general_election
- https://en.wikipedia.org/wiki/Opinion_polling_for_the_2018_Turkish_general_election
- https://en.wikipedia.org/wiki/Opinion_polling_for_the_2023_Turkish_parliamentary_election
- https://tr.wikipedia.org/wiki/2023_Türkiye_genel_seçimleri ; https://tr.wikipedia.org/wiki/2018_Türkiye_genel_seçimleri
- Aydaş (2020): https://research.sabanciuniv.edu/id/eprint/41396/
- Al-Monitor 2015: https://www.al-monitor.com/originals/2015/11/turkey-elections-pollsters-hit-bottom-polling-companies.html
- Daily Sabah 2018: https://www.dailysabah.com/elections/2018/06/26/pollsters-failed-to-predict-mhps-success
- Al Jazeera 2023: https://www.aljazeera.com/news/2023/5/15/erdogan-defies-politicised-polls-in-turkey-election
- Türk simülatörü örneği: https://imer.av.tr/istatistikler/secim-simulatoru
- Çilekağacı: §8'deki bağlantılar; https://github.com/cilekagaci/secimverisi

---

## 11. Dosyalar (`/private/tmp/claude-501/s/833665972157/scratchpad/research/`)

| Dosya | İçerik |
|---|---|
| `backtest.py` | Veri yükleme ve temizleme, bölge eşlemesi, 13 yöntem, D'Hondt (parti ve ittifak modu), metrikler, yeni parti deneyi, artık ayrıştırması. `python3 -I backtest.py <csv>` ve `... <csv> extra` |
| `backtest_output.txt`, `backtest_output_extra.txt` | Şema A, B (ana) ve C, P çıktıları |
| `mc_params.py`, `mc_params_output.txt` | Coğrafi yoğunlaşma (CV), sandalye motoru doğrulaması, artık SD'leri, kapsama testi, referans MC |
| `scenario_demo.py`, `scenario_demo_output.txt` | θ etkisinin gösterimi (DEM +3 ve CHP +5 senaryoları) |
| `scenario_2026.py`, `scenario_2026_output.txt` | 2026 senaryosu: CHP→YEP+CHP bölünmesi (η profil belirsizliği), Anahtar tohumlama, yurt dışı birimi, baraj duyarlılığı, tam MC |
| `seats_check.py`, `official_seats.py`, `compare_seats.py`, `official_seats_output.txt` | 2023 resmî bölge sandalyeleriyle motor karşılaştırması (597/600) |
| `extract_polls.py`, `compute_errors.py`, `polls_raw.csv`, `polls_all.csv`, `results.txt`, `raw/` | Anket hatası analizi (2015–2023) |
