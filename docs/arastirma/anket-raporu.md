# TBMM Seçim Simülatörü: Anket Toplama (Poll Aggregation) Araştırma ve Tasarım Raporu

Tarih: 5 Aralık 2026. Kapsam: anket şirketi (pollster) puanlaması, anket ortalaması algoritması, veri hattı (pipeline).
Kapsam dışı: ulusal oyların ilçe/il düzeyine indirilmesi ve toplam Monte Carlo hata modeli. Bunları başka bir ajan çalışıyor. Bu rapor yalnızca o modele girecek girdiyi tanımlıyor (§7).

Tüm betikler `/private/tmp/claude-501/s/833665972157/scratchpad/polls/scripts/` altında, tüm indirilen ve üretilen veriler `/private/tmp/claude-501/s/833665972157/scratchpad/polls/data/` altında. Python her zaman `-I` bayrağıyla çalıştırıldı. İndirilen içerik güvenilmeyen veri olarak işlendi: yalnızca metin ayrıştırıldı, hiçbir şey çalıştırılmadı.

---

## 0. Özet

- **Veri.** tr.wikipedia'daki "Bir sonraki ... anketler" sayfasından 286 ulusal anket ayrıştırıldı (Haziran 2023 – Ekim 2026). Sonuç: `data/polls_next.csv`. Wikipedia **güncel değil**: sayfada en son anketin saha bitişi 10 Ekim 2026, oysa sayfa 30 Kasım'da düzenlenmiş. siyasetmarkt.com'un **herkese açık, salt-okunur JSON/CSV API'si** var (`/api/polls`). Buradan 56 ek anket alındı (çoğu Ekim–Kasım 2026). Birleşik dosya: `data/polls_merged.csv`.
- **2023'te yarışmamış partiler.** **Yeni Parti (YEP, 24 Temmuz 2026'da Özgür Özel kurdu)**, kuruluştan sonraki 67 ankette ortalama %23,6 alıyor (aralık 13,8–34,8). **Anahtar Parti** ortalama %3,2 (1,2–6,2). Saadet, BBP, DEVA ve BTP yalnızca siyasetmarkt'ta ayrı listeleniyor, her biri yaklaşık %1–1,7. Gelecek Partisi hiçbir kaynakta ayrı sütun olarak yok.
- **Şirket puanları.** 2023 sonucu yurt içi oylarla karşılaştırıldı (seçimden önceki son 21 gün, 30 şirket, 45 anket). Son anketlerin ortalama mutlak hatası (MAE) 2,29 puan. Sektör genelinde CHP +3,4 fazla, MHP −2,5 eksik ölçülmüş. AKP–CHP farkı ortalama 2,0 puan dar gösterilmiş. Ham puanlar ampirik Bayes ile ortalamaya büzüldü. Sıralamanın başında TÜSİAR, TEAM, GENAR, ASAL, İEA ve Yöneylem var. Sonunda İvem, MetroPOLL, Sosyo Politik, AR-G ve SAROS var. Ağırlık çarpanı aralığı 0,70–1,59. Puanı olmayan şirketler için varsayılan çarpan 0,79.
- **Önemli uyarı.** 2023'te AKP lehine sapan şirketler daha isabetli göründü (korelasyon −0,46), çünkü sektör hatası muhalefet lehineydi. Bu kısmen şans. Ayrıca 2023 ile 2026 ev etkileri arasında **kalıcılık yok** (AKP için r = 0,01, MHP için 0,09, n = 15). Bu yüzden ev etkileri (house effect) 2023'ten taşınmamalı, güncel verilerden tahmin edilmeli.
- **Algoritma önerisi.** Ağırlık = (puan) × √(örneklem) × (aynı şirket cezası 1/√k). Ev etkileri yinelemeli olarak tahmin edilip büzülüyor. Eğilim, olay bazlı kırılmaları (yapısal kırılma) destekleyen bir yerel düzey Kalman filtresi ve RTS düzleştiricisiyle çıkarılıyor. Basit yedek yöntem: yarı ömrü 21 gün olan üstel ağırlıklı ortalama.
- **Bugünkü ortalama (5 Aralık 2026, Kalman, ±1 SD şimdi-tahmin belirsizliği):** AKP 29,9 ±0,7 · YEP 23,5 ±0,9 · DEM 9,2 ±0,4 · MHP 7,6 ±0,4 · İYİ 7,6 ±0,4 · CHP 6,4 ±0,5 · ZP 3,9 ±0,3 · Anahtar 3,4 ±0,3 · YRP 2,9 ±0,2 · TİP 1,6 ±0,2 · Diğer 4,2. Bu SD yalnızca ortalamanın belirsizliği. Sektör hatası ve seçime kadarki kayma Monte Carlo modelinde eklenmeli. Geçmişe göre sektör hatası büyük partilerde parti başına SD 2–3 puan.
- **Hat önerisi.** Repoda statik `polls.json` tutulsun. Zamanlanmış bir GitHub Action (a) Wikipedia'yı MediaWiki API'siyle çeksin, (b) siyasetmarkt API'sini atıf vererek çeksin, (c) değişiklikleri doğrudan yazmak yerine **Pull Request** açsın. Ayrıca manuel giriş formu (GitHub Issue şablonu) olsun. Veri katmanında ham kaynağı ve işlenmiş veriyi ayrı tutun.

---

## 1. Veri seti

### 1.1 Wikipedia (tr) — birincil kaynak

- Kaynak sayfa: https://tr.wikipedia.org/wiki/Bir_sonraki_Türkiye_genel_seçimleri_için_yapılan_anketler
- Erişim yöntemi: MediaWiki API'si (`action=parse&prop=wikitext`), UA "SecimSim/0.1 (research script)". Ham dosya: `data/next_tr.wiki`.
- Yapı: yıl başlıkları altında (`=== 2026 ===`, `2025`, `2024`, `2023`) tablolar var. 2024–2026 bölümlerinde önce bir "en yüksek / en düşük / ortalama" özet tablosu, ardından katlanmış anket tablosu geliyor.
  - Sütunlar: Tarih | Anket şirketi | Örneklem | AKP | CHP | MHP | İYİ | DEM | YRP | ZP | TİP | A (Anahtar) | YEP | Diğer | Fark.
  - Satır arasında olay satırları var (`colspan`): mutlak butlan (21 Mayıs 2026), Yeni Parti'nin kuruluşu (24 Temmuz 2026), Çerçeve Yasa (10 Ağustos), "fon krizi" (17 Eylül).
  - YEP öncesi satırlarda YEP hücresi `rowspan="8" {{N/A}}` biçiminde birleştirilmiş. Ayrıştırıcı bu durumu ele alıyor.
- Kural (sayfa notu): kaynak ham veri verdiyse Wikipedia editörleri kararsızları **oransal olarak elle dağıtıyor** ve tarihin yanına `(*)` koyuyor. Bu, 286 anketin 17'sinde var ve `undecided_redistributed_by_wiki` sütununda işaretli. Şirket kendisi dağıtmışsa değerler olduğu gibi giriliyor. Listelenmeyen parti "–" olarak gösteriliyor, yani "Diğer"e dahil.
- Şirket hücresinin arka plan rengi partiye yakınlığı gösteriyor (AKP / CHP / İYİ / DEM'e yakın). Bu bilgi `pollster_lean_wiki` sütununa alındı.

**`data/polls_next.csv` şeması (286 satır):**
`fieldwork_start, fieldwork_end, date_precision (day|month), pollster, pollster_lean_wiki, sample_size, AKP, CHP, MHP, IYI, DEM, YRP, ZP, TIP, ANAHTAR, YEP, OTHER, sum, undecided_redistributed_by_wiki, table_year, raw_date`

- Yalnızca ay bilgisi olan anketler (örneğin "Eylül") ayın 1'i ile son günü olarak kodlandı ve `date_precision=month` işaretlendi.
- Boş hücre, partinin o ankette listelenmediği anlamına geliyor (NaN). Sıfır olarak okunmamalı.
- Satır sayıları: 2026 için 75, 2025 için 120, 2024 için 79, 2023 (seçim sonrası) için 12.
- `sum` kontrolü: 2 satır dışında hepsi 97–101,5 arasında. İstisnalar: bir CHP iç anketi (103) ve eksik partili bir Optimar anketi (87). Algoritma toplamı 100'e normalize ediyor.

**Kalite ve güvenilirlik bulguları:**
- **Gecikme:** sayfada son anket 10 Ekim 2026'da bitiyor. Kasım anketleri (Özdemir 28.11, BETİMAR 21.11, AREA 20.11, ASAL 15.11, MAK, ATLAS, ALF, HBS, MetroPOLL…) yok. Yalnızca Wikipedia ile hesaplanan ortalama AKP'yi 32,5 veriyor. Birleşik veriyle 29,9 çıkıyor (§6). Tek kaynağa dayanmak ciddi yanlılık yaratıyor.
- **Vandalizm / anonim düzenleme:** 29 Kasım 2026'da anonim bir düzenleme "Anahtar Parti" sütun başlığını "DEVA" yaptı. 30 Kasım'da geri alındı. 25 Kasım'da anonim bir kullanıcı kaynağı Wikipedia'nın kendisi olan bir olay satırı ekledi. Otomatik çekimde **sütun başlıkları beklenen listeyle doğrulanmalı**, ve ancak son düzenlemeden 24–48 saat sonra kabul edilmeli (§5).
- Sayfanın ekleme kriterleri var: doğrulanabilir web/sosyal medya hesabı, adres, sahibi ve ulusal kanallarda görünürlük. Bu nedenle bazı küçük şirketler (ATLAS, ROTA, Eksen, İlsa, Yön, Verimetre, OCR…) Wikipedia'da yok ama siyasetmarkt'ta var.
- en.wikipedia'da "next election" için anket tablosu **yok**. Sayfa Türkçe sürüme yönlendiriyor ("Expand Turkish").

### 1.2 siyasetmarkt.com

- `/anketler` sayfası bir React/Vite SPA. Veri istemci tarafında yükleniyor, ham HTML'de içerik yok, düz HTML kazıma işe yaramaz. Arka uç Supabase (tablolar: `polls(id, poll_date, source, notes, sample_size, source_url, is_active, created_at)`, `poll_results(poll_id, party_id, percentage)`, `party_stats`).
- **Resmi, herkese açık salt-okunur API var.** Katalog: https://siyasetmarkt.com/api/data
  - `/api/polls` (JSON, `?format=csv`, `&limit=`): anket kimliği, `pollDate` (tek tarih, büyük olasılıkla yayın tarihi), `source` (şirket), `sampleSize`, `sourceUrl`, `parties[{partyId, percentage}]`.
  - `/api/parties`: parti listesi ve site ortalaması. `/api/constituencies`: 87 çevre ve 600 vekil. `/api/elections`, `/api/transfers` ve embed widget'ları da var.
  - Kimlik doğrulama gerekmiyor. İsteğe bağlı `?p=<ortak anahtar>` yalnızca kullanım sayımı için. Yanıtlar kenarda yaklaşık 5 dakika önbellekleniyor. Sayfa "uç adresleri geriye dönük uyumlu tutulur, kaldırılacak alan 30 gün önce duyurulur" diyor.
  - Bugün `limit=1000` ile 99 anket döndü (16 Mart – 28 Kasım 2026). API ya yalnızca 2026'yı sunuyor ya da veritabanı o tarihten başlıyor. Parti kimlikleri: `akp, yeni-parti, chp, dem-parti, mhp, iyip, zp, a-parti, yye (=Yeniden Refah), tip, sp, bbp, deva-parti-si, btp, huda-par, ymp`.
- **Kullanım şartları** (sitenin "açık veri / API ve embed" metni, `license: "Reference with attribution to SiyasetMarkt"`):
  1. Atıf zorunlu: grafiğin altında "Kaynak: SiyasetMarkt" ve bağlantı.
  2. "Rakamlar değiştirilmeden kullanılır. Yuvarlama dışında düzeltme, birleştirme veya başka kaynakla harmanlama yapılırsa SiyasetMarkt adı kullanılmaz."
  3. Sunucuyu zorlayan kullanım (saniyede onlarca istek) veya atıf ihlali halinde anahtar kapatılabilir.
  4. Veriler "olduğu gibi" sunuluyor.
  - Yorum: ham satırları kendi ortalamamıza **girdi** olarak kullanmak şartlarla çelişmiyor gibi görünüyor. Ancak harmanlanmış çıktıyı "SiyasetMarkt ortalaması" diye sunamayız. Doğru atıf şöyle olur: "Kaynak anketler: Wikipedia ve SiyasetMarkt (ham anket satırları); ortalama bize ait." Bu nokta kesinleşmeden önce site sahibine sorulmalı (§8). `robots.txt` tüm botlara `Allow: /` veriyor, yalnızca `/editor` ve yönetim yollarını kapatıyor.
- **İçerik özellikleri:**
  - Kendi anketleri "SiyasetMarkt Araştırma" adıyla aynı tabloda yer alıyor (6 anket, bazılarının örneklemi 340 veya 750). Bunlar çıkar çatışması ve bilinmeyen yöntem nedeniyle düşük ağırlık almalı.
  - Bazı Haziran 2026 satırlarında, yani YEP kurulmadan önce, `yeni-parti` değeri var. Bunlar büyük olasılıkla "Özel yeni parti kurarsa" senaryo anketleri. Kırılma tarihinden önceki satırlar bu yüzden atılıyor.
  - Bazı satırlar Wikipedia'dan içe aktarılmış (`notes` alanında `import:wiki-genel` etiketi).
- **Sitenin kendi ortalaması:** JS kaynağına göre (`pollAverages-*.js`) son 3 aydaki anketlerin **ağırlıksız aritmetik ortalaması**. Alternatif mod: son 10 kendi girdisi + son 5 Wikipedia girdisi. Eğilim, ikinci yarı ortalaması eksi birinci yarı ortalaması. Ev etkisi düzeltmesi yok.
- Ayrıca `/data/anket-isabet.json` adlı statik bir dosyada şirket isabet analizi var (2023, 2018, Kasım 2015, Haziran 2015; 21 günlük pencere; yurt içi sonuçlar). Bizim hesapla karşılaştırma için kullanıldı (§2.4).
- **Güncelleme sıklığı:** Kasım 2026'da 10, Ekim'de 17 anket girilmiş. Kayıtlar yayından birkaç gün içinde düşüyor, Wikipedia'dan belirgin biçimde hızlı.

### 1.3 Wikipedia ile siyasetmarkt karşılaştırması

| | tr.wikipedia | siyasetmarkt |
|---|---|---|
| Kapsam | Haziran 2023'ten bugüne, 286 anket | 2026 (Mart–Kasım), 99 anket |
| Güncellik | Gönüllü editörler; şu anda yaklaşık 8 hafta geride | Günler içinde |
| Erişim | MediaWiki API (wikitext), CC BY-SA 4.0 | Resmi JSON/CSV API, atıf zorunlu, harmanlama kısıtı |
| Saha tarihleri | Başlangıç–bitiş tarihi var | Tek tarih (`pollDate`) |
| Kararsız bilgisi | `(*)` işareti var | Yok |
| Şirket yakınlığı | Renk kodu var | Yok |
| Kaynak URL | Satır içi referans | `sourceUrl` alanı |
| Dahil etme kriteri | Açık (yazılı kurallar) | Daha geniş; küçük ve yeni şirketler dahil |
| Değişiklik takibi | Revizyon geçmişi, diff alınabilir | Yok |
| Riskler | Vandalizm, format değişikliği | Kapanma veya şart değişikliği, kendi anketleri |

Tutarlılık: 43 anket her iki kaynakta da var (aynı şirket, tarih farkı en fazla 10 gün). AKP değerlerinde 0,25 puandan büyük fark çıkmadı. Pratik sonuç: iki kaynak birbirini tamamlıyor. **Wikipedia tarih ve kararsız bilgisi için, siyasetmarkt güncellik için** kullanılmalı.

### 1.4 2023'te yarışmamış partiler

| Parti | Kuruluş / not | Anket sayısı (1 Ağu 2026 sonrası) | Ortalama | Aralık |
|---|---|---|---|---|
| **Yeni Parti (YEP)** | 24.07.2026, Özgür Özel. CHP'deki mutlak butlan kararının (21.05.2026) ardından kuruldu. | 67 | **23,6** | 13,8–34,8 |
| **Anahtar Parti** | 28.10.2024, Yavuz Ağıralioğlu | 65 | 3,2 | 1,2–6,2 (2024 ort. 2,1; 2025 ort. 2,4) |
| Saadet (2023'te CHP listesinden girdi) | yalnızca siyasetmarkt | 18 | 1,5 | 0,5–3,7 |
| BBP (2023'te Cumhur ittifakında kendi listesiyle) | yalnızca siyasetmarkt | 10 | 1,7 | 0,6–3,5 |
| DEVA (2023'te CHP listesinden girdi) | yalnızca siyasetmarkt | 3 | 1,0 | 0,8–1,1 |
| BTP | yalnızca siyasetmarkt | 2 | 1,1 | — |
| Gelecek Partisi | Hiçbir kaynakta ayrı sütun yok ("Diğer") | — | — | — |

Notlar:
- 2023'teki "CHP %25,35" rakamına SP, DEVA, GP, DP ve TDP adaylarının oyları dahil, çünkü bu partiler CHP listesinden girdi. 2026'da CHP (Kılıçdaroğlu yönetiminde) ve YEP ayrı ölçülüyor. CHP ortalaması %6,6 (1,9–14,3).
- **YEP için 2023'ten tarihsel referans yok.** Ulusal düzeyde tek bilgi kaynağı anketler. İlçe dağılımı için diğer ajanın bir vekil coğrafya seçmesi gerekecek (örneğin 2023 CHP ve 2024 yerel CHP deseni).
- YEP'te şirketler arası yayılma çok büyük. Ev etkileri −5,5 (SAROS) ile +7,0 (Gündemar) arasında (§6.3). Ev etkisi düzeltmesi ve şirket ağırlığı en çok YEP tahminini etkiliyor.

---

## 2. Anket şirketi puanları (pollster ratings)

### 2.1 Gerçek sonuçlar (doğrulandı)

Kaynak: tr.wikipedia "2023 Türkiye genel seçimleri" maddesindeki YSK kesin sonuç tablosu, yurt içi ve yurt dışı ayrımıyla.

| Parti | Toplam (yurt içi + yurt dışı + gümrük) | Yurt içi |
|---|---|---|
| AKP | **35,62** | 35,32 |
| CHP | **25,35** | 25,41 |
| MHP | **10,07** | 10,04 |
| İYİ | **9,69** | 9,90 |
| YSP | **8,82** | 8,79 |
| YRP | **2,80** | 2,86 |
| Zafer | **2,23** | 2,28 |
| TİP | **1,76** | 1,72 |
| Geçerli oy | **54.442.588** | 52.628.182 |

Verilen rakamlar teyit edildi. Küçük düzeltmeler: YRP 2,81 değil **2,80**, TİP 1,77 değil **1,76**. Geçerli oy yaklaşık 52,96 milyon değil, **54.442.588 (toplam)**. Yurt içi geçerli oy **52.628.182**. (en.wikipedia'daki `{{Election results}}` şablonunda oy sayıları tutarsız, toplam 53,96 milyon çıkıyor. Bu kaynak kullanılmamalı.)

Anketler yalnızca yurt içi seçmeni kapsıyor (tr.wiki notu da böyle diyor). Bu yüzden **puanlama yurt içi sonuçlara göre yapıldı**. Simülatöre giren ulusal tahmin de yurt içi oy anlamına geliyor. Yurt dışı oylar (yaklaşık %3,3) ayrıca eklenmeli. Bu, ilçe modelini yürüten ajanla koordine edilecek bir nokta.

2018 (yurt içi): AKP 42,28 · CHP 22,80 · HDP 11,53 · MHP 11,20 · İYİ 10,14 · SP 1,36 (toplam: 42,56 / 22,65 / 11,70 / 11,10 / 9,96 / 1,34).

### 2.2 Yöntem

Veri: en.wikipedia "Opinion polling for the 2023 Turkish parliamentary election" (iki tablo) ve "…2018 Turkish general election". Ayrıştırılmış dosyalar `data/polls_2023.csv` ve `data/polls_2018.csv`.
- 2023'ün ikinci tablosunda SP, DEVA, GP, DP ve TDP ayrı sütunlarda. Bunlar CHP listesinden girdiği için CHP'ye eklendi.
- 2018 için Wikipedia'da 21 günlük pencerede yalnızca 9 anket ve 8 şirket var.

1. **Pencere:** saha bitişi seçimden en fazla 21 gün önce (bitiş ≥ E−21). "Mayıs" gibi yalnızca ay bilgisi olan girdiler E−1'e sabitlendi.
2. **Çekirdek partiler:** 2023 için AKP, CHP, MHP, İYİ, YSP. 2018 için AKP, CHP, MHP, HDP, İYİ.
3. Anket başına:
   - `MAE = ortalama_p |anket_p − gerçek_p|`
   - `fark_hatası = (AKP−CHP)_anket − (AKP−CHP)_gerçek`
   - Parti bazında işaretli sapma: `b_p = anket_p − gerçek_p`
4. **Zaman düzeltmeli artı-eksi (538'in "Simple Plus-Minus" fikri):**
   - Önce o seçimdeki tüm anketlerde `MAE ~ a + b·gün` doğrusal regresyonu kuruldu. 2023 için a = 2,07, b = 0,038 puan/gün.
   - `PM_i = MAE_i − (a + b·gün_i)`. Negatif değer daha iyi demek.
5. **Şirket düzeyi:** `PM_f,e = ortalama(PM_i)`, o seçimde şirketin penceredeki tüm anketleri üzerinden. Tabloda son anketin metrikleri de ayrıca var.
6. **Ampirik Bayes büzme:**
   - Gürültü: `v_f,e = (σ²_w / min(m_f,e, 3) + δ²) / w_e`
     - σ²_w = şirket içi varyans. Gözlenen 0,14, korumacı taban 0,25 kullanıldı.
     - m: şirketin penceredeki anket sayısı. 3 haftalık pencerede aynı şirketin anketleri birbirine çok bağlı olduğu için etkin sayı 3'te kesildi.
     - δ² = 0,15: bir seçimden ötekine "şans" bileşeni.
     - w_e = seçim ağırlığı: 2023 için 1, 2018 için 0,5.
   - Önsel dağılım: `PM_f ~ N(0, τ²)`. Momentler yöntemiyle `τ² = Var(PM_f) − ort(σ²_w/m)`, 2023 için 0,22.
   - Sonsal: `PM*_f = (Σ_e PM_f,e / v_f,e) / (1/τ² + Σ_e 1/v_f,e)`, `SD*_f = (1/τ² + Σ 1/v)^(-1/2)`.
   - Örnek: tek anketli bir şirketin ham puanı yaklaşık %35'e indirgeniyor.
7. **Ağırlığa çevirme:**
   - `beklenen_MAE_f = MAE̅ + PM*_f`, burada MAE̅ = 2,42 (2023'teki tüm pencere anketleri).
   - `w_rating = clip((MAE̅ / beklenen_MAE_f)², 0,3, 1,6)`. Kare alma, ağırlığın hata varyansıyla ters orantılı olmasından geliyor.
8. **Puanı olmayan şirket:** `PM = +0,30` (ortalamadan biraz kötü; 538'in yeni şirketlere düşük önsel verme yaklaşımı). Bu `w = 0,79` ediyor.
   - Parti iç anketleri ve aggregator'ın kendi anketleri (CHP iç anketi, "SiyasetMarkt Araştırma") için `w ≤ 0,5`.
   - Yalnızca ay bilgisi olan anketler için ek çarpan 0,8.

### 2.3 Sonuç tablosu

Dosyalar: `data/pollster_ratings.csv` (tam) ve `data/pollster_scores_polls.csv` (anket bazında).

Sütunlar: Sıra | Şirket | 2023 pencerede anket sayısı | 2023 son anket MAE | AKP−CHP fark hatası | sapma (AKP, CHP, MHP, İYİ, YSP) | 2023 ham PM | 2018 son anket MAE | büzülmüş PM ± SD | ağırlık | 2026'da aktif mi.

| # | Şirket | n23 | MAE23 | Fark h. | AKP | CHP | MHP | İYİ | YSP | PM23 ham | MAE18 | PM* ± SD | w | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | TÜSİAR | 1 | 1,38 | +0,9 | +2,3 | +1,4 | −1,5 | −1,2 | +0,5 | −1,42 | – | −0,50 ±0,38 | 1,59 | |
| 2 | TEAM | 1 | 1,86 | −1,6 | +0,6 | +2,2 | −2,5 | +1,6 | +2,4 | −0,90 | – | −0,32 ±0,38 | 1,32 | (2024–25) |
| 3 | GENAR | 2 | 0,97 | +3,4 | +2,6 | −0,8 | +0,2 | −0,1 | +1,2 | −0,71 | – | −0,31 ±0,35 | 1,32 | ✓ |
| 4 | ASAL | 1 | 1,76 | +1,9 | +3,2 | +1,3 | −2,0 | −1,7 | +0,6 | −0,77 | – | −0,27 ±0,38 | 1,27 | ✓ |
| 5 | İEA | 2 | 1,94 | −3,8 | +1,4 | +5,2 | −2,6 | +0,2 | +0,3 | −0,56 | – | −0,25 ±0,35 | 1,24 | |
| 6 | Yöneylem | 2 | 1,82 | −4,8 | +0,2 | +5,0 | −2,2 | −0,3 | +1,4 | −0,53 | – | −0,23 ±0,35 | 1,23 | (2024–25) |
| 7 | ADA | 2 | 1,94 | +3,4 | +4,3 | +0,9 | −0,3 | −2,7 | +1,5 | −0,51 | – | −0,23 ±0,35 | 1,22 | ✓ |
| 8 | Özdemir | 2 | 1,83 | +4,6 | +3,0 | −1,6 | −2,1 | +0,1 | +2,3 | −0,50 | – | −0,22 ±0,35 | 1,21 | ✓ |
| 9 | ARGETUS | 1 | 1,64 | +2,2 | +3,5 | +1,3 | −1,2 | −0,8 | +1,4 | −0,58 | – | −0,21 ±0,38 | 1,19 | |
| 10 | KONDA | 1 | 1,69 | −2,2 | −0,3 | +1,9 | −2,0 | +2,5 | +1,7 | −0,65 | 2,43 | −0,17 ±0,35 | 1,16 | (2024–25) |
| 11 | ALF | 1 | 1,84 | −2,2 | +0,2 | +2,4 | −2,2 | +2,4 | +2,0 | −0,42 | – | −0,15 ±0,38 | 1,13 | ✓ |
| 12 | Areda Survey | 2 | 2,12 | +5,5 | +6,1 | +0,6 | −1,1 | −2,4 | +0,4 | −0,29 | – | −0,13 ±0,35 | 1,12 | ✓ |
| 13 | BETİMAR | 1 | 1,95 | +5,0 | +3,4 | −1,6 | −2,2 | +0,3 | +2,2 | −0,20 | – | −0,07 ±0,38 | 1,06 | ✓ |
| 14 | Optimar | 2 | 1,70 | +0,4 | +2,7 | +2,3 | −1,3 | −1,5 | −0,7 | −0,11 | – | −0,05 ±0,35 | 1,04 | ✓ |
| 15 | AREA | 1 | 2,12 | −3,1 | +1,5 | +4,6 | −1,7 | −1,3 | +1,5 | −0,14 | – | −0,05 ±0,38 | 1,04 | ✓ |
| 16 | MAK | 1 | 2,80 | −3,1 | +1,6 | +4,7 | −3,4 | +2,7 | +1,6 | +0,35 | 1,42 | −0,05 ±0,35 | 1,04 | ✓ |
| 17 | Mediar | 0 | – | | | | | | | | 2,16 | −0,02 ±0,41 | 1,02 | |
| 18 | Plus Mayak | 0 | – | | | | | | | | 2,16 | 0,00 ±0,41 | 1,00 | |
| 19 | Avrasya | 1 | 2,43 | −7,8 | −0,2 | +7,6 | −2,1 | −1,3 | +0,9 | +0,02 | – | +0,01 ±0,38 | 1,00 | |
| 20 | HBS | 1 | 2,24 | −0,6 | +2,1 | +2,7 | −2,3 | +2,5 | +1,6 | +0,14 | – | +0,05 ±0,38 | 0,96 | ✓ |
| 21 | Aksoy | 3 | 2,30 | −3,2 | +1,9 | +5,1 | −3,1 | −0,8 | −0,6 | +0,11 | – | +0,06 ±0,34 | 0,96 | |
| 22 | Remres | 1 | 2,25 | −5,4 | −0,4 | +5,0 | −2,7 | +2,7 | +0,4 | +0,03 | 3,05 | +0,08 ±0,35 | 0,94 | |
| 23 | ORC | 2 | 2,43 | −3,8 | −0,8 | +3,0 | −2,7 | +3,8 | +1,8 | +0,38 | 1,49 | +0,09 ±0,33 | 0,93 | ✓ |
| 24 | Bulgu | 2 | 2,57 | −8,5 | −1,1 | +7,4 | −4,2 | 0,0 | +0,1 | +0,29 | – | +0,13 ±0,35 | 0,90 | |
| 25 | Artıbir | 1 | 3,21 | −9,0 | −3,0 | +6,0 | −3,6 | +0,3 | +3,1 | +0,37 | – | +0,13 ±0,38 | 0,90 | (2024–25) |
| 26 | Gezici | 1 | 2,76 | +0,2 | +3,8 | +3,6 | −3,7 | −1,9 | +0,8 | +0,42 | 2,35 | +0,16 ±0,34 | 0,88 | (2024–25) |
| 27 | TAG | 1 | 2,75 | −4,8 | −1,5 | +3,3 | −3,2 | +4,7 | +1,0 | +0,60 | – | +0,21 ±0,38 | 0,84 | |
| 28 | SAROS | 3 | 3,04 | −4,8 | +1,3 | +6,1 | −3,4 | −1,3 | +3,1 | +0,59 | – | +0,29 ±0,34 | 0,80 | ✓ |
| 29 | AR-G | 2 | 2,97 | −7,7 | −2,0 | +5,7 | −3,2 | +3,4 | +0,5 | +0,69 | – | +0,31 ±0,35 | 0,79 | |
| 30 | Sosyo Politik | 1 | 3,93 | −11,4 | −3,0 | +8,4 | −3,9 | +1,4 | +2,9 | +1,25 | – | +0,44 ±0,38 | 0,72 | |
| 31 | MetroPOLL | 1 | 3,50 | −0,1 | +5,0 | +5,1 | −4,8 | −1,3 | +1,3 | +1,28 | 2,77 | +0,46 ±0,35 | 0,70 | ✓ |
| 32 | İvem | 2 | 2,90 | +1,1 | +5,3 | +4,2 | −1,8 | −2,1 | +1,1 | +1,09 | – | +0,48 ±0,35 | 0,70 | ✓ |

**Puanı olmayan ama 2026'da aktif şirketler** (varsayılan w = 0,79): Gündemar, PanoramaTR, Türkiye Raporu, Türkiye'nin Fikri, Kontak, İm Global, ANK-AR, SONAR (2023 penceresinde anketi yok), SER-AR, OCR (ORC'nin yazım hatası olabilir, kontrol edilmeli), Verimetre, Veri Saptama Merkezi, ATLAS, ROTA, Eksen, İlsa, Yön, Toplum Çalışmaları Enstitüsü. SiyasetMarkt Araştırma ayrıca 0,5 ile sınırlı.

### 2.4 Sektör geneli bulgular ve doğrulama

| Seçim | Pencere: anket / şirket | Son anketlerin ort. MAE | Ort. AKP−CHP fark hatası | Ort. sapma (anket − gerçek) |
|---|---|---|---|---|
| 2023 (bu çalışma) | 45 / 30 | 2,29 (medyan 2,18) | −2,0 | AKP +1,4 · **CHP +3,4** · **MHP −2,5** · İYİ +0,3 · YSP +1,3 |
| 2018 (bu çalışma) | 9 / 8 | 2,23 | −1,8 | AKP +0,6 · **CHP +2,4** · **MHP −4,1** · HDP 0,0 · İYİ +0,7 |
| 2023 (siyasetmarkt) | 37 / 28 | 2,34 | −2,3 | AKP +1,4 · CHP +3,7 · MHP −2,6 |
| 2018 (siyasetmarkt) | 9 / 8 | 2,12 | −1,9 | AKP +0,4 · CHP +2,3 · MHP −4,2 |
| Kas 2015 (siyasetmarkt) | 17 / 15 | 3,14 | **−8,0** | AKP **−6,5** · CHP +1,4 · MHP +2,2 · HDP +2,4 |
| Haz 2015 (siyasetmarkt) | 16 / 14 | 1,92 | −0,3 | AKP +1,2 · CHP +1,5 · MHP +0,3 · HDP −2,5 |

Bağımsız hesaplanan sonuçlar siyasetmarkt'ın analiziyle 0,1–0,3 puan içinde örtüşüyor. Bu, yöntemin ve verinin sağlam olduğunu gösteriyor.

1. **Ana muhalefet partisi (CHP) dört seçimin dördünde de fazla ölçülmüş** (+1,4 ile +3,7). MHP'nin işareti değişken: 2018 ve 2023'te ciddi eksik ölçülmüş, Kasım 2015'te fazla. AKP Kasım 2015'te 6,5 puan eksik ölçülmüş. Sonuç: sektör hatası seçimden seçime işaret değiştiriyor ve **sistematik bir düzeltme olarak eklenmemeli**. Monte Carlo'da parti başına SD yaklaşık 2–3 puan olan ortak bir rastgele terim olarak modellenmeli. Opsiyon olarak "ana muhalefet fazla ölçülür" senaryo düğmesi konabilir (varsayılan kapalı).
2. **Şans ile beceri:** 2023'te ham PM ile fark hatası arasındaki korelasyon −0,46. AKP lehine sapan şirketler (GENAR, ADA, Özdemir, Areda, BETİMAR) iyi skor aldı, çünkü sektör muhalefet lehine yanılmıştı. Şirketin "konsensüse uzaklığı" ile PM arasındaki korelasyon +0,42. Tek seçimle bu ikisini ayırmak mümkün değil. Bu yüzden büzme güçlü tutuldu ve ağırlık aralığı dar (0,7–1,6). Önerim, uygulamada `[0,6; 1,5]` ile kırpmak.
3. **Kalıcılık zayıf:** 2018 ve 2023'te ortak 6 şirket var (KONDA, MAK, ORC, Remres, Gezici, MetroPOLL). PM'ler arasında anlamlı bir ilişki yok. 2023'teki göreli AKP ve MHP sapmaları ile 2026'da tahmin edilen ev etkileri arasında da korelasyon ≈ 0 (n = 15). Bu, 538'in de vardığı sonuçla uyumlu: isabet kısmen kalıcı ama gürültülü. Bu yüzden önsel ve büzme şart.
4. **Cumhurbaşkanlığı 2023 1. tur anketleri** de puanlamaya eklenebilir (çok daha fazla şirket ölçmüştü). Sonraki iterasyon için önerilir; şimdilik yapılmadı.

---

## 3. Toplayıcıların yöntem taraması

| Toplayıcı | Ağırlık | Ev etkisi | Düzleştirme | Not / URL |
|---|---|---|---|---|
| **538 (ABC, 2024)** | Pollster puanı (POLLSCORE + şeffaflık), örneklem (modelde 1.500'de kesiliyor), aynı şirketin çoklu anketleri | Modelde tahmin ediliyor | Bayesçi çok düzeyli dinamik doğrusal model (Stan/MCMC). Sektör hatası t(5) dağılımıyla, parti başına yaklaşık 2 puan. | https://abcnews.com/538/538s-polling-averages-work/story?id=110867585 |
| **538 pollster puanı** | Excess Error ve Excess Bias (çok düzeyli regresyonla beklenen hataya göre), göreli hata (aynı yarıştaki diğer anketlere göre) | — | Büzme: `Predictive = Adjusted·n/(n+n_s) + grup_önseli·n_s/(n+n_s)`. Yeni şirkete AAPOR/Roper üyeliğine ve partizan sponsorluğa göre önsel. Herding cezası. Yıllık %14 zaman azalması. | https://abcnews.com/538/538s-pollster-ratings-work/story?id=105398138 |
| **Silver Bulletin** | Puan (geçmiş isabet + şeffaflık), azalan getirili örneklem, şirketin penceredeki toplam örneklemi anketlerine bölünüyor | Yinelemeli: ortala → ev etkisi → yeniden ortala. Düzeltme oranı şirketin toplam örneklemiyle artıyor (100%'e yaklaşabiliyor). | Yerel polinom regresyon (agresif ve yumuşak ayarların karışımı). Parametreler "sonraki 2 haftanın anketlerini en iyi tahmin eden" değerlere kalibre ediliyor. Hata bandı yeni anketlerin %90'ını kapsıyor. | https://www.natesilver.net/p/silver-bulletin-polling-average-methodology · https://www.natesilver.net/p/pollster-ratings-silver-bulletin |
| **The Economist (ABD 2020, açık kaynak)** | Örneklem, mod, nüfus tipi | Şirket, mod ve nüfus etkileri ayrı terimler; ölçüm hatası ayrı | Dinamik Bayesçi model (rastgele yürüyüş + temel değişkenler önseli, Stan) | https://github.com/TheEconomist/us-potus-model · Heidemanns, Gelman & Morris (2020), *Harvard Data Science Review* |
| **İngiltere akademik state-space** | — | "Aktif" şirketlerin ev etkileri ortalaması 0 kısıtı | Durum-uzay modeli, MCMC | Ör. https://eprints.soton.ac.uk/336581/ |
| **POLITICO Poll of Polls** | (yayınlanmış ayrıntı yok) | — | **Kalman filtresi ve düzleştirme**. En son anketler bugünkü değeri belirgin biçimde etkiliyor. Dahil etme kararları sonucu büyük ölçüde belirliyor. | https://www.politico.eu/europe-poll-of-polls/ (metodoloji sayfasına buradan erişilemedi; ikincil kaynak: https://production.telex.hu/english/2025/11/25/fact-check-did-politicos-poll-really-show-fidesz-ahead-of-tisza) |
| **Europe Elects** | EP2024 projeksiyonu: son 90 gün, **her şirketin yalnızca son anketi**, örneklemi 501'den küçük anketler hariç | — | Bazı ülke ortalamalarında düzleştirici kübik spline. "Nowcast", tahmin değil. | https://europeelects.eu/ep2024/ |
| **PolitPro (Türkiye dahil)** | "Tüm kuruluşların ağırlıklı ortalaması"; şirket güvenilirlik puanı var, ağırlık formülü yayınlanmamış | — | — | https://politpro.eu/en/turkey. 5.12.2026 trendi: AKP 29,7 · YEP 25,7 · DEM 9,7 · İYİ 7,5 · MHP 7,2 · CHP 5,0 · ZP 4,0 · A 3,2 · YRP 3,1 |
| **siyasetmarkt.com** | Ağırlıksız; son 3 ay (veya son 10 kendi girdisi + son 5 Wikipedia girdisi) | Yok | Yok (basit ortalama). Eğilim = ikinci yarı − birinci yarı. | https://siyasetmarkt.com/anketler · `/api/parties` ortalaması: AKP 31,9 · YEP 24,8 · DEM 9,5 · İYİ 7,7 · MHP 7,5 · CHP 6,2 · ZP 4,1 · A 3,3 · YRP 3,1 |
| **tr.wikipedia** | Ağırlıksız aylık ortalama ve medyan; grafik LOESS | Yok | LOESS (grafik), 14 günlük ortalama | Kaynak sayfa |

Çıkarımlar:
- (i) Ev etkisi düzeltmesi ve aynı şirketin baskın olmasını engelleyen mekanizma tüm ciddi toplayıcılarda standart.
- (ii) Düzleştirme yöntemi olarak üç seçenek öne çıkıyor: yerel regresyon (Silver), Kalman veya durum-uzay (POLITICO, Economist, akademik modeller) ve spline (Europe Elects).
- (iii) Türk toplayıcıların hiçbiri şirket isabetini ağırlığa çevirmiyor ve ev etkisi düzeltmesi yapmıyor. Bu, projemiz için bir farklılaşma noktası.

---

## 4. Önerilen algoritma

Notasyon: anket i, şirket f(i), parti p. Gözlenen pay y_ip (yüzde). Örneklem n_i. Saha orta noktası t_i.

### 4.1 Ön işleme

1. **Tarih:**
   - Saha başlangıcı ve bitişi biliniyorsa `t_i = (başlangıç + bitiş) / 2`.
   - Yalnızca ay biliniyorsa ayın 15'i (ve ağırlık × 0,8).
   - Yalnızca yayın tarihi biliniyorsa yayın − 3 gün.
2. **Kararsızlar:**
   - Şirket kararsızları dağıtılmış oranlar verdiyse veri olduğu gibi kullanılır.
   - Ham veri verdiyse (kararsız k oranında) varsayılan **oransal dağıtım** uygulanır: `y_ip ← y_ip / (100 − k − ilgisiz) × 100`. Kayıtta `undecided_redistributed=1` tutulur.
   - Ham kararsız oranı ayrıca saklanmalı. Kararsız oranı yüksek (k > %15) anketlerin ölçüm varyansı `× (1 + k/100)` ile artırılmalı.
   - Gelecekte "eğilim sorusu" (leaners) veya demografik dağıtım verisi olursa o tercih edilir. Varsayılan oransal kalır, çünkü Wikipedia da böyle yapıyor ve ev etkisi düzeltmesi şirketin dağıtım tarzından gelen farkı zaten emiyor.
3. **Normalizasyon:** listelenen partiler artı "Diğer" toplamı 100'den 0,5 puandan fazla saparsa 100'e ölçeklenir. Listelenmeyen parti NaN olarak kalır, 0 yapılmaz.
4. **Yapısal kırılma:** bir olay listesi tutulur. Örnek: `{tarih: 2026-07-24, tür: "parti_kuruluşu", partiler: ["YEP","CHP"]}`. Kırılmadan önceki anketler, etkilenen partiler için kullanılmaz. Pratikte en son büyük kırılma tüm partilerin pencere başlangıcı yapılır: 25 Temmuz 2026. Kırılmadan önceki "yeni parti kurulursa" senaryo anketleri atılır.
5. **Dışlama:** parti iç anketleri ve sonucu bilinen sahte veya şüpheli kaynaklar (`exclude=true` alanı). Örneklemi 500'den küçük anketler hariç (Europe Elects kuralı) veya ağırlıkla cezalandırılır.

### 4.2 Ağırlık

```
w_i = r_f · s_i · d_i · τ_i
  r_f = şirket puan çarpanı (§2.2): clip((MAE̅/(MAE̅+PM*_f))², 0,6, 1,5)
        puansız şirket 0,79; iç anket / toplayıcının kendi anketi ≤ 0,5; ay-hassasiyetli × 0,8
  s_i = √( min(n_i, 5000) / 1500 )        (örneklem bilinmiyorsa n = 1200)
  d_i = 1/√k_i, k_i = aynı şirketin t_i ± 30 gün içindeki anket sayısı (kendisi dahil)
  τ_i = 0,5^(yaş_i / h)                    (yalnızca basit ağırlıklı ortalama yönteminde)
```

**Parametreler:**
- h = 21 gün (normal dönem). Seçime 60 gün kala h = 10 gün. Bu değerler sonraki 14 günün anketlerini tahmin etme başarısıyla kalibre edilmeli (Silver Bulletin yaklaşımı).
- Pencere 120 gün, ancak son yapısal kırılmadan geriye gidilmez.
- Örneklem tavanı 5.000. 538 ve Silver çok büyük örneklemleri sınırlıyor, çünkü örneklem dışı hata baskın.

### 4.3 Ölçüm modeli ve ev etkisi

```
y_ip = μ_p(t_i) + h_f,p + ε_ip,
ε_ip ~ N(0, R_ip),
R_ip = [ m_p(100−m_p)/n_eff,i · deff + σ²_ns,p ] · √k_i / r_f
```

- `deff = 1,5`. Türkiye'deki yüz yüze ve telefon karışık yöntemlerde 2 de makul.
- `σ²_ns,p` (örneklem dışı kalıntı varyansı) momentler yöntemiyle veriden tahmin edilir: `ort(e²) − ort(örnekleme varyansı)`. Taban 0,5². Bugünkü tahminler: YEP 1,9; CHP 1,35; İYİ 0,9; diğerleri tabanda (0,5).

**Ev etkisi tahmini (yinelemeli, 3–4 tur):**

```
h_f,p = Σ_i∈f (y_ip − μ̂_p(t_i)) / R_ip  /  ( Σ_i∈f 1/R_ip + 1/τ_h,p² )
τ_h,p = 0,5 + 0,12·m_p        (önsel SD: AKP ≈ 4, YEP ≈ 3,3, MHP ≈ 1,4 puan)
```

**Merkezleme (tanımlanabilirlik):** ev etkilerinin şirket ağırlıklı ortalaması 0 olur:

```
h_f,p ← h_f,p − Σ_f ω_f h_f,p / Σ_f ω_f,   ω_f = r_f · min(anket_sayısı_f, 3)
```

- Bu, ortalamayı "puan-ağırlıklı sektör ortalamasına" demirler. Sektör genelindeki hatayı (§2.4) **gidermez**.
- Alternatif çapa: yalnızca puanlı şirketler veya yalnızca tarafsız (Wikipedia renk kodu yok) şirketler. Arayüzde seçenek olarak sunulmalı.
- Düzeltilmiş gözlem: `y'_ip = y_ip − λ·h_f,p`, λ = 1. Silver'ın yaklaşımı yerine Bayesçi büzme kullanılıyor: az anketli şirketin düzeltmesi zaten küçük çıkıyor.

### 4.4 Düzleştirme: yerel düzey Kalman filtresi ve RTS düzleştiricisi (önerilen)

Durum (her parti ayrı):

```
μ_p(t) = μ_p(t−1) + η_t,   η_t ~ N(0, q_p)
q_p = (0,10 · √(m_p/25))²  pp²/gün
```

- Örnek: AKP için yaklaşık 0,11 puan/gün (30 günde SD ≈ 0,6). %3'lük bir parti için 0,035 puan/gün.
- **Kırılma müdahalesi:** olay tarihinde etkilenen partilere `q += 3²` eklenir (ani sıçramaya izin verir). Yeni parti için başlangıç `μ0 = ilk 2 haftanın ortalaması`, `P0 = 5²` alınır.
- Güncelleme (aynı gün birden fazla anket varsa sırayla):

```
K = P/(P+R); μ ← μ + K(y' − μ); P ← (1−K)P
```

- Geçmiş eğri için RTS düzleştiricisi uygulanır. Ev etkisi kalıntıları düzleştirilmiş eğriye göre hesaplanır.
- **Bugünkü tahmin** = son gündeki filtrelenmiş değer `μ_p(T)` ve SD = `√P_p(T)`. Çapa belirsizliği de eklenir: `sd_anchor = SD(h_f,p)/√F`. Sonuç: `SD_nowcast = √(P + sd_anchor²)`.
- Neden Kalman?
  - Düzensiz örnekleme (ayda 10–25 anket) doğal olarak ele alınıyor.
  - Anket varyansı doğrudan ağırlık oluyor.
  - Belirsizlik bedavaya geliyor.
  - Yapısal kırılma müdahalesi kolay.
  - Tarayıcıda O(gün × parti) işlem, milisaniyeler sürüyor.
- LOESS'te bant genişliği seçimi ve kenar etkisi (son günler) sorunlu. Kalman, bugünü tahmin ederken yalnızca geçmişi kullanıyor.
- **Basit yedek (sağlama):** `μ_p = Σ w_i·y'_ip / Σ w_i` (τ_i dahil), `SE = √(Σ w_i (y'−μ)²/Σw_i / n_eff)`, `n_eff = (Σw)²/Σw²`. Kalman sonucundan 1 puandan fazla saparsa uyarı verilmeli.

**Bileşim (toplamın 100 olması):**
- "Diğer" = 100 − Σ ana partiler. Bugünkü değer 4,2. Negatif çıkarsa tüm partiler ölçeklenir.
- İleri sürüm: Kalman'ı ALR (additive log-ratio) uzayında çalıştırmak. Partiler arası negatif korelasyon kendiliğinden gelir.

### 4.5 Parametre özeti

| Parametre | Değer | Gerekçe |
|---|---|---|
| Puanlama penceresi | 21 gün | 538 / siyasetmarkt ile uyumlu |
| τ² (şirket becerisi) | 0,22 | 2023, momentler yöntemi |
| σ²_w taban; δ² | 0,25; 0,15 | Gözlenen 0,14, korumacı |
| 2018 seçim ağırlığı | 0,5 | Daha eski, az veri |
| Puansız şirket PM | +0,30 → w = 0,79 | 538'in "yeni şirket" önseli yaklaşımı |
| Ağırlık kırpma | [0,6; 1,5] | Kalıcılık kanıtı zayıf |
| Örneklem: referans / tavan / eksik | 1.500 / 5.000 / 1.200 | |
| Aynı şirket cezası | 1/√k, ±30 gün | 538 |
| Yarı ömür (yedek yöntem) | 21 gün; son 60 günde 10 | Kalibre edilmeli |
| deff | 1,5 | |
| Rastgele yürüyüş σ_gün | 0,10·√(m/25) | AKP için 30 günde ≈ 0,6 puan |
| Ev etkisi önsel SD | 0,5 + 0,12·m | |
| Kırılmada P0 / q sıçrama | 5² / 3² | |

---

## 5. Sürekli güncelleme hattı (pipeline)

**Önerilen mimari: statik JSON + zamanlanmış GitHub Action + PR ile insan onayı + manuel giriş yolu.**

```
repo/
  data/raw/wikipedia/<revid>.wikitext      # ham kaynak, revizyon kimliğiyle
  data/raw/siyasetmarkt/<YYYY-MM-DD>.json
  data/polls.json                          # temiz, birleşik, tek doğruluk kaynağı
  data/polls_manual.json                   # elle eklenenler / düzeltmeler / dışlamalar (override)
  data/pollster_ratings.json               # yılda bir veya seçim sonrası güncellenir
  data/events.json                         # yapısal kırılmalar
  scripts/ (parse_wiki.py, fetch_sm.py, merge.py, validate.py, aggregate.ts/py)
  public/aggregate.json                    # tarayıcının okuduğu çıktı
.github/workflows/polls.yml                # cron: her gün 06:00 ve 18:00 TR
```

1. **Çekme:**
   - Wikipedia: `action=query&prop=revisions` ile son revid alınır. Değişmediyse çıkılır.
   - **Bekleme kuralı:** son düzenleme 24 saatten yeniyse bir önceki "olgun" revizyon kullanılır (`rvstart`). Böylece vandalizm genellikle geri alınmış olur.
   - siyasetmarkt: `GET /api/polls?limit=500&p=<ortak-anahtar>`, günde 1–2 istek.
2. **Doğrulama (`validate.py`, başarısız olursa PR'a "needs-review" etiketi konur):**
   - Sütun başlıkları beklenen parti kümesiyle eşleşmeli. Bilinmeyen başlık (ör. "DEV") bulunursa birleştirme durur.
   - Her anketin toplamı 97–102 arasında olmalı. Değerler 0–60 aralığında olmalı.
   - Tarih ayrıştırılabilir olmalı, gelecekte olmamalı.
   - Bilinen şirket anahtarı olmalı. Yeni şirket çıkarsa takma ad tablosuna ekleme isteği açılır.
   - Bir partinin ortalaması tek revizyonda 1 puandan fazla oynarsa uyarı.
   - Önceki `polls.json` ile diff: silinen veya değişen eski anketler ayrıca listelenir (Wikipedia'da geriye dönük düzenleme olur).
3. **Birleştirme:**
   - Çift kayıt tespiti: aynı şirket anahtarı ve tarih farkı −3 ile +10 gün arası. Wikipedia değerleri öncelikli, siyasetmarkt'tan yalnızca URL tamamlanır.
   - Çakışmada fark 0,25 puandan büyükse PR'da raporlanır.
   - `polls_manual.json` en son uygulanır: düzeltme, dışlama ve elle eklenen anketler.
4. **Çıktı:** Action `aggregate` adımını çalıştırır ve `public/aggregate.json` üretir. Değişiklikler için **otomatik PR** açar, doğrudan main'e yazmaz. Bakım yapan kişi onaylayınca site (GitHub Pages / Cloudflare Pages) yeniden yayınlanır. Tamamen otomatik mod da mümkün: doğrulama temizse otomatik birleştirme (auto-merge).
5. **Manuel giriş:**
   - GitHub Issue Form (YAML şablon). Alanlar: şirket (açılır liste), saha başlangıç/bitiş, örneklem, kaynak URL (zorunlu), parti yüzdeleri, kararsız oranı, "kararsızlar dağıtılmış mı?".
   - `issues: opened` tetikleyicili bir Action formu ayrıştırır ve `polls_manual.json`'a PR açar.
   - Statik sitede ayrıca tarayıcıda "kendi anketini ekle" formu olur. Bu yalnızca localStorage'a yazar, kullanıcının senaryosu için. Herkese açık veriye karışmaz.
6. **Sağlamlık notları:**
   - Wikipedia tablo biçimi sık değişiyor: yeni sütun (YEP eklendi), birleşik hücreler (`rowspan {{N/A}}`), olay satırları, yıl bölünmesi, kırık link sözdizimi.
   - Ayrıştırıcı başlık metninden sütun eşlemesi yapmalı, sabit indekse dayanmamalı. Bilinmeyen durumda hata vermeli, sessizce yanlış veri üretmemeli.
   - Alternatif olarak Parsoid HTML (`/api/rest_v1/page/html/...`) daha kararlı olabilir. Wikitext birincil, HTML yedek olarak kullanılabilir.
7. **Hukuki ve şartlar:**
   - Wikipedia içeriği CC BY-SA 4.0 lisanslı. Türetilmiş veri setine atıf ve aynı lisans yükümlülüğü gelebilir. Olgusal anket rakamları tek başına telif konusu değil, ancak derlemeye atıf vermek iyi uygulama.
   - siyasetmarkt resmi API'si atıf şartıyla serbest. Supabase arka ucuna doğrudan erişilmemeli (belgelenmemiş, şartların ruhuna aykırı). Yalnızca `/api/*` uçları kullanılmalı.
   - "Harmanlama yapılırsa SiyasetMarkt adı kullanılmaz" maddesi nedeniyle arayüzde "ortalama SiyasetMarkt'a ait değildir; ham anket satırlarının bir kısmı SiyasetMarkt API'sinden alınmıştır" notu konmalı. Mümkünse yazılı izin alınmalı.
   - Seçim yasakları: seçimden önceki son 10 günde Türkiye'de anket yayımlanması yasak (298 sayılı Kanun). Sitenin bu dönemde yeni anketleri **yayımlayıp yayımlamayacağı** hukuken kontrol edilmeli. Önerim: yasak döneminde yeni anket eklemeyi dondurmak.

---

## 6. Hızlı demo: 5 Aralık 2026 tahmini

Komut:

```
python3 -I scripts/aggregate.py data/polls_merged.csv data/pollster_ratings.csv data 2026-12-05 2026-07-25
```

Girdi: saha orta noktası 25 Temmuz 2026 ile 5 Aralık 2026 arasında olan 72 anket, 31 şirket (yaklaşık 30'u Wikipedia'dan, 42'si yalnızca siyasetmarkt'ta olan anketler; iki kaynakta da olan anketler tek sayıldı). Çıktı: `data/aggregate_2026-12-05.json` (haftalık düzleştirilmiş seri, ev etkileri ve ağırlıklar dahil).

### 6.1 Sonuç

| Parti | **Kalman ortalaması** | Kalman SD | Çapa SD | **Şimdi-tahmin SD** | Ağırlıklı ort. (h = 21) | Ham ort. (son 45 gün) | 30 gün önce (Kalman) |
|---|---|---|---|---|---|---|---|
| AKP | **29,9** | 0,61 | 0,41 | **0,73** | 30,5 | 30,0 | 30,4 |
| YEP | **23,5** | 0,73 | 0,60 | **0,94** | 23,5 | 23,5 | 23,5 |
| DEM | **9,2** | 0,35 | 0,16 | **0,39** | 9,2 | 9,1 | 9,2 |
| MHP | **7,6** | 0,32 | 0,20 | **0,38** | 7,6 | 7,8 | 7,6 |
| İYİ | **7,6** | 0,36 | 0,19 | **0,41** | 7,6 | 8,0 | 7,5 |
| CHP | **6,4** | 0,43 | 0,22 | **0,48** | 6,0 | 5,5 | 6,4 |
| ZP | **3,9** | 0,27 | 0,18 | **0,32** | 3,9 | 4,0 | 3,9 |
| Anahtar | **3,4** | 0,23 | 0,11 | **0,25** | 3,4 | 3,4 | 3,3 |
| YRP | **2,9** | 0,22 | 0,10 | **0,24** | 2,9 | 3,2 | 2,9 |
| TİP | **1,6** | 0,18 | 0,06 | **0,19** | 1,6 | 1,7 | 1,5 |
| Diğer (kalan) | 4,2 | | | | | | |

**Yorum (barajla ilgili):**
- 7 puan barajını AKP, YEP, DEM, MHP ve İYİ ortalamada geçiyor.
- **MHP (7,6) ve İYİ (7,6) barajın çok yakınında.** Şimdi-tahmin SD'si yaklaşık 0,4 ama sektör hatası (MHP için geçmişte ±2,5–4) eklendiğinde baraj altında kalma olasılığı ciddi.
- CHP (6,4) ittifaksız giderse barajın altında. Simülatörde ittifak senaryoları kritik: Cumhur ittifakı MHP'yi, olası bir muhalefet ittifakı CHP'yi barajdan bağımsız kılar.

### 6.2 Duyarlılık

| Senaryo | AKP | YEP | CHP | MHP | İYİ | DEM |
|---|---|---|---|---|---|---|
| Önerilen (Kalman + ev etkisi + puan) | 29,9 | 23,5 | 6,4 | 7,6 | 7,6 | 9,2 |
| Ev etkisi düzeltmesi yok | 30,6 | 23,7 | 6,4 | 7,5 | 7,5 | 9,0 |
| Yalnız Wikipedia (son anket 10 Eki) | **32,5** | 23,0 | 7,1 | 7,2 | 7,3 | 9,0 |
| Yedek yöntem, yarı ömür 10 gün | 29,6 | 23,4 | 5,8 | 7,7 | 7,7 | 9,1 |
| PolitPro trendi (5.12) | 29,7 | 25,7 | 5,0 | 7,2 | 7,5 | 9,7 |
| siyasetmarkt ortalaması (5.12, ağırlıksız, 3 ay) | 31,9 | 24,8 | 6,2 | 7,5 | 7,7 | 9,5 |

- En büyük duyarlılık **veri güncelliğinde**: yalnız Wikipedia kullanılırsa AKP 2,5 puan yüksek çıkıyor. Ekim–Kasım'da AKP düşüşü var (Eylül'de yaklaşık 32, şimdi 30). Bu, ikinci kaynak ve manuel giriş gerekliliğini doğruluyor.
- YEP'te bizim tahminimiz PolitPro'dan yaklaşık 2 puan düşük. Nedeni, YEP'i yüksek ölçen düşük puanlı veya puansız şirketlerin ev etkisi düzeltmesi: Gündemar +7,0, ROTA +6,3, İvem +5,7, SONAR +5,7, ANK-AR +4,8, Kontak +4,0. Çapa seçimi (tüm şirketler mi, puanlı şirketler mi) burada ±1 puanlık fark yaratır. Arayüzde gösterilmeli.

### 6.3 Tahmin edilen ev etkileri (seçme)

Değerler puan, sektör ortalamasına göre.

| Şirket | Anket sayısı | AKP | YEP | CHP | MHP |
|---|---|---|---|---|---|
| Gündemar | 4 | −3,7 | **+7,0** | −2,3 | −1,7 |
| ANK-AR | 4 | −2,1 | +4,8 | −2,4 | −0,4 |
| ALF | 4 | +1,0 | −2,3 | +2,5 | +2,2 |
| SAROS | 3 | +1,6 | **−5,5** | +1,2 | +2,1 |
| Areda Survey | 2 | +2,6 | −4,7 | +2,1 | +1,3 |
| GENAR | 3 | +2,6 | −1,2 | 0,0 | +0,7 |
| OCR | 3 | +1,2 | −3,7 | +1,8 | +0,6 |
| ASAL | 4 | +0,5 | +0,5 | −0,2 | +0,7 |
| AREA | 3 | +0,3 | −0,6 | +0,6 | +0,1 |

---

## 7. Simülatöre çıktı arayüzü (diğer ajanla sözleşme)

`public/aggregate.json` (örnek alanlar):

```json
{
  "as_of": "2026-12-05",
  "scope": "domestic_valid_votes",
  "structural_break": "2026-07-25",
  "parties": {
    "AKP": {"mean": 29.95, "sd_nowcast": 0.73, "sd_state": 0.61, "sd_anchor": 0.41},
    "YEP": {"mean": 23.46, "sd_nowcast": 0.94},
    "...": {}
  },
  "other_residual": 4.19,
  "suggested_systematic_error_sd": {"AKP": 2.5, "YEP": 2.5, "CHP": 1.5, "MHP": 2.5, "IYI": 1.5, "DEM": 1.5, "small": 0.8},
  "house_effects": {"GUNDEMAR": {"YEP": 7.0}},
  "series": {"AKP": [["2026-07-25", 32.2, 0.45], ["2026-08-01", 32.21, 0.39]]},
  "params": {"half_life_days": 21}
}
```

**Monte Carlo için öneri** (ayrıntı diğer ajanda):

```
toplam_SD_p² = sd_nowcast_p² + σ_sistematik_p² + σ_kayma_p(T)²
```

- `σ_sistematik_p` için 2015–2023 verisi, parti başına yaklaşık 1,5–3 puanlık ortak bir sektör hatası öneriyor. 538 de yaklaşık 2 puan ve t(5) dağılımı kullanıyor.
- `σ_kayma(T)`, seçime kalan süreye göre artan rastgele yürüyüş: σ_gün·√T.
- Toplam 100 kısıtı için çekimler log-oran uzayında yapılmalı: `z_p ~ N(log(m_p/m_ref), (SD_p/m_p)²)`, ardından softmax.
- Sektör hatası partiler arasında negatif korelasyonlu olmalı. Örneğin 2018 ve 2023'te CHP fazla, MHP eksik ölçüldü.

---

## 8. Açık sorular

1. **siyasetmarkt izni:** harmanlanmış ortalama için ham satırları kullanmak şartlara uygun mu? Yazılı teyit alınmalı. Alınamazsa siyasetmarkt yalnızca "kontrol/uyarı" kaynağı olur ve eksik anketler manuel giriş formuyla, orijinal kaynak URL'siyle eklenir.
2. **Çapa seçimi:** ev etkileri tüm şirketlerin ortalamasına mı, yalnızca puanlı veya tarafsız şirketlere mi göre merkezlenmeli? YEP'te ±1 puanlık fark yaratıyor.
3. **Ana muhalefetin sistematik fazla ölçülmesi** (4/4 seçim): YEP için kısmi düzeltme bir senaryo düğmesi olsun mu? Önerim: varsayılan kapalı.
4. **Yeni şirket önseli:** +0,30 PM (w = 0,79) uygun mu? Bilinmeyen şirket sayısı arttıkça (2026'da 31 şirketin 16'sı puansız) bu seçim ortalamayı etkiliyor.
5. **Cumhurbaşkanlığı 2023 anketleri ve 2015 seçimleri** puanlamaya eklensin mi? Daha fazla şirket kapsanır ve kalıcılık daha iyi test edilir.
6. **OCR / ORC** aynı şirket mi? Ayrıca ALF / AREA / Areda / Area gibi isim karışıklıkları var. Takma ad tablosu insan gözüyle onaylanmalı.
7. **siyasetmarkt'ın `pollDate` alanı** saha bitişi mi, yayın tarihi mi? Şimdilik yayın − 3 gün varsayıldı.
8. **Yurt dışı oylar:** simülatör ulusal toplamı yurt içi anket ortalaması artı yurt dışı tahmini olarak mı hesaplayacak? 2023'te yurt dışı geçerli oy 1,81 milyondu ve AKP yurt dışında %44 aldı.
9. **Seçim yasağı dönemi** (son 10 gün): site bu sürede yeni anket yayımlamalı mı? Hukuki görüş gerekli.
10. **Kalibrasyon:** yarı ömür ve q parametreleri "sonraki 14 günün anketlerini tahmin etme" çapraz doğrulamasıyla ayarlanmalı. Bu demo varsayılan değerlerle çalıştı.

---

## 9. Dosya listesi

**Betikler** (`/private/tmp/claude-501/s/833665972157/scratchpad/polls/scripts/`):
- `wikitable.py`: wikitext tablo ayrıştırıcı (rowspan/colspan, ref ve link temizleme, Türkçe tarih).
- `parse_next.py`: güncel anket tablosu → `polls_next.csv`.
- `parse_hist.py`: 2023 ve 2018 en.wiki tabloları → `polls_2023.csv`, `polls_2018.csv`.
- `pollsters.py`: şirket adı normalizasyonu (takma adlar).
- `score_pollsters.py`: puanlama ve ampirik Bayes → `pollster_ratings.csv`, `pollster_scores_polls.csv`.
- `merge_sources.py`: Wikipedia ve siyasetmarkt birleştirme, çift kayıt tespiti → `polls_merged.csv`.
- `aggregate.py`: ağırlık, ev etkisi, Kalman/RTS ve ağırlıklı ortalama → `aggregate_<tarih>.json`. Seçenekler: `nohouse`, `hl=<gün>`.

**Veri** (`/private/tmp/claude-501/s/833665972157/scratchpad/polls/data/`):
- `polls_next.csv`, `polls_merged.csv`, `polls_merged_wikionly.csv`
- `polls_2023.csv`, `polls_2018.csv`
- `pollster_ratings.csv`, `pollster_scores_polls.csv`
- `aggregate_2026-12-05.json` (ayrıca `_nohouse`, `_hl10` ve `wikionly/`)
- Ham kaynaklar: `*.wiki`, `*.json`. siyasetmarkt ham verisi ayrı klasörde: `sm/`.
