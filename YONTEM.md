# Altıyüz: Yöntem

Bu belge, uygulamanın ham veriden ekrandaki her sayıya kadar neyi nasıl hesapladığını anlatır. Çalışma ağacındaki koddan ve veri dosyalarından çıkarıldı (5 Aralık 2026; commit edilmemiş değişiklikler dahil). Eski belgelerle kod çeliştiğinde kod esas alındı. Çelişkilerin listesi sonda (§11).

Referanslar `dosya:satır` biçimindedir. Formüllerde yüzde değil oran kullanılır (0,07 = %7), aksi yazılmadıkça.

---

## 1. Özet

Uygulama iki ayrı hattan beslenir. Python hattı 2023 seçim sonuçlarını, seçmen tahminini, 2026 sandalye dağılımını ve bölge profilini tek bir dosyada (`public/data/bolgeler.json`) toplar. Anket hattı Vikipedi ve siyasetmarkt anketlerinden ev etkisi düzeltilmiş bir Kalman ortalaması çıkarır (`data/anketler/ozet.json`, `public/data/anketler.json`). Tarayıcıda motor, anket ortalamasını (yurt içi ulusal pay) 2023 bölge sonuçlarından bir "yapısal adım" ve bir "akış (geçiş) modeli" ile 87 bölgeye indirir. Bölge oylarını kayıtlı seçmen × katılım × geçerli oy oranıyla kurar, yurt dışı oylarını 298 sayılı Kanun md. 94/B'ye göre ekler, %7 barajı (ittifak kuralıyla) ve bölge bazında D'Hondt'u uygular. Aynı adımlar ulusal, bölgesel, seçim bölgesi ve katılım şoklarıyla 5.000 kez (simülasyon modunda 3.000) tekrarlanır. Aralıklar bütün turlardan, ekrandaki bütün sandalye sayıları ise bütün turların ortancalarından kurulan tek bir tutarlı meclisten ("uzlaşı meclisi", §7.4) okunur. Arayüz olasılık yüzdesi göstermez (çoğunluk ve baraj olasılıkları motorda hesaplanır, testlerde kullanılır).

Akış:

1. `pipeline/scripts/build_bolgeler.py` → `public/data/bolgeler.json` (2023 oyları, yurt dışı, seçmen, sandalye, NUTS-1, profil, gizli oy tahmini).
2. `pipeline/scripts/anket/anket.py` → `data/anketler/ozet.json` (projeksiyon girdisi, derlemeye gömülü) ve `public/data/anketler.json` (eğilim, anket listesi, ev etkileri).
3. Tarayıcıda `tabanHazirla` (`src/engine/taban.ts:114`): CHP–İYİ ortak liste düzeltmesi, aday gösterilmeyen bölgelerde gizli oy, 2023 pay matrisi.
4. Hedef paylar T (yurt içi, toplam 1): `hedefDizisi` (`src/engine/projeksiyon.ts:45`).
5. Yapısal adım `yapisal` (`src/engine/taban.ts:230`): 2023 kolonlarından 2026 parti listesine.
6. Akış adımı `akis` (`src/engine/akis.ts:24`): bölge paylarını ulusal hedefe taşır.
7. Oy ağırlıkları `oyAgirliklari` (`src/engine/katilim.ts:57`): seçmen × katılım × geçerli oran.
8. Sandalye `sandalyeDagit` (`src/engine/sandalye.ts:39`): yurt dışı ekleme, baraj, D'Hondt.
9. Monte Carlo `simuleEt` (`src/engine/montecarlo.ts:150`): 3–8 şoklarla tekrar, özet, uzlaşı meclisi (`src/engine/uzlasi.ts`).
10. Arayüz `src/lib/durum.svelte.ts`: hangi sayının hangi kaynaktan okunacağı (§8).

---

## 2. Veriler

### 2.1 Girdi dosyaları

| Dosya | İçerik | Kullanım |
|---|---|---|
| `data/raw/ysk2023/cevre.csv`, `cevre_parti.csv` | YSK 2023/1255 kesin sonuç kararı (RG 30.05.2023), 87 çevre: kayıtlı, oy kullanan, geçerli; 25 parti ve bağımsızların çevre ve yurt dışı oyu. Taranmış PDF'ten OCR | 2023 bölge oyları, seçmen, katılım, yurt dışı oyları |
| `data/raw/wiki/tr_2023_genel_secim.wiki` | Vikipedi "İllere göre sonuçlar" tablosu | Bölge adları, 2023 sandalye sayısı ve kazanılan sandalyeler (doğrulama), yurt dışı eklenmiş geçerli oyla çapraz kontrol |
| `data/raw/secmen/sandalye_il.csv` | İl milletvekili sayıları: 2023 ve YSK 2026/109 | Bir sonraki seçimin sandalyeleri |
| `data/raw/secmen/secmen_tahmin_2028.csv` | Bölge başına kayıtlı seçmen, 7 Mayıs 2028 tahmini | Bölge oy ağırlığı |
| `data/raw/secim_sonuclari_2023_2018.csv` | İlçe bazında 2018/2023 sonuçları (liberbey, MIT) | Yalnızca 7 ortak liste ilinde 2018 CHP/İYİ oranı |
| `data/raw/profil/bolge_profili.csv` | 87 bölge × demografik/sosyoekonomik değişken (2018, 2023, 2025) | Profil kartı, benzer bölgeler, demografik çarpan, gizli oy modeli |
| `pipeline/secim_bolgeleri.json` | Büyükşehir ilçe → seçim bölgesi eşlemesi, 12 NUTS-1 bölgesi | NUTS-1 ataması, harita |
| `data/raw/geo/*.geojson` (git'te yok) | geoBoundaries ilçe/il sınırları (OSM) | Yalnızca harita geometrisi (`harita.topo.json`) |
| `data/anketler/sirket_puanlari.csv` | 32 şirketin 2023 (ve 2018) isabetinden puan ağırlığı (`rating_weight`, 0,70–1,59) | Anket ağırlığı |
| `data/anketler/elle.json` | Elle dışlama/düzeltme/ekleme | Anket birleştirme |
| `data/varsayimlar/varsayimlar.json` | Partiler, taban kuralları, ek partiler, gizli oy kuralları, demografik kırılımlar, ittifak senaryoları, olaylar | Motorun bütün varsayımları |

`data/raw/yerel2024/` ve `tr_2023_yurt_disi.wiki`, `tr_2023_gumruk.wiki` hiçbir betik ya da motor tarafından okunmuyor.

### 2.2 2023 bölge oyları

`build_bolgeler.py` 11 kolon tutar: `akp, chp, mhp, iyi, ysp, yrp, zafer, tip, bbp, memleket, diger` (`build_bolgeler.py:39`). Listede olmayan partiler ve bağımsızlar `diger` kolonuna eklenir (`build_bolgeler.py:215`). Betik şunları sınar ve tutmazsa durur:

- Her bölgede parti oylarının toplamı = geçerli oy (`:220`).
- Vikipedi'nin bölge geçerli oyu = YSK'nın yurt dışı eklenmiş toplamı (`:222`).
- Yurt içi geçerli toplam = 52.628.182 (`:223`).
- Yurt dışı parti oyları toplamı 1.814.406'dan en fazla 87 oy farklı; fark (bölge yuvarlamaları) `diger`e yazılır (`:224–225`).

`bolgeler[].oy` yurt içi geçerli oylardır. Yurt dışı ayrı tutulur (`yurtdisi.oy`).

### 2.3 Yurt dışı oyları (298 sayılı Kanun md. 94/B)

Her bölgenin geçerli oyu aynı oranda (yurt dışı geçerli / yurt içi geçerli; 2023'te 1.814.406 / 52.628.182 = %3,448) artırılır. Bu ek oy partilere yurt dışındaki payları oranında bölünür:

```
yd[p, c] = YD[p] × geçerli[c] / Σ geçerli          (build_bolgeler.py:160–163)
```

Motor aynı kuralı her senaryoda kendi oy ağırlıklarıyla uygular (§6). Yurt dışı seçmeni 2018→2023 doğrusal eğilimiyle 7 Mayıs 2028'e uzatılır (`build_bolgeler.py:244–245`): 3.810.110. Yurt dışı katılımı 2023 düzeyinde sabittir: 1.841.846 / 3.423.759 = %53,80; geçerli oranı 1.814.406 / 1.841.846.

### 2.4 2023 sonucunun yeniden üretilmesi

Build betiği 2023 sandalyelerini kesin oylar, 94/B kuralı ve %7 ittifak barajıyla yeniden hesaplar. 87 bölgenin hepsinde büyük beş partinin sandalyesi ve YRP + TİP toplamı resmî sonuçla aynı değilse durur (`build_bolgeler.py:176–196`). Küçük partilerin 2023 sandalyeleri (YRP 5, TİP 4) aynı hesapla ayrıştırılır (`:324–330`).

### 2.5 Bir sonraki seçimin sandalyeleri (YSK 2026/109)

İl sayıları `sandalye_il.csv`'den, büyükşehir bölgeleri betiğin içindeki listeden gelir (`build_bolgeler.py:55`, `BOLGE_2026`): İstanbul 35/25/36, Ankara 13/11/13, İzmir 14/14, Bursa 11/10. Toplam 600 sınanır. 2023'e göre değişenler (DEGISIKLIKLER.md): İstanbul 98→96 (2. bölge 27→25); Ankara III, Antalya, Bursa I, Eskişehir, Muğla, Şanlıurfa, Tunceli +1; Erzurum, Hatay, Kütahya, Yozgat, Karabük −1. Motor varsayılan olarak bu dağılımı kullanır (`taban.ts:153`, `secim = 'gelecek'`). 2023 dağılımı yalnızca yeniden üretme testlerinde seçilir.

**Sınır değişikliği (v2).** YSK 2026/109 (RG 03.03.2026, 33185) Güdül'ü Ankara 2. bölgeden 3. bölgeye aldı; büyükşehirlerdeki tek ilçe değişikliği budur (İstanbul, İzmir, Bursa ilçe listeleri 2023 ile aynı). `pipeline/secim_bolgeleri.json` 2023 tanımını korur, değişiklik `degisiklik2026` altında yazılır. 2023 oyları resmî çevre tutanaklarından geldiği için bölge alanları 2023 sınırlarında kalır (yeniden üretme testi); build betiği Güdül'ün 2023 yurt içi oyunu (ilçe CSV'sindeki paylar × 6.219 geçerli oy), seçmenini ve oy kullananını `sinirDegisiklikleri` olarak yazar, motor gelecek seçim hesabında bunları Ankara II'den Ankara III'e taşır. Seçmen tahmini (§2.6) Güdül'ü zaten 3. bölgede sayar; harita da yeni sınırla çizilir. Bölge profili ve 2024 yerel meclis oyu 2023 sınırlarında kalır (Güdül Ankara III'ün nüfusunun binde 3'ü). Etki: ölçülebilir sandalye farkı yok.

### 2.6 Seçmen tahmini (7 Mayıs 2028)

`secmen_tahmin_2028.csv` hazır bir dosyadır; üretimi `docs/arastirma/scripts-secmen/` altında, yöntemi `docs/arastirma/secmen-verisi-raporu.md` §5'te:

- Ulusal yurt içi: 2015–2024 kütüğüne doğrusal eğilim, eğim 883.452 kişi/yıl. Geriye dönük sınamada hata %0,5'in altında.
- İl payı: 2023 payına, 2018→2023 yıllık pay değişiminin yarısı eklenir (sönümlü eğilim), sonra ulusal toplama ölçeklenir. Bu adım geriye dönük sınanmadı (raporda il başına ±%3 belirsizlik).
- Bölge payı: il içinde 2023 çevre oranı sabit.

Dosyadaki yurt içi toplam: 65.088.641. Seçim tarihi `SECIM_TARIHI = 2028-05-07` (`build_bolgeler.py:47`).

### 2.7 CHP–İYİ ortak liste düzeltmesi

2023'te CHP adayları 7 ilde İYİ listesinden girdi; YSK sonucunda bu illerde CHP oyu yok gibi görünür. Build betiği bu bölgeleri "CHP payı %3'ün altında" ölçütüyle bulur ve tam 7 tane olduğunu sınar (`build_bolgeler.py:266–274`). Her birine 2018'deki il düzeyi CHP / (CHP + İYİ) oranını yazar (ilçe CSV'sinden geçerli oyla ağırlıklı, `:130–145`):

| Bölge | `ortakListeChpOrani` |
|---|---:|
| Aksaray | 0,4733 |
| Bayburt | 0,3826 |
| Bitlis | 0,4105 |
| Çankırı | 0,3441 |
| Gümüşhane | 0,3813 |
| Muş | 0,3161 |
| Yozgat | 0,6041 |

Motor bu oranla İYİ listesinin oyunu böler (`taban.ts:132–136`):

```
taşınan = oy_İYİ × oran;   oy_İYİ ← oy_İYİ − taşınan;   oy_CHP ← oy_CHP + taşınan
```

**Tersi (v2): İYİ'nin liste vermediği 9 il.** YSK 2023/643 kesin aday listelerine göre İYİ 78, CHP 80 çevrede liste verdi. İYİ'nin listesiz kaldığı Adıyaman, Bartın, Batman, Çorum, Düzce, Erzincan, Hakkâri, Rize ve Van'da İYİ seçmeni CHP listesine oy verdi (beşinde İYİ il başkanı CHP listesinde 2. sıradaydı). Bu bölgelerde CHP oyu şişkin, İYİ'nin tabanı sıfır görünür (v1'de Erzincan'da kalan CHP %36, Çorum %31). Build betiği bu bölgeleri "İYİ payı %0,5'in altında" ölçütüyle bulur, tam bu 9 il olduğunu sınar ve 2018 il düzeyi İYİ / (CHP + İYİ) oranını `ortakListeIyiOrani` olarak yazar: Adıyaman 0,31, Bartın 0,19, Batman 0,45, Çorum 0,30, Düzce 0,32, Erzincan 0,14, Hakkâri 0,29, Rize 0,32, Van 0,35. Motor CHP listesinin oyunu bu oranla İYİ'ye taşır (`oy_İYİ += oy_CHP × oran`). Örnek, Çorum 2023 tabanı: İYİ %0 → %9,2, CHP %31,0 → %21,8.

Düzeltmeler varsayılan olarak açıktır; yalnızca 2023'ü birebir yeniden üreten testlerde kapatılır.

### 2.8 Aday gösterilmeyen bölgelerde gizli oy

2023'te TİP 33 bölgede (YSP lehine), Zafer 12 bölgede aday göstermedi. Bu bölgelerde 2023 tabanı 0'dır; akış modeli sıfır tabandan oy büyütemediği için (§5.3) motor bu bölgelere bir "gizli oy" yazar.

**Profil modeli** (`pipeline/scripts/profil.py:78–85`, build sırasında): partinin aday gösterdiği bölgelerde

```
logit(pay_i) = b0 + Σ_v b_v · z_iv
```

ridge regresyonu kurulur. z: 11 değişkenin 87 bölge üzerinden z-skoru (2023 değerleri, yoğunluk logaritmik; `profil.py:19–21`): üniversite mezunu payı, 18–24 payı, 65+ payı, emekli payı, hane büyüklüğü, aynı ilde kayıtlı nüfus payı, ilçe SEGE ortalaması, yoğunluk, SGK 4/a payı, tarım katma değeri payı, Kürt nüfus tahmini (Mutlu, 1965 sayımı). Ceza λ·n, λ = 0,3, kesişim cezasız (`profil.py:67–75`). Model aday gösterilmeyen bölgelere uygulanır ve `bolgeler[].gizliOy` olarak yazılır (TİP ve Zafer için, `build_bolgeler.py:282–289`). Girdi payları ortak liste düzeltmesinden önceki ham 2023 paylarıdır.

**Motordaki kural** (`taban.ts:70–112`, parametreler `varsayimlar.json` `girmedigiBolgeler`). Partinin 2023 oyu 0 olan her bölge i için:

```
ρ = Σ oy_parti / Σ oy_benzer     (partinin girdiği bölgelerde; aynı NUTS-1'de ≥ 2 böyle bölge varsa o NUTS-1'in,
                                   yoksa ülkenin oranı)
oran tahmini   = ρ × oy_benzer,i
profil tahmini = gizliOy_i × (bölgenin toplam oyu)
tahmin2023 = (1 − a) × oran tahmini + a × profil tahmini     (profil tahmini yoksa yalnız oran tahmini)
ρ24 = Σ oy_parti,2023 / Σ (yerel2024_parti × bölge oyu)       (2023'te girdiği VE 2024'te meclis listesi olan bölgelerde)
yerel tahmin = ρ24 × yerel2024_parti,i × (bölgenin toplam oyu)
tahmin = (1 − y) × tahmin2023 + y × yerel tahmin             (2024'te listesi yoksa yalnız tahmin2023)
taban   = kaynakTabani varsa min(oy_kaynak,i, yerel2024_kaynakTabani,i × bölge oyu), yoksa 0
taşınan = min(tahmin, tavan × oy_kaynak,i, oy_kaynak,i − taban)   → kaynak partilerden oranlı
taşma   = min(tahmin − taşınan, tasmaTavan × oy_taşma,i)    → taşma partilerinden oranlı
bölgenin toplam oyu değişmez
```

`yerel2024`: 31 Mart 2024 yerel seçiminde partinin meclis oyu payı (büyükşehirlerde belediye meclisi, öteki illerde il genel meclisi; YSK Sonuç Bilgi Sistemi, `data/raw/yerel2024/bolge.csv`, `bolgeler[].yerel2024`). Meclis oyu, başkanlık oyuna göre aday etkisinden daha az etkilenen parti listesi oyudur.

| Parti | benzer | kaynak | tavan | taşma (tavan) | a (profil) | y (yerel) | ρ24 |
|---|---|---|---:|---|---:|---:|---:|
| TİP | CHP (ortak liste düzeltmesinden sonraki) | YSP | 0,65 | CHP (0,10) | 0,5 | 0,5 | ≈ 3,8 |
| Zafer | MHP + İYİ | MHP + İYİ | 0,25 | – | 1 | 0,5 | ≈ 0,93 |

TİP'te YSP tabanı (v2, `kaynakTabani: "dem"`): TİP payı alındıktan sonra YSP, DEM'in 2024 meclis payının altına inmez. v1'de Kocaeli'de YSP %5,7'den %2,0'ye düşüyordu, DEM'in 2024 meclis payı %2,7 iken; şimdi %2,7'de kalır, TİP'in kalan kısmı CHP'den (taşma) gelir (Kocaeli 2023 tabanı: TİP %4,5, YSP %2,7, CHP %22,5). Aynı sınır İzmir I'de YSP'yi %5,1 yerine %5,6'da tutar.

TİP'te taşma: 2024'te TİP'in Ankara I'deki meclis oyu (%1,74; Ankara III'te %0,35) 2023'teki YSP oyuna (%3,96) sığmayacak kadar güçlü bir taban gösteriyor; TİP'e yakın seçmenin bir kısmı 2023'te TİP'in girmediği bölgede CHP'ye oy vermiş sayılır.

Ağırlıklar birini-dışarıda-bırak doğrulamasına dayanır (partinin 2023'te aday gösterdiği bölgelerde gerçek 2023 payı tahmin edilir; `docs/arastirma/scripts-model/gizli_oy_cv.py`, `docs/arastirma/scripts-model/yerel2024_cv.py`):

| Parti | Yöntem | MAE (puan) | Oy ağırlıklı MAE | r |
|---|---|---:|---:|---:|
| TİP (54 bölge) | NUTS-1 oranı | 0,81 | 0,83 | 0,61 |
| | NUTS-1 ⊕ profil | 0,65 | 0,74 | 0,64 |
| | NUTS-1 ⊕ profil ⊕ 2024 meclis (kullanılan) | 0,64 | 0,67 | 0,87 |
| Zafer (75 bölge) | NUTS-1 oranı | 0,80 | 0,54 | 0,34 |
| | profil | 0,39 | 0,54 | 0,74 |
| | profil ⊕ 2024 meclis (kullanılan) | 0,35 | 0,44 | 0,86 |

Örnek (2023 tabanı): Ankara I TİP %4,90, YSP %1,38, CHP %39,8 (ham: 0, %3,96, %42,2).

Düzeltmelerin (ortak liste her iki yönde, gizli oy) 2023 yurt içi ulusal tabana (B23) etkisi (motorla hesaplandı):

| Kolon | Ham | Düzeltilmiş |
|---|---:|---:|
| CHP | %25,41 | %25,21 |
| İYİ | %9,90 | %9,95 |
| YSP | %8,79 | %8,38 |
| TİP | %1,72 | %2,26 |
| Zafer | %2,28 | %2,33 |
| MHP | %10,04 | %10,01 |

### 2.9 Bölge profili

`profil.ozet` (`profil.py:94–109`) arayüz ve demografik çarpan için 2025 değerlerini yazar: yaş (18+ içinde 18–24, 25–34, 35–44, 45–54, 55+), eğitim (25+ içinde ilkokul ve altı, ortaokul, lise, yükseköğretim; bilinmeyen hariç), 65+ payı, öğrenci payı, emekli payı (il değeri), göçmen payı (1 − aynı ilde kayıtlı), SEGE, yoğunluk. Türkiye ortalaması 18+ nüfusla ağırlıklıdır (`:112–125`). SEGE sırası 87 bölge içinde büyükten küçüğe (`build_bolgeler.py:281`). "Benzer bölgeler": 10 değişkenin (2025) z-skoru uzayında öklid uzaklığı en küçük üç bölge (`profil.py:25–26, 88–91`).

---

## 3. Anket ortalaması

Kod: `pipeline/scripts/anket/`. Varsayılan parametreler `ortala.py:11–23`.

### 3.1 Kaynaklar

- **Vikipedi** (tr), "Bir sonraki Türkiye genel seçimleri için yapılan anketler". En az 24 saat önceki son revizyon alınır (vandalizme karşı; `cek.py:15, 29–43`). Sütunlar başlıktan eşlenir (`ayristir.py:11–14`): AKP, CHP, MHP, İYİ, DEM, YRP, ZP, TİP, A (Anahtar), YEP, Diğer. Tanınmayan başlık çıkarsa hat durur ve hiçbir dosya yazılmaz.
- **siyasetmarkt.com** `/api/polls` (`ayristir.py:97–122`). Tanınmayan partiler "diğer"e eklenir. BBP yalnızca bu kaynakta ayrı sütun olarak var.

### 3.2 Birleştirme ve süzme (`birlestir.py`)

- Şirket adları tek anahtara indirilir (`sirketler.py`).
- Aynı şirketin siyasetmarkt anketi, Vikipedi saha bitişinin −3…+10 günü içindeyse (ya da Vikipedi kaydı yalnız ay bilgili ve ay aynıysa) aynı anket sayılır. Vikipedi değerleri kullanılır, siyasetmarkt'tan yalnız bağlantı, Vikipedi'de yalnız ay yazıyorsa aynı aydaki yayın günü, bir de Vikipedi'de sütunu olmayan partinin (BBP) oranı alınır; bu oran "diğer"den düşülür (`birlestir.py:43–59`).
- `elle.json` dışlama, düzeltme ve eklemeleri uygulanır (`:61–78`).
- Anketin temsil ettiği gün (`orta_tarih`, `:19–27`): saha başı ve sonu biliniyorsa ortası; yalnız ay biliniyorsa ayın 15'i; yalnız yayın tarihi biliniyorsa yayın − 3 gün.
- Kırılma: `varsayimlar.json` `olaylar` içindeki en son `kirilma` tarihinin ertesi günü; şu an 2026-07-25 (`anket.py:50–54`). Orta tarihi bundan önce olan anketler atılır (`birlestir.py:81`).
- "Diğer"i %8'i aşan anket PR açıklamasında uyarılır (kaynakta eksik parti ya da dağıtılmamış kararsız olabilir); değerler değiştirilmez.
- Doğrulama hataları (gelecek tarih, 0–60 dışı değer) hattı durdurur (`:84–100`).
- Ortalamaya giren partiler: en az 5 ankette değeri olanlar (`anket.py:112`).

### 3.3 Hazırlık (`ortala.py:37–60`)

Her anket q için:

- CHP iç anketi (`CHP_IC`) tamamen dışlanır (`:41`).
- Değerlerin (izlenen partiler + diğer) toplamı 100'den 0,5 puandan fazla saparsa 100'e ölçeklenir (`:47–48`). Kararsız dağıtımı ayrıca yapılmaz.
- Puan çarpanı rw = √puan (v2.3; önce rw = puan). Puan `sirket_puanlari.csv` `rating_weight`, puanı olmayan şirkette 0,79 (rw 0,89). Karekök şirketler arası farkı daraltır: puanlar neredeyse yalnız 2023'e dayanıyor, o seçimde sektör muhalefeti yüksek ölçtüğü için AK Parti'yi yüksek gösteren şirketler iyi puan aldı. Kırılma sonrası 55 anketi 1–4 gün önceden öngörme sınamasında altı partinin ortalama RMSE'si: puan 1,852, √puan 1,834, eşit ağırlık 1,819 (fark küçük; sınama anketleri öngörür, seçimi değil). siyasetmarkt'ın kendi anketi için rw en fazla 0,5. Yalnız ay bilgisi olan anket ×0,8 (`:49–53`).
- Örneklem n = min(örneklem, 5000); bilinmiyorsa 1200 (`:54`).
- k = aynı şirketin ±30 gün içindeki anket sayısı, kendisi dahil (`:58–59`).

### 3.4 Ölçüm modeli ve Kalman süzgeci

Her parti p ayrı işlenir. m = partinin bütün anketlerdeki ham ortalaması. Gözlem:

```
y'_q = y_q − h_{f(q),p}                                   (ev etkisiyle düzeltilmiş değer)
örnekleme varyansı  v_q = max(m, 0,5) × (100 − m) / n_q × 1,5       (deff = 1,5)
gözlem varyansı     R_q = (v_q + σ²_ns,p) × √k_q / rw_q        (gozlem_varyansi, ortala.py:63–69)
```

Durum modeli (yerel düzey, günlük adım, gün 0 = kırılma günü):

```
μ_t = μ_{t−1} + η_t,   η_t ~ N(0, q),   q = (0,20 × √(max(m, 1) / 25))²      (ortala.py:30–34)
başlangıç: μ_0 = ilk 14 günün y' ortalaması (yoksa hepsinin),  P_0 = 5²
güncelleme (aynı gündeki anketler sırayla):
   K = P / (P + R_q);   μ ← μ + K (y'_q − μ);   P ← (1 − K) P
```

Ardından RTS düzleştiricisi geriye doğru uygulanır (`:84–87`). σ²_ns,p örneklem dışı varyanstır (ilk değer 1,0; §3.5'te yeniden tahmin edilir). Katsayı 0,20, kırılma sonrası anketlerde bir sonraki anketi en iyi öngören değer olarak seçildi (DEGISIKLIKLER.md; araştırma raporunda 0,10 idi).

### 3.5 Ev etkileri (4 yineleme, `ortala.py:118–151`)

Her yinelemede önce bütün partilerin eğilimi yukarıdaki gibi bulunur, sonra şirket f ve parti p için:

```
μ̂_q = düzleştirilmiş eğilimin anket günündeki değeri
R_q  = (v_q + σ²_ns,p) × √k_q / rw_q              (eğilimdeki gözlem varyansıyla aynı)
τ_p  = 0,5 + 0,12 × m                              (önsel SD)
h_f  = Σ_{q∈f} (y_q − μ̂_q) / R'_q  /  ( Σ_{q∈f} 1/R'_q + 1/τ_p² )      (büzülmeli tahmin)
merkezleme: ω_f = max rw_f × min(şirketin bu partide anket sayısı, 3)
            h_f ← h_f − Σ_f ω_f h_f / Σ_f ω_f        (puan ağırlıklı ortalama 0)
σ²_ns,p ← max(0,25;  ort(e²) − ort(v)),   e = y − μ̂ − h_eski      (anket sayısı > 5 ise)
```

4 yinelemeden sonra eğilim, yayımlanan son ev etkileriyle bir kez daha hesaplanır. Ev etkileri tüm şirketlerin puan ağırlıklı ortalamasına göredir. Sektörün ortak hatasını gidermez.

### 3.6 Çıktılar (`ortala.py:152–175`, `anket.py:120–180`)

- Güncel ortalama: son günün süzülmüş değeri `xf[T]` (T = bugün − kırılma; son günde düzleştirilmiş değerle aynı).
- SD: `√(P_T + çapa_sd²)`, çapa_sd = ev etkilerinin standart sapması / √(şirket sayısı).
- `otuzGunOnce`: 30 gün önceki düzleştirilmiş değer.
- Günlük seri: düzleştirilmiş ortalama ve SD (arayüzdeki eğilim grafiği).
- Sağlama: üstel ağırlıklı yedek ortalama, w = rw × √(n/1500) × 0,5^(yaş/21) / √k, son 120 gün. Kalman'dan 1 puandan fazla sapan parti PR açıklamasına uyarı olarak yazılır; sonuca girmez.
- Diğer = 100 − Σ ortalamalar; negatifse hepsi 100'e ölçeklenir ve Diğer = 0 (`anket.py:121–124`).
- Projeksiyon girdisi: her parti onda bire yuvarlanır, Diğer = 100 − Σ yuvarlanmış (`anket.py:127–128`).

`ozet.json` içindeki `sd` değerleri motorda kullanılmaz. Monte Carlo'nun ulusal belirsizliği kendi formülüyle hesaplanır (§7.1).

5 Aralık 2026 ortalaması (31 şirket, 72 anket; `data/anketler/ozet.json`):

| AK Parti | YENİ | CHP | DEM | MHP | İYİ | Zafer | Anahtar | YRP | TİP | BBP | Diğer |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 29,2 | 23,6 | 5,9 | 9,1 | 7,7 | 7,8 | 3,9 | 3,5 | 3,0 | 1,6 | 1,7 | 3,0 |

### 3.7 Otomasyon

`.github/workflows/anketler.yml` günde iki kez (cron `0 3,15 * * *` UTC = 06:00 ve 18:00 TSİ) `anket.py --cek --yalniz-degisirse` çalıştırır. Anket listesi değişmediyse dosya yazılmaz. Değiştiyse PR açılır; birleştirme elle yapılır.

---

## 4. Senaryo

### 4.1 Partiler ve taban kuralları (`varsayimlar.json`)

| Parti | Taban kuralı | θ | Hükümet işareti |
|---|---|---:|---|
| AK Parti | mevcut: `akp` | 0 | evet |
| YENİ Parti | bölünme: kaynak `chp`, eğim yok | 0,5 (v2.2) | |
| CHP | bölünme: kaynak `chp`, η = −1 (MC'de σ 0,5), demografi `chp_yep` güç 0,25 | 0,5 (v2.2) | |
| DEM | mevcut: `ysp`; 2024 meclis eğimi λ = 0,3 (§5.2) | 0,5 | |
| MHP | mevcut: `mhp` | 0 | evet |
| İYİ | mevcut: `iyi` | 0 | |
| Zafer | mevcut: `zafer` | 1 (v2.1) | |
| Anahtar | yeni: düz 0,5 × (1 − bölgenin 2023 YSP payı); donör İYİ 0,3, Zafer 0,1, MHP 0,1; demografi `anahtar_yas` güç 0,5 | 0 | |
| YRP | mevcut: `yrp` | 0,5 (v2.2) | evet |
| TİP | mevcut: `tip` | 0,5 | |
| BBP | mevcut: `bbp` | 0,5 (v2.2) | evet |
| Diğer | kalan (atanmamış 2023 kolonları: `memleket`, `diger`) | 0 | |

"Hükümet işareti" yalnızca Monte Carlo'daki ortak blok şoku içindir; ittifaktan bağımsızdır.

Ek partiler (bir senaryonun `ekli` listesiyle ya da simülasyonda "Parti ekle" ile; hepsi `yeni` tabanlı, demografisiz): SP, DEVA, GP, HÜDA PAR, DP, TKP, SOL, EMEP. Başlangıç oyları ve donörleri `varsayimlar.json` `ekPartiler`. SP ve DEVA'nın profili yarı düz, yarı kendi 2024 meclis coğrafyası; GP'ninki düz 0,4, AKP 0,25, YRP 0,1, 2024 meclis 0,25 (yalnız 51 bölgede listeliydi). Eklenince başlangıç oyu Diğer'den alınır; Diğer yetmezse toplam 100'e ölçeklenir (`senaryoHedefi`, `varsayilanSenaryo.ts`; simülasyonda `partiEkle`). Anketlerde ölçülmedikleri için Monte Carlo'daki ortalama belirsizliği yerine `sd` kullanılır (SP ve DEVA 0,5 puan, yalnız siyasetmarkt ölçüyor).

Dosya yüklenirken `dogrula` (`varsayimlar.ts:13–54`) ve ek kontroller (`:56–89`) tanımları sınar: tekrarlanan kimlik, aynı 2023 kolonunu iki `mevcut` partinin kullanması, bir kolonun hem `mevcut` hem `bolunme` kaynağı olması, birden fazla `kalan`, bir partinin iki ittifakta olması, demografi kırılımının 5 yaş ve 4 eğitim grubu olması vb. Hata varsa uygulama açılmaz.

### 4.2 Hedef paylar (T)

T yurt içi ulusal paydır, çünkü anketler yurt içi örneklemle yapılır. `hedefDizisi` (`projeksiyon.ts:45–52`) negatifleri 0'a çeker ve toplamı 1'e normalize eder. Simülasyonda sürgülerin toplamı 100 olmak zorunda değildir; motor sessizce normalize eder ("100'e tamamla" düğmesi değerleri onda bire yuvarlayıp artığı en büyük partiye verir, `durum.svelte.ts:361–369`).

### 4.3 İki mod

| | Projeksiyon | Simülasyon |
|---|---|---|
| Hedef | `ozet.json` ortalaması (derlemeye gömülü, `varsayilanSenaryo.ts`); senaryonun ek partileri başlangıç oyuyla, Diğer'den | Kullanıcının sürgüleri (0–50, adım 0,1); başlangıç projeksiyon |
| Partiler | `varsayimlar.partiler` + senaryonun `ekli` partileri | Aynı + eklenen ek partiler (Diğer en sonda) |
| İttifaklar | Seçili senaryonun ittifakları (§4.4) | Kullanıcı değiştirebilir; boş ittifaklar düşer |
| Baraj | %7 | Sürgü 0–10, adım 0,5 (URL 0–15 kabul eder) |
| Katılım | Her bölgenin 2023 katılımı | Sürgü %70–95 (URL 50–99) ya da 2023 düzeyi |
| Tarihsel sapma | Kapalı | İsteğe bağlı (§7.6) |
| Monte Carlo turu | Her senaryo için 5.000; üretimde derlemede önceden hesaplanır (aşağıda), geliştirmede her senaryo ayrı worker'da | 3.000; senaryo seçili projeksiyon senaryosuyla aynıysa onun 5.000 turu kullanılır |
| Tohum | 20261205 (sabit) | 20261205 (sabit) |

Projeksiyonun girdisi sabit olduğu için (varsayılan senaryo, sabit tohum) sonucu her ziyaretçide aynıdır. Üretim derlemesi (`npm run build`) bu yüzden senaryoyu Node'da bir kez hesaplar (`pipeline/scripts/projeksiyon.mjs` → `dist/data/projeksiyon-<senaryo>.json`, senaryo başına yaklaşık 25 KB sıkıştırılmış); sayfa sonucu bu dosyadan okur ve uzlaşı meclisini ilk anda gösterir. Dosyada turların ham dizileri yok, yalnız özetler ve arayüzün okuduğu bölge dizileri var (`src/lib/ozetle.ts`). Hesabın girdisi dosyaya yazılır; sayfadaki girdiyle tutmazsa ya da dosya yüklenemezse projeksiyon tarayıcıda worker'la hesaplanır, sonuç aynıdır. Her deploy derlemeyi yeniden çalıştırdığı için dosya kodla hep uyumludur. Aynı betik varsayılan senaryonun uzlaşı meclisini (parti sandalyeleri, %5–95 aralık, ittifak toplamları) `dist/index.html`'deki `#statik` bloğuna düz HTML olarak da yazar; bu blok yalnız JavaScript çalıştırmayan tarayıcı ve botlar içindir, JavaScript açıkken görünmez ve uygulama açılınca silinir.

Simülasyon her değişiklikten 180 ms sonra yeniden çalışır (`durum.svelte.ts:339`); yeni çağrı eskisini iptal eder (`montecarloIstemci.ts:39–43`). Sürgü oynarken meclis anlık merkez hesapla güncellenir, Monte Carlo bitince uzlaşı meclisine geçer.

Paylaşılan simülasyon linki yalnız girdileri taşır; sonuç linki açanın tarayıcısında hesaplanır (3.000 tur). Tohum sabit olduğu için aynı link her cihazda aynı sayıları verir. Linkle açılışta hesap bölge verisini beklemeden başlar (worker veriyi kendisi yükler) ve ilk ekran sonuç gelince gösterilir; anlık merkez hesap bu ilk hesapta gösterilmez, linki açan paylaşanın gördüğü sayıyı ilk anda görür. Dokunulmamış senaryo projeksiyonun aynısıdır ve onun sonucunu beklemeden kullanır. Simülasyon moduna geçilince worker önceden açılıp bölge verisini hazırlar; ilk sürgü hareketinde hesap hemen başlar. Tohum hep aynı olduğu için iki senaryo aynı rastgele sayılarla karşılaştırılır. `belirsizlik` çarpanı arayüzde ayarlanamaz, hep 1'dir.

URL parametreleri (`simKodla`, `simCoz`): `o` = `parti_oy-…`, `i` = `ittifak_parti.parti-…`, `b` = baraj, `s=1` = sapma, `k` = katılım, `mod=sim`, `senaryo=b` (varsayılan dışındaki projeksiyon senaryosu), `dil=en`. Linkten gelen girdi süzülür: bilinmeyen parti adları atlanır, yinelenen ittifak kimliği ve bir partinin ikinci ittifakı yok sayılır, Diğer ittifaka giremez, `b` yoksa baraj varsayılanda kalır. Oylar toplamı 0 ya da tanımlar tutarsızsa link açılmaz; projeksiyonun senaryosu bir uyarıyla gösterilir (`src/lib/durum.test.ts`).

### 4.4 İttifak varsayımı

İttifaklar resmen belli olmadığı için projeksiyon beklenen ittifakları varsayar (`varsayimlar.json` `senaryolar`; v3'ten beri tek senaryo, kimliği `a`). Listeye ikinci bir senaryo yazılırsa her biri ayrı hesaplanır ve arayüzde seçici çıkar.

| İttifak | Partiler |
|---|---|
| Cumhur | AKP, MHP, BBP |
| YENİ–TİP | YENİ, TİP |
| DEM–CHP | DEM, CHP |
| İYİ–Zafer–Anahtar | İYİ, Zafer, Anahtar |
| Saadet–DEVA–YRP | Saadet, DEVA, YRP |

Saadet ve DEVA anketlerde ayrı ölçülmez; `ekli` partiler olarak başlangıç oyları (%1,2 ve %1,1) Diğer'den alınır. Diğer yetmezse ikisi Diğer'e sığacak kadar orantılı küçülür (`senaryoHedefi`), ölçülen partilerin oyu anket ortalamasında kalır. 22 Aralık ortalamasında Diğer %1,8 olduğu için ikisi de %0,9 alır.

İttifak yalnızca barajı etkiler; ittifaka girmek partilerin oyunu değiştirmez (stratejik oy ya da ortaktan kaçan seçmen etkisi varsayılmaz). Gerekçeler: `DEGISIKLIKLER.md` 2026-12-22.

22 Aralık verisiyle (5.000 tur) Saadet–DEVA–YRP %4,7 ile barajın altında kalır; geçmesi için yaklaşık 2,5 puan gerekir. YRP Cumhur'da olsaydı yaklaşık 5 sandalye alırdı. CHP (%5,0) barajı DEM ile geçer. v3'ten önceki iki senaryo (A: YENİ ve İYİ ayrı, B: YENİ ve İYİ birlikte; CHP ve YRP ikisinde de Cumhur'da) geçmiş kayıtlarda durur; `senaryo=b` içeren eski linkler bugünkü senaryoyu açar.

## 5. Bölgelere indirme

### 5.1 Taban (`tabanHazirla`, `taban.ts:114–178`)

Düzeltmelerden (§2.7, §2.8) sonra, bölge i ve 2023 kolonu c için:

```
w23_i = bölgenin 2023 yurt içi geçerli oyu (düzeltme toplamı değiştirmez)
q_ic  = oy_ic / w23_i                       (son satır I = yurt dışı: q_Ic = YD_c / A23)
B23_c = Σ_i w23_i q_ic / W23                 (2023 yurt içi ulusal pay)
katılım23_i = oy kullanan / kayıtlı (2023);   geçerliOran_i = geçerli / oy kullanan (2023)
```

Pay matrisleri (I + 1) satırdır; son satır yurt dışı birimidir ve ulusal yurt içi kısıtlara katılmaz.

### 5.2 Yapısal adım (`yapisal`, `taban.ts:230–373`)

2023 kolonlarını senaryonun parti listesine çevirir. Sonuç p0 (her satır toplamı 1).

**2024 meclis eğimi** (`yerelEgimliTaban`). `yerel` tanımı olan `mevcut` parti için, yapısal adımdan önce 2023 kolonu c eğilir. Bugün yalnız DEM (`ysp`):

```
r_i = (DEM24 / geçerli24)_S / (YSP23 / geçerli23)_S      (bolgeler.json yerelOran, pipeline/scripts/yerel.py)
      S: bölgede DEM'in 2024'te meclis listesi verdiği (oyu > 0) ilçeler; S bölgenin 2023 geçerli oyunun
      %50'sinden azını kapsıyorsa r yok ve bölge aynen kalır (58 bölgede var; İstanbul'un üç bölgesinde yok)
ρ    = Σ_{i: r var} w23_i q_ic / Σ_{i: r var} w23_i q_ic r_i
q'_ic = (1 − λ) q_ic + λ ρ q_ic r_i,  sonra satır i yeniden 1'e normalleştirilir;  B23 eğilmiş q'dan yeniden hesaplanır
λ = 0,3 (merkez);  Monte Carlo'da λ ~ U(0; 0,5)
```

Dayanak (`docs/arastirma/yerel-geri-test-raporu.md`): 2018 genel + 2019 meclis → 2023 geri testinde aynı oran karışımı YSP bölge MAE'sini 1,83'ten 0,85–0,90 puana indirdi (bootstrap %90 aralığı tamamen negatif); kazancın çoğu, bugünkü akışın YSP'yi 6,4 puan eksik tahmin ettiği 15 doğu bölgesinden. 2011 + 2014 meclis → 2015 Haziran testinde de küçük, aynı yönlü kazanç var. AKP, CHP, MHP ve İYİ'de hiçbir eğim örneklem dışında tutarlı kazanç vermedi, bu yüzden onlara uygulanmaz. En iyi λ 0,5 iken 0,3 seçildi; kazancın emanet oyun dönmesinden mi, stratejik aday çıkarmamadan mı, gerçek coğrafi sinyalden mi geldiği ayrılamıyor. 5 Aralık 2026 senaryosunda etkisi küçük: merkez DEM 68 → 67 sandalye.

**mevcut** (`:257–261`): `p0_rk = q_rc`.

**kalan** (`:262–267`): hiçbir partiye atanmamış 2023 kolonlarının toplamı. Bugün `memleket + diger`.

**bölünme** (`:271–327`). Aynı kaynağı paylaşan üyeler u = 1..U. Ulusal oranlar hedeften gelir:

```
φ_u = T_u / Σ_{v∈grup} T_v
bölge eğilimi h_ru = ((q_rc + 0,02) / (B23_c + 0,02))^η_u × m_ru^κ_u      (η ve κ yoksa h = 1)
bölge oranı  φ_ru = a_u h_ru / Σ_v a_v h_rv
a_u, Σ_i w23_i q_ic φ_iu / W23 = φ_u B23_c olacak şekilde çarpımsal olarak ayarlanır
   (en çok 40 tur, |f − 1| < 1e−10, taban.ts:309–320)
p0_ru = q_rc × φ_ru
```

Böylece ulusal YENİ/CHP oranı hedefle aynı kalır, bölgeler arasındaki dağılım eğilir. Bir üyenin payı hiçbir bölgede kaynağın 2023 payını aşamaz. η < 0, kaynağın zayıf olduğu yerde daha büyük pay demektir. Bugün yalnızca CHP'nin eğilimi var (η = −1, κ = 0,25); YENİ'nin h'si 1'dir. η, geçmiş bölünmelerde ayrılan partinin ana partiden daha düz dağılmasından türetildi (İYİ ≈ −0,45, Memleket ≈ −0,3, Zafer ≈ −1; `docs/arastirma/demografik-model-raporu.md` §0 madde 3). v1'de −0,4 idi; v2'de −1, model incelemesinin önerisiyle: İzmir il anketi ve demografik model raporu, kalan CHP'nin İYİ örneğinden (−0,45) çok Zafer örneği (−1) gibi düz dağıldığına işaret ediyor. Belirsizlik büyük olduğu için Monte Carlo'da η ~ N(−1; 0,5). Sonuç: kalan CHP batıda %6 civarında düz, CHP'nin 2023'te zayıf olduğu Kürt illerinde %2–3. κ v1'de 0,5 idi; yaş kırılımı partinin kurulduğu hafta alınmış tek bir tablodan geliyor ve genç Kürt nüfusunu CHP'ye yazıyordu (Diyarbakır 2,1 → 2,8), bu yüzden 0,25.

**Demografik çarpan** m_r (`demografiCarpani`, `taban.ts:187–208`). Kırılımdaki grup değerleri r_g (yalnızca gruplar arası oranları önemlidir), bölgenin grup payları π_rg (2025 profili, yaş 18+ içinde 5 grup, eğitim 25+ içinde 4 grup):

```
x_r = Σ_g π_rg r_g;     m_r^(boyut) = x_r / ( Σ_i w23_i x_i / W23 )
m_r = m_r^(yaş) × m_r^(eğitim)         (yurt dışı satırında 1)
```

| Kırılım | Ölçü | Yaş (18–24, 25–34, 35–44, 45–54, 55+) | Eğitim (ilkokul−, ortaokul, lise, yüksek) |
|---|---|---|---|
| `chp_yep` | CHP / (CHP + YENİ) | 0,373 · 0,525 · 0,38 · 0,254 · 0,127 | 0,12 · 0,244 · 0,259 · 0,125 |
| `anahtar_yas` | Anahtar oyu (%) | 2,5 · 5,5 · 3,8 · 2,4 · 2,2 | yok |

Kaynak: Özdemir Araştırma, yaş Temmuz 2026, eğitim Eylül 2026 (`docs/arastirma/anket-kirilimlari-raporu.md`). Tek şirket olduğu için güç 0,5 ile uygulanır.

**yeni** (`:329–371`). Parti N için, donör kolonları j ve ağırlıkları ω_j, 2024 meclis donörleri l ve ağırlıkları ω_l (`yerelDonorler`), düz ağırlık ω_0:

```
profil_r = (ω_0 + Σ_j ω_j q_rj / B23_j + Σ_l ω_l y_rl / Y_l) × m_r^κ
   y_rl: 2024 meclis payı (bolgeler.json yerel2024), Y_l = Σ_i w23_i y_il / W23, yurt dışı satırında y/Y = 1
p0_rN = T_N × profil_r / norm,   norm = Σ_i w23_i profil_i / W23   (demografi yoksa norm = ω_0 + Σ ω_j + Σ ω_l)
diğer bütün partiler satır bazında (1 − Σ yeni paylar) ile çarpılır
```

Bir satırda yeni partilerin toplamı 0,95'i aşarsa önce 0,95'e sıkıştırılır (`:360–364`). 2023 ağırlıklarıyla yeni partinin ulusal payı tam T_N olur. Yeni partinin donör yaklaşımının dayanağı: `docs/arastirma/oy-modeli-raporu.md` §5.1 (doğru donör hatayı düz dağıtıma göre %10–30 azaltıyor; yanlış donör düzden kötü). Partinin kendi yerel meclis coğrafyasının dayanağı: 2018'de genel seçime girmeyen BBP'nin 2019 meclis coğrafyası, 2023 bölge hatasını 0,57'den 0,43 puana indirdi, korelasyonu 0,24'ten 0,77'ye çıkardı (`yerel-geri-test-raporu.md` §3.4; tek vaka). Başka partinin yerel coğrafyası işe yaramadı (YRP için SP 2019: 1,19 → 1,28).

### 5.3 Akış (geçiş) modeli (`akis`, `akis.ts:24–105`)

Electoral Calculus "Transition Model"inin genelleştirilmiş hali. Girdi p (= p0), ağırlıklar w (§5.4'teki beklenen yurt içi oylar), hedef T, θ:

```
B_k = Σ_i w_i p_ik / W                                   (p'nin bu ağırlıklarla ulusal payı)
kazananlar G = {k: T_k − B_k > 1e−12},  kaybedenler L = {j: T_j − B_j < −1e−12}
Γ = Σ_{k∈G} (T_k − B_k)
F_jk = (B_j − T_j)(T_k − B_k) / Γ                          (j ∈ L, k ∈ G; ulusal akış)
yakınlık a_rk = ((p_rk + 0,02) / (B_k + 0,02))^θ_k          (θ_k = 0 ise 1)
D_jk = Σ_i (w_i / W) p_ij a_ik                             (bütün θ'lar 0 ise D_jk = B_j)
bölge akışı f_rjk = F_jk × p_rj × a_rk / D_jk
p'_rk = p_rk + Σ_j f_rjk − Σ_m f_rkm
```

Kaybeden parti her bölgede oyunun aynı oranını kaybeder (θ = 0'da tam olarak T_j/B_j oranında küçülür). Kayıp, kazananlara ulusal kazançları oranında gider. θ > 0 ise kazanç partinin güçlü olduğu bölgelere yönelir (bugün Zafer için 1, DEM, TİP, YENİ, CHP, YRP ve BBP için 0,5; MHP, İYİ, AK Parti ve Anahtar bugün kaybeden ya da sabit olduğundan etkisiz). Zafer (v2.1): θ = 0'da kazancı her bölgede kaybedenlerin payıyla orantılı geliyor, AK Parti'nin güçlü olduğu Kürt ve doğu illerinde tabanının 3–4 katına çıkıyordu. 1995–2024 arasındaki 13 yükselen parti örneğinde saf geçiş modeli zayıf olunan yerlerde 1,87 kat fazla, tam oranlı büyüme eksik tahmin ediyor; Zafer'in büyüklüğünde θ = 1 (κ = 0,02 ≈ taban) kazancın yaklaşık yarısını tabanla orantılı dağıtır ve hatayı geçiş modelinin 0,86–0,88'ine indirir (`docs/arastirma/kazanc-dagilimi-raporu.md`). Büyük partilerde θ = 1 geri testte zarar verdi. Öbür kazananlar (v2.2) 0,5: büyük kazananlarda θ = 0,5 geri test örneklerinin beşinin dördünde daha iyi (CHP 2007→11 2,78 → 2,26; AKP 2015 Haziran→Kasım 2,59 → 1,85; CHP 2023→2024 yerel 6,78 → 5,99; tek kötüleşen AKP 2002→07 3,53 → 3,73); 2018 → 2023 87 bölge testinde bütün kazananlara 0,5 ortalama bölge hatasını 1,504'ten 1,478 puana, yanlış sandalyeyi 37'den 35'e indiriyor (`scripts-kazanc/theta_87bolge.py`). Bu test yalnız CHP'nin büyümesini sınıyor; küçük kazananlar (YRP, BBP) için kanıt genel → yerel örneklerdeki küçük iyileşmeler. Etki bugün küçük: YENİ'nin kazancı batıda toplanır (İzmir II %37,4 → %38,5, Şanlıurfa %8,2 → %6,4), sayfadaki mecliste YENİ −1, AK Parti +1. Ulusal toplam tam tutar ve pay negatif olmaz.

Kırpma (`:87–91`): bir bölgede j'nin toplam çıkışı 0,98 × p_rj'yi aşarsa o bölgedeki bütün çıkışları orantılı küçültülür. Bir yurt içi satırda kırpma olduysa `yenidenMerkezle` 5 tur uygulanır (`:103`):

```
N_k = Σ_i w_i p_ik / W;   p_rk ← p_rk × T_k / N_k;   satır 1'e normalize      (akis.ts:111–136)
```

Yurt dışı satırı aynı akışla dönüştürülür (kendi p ve a değerleriyle) ama D ve ulusal kısıta katılmaz.

Yöntem seçimi: 2018 → 2023 geri testinde (87 bölge, gerçek 2023 ulusal payları girdi) TM her şemada en düşük hatayı verdi: CHP/İYİ ayrı 6 blokta MAE 2,13 puan, 36 yanlış sandalye; UNS 2,50 / 43; θ = 0,5'te 2,23 / 37 (`docs/arastirma/oy-modeli-raporu.md` §4.1).

Ağırlık notu: yapısal adım 2023 ağırlıklarıyla (w23), akış ise senaryonun beklenen oylarıyla (w) çalışır. Akış bu ağırlıklarla B'yi yeniden hesapladığı için sonuç, beklenen oylarla ağırlıklandığında T'yi tam verir (test: `projeksiyon.test.ts:64`).

### 5.4 Katılım ve oy ağırlıkları (`katilim.ts`)

```
katılım_i = expit(logit(katılım23_i) + δ + ε_i)        (δ = ε_i = 0 ise katılım23_i aynen)
w_i = seçmen2028_i × katılım_i × geçerliOran_i
A   = seçmenYD2028 × katılımYD23 × geçerliOranYD23 = 3.810.110 × 0,5380 × 0,9851 ≈ 2.019.151
ulusal katılım = Σ seçmen_i katılım_i / Σ seçmen_i
```

- Varsayılan ulusal katılım (2023 bölge katılımları, 2028 seçmeniyle ağırlıklı): %88,85 (`katilim.ts:23–31`).
- Kullanıcı ulusal katılım h verirse δ, `Σ seçmen_i expit(logit(katılım23_i) + δ) / Σ seçmen_i = h` denkleminin [−6, 6] aralığında 60 adımlık ikiye bölmeyle çözümüdür; h önce [0,2; 0,995] aralığına kırpılır (`katilim.ts:34–51`). Bölgeler arası fark log-odds ölçeğinde korunur.
- ε_i yalnızca Monte Carlo'da (§7).
- Yurt dışı katılımı her durumda sabittir.

Varsayılan senaryoda beklenen yurt içi geçerli oy ≈ 56,36 milyon, yurt dışı ≈ 2,02 milyon.

Dayanak: 2018–2023 bölge katılımı korelasyonu 0,896; "2023 sapması = 2018 sapması" varsayımının hatası RMSE 1,95 puan (`docs/arastirma/secmen-verisi-raporu.md` §4).

---

## 6. Sandalye (`sandalyeDagit`, `sandalye.ts:39–93`)

p = son pay matrisi ((I + 1) × K), w ve A §5.4'ten, W = Σ w_i.

**Toplam pay ve baraj:**

```
yurtiçi_k = Σ_i w_i p_ik;      yurtdışı_k = A × p_Ik
toplamPay_k = (yurtiçi_k + yurtdışı_k) / (W + A)
geçer_k ⇔ (k "kalan" değil ve toplamPay_k > baraj)
       veya (k bir ittifakın üyesi, "kalan" değil ve Σ_{m∈ittifak} toplamPay_m > baraj)
```

İttifak yalnızca barajda sayılır (2839 s.K., 7393 ile değişik). Diğer hiçbir zaman sandalye almaz. Tek üyeli ittifak tek başına partiyle aynı davranır. Baraj kesin eşitsizliktir: tam %7 yetmez (2839 md. 33 "barajı geçmeyen").

**Bölge oyları (94/B):**

```
v_ik = w_i p_ik + yurtdışı_k × w_i / W
```

**D'Hondt:** her bölgede yalnızca barajı geçen partilerin kendi v_ik'sı, S_i sandalye için sırayla en büyük `v_ik / (s_ik + 1)` bölümüne verilir. Bölüm eşitse toplam oyu büyük olan, o da eşitse parti listesinde önce gelen kazanır (`sandalye.ts:82`). YSK eşitlikte kura çeker; motor deterministik kalmak için bu kuralı kullanır. Oylar beklenen değer (ondalıklı) olduğu için tam eşitlik pratikte oluşmaz. `src/engine/dhondt.ts` aynı kuralın bağımsız uygulamasıdır, yalnızca testlerde kullanılır.

Bölge oyları `bolgeOy` (I × K, bütün partiler, yurt dışı payı eklenmiş) olarak dışarı verilir; bölge ayrıntısındaki D'Hondt tablosu bunu kullanır.

### 6.1 Deterministik merkez projeksiyon (`hesapla`, `projeksiyon.ts:58–98`)

Gürültüsüz tek hesap: T → `oyAgirliklari(δ)` → `yapisal` → `akis` → `sandalyeDagit`. Ekranda yalnızca Monte Carlo sonucu gelmeden önce (ya da simülasyon yeniden hesaplanırken) sandalye kaynağıdır; Monte Carlo geldikten sonra parti tablosundaki oy yüzdesi ve oy sayısıyla bölge ayrıntısındaki beklenen katılım buradan okunur (§8).

5 Aralık verisiyle, v3 öncesi A senaryosunun merkez sonucu (motorla hesaplandı): AK Parti 250, YENİ 177, DEM 66, MHP 42, İYİ 33, CHP 17 (Cumhur'da), YRP 5, Zafer 5, Anahtar 3, TİP 2, BBP 0 (ittifakla barajı geçiyor ama hiçbir bölgede sandalye kazanamıyor).

---

## 7. Monte Carlo (`montecarlo.ts`)

### 7.1 Parametreler (`MC_PARAMETRELERI`, `montecarlo.ts:45–75`; log-odds ölçeği)

| Katman | Dağılım | Değer |
|---|---|---|
| Ulusal parti şoku | t₅ (birim varyanslı) | σ_k = min(0,6; √(σ_tar² + σ_ort²)) × belirsizlik; σ_tar = 0,05 / √(T_k(1 − T_k)) (tarihsel anket hatası), σ_ort = sd_k / (T_k(1 − T_k)) (anket ortalamasının SD'si, `ozet.json` `sd`, oran cinsinden) |
| Hükümet bloğu ortak faktörü | t₅, bütün partilerde aynı z₀ | 0,08 × belirsizlik; işaret +1 hükümet, −1 diğer, 0 Diğer |
| NUTS-1 bölge şoku (12 bölge) | Normal | 0,08 / 0,15 / 0,30 |
| Seçim bölgesi şoku | Normal | 0,18 / 0,35 / 0,50 |
| Bölünme oranı (v2) | Normal, logit | CHP–YENİ grubunda oran şoku σ = 0,45 × belirsizlik (`sigmaBolunmeOrani`, §7.2) |
| Bölünme eğimi η | Normal | N(egim, egimSd); CHP N(−1; 0,5); `egimSd` yoksa σ 0,25; grupta eğimli üye yoksa her üyeye N(0, 0,25) |
| Demografi gücü κ | Düzgün | U(0, 2 × güç) (bugün CHP U(0; 0,5), Anahtar U(0; 1)) |
| 2024 meclis eğimi λ | Düzgün | U(0, enFazla); DEM U(0; 0,5) |
| Ulusal katılım şoku | Normal | 0,10 (≈ ±1 puan) |
| Bölge katılım şoku | Normal | 0,18 (≈ ±1,8 puan) |
| Tarihsel sapma | Sabit kayma | 2 puan (yalnızca açılırsa) |

Şok sınıfı (`sinif`, `:109–114`): `yeni` taban → küçük (2); aksi halde T ≥ 0,20 büyük (0), 0,05 ≤ T < 0,20 orta (1), T < 0,05 küçük (2). Sınıf merkez T'ye göre bir kez belirlenir. Bugün AK Parti ve YENİ büyük; CHP, DEM, MHP, İYİ orta; Zafer, YRP, TİP, BBP, Diğer küçük; Anahtar küçük (yeni).

Küçük şoklarda ulusal SD puan cinsinden yaklaşık `0,05 × √(T(1 − T))`: AK Parti (%29,2) ≈ 2,3 puan, CHP (%5,9) ≈ 1,2 puan; hükümet partilerine ayrıca ortak `0,08 × T(1 − T)` (AK Parti ≈ 1,65 puan).

Kalibrasyon kaynağı: `docs/arastirma/oy-modeli-raporu.md` §6.1–6.3 (2015–2023 Türk anket hataları, 2018→2023 TM artıkları; örneklem içi %80 aralık kapsaması %81,8–84,5) ve `docs/arastirma/secmen-verisi-raporu.md` §4 (katılım).

### 7.2 Bir turun adımları (kod sırasıyla, `birTur`, `montecarlo.ts:246–313`)

Rastgele sayılar bu sırayla çekilir; aynı tohum aynı sonucu verir.

1. **Ulusal şok** (`:247–273`): z₀ ~ t₅. T_k > 0 olan her parti için `e_k = işaret_k × 0,08 × z₀ + σ_k × t₅`, `T^s_k = expit(logit T_k + e_k)`, sonra ΣT^s = 1'e normalize. T_k = 0 olan parti için sayı çekilmez.
   **Bölünme grupları (v2).** Aynı 2023 kaynağını paylaşan partiler (bugün CHP ve YENİ) ayrı ayrı şoklanmaz: grubun toplamı tek parti gibi `T_g = expit(logit T_toplam + işaret × 0,08 × z₀ + σ_g × t₅)` ile şoklanır (σ_g toplamın tarihsel hatası ve ortalama SD'lerinin karesel toplamıyla), sonra grup içi oranlar ayrıca şoklanır: en büyük üye referans, öteki üyeler için `log(T_k / T_ref) + 0,45 × N(0, 1)`; T_g bu oranlarla bölünür. Gerekçe: 15 Ekim'den beri 19 ankette CHP / (CHP + YENİ) 0,06–0,34 arasında, logit SD 0,61. v1'de iki parti bağımsız şoklandığı için oran yayılımı dolaylı olarak ≈ 0,28 kalıyordu; toplam (2023 CHP tabanı) ise anketlerde çok daha kararlı.
2. **Bölünme eğimi, demografi gücü ve yerel eğim λ**: §7.1'deki dağılımlardan; yapısal adıma parti tanımı yerine bu değerler verilir.
3. **Katılım şoku** (`:280–283`): `ku ~ N(0, 0,10)`; her bölge için `ε_i = ku + N(0, 0,18)`; `oyAgirliklari(δ, ε)` ile w ve A. Yurt dışı A sabittir.
4. **Yapısal adım + akış** (`:285–287`): T^s ve bu turun w'siyle.
5. **Coğrafi şok** (`:289–302`): her NUTS-1 bölgesi r ve parti k için `u_rk ~ N(0, σ_reg,k)`; her yurt içi bölge i ve payı > 0 olan parti için `p_ik ← expit(logit p_ik + u_{r(i)k} + N(0, σ_dist,k))`, sonra satır 1'e normalize. Yurt dışı satırına coğrafi şok uygulanmaz.
6. **Yeniden merkezleme** (`:305`): `yenidenMerkezle(p, w, T^s, 3 tur)`. Ulusal yurt içi paylar T^s'ye yaklaşık (3 turluk IPF) oturur.
7. **Baraj ve D'Hondt** (`:307–311`): §6.

Dosyanın başındaki yorum (`:5–13`) katılımı 5. adım diye yazar; kodda katılım şoku yapısal adımdan önce çekilir.

### 7.3 Kayıtlar ve özetler

Her turda saklanır (`:315–341`): parti sandalyeleri, barajı geçti mi, toplam (yurt içi + yurt dışı) pay. Bölge sandalyeleri ve bölge oy payları turlar boyunca toplanır (ortalama ve √pay histogramı); tek tek turların bölge sonuçları saklanmaz.

Bütün turlardan (`ozet.ts`):

- Dağılım: ortalama, ortanca, %5 ve %95 yüzdelikleri; yüzdelik doğrusal aradeğerlemeyle (`ozet.ts:32–46`).
- `pGecti`: barajı geçtiği turların oranı; `pSandalye`: en az bir sandalye aldığı turların oranı (`:54–71`).
- Blok (ittifak ya da ittifaksız parti) toplamlarının dağılımı ve P(toplam ≥ 301 / 360 / 400) (`:74–88`).
- Koşullu özet: parti barajı geçtiği ve geçemediği turlarda ayrı ayrı blok özeti (`:102–120`). Arayüzde gösterilmez; testlerde ve ileride ayrıntı görünümü için durur.
- `bolgeOrtSandalye`: bölge × parti ortalama sandalye.
- `bolgePayOrtanca`, `bolgePayAlt`, `bolgePayUst`: bölge oy payının (yurt dışı payı dahil) ortancası, %5 ve %95 yüzdeliği; √pay ölçeğinde 400 kutulu histogramdan.
- `uzlasiSandalye`, `uzlasiBolgeSandalye`: ekranda gösterilen meclis (§7.4).
- `bolgeBirincilik`: bölgede birinci olma oranı. Birincilik, adım 6 sonundaki yurt içi paya (yurt dışı eklenmeden, Diğer ve baraj altı partiler dahil) göre belirlenir; eşitlikte listede önce gelen (`:309–315`). Arayüzde artık kullanılmaz (harita rengi bölge oyu ortancasına bakar, §8).

Uygulama katmanında (`ozetle`, `durum.svelte.ts`): bloklar = dolu ittifaklar + ittifaksız olup %95 yüzdeliği > 0 olan partiler, ortancaya göre sıralı. Çoğunluk ve koşullu olasılıklar arayüze taşınmaz.

### 7.4 Uzlaşı meclisi ("tek tutarlı meclis" kuralı, v2)

Ekrandaki bütün sandalye sayıları tek bir meclisten okunur: toplam hep 600'dür, parti, ittifak ve bölge sayıları birbiriyle tutarlıdır. v2'den beri bu meclis tek bir tur değil, bütün turların özetinden kurulur (`src/engine/uzlasi.ts`, `simuleEt` sonunda, `montecarlo.ts:356–361`).

**Neden.** Parti ortancaları doğrudan kullanılamaz: küçük partilerin dağılımı sağa çarpık olduğu için ortancaların toplamı 600 etmez (6 Aralık'ta A 589, B 587), barajın kıyısındaki partinin ortancası 0 olabilir. v1 bu yüzden ortancalara en yakın tek turu ("temsilî tur") gösteriyordu. Ama 5.000 tur içinde bütün parti ve ittifak ortancalarına aynı anda uyan tur yok: temsilî tur ortancalardan 10 sandalyeye kadar sapıyor, sayfadaki sayılar rastgele tohuma göre değişiyordu (12 tohumda Cumhur 18–19 sandalye oynadı).

**1. Parti sayıları** (`uzlasiHedefi`), yukarıdan aşağı:

- Bloklar (dolu ittifaklar ve ittifaksız partiler) için ortak yüzdelik q: Σ_b Q_b(q) = 600 (Q_b, bloğun turlar boyunca sandalye dağılımının q yüzdeliği, doğrusal aradeğerlemeyle; q ikiye bölmeyle bulunur). Bugün q ≈ %50,5. Kesirli değerler en büyük artıkla tamsayıya yuvarlanır.
- Her çok üyeli ittifakın içinde üyeler yine ortak bir yüzdelikle ittifakın sayısına tamamlanır.
- Sonuç: her sayı kendi ortancasının birkaç sandalye yakınında ve %5–95 aralığında; turların yarısından azında sandalye alan parti 0 kalır.

**2. Bölge sandalyeleri** (`uzlasiMatrisi`): satır toplamı bölge kontenjanı, sütun toplamı 1. adımdaki parti sayısı olan tamsayı tablo x. Üç kural, önem sırasıyla:

- **Oy sırası.** Aynı bölgede gösterilen oyu (bütün turların ortanca payı, `bolgePayOrtanca`) yüksek olan parti, düşük olandan az sandalye almaz. Kural o bölgede sandalye alabilen partiler arasında geçerlidir (m > 0 ve ülke sayısı > 0; ülke sayısı 0 olan parti barajı geçememiş sayılır).
- **Makul aralık.** Her hücre, o bölge–parti sandalye sayısının turlar boyunca dağılımında iki uçtan da en az %25 olasılıkla görülen aralıkta kalır (P(X ≤ alt) ≥ q, P(X ≥ üst) ≥ q). Ülke toplamlarıyla bağdaşmazsa sınır %15, %10, %5'e gevşer. Turların ancak %10'unda bir bölgede sandalye alan parti orada sandalye almaz, başka yol varken.
- **Ortalamaya yakınlık.** Bu kurallar içinde bütün turlardaki bölge ortalama sandalyesine (`bolgeOrtSandalye`, m) en yakın tablo: Σ (x_ik − m_ik)² en küçük. Hiçbir turda kazanılmamış hücreye (m = 0) sandalye konmaz.

Neden oy sırası: bölge oyları (ortanca), bölge sandalyeleri (ortalama) ve ülke sayıları (ortak yüzdelik) üç ayrı istatistikten gelir. v2'de tablo yalnız ortalamaya yakınlığa bakıyordu; bir partinin ülke sayısı için gereken fazladan sandalye, oy sırasına bakılmadan sapmayı en az artıran bölgeye konuyordu. 6 Aralık ortalamasıyla A'da 16, B'de 14 ters çift vardı: İstanbul III'te MHP (%4,2) 1, Zafer (%3,9) 2 sandalye; Ankara I'de Zafer (%4,0) 0, Anahtar (%3,7) 1; Sivas'ta (B) MHP (%12,2) 0, BBP (%9,5) 1.

Bakılan ama seçilmeyen yol: gösterilen ortanca oylara her bölgede D'Hondt uygulamak. Ters çift kalmaz ama meclis artık simülasyonları özetlemez: küçük partiler sandalyelerini yalnız bazı turlarda, farklı bölgelerde kazanır ve ortanca oyda hiçbir bölgede son sandalyeye yetişmez. A senaryosunda Cumhur 307 → 319, Zafer 9 → 3, İYİ–Zafer–Anahtar 50 → 37 olurdu; ülke sayıları %5–95 aralığının kenarına itilir.

Çözüm (`siraliMatris`): Lagrange ayrıştırması. Her partiye bir fiyat π_k verilir; fiyatlar sabitken her bölge ayrı ayrı ve kesin çözülür: oy sırasına dizili partilerde sandalyeler artmayan bir dizi, toplamı kontenjan, her hücre makul aralıkta, Σ (x − m)² − π_k x en küçük (dinamik programlama, bölge başına O(S²) parti başına). Fiyatlar alt gradyanla aranır (120 adım): ülke toplamı eksik kalan partinin fiyatı artar, fazla olanınki azalır. Kalan birkaç sandalyelik fark sırayı ve aralığı koruyan tek ve iki hamleli taşımalarla kapatılır, sonra sütunları koruyup Σ (x − m)²'yi düşüren takaslar yapılır. Hiçbir eşikte tutmazsa önce aralıksız, en sonda kısıtsız (v2) tablo kullanılır: ülke sayıları ve Tek Meclis kuralı her koşulda tutar. Hesap projeksiyonda senaryo başına ≈ 0,1 sn ekler.

**3. Bölge oyları** (`durum.svelte.ts` `aktifOylar`): bölge kartı, bölge ayrıntısı ve D'Hondt tablosu, bütün turlardaki bölge payı ortancasını (`bolgePayOrtanca`, satır 1'e normalize) merkez hesabın bölge toplam oyuyla çarparak gösterir. Barajı geçenler: uzlaşı mecliste sandalyesi olan ya da merkez hesapta barajı geçen partiler.

**Ölçümler (6 Aralık 2026, v2 modeli).** Uzlaşı sayısı ile ortanca arasındaki fark partilerde en çok 3 (AK Parti 244 / 241), ittifaklarda en çok 1. 12 tohumda gösterilen sayıların oynaması 0–2 sandalye (temsilî turda 18–19). Bölge tablosunda hücre ile ortalama arasındaki fark en çok 0,85 sandalye (oy sırası kuralından önce 0,89); ters çift 0 (önce A 16, B 14); 6 rastgele girdide (oylar ±%35, baraj %3–10) ve 24 rastgele girdilik bir denemede de 0. Oy sırası kuralı A'da 21, B'de 23 bölgede birer ikişer sandalyenin yerini değiştirdi; ülke ve ittifak sayıları değişmedi.

**Kaynaklar.** Europe Elects'in AB Parlamentosu projeksiyonu ortancaları alıp toplamı meclis büyüklüğüne eşitliyor; Electoral Calculus bölge bazında en olası sonuçların toplanmasının büyük partiyi şişirdiğini gösteriyor. Tamsayı tablonun satır ve sütun toplamlarını koruyarak yuvarlanması kontrollü yuvarlama (Cox ve Ernst 1982) ve çift oranlı dağıtım (Balinski ve Demange 1989) yazınındaki probleme karşılık gelir. Alternatif olarak bakılan iki aşamalı tur seçimi (önce desene uyan turlar, sonra ortancalara en yakını) AK Parti ve YENİ'yi 4–7 sandalye kaydırıyordu.

**Sınır.** Uzlaşı meclisi gerçekleşmiş tek bir seçim sonucu değildir. Gösterilen bölge oyları (ortanca paylar) D'Hondt'a sokulduğunda 87 bölgenin yaklaşık 20'sinde son sandalye başka partiye düşer (A 20, B 19 bölge); D'Hondt tablosu bu bölgelerde "son sandalye başa baş" notu gösterir. Ortanca paylar tek bir turun payları olmadığı için böyle bölgeler kaçınılmazdır; meclis sayıları bütün turları özetler, bölge oyu tablosu ise bölgedeki tipik oyu.

### 7.5 6 Aralık 2026 projeksiyonu, model v2.2 (motorla hesaplandı; tohum 20261205, 5.000 tur)

v3 öncesi iki senaryoyla (§4.4). Güncel sayılar: `public/data/gecmis.json`, son kayıt. A senaryosu:

| Parti | Uzlaşı meclisi | Ortanca | %5–95 | P(baraj) |
|---|---:|---:|---|---:|
| AK Parti | 244 | 241 | 201–282 | 1,000 |
| YENİ | 171 | 170 | 128–210 | 1,000 |
| DEM | 67 | 66 | 51–85 | 0,995 |
| MHP | 38 | 36 | 18–61 | 1,000 |
| İYİ | 33 | 32 | 17–54 | 1,000 |
| CHP | 18 | 16 | 2–47 | 1,000 |
| Zafer | 10 | 9 | 3–21 | 1,000 |
| Anahtar | 7 | 7 | 1–17 | 1,000 |
| YRP | 7 | 6 | 1–16 | 1,000 |
| TİP | 4 | 4 | 0–10 | 0,995 |
| BBP | 1 | 1 | 0–6 | 1,000 |

Cumhur (CHP dahil): uzlaşı 308, ortanca 307 (%5–95: 254–361); CHP hariç 290. İYİ–Zafer–Anahtar 50 (ortanca 50, 31–77), Emek ve Özgürlük 71 (70, 55–91). CHP'nin aralığı v1'de 7–35 iken oran şokuyla 2–47 oldu.

B senaryosunda ortancalar 1 sandalye içinde aynı: Cumhur uzlaşı 307, ortanca 306 (253–361); Millet 205 (204, 155–248); Emek ve Özgürlük 70 (70, 55–90); Zafer–Anahtar–DEVA–Saadet 18 (18, 8–38); DEVA ve Saadet 0 (0–4).

### 7.6 Tarihsel sapma (`sapmaUygula`, `montecarlo.ts:134–148`)

Yalnızca simülasyonda, açılırsa: hükümet işareti olmayan, "kalan" olmayan en büyük parti (bugün YENİ) min(2 puan, kendi payının yarısı) kaybeder; bu puan hükümet işaretli partilere payları oranında eklenir. Toplam korunur. Sapmalı T, şok sınıflarını ve σ_k'yı da belirler. Gerekçe: son dört seçimde hükümet bloğu üçünde 3–7 puan eksik, CHP dördünde fazla ölçüldü (`docs/arastirma/oy-modeli-raporu.md` §6.1).

---

## 8. Ekranda ne nereden geliyor

"Uzlaşı meclisi" = §7.4; "bütün turlar" = §7.3; "merkez" = §6.1. Sayfadaki bütün aralıklar %90'dır (sandalye, bölge oy payı ve anket bandı). Monte Carlo henüz gelmediyse ya da simülasyon yeniden hesaplanırken, sandalye kaynakları merkeze düşer (`durum.svelte.ts:212–258`) ve aralık bölümleri soluk (bayat) gösterilir.

| Ekran öğesi | Bileşen | Kaynak |
|---|---|---|
| İttifak varsayımı | `SenaryoSecici.svelte` | `varsayimlar.json` `senaryolar` açıklaması; ardından uzlaşı meclisinde sandalyesi olmayan ittifaklar için "barajın altında kalıyor" cümlesi (§4.4). Açıklamanın sonundaki bağlantı Varsayımlarımız bölümüne gider ve ittifak varsayımlarını açar |
| Sonuç şeridi (blok toplamları, 301 çizgisi) | `SonucSeridi.svelte` | Uzlaşı meclisinin parti sandalyeleri, ittifaklara toplanmış (`gorunum.ts:23–34`). Yanındaki küçük rakamlar: bütün turların blok toplamı, %5–95 (`blokOzeti`). Alt çizgi yalnızca gösterilen sayı ≥ 301 ve aralığın alt ucu ≥ 301 ise. Simülasyonda fark: projeksiyonun uzlaşı meclisine göre |
| Simülasyon satırı | `SonucSeridi.svelte` (`damgali`) | Yalnız simülasyonda: "Senin senaryon · projeksiyonla farkları küçük rakamlarla". Projeksiyonda satır yok; anket tarihi altbilgide, senaryo seçicide, model sürümü altbilgideki sürüm linkinde. Aralıkların "seçim bugün yapılsa" anlamı (seçime kalan süre hesaba katılmaz, varsayım `bugun`) Varsayımlarımız bölümünde yazılı |
| Meclis grafiği | `MeclisBolumu.svelte:11–14`, `Meclis.svelte` | Uzlaşı meclisinin parti sandalyeleri; sıra: bloklar sandalyeye göre, blok içinde partiler sandalyeye göre (`gorunum.ts:44–54`). Koltuklar açıya göre dolar; 24 ve daha az sandalyeli parti kendi ışınının ortasında (uçtaki parti dış köşede) kümelenir. Her koltuğun bölgesi uzlaşı meclisinin bölge sandalyelerinden (`gorunum.ts:146–166`) |
| Çoğunluk: sandalye ve partilere bölünmüş çubuk | `CogunlukTablosu.svelte` | Uzlaşı meclisinin parti sandalyeleri, bloğa toplanmış |
| Çoğunluk: olası aralık (gri çizgi ve metin) | aynı | Bütün turların blok toplamı, %5–95 (`blokOzeti`) |
| Çoğunluk: durum cümlesi | aynı | Uzlaşı meclisindeki blok toplamının 301/360/400'e uzaklığı ve olası aralık |
| Çoğunluk: özet (tek hüküm) | aynı | En büyük blok için üç durumdan biri: gösterilen sayı ≥ 301 ve aralığın tamamı 301'in üstünde → "salt çoğunluğu alıyor"; aralık 301'in iki yanında → "başa baş"; aralığın tamamı altında → "hiçbir ittifak ulaşmıyor" |
| Çoğunluk: hangi bloklar | aynı | Uzlaşı mecliste sandalyesi > 0 olan dolu ittifaklar ve ittifaksız partiler, sandalyeye göre |
| Çoğunluk: "CHP hariç N" | aynı | Uzlaşı mecliste CHP'nin bulunduğu ikiden çok üyeli blok için blok toplamı − CHP sandalyesi (v2). CHP'nin ittifakı en tartışmalı varsayım (`chp-dem`); bugünkü projeksiyonda DEM–CHP iki üyeli olduğu için not çıkmaz, simülasyonda çıkabilir |
| Parti tablosu: Oy yüzdesi | `PartiTablosu.svelte:27` | Merkez `yurticiPay` = normalize edilmiş hedef T (yurt içi). Tarihsel sapma burada uygulanmaz |
| Parti tablosu: oy sayısı | `PartiTablosu.svelte:29` | Merkez `toplamOy` = Σ_i v_ik (yurt içi + yurt dışı) |
| Parti tablosu: Sandalye (kalın) | `PartiTablosu.svelte:31` | Uzlaşı meclisi |
| Parti tablosu: Olası aralık ve çubuk | `PartiTablosu.svelte:32–33` | Bütün turlar, %5–95; çubuktaki nokta uzlaşı meclisinin değeri |
| Parti tablosu: "barajın altında" | `PartiTablosu.svelte` | Merkez senaryonun `gecti` dizisi (parti ya da ittifakı %7'nin altında) |
| Parti tablosu: fark (simülasyon) | `PartiTablosu.svelte:41` | Simülasyonun uzlaşı meclisi − projeksiyonun uzlaşı meclisi |
| Harita lejantı | `HaritaBolumu.svelte` | Her parti için önde olduğu bölge sayısı (renkten) ve uzlaşı meclisindeki toplam sandalyesi; ikisi farklı şeyleri sayar |
| Harita rengi | `HaritaBolumu.svelte`, `gorunum.ts` `bolgeRenkleri` | Bütün turlarda bölge oy payı ortancası (yurt dışı payı dahil) en yüksek parti; doygunluk `0,28 + 0,72 × min(1, fark / 0,10)`, fark = birinci ile ikinci ortanca pay arasındaki fark. MC yoksa merkezin yurt içi bölge payı |
| Bölge kartı: noktalar ve sayılar | `BolgeKarti.svelte` | Uzlaşı meclisinin bölge sandalyeleri |
| Bölge kartı: oy yüzdesi | `BolgeKarti.svelte` | Bölge oy payı ortancası, satır 1'e normalize (yurt dışı payı dahil; §7.4 adım 3) |
| Bölge ayrıntısı: Oy (yüzde ve sayı) | `BolgeDetay.svelte` | Bütün turlardaki bölge oy payı ortancası, satır 1'e normalize, × merkezin bölge toplam oyu (yurt dışı payı dahil; §7.4 adım 3). MC yoksa merkezin bölge oyları. Satırlar buna göre sıralı |
| Bölge ayrıntısı: Olası aralık | `BolgeDetay.svelte`, `montecarlo.ts` `bolgePayAlt/Ust` | Bütün turlarda bölge oy payının (yurt dışı payı dahil) %5 ve %95 yüzdeliği; √pay ölçeğinde 400 kutulu histogramdan |
| Bölge ayrıntısı: Sandalye | `BolgeDetay.svelte` | Uzlaşı meclisi |
| Bölge ayrıntısı: "ort." | `BolgeDetay.svelte` | Bütün turların ortalama bölge sandalyesi |
| Bölge ayrıntısı: hangi partiler | `BolgeDetay.svelte` | Sandalye > 0 ya da ort. ≥ 0,05 ya da pay ≥ %3 ya da bölge oy payı ortancası ≥ %2 |
| Bölge ayrıntısı: kayıtlı seçmen | `BolgeDetay.svelte` | `bolgeler.json` `secmen` (7 Mayıs 2028 tahmini) |
| Bölge ayrıntısı: beklenen katılım | `BolgeDetay.svelte:18` | Merkez senaryonun bölge katılımı (2023 değeri ya da sürgünün δ kayması); turların şoklu katılımı değil |
| D'Hondt tablosu | `DhondtTablosu.svelte`, `dhondtAnaliz.ts` | Bölge ayrıntısındaki oylar ve barajı geçenler (§7.4 adım 3); S = 2026 sandalyesi. Diğer ve baraj altında olup payı < %1 olanlar gizli. Bu oylarla D'Hondt sonucu uzlaşı meclisinin bölge sandalyelerinden farklıysa "son sandalye başa baş" notu iki sonucu da yazar (bugün ≈ 20 bölge) |
| D'Hondt: "bir sandalye daha için" | `dhondtAnaliz.ts:58–68` | Diğerleri sabitken: diğer partilerin bölümleri içinde (S − s_k)'ıncı en büyük bölüm `q*`; gereken = ⌈q* × (s_k + 1) − v_k⌉ (tam eşitlikte toplam oy kuralına göre +1) |
| Kıl payı listesi | `KilPayi.svelte`, `kilPayi.ts` | Bütün turlardan (v2): bölge × parti ortalama sandalye (`bolgeOrtSandalye`); bölgenin puanı Σ_k min(kesir, 1 − kesir), yani tam sayıdan uzaklıkların toplamı (yarı yarıya el değiştiren tek sandalye ≈ 1). Sandalyesi belirsiz (uzaklık ≥ 0,25) partilerden ortalaması en büyük dördü ortalama sandalyeleriyle; büyükten küçüğe, ilk 8. Olasılık yüzdesi yok. D'Hondt "gereken oy" hesabı bölge ayrıntısında kalır |
| Bölge profili | `BolgeProfili.svelte` | `bolgeler.json` `profil` (2025), Türkiye ortalaması, benzer üç bölge (§2.9) |
| Anket eğilimi | `AnketEgilimi.svelte` | `anketler.json` `seri`: düzleştirilmiş günlük ortalama ± 1,645 SD (%90 bant); üst panel en az bir gün %15'i geçen partiler, alt panel öbürleri, bir puan iki panelde eşit boy. Noktalar: anketlerin ham değerleri (ev etkisi düzeltmesi ve 100'e ölçekleme uygulanmamış), x = saha ortası |
| Son anketler | `SonAnketler.svelte` | `anketler.json` `anketler` (ortalamaya girenler), ortalamada en yüksek 6 parti |
| Şirket ev etkileri | `EvEtkileri.svelte` | `anketler.json` `sirketler`: son yinelemenin ev etkileri, puan = kullanılan en büyük rw |
| Yöntem notu, tarih ve tur sayısı | `Yontem.svelte` | `ozet.json` tarihi, projeksiyonun tur sayısı |
| Tahminin geçmişi ve sürümler | `TahminGecmisi.svelte` | `public/data/gecmis.json` kayıtları ve `data/surumler/surumler.json`; ayrıntı §12 |
| Varsayımlarımız | `Varsayimlarimiz.svelte` | `varsayimlar.json` `varsayimlarimiz` (ne, neden, değişirse etkisi); aynı liste `npm run docs:varsayimlar` ile `data/varsayimlar/VARSAYIMLAR.md` belgesine yazılır, test belgenin güncel olduğunu denetler. Etki rakamları merkez hesaptan, sandalye farkı olarak |

---

## 9. Doğrulama

### 9.1 Otomatik testler

`npx vitest run`: 7 dosya, 67 test, hepsi geçiyor (5 Aralık 2026). `python3 -I pipeline/tests/test_anket.py`: 10 test, hepsi geçiyor.

| Dosya | Ne sınıyor |
|---|---|
| `src/lib/veri.test.ts` | 87 bölge, 600 sandalye (2023 ve 2026); İstanbul 96, Ankara 37; seçmen 60.774.566, oy kullanan 53.994.049, yurt içi geçerli 52.628.182, yurt dışı 1.814.406; 2028 seçmeni 64,5–65,5 milyon; 94/B + ittifak barajıyla 2023'ün 87/87 bölge ve 600/600 sandalye birebir üretimi; her bölgenin harita geometrisi |
| `src/engine/projeksiyon.test.ts` | Motor üzerinden 2023 üretimi (düzeltmeler kapalı): ulusal ve 87 bölge sandalyesi resmî sonuçla aynı, toplam paylar resmî yüzdelerle aynı. 2026: 600 sandalye, bölge payları beklenen oylarla ağırlıklanınca hedefi tam tutar, katılım sürgüsü ulusal katılımı tutar ve bölge sırasını korur, ittifak barajı, iki ittifak senaryosu (A: CHP, Zafer, Anahtar ittifakla sandalye alır; B: DEVA ve Saadet Diğer'den oy alır, dörtlü ittifak barajı geçer), ortak liste illerinde YENİ'nin oy alması, gizli oy kuralları (toplam oy değişmez, TİP en fazla YSP'nin %65'i, Zafer doğuda sıfır değil), bölünme eğimi ve demografik çarpan (ulusal φ korunur, kalan CHP kaynağı aşmaz, çarpanın ağırlıklı ortalaması 1), ek partiler |
| `src/engine/akis.test.ts` | Hedef = taban ise değişiklik yok; ulusal hedef tam, negatif pay yok, satırlar 1; θ = 0'da kaybeden her yerde aynı oranda küçülür; θ = 0,5'in etkisi |
| `src/engine/montecarlo.test.ts` | Üretecin tekrarlanabilirliği ve birim varyans; 2023 kalibrasyonu (2.000 tur): her turda 600, uzlaşı meclisinin satır, sütun ve genel toplamı tutar, her bölge hücresi ortalamadan en çok 1 uzaktır ve m = 0 hücre boş kalır, çoğunluk desenine uyar, %5–95 içinde ve ortancaya yakın kalır, parti ortancalarının toplamı 600'ün %8 yakınında, AKP ortancası 255–277, P(Cumhur ≥ 301) 0,65–0,92 ve gerçek 323 %5–95 içinde, AKP pay SD'si 2–4 puan; 2026 (sabit eski ortalamayla): aynı tohumla aynı sonuç, AKP, YENİ ve DEM'in MC ortancası merkeze 15 sandalyeden yakın, CHP ve İYİ tek başınayken baraj olasılıkları ve koşullu sonuç, tarihsel sapma toplamı korur ve Cumhur ortancasını artırır, 5.000 tur 8 saniyeden kısa; v2: CHP / (CHP + YENİ) logit SD 0,4–0,8 ve toplamın göreli yayılımı < 0,15, uzlaşı meclisinin üç tohumda kararlılığı (partiler ≤ 3 küçük / ≤ 6, bloklar ≤ 3) |
| `src/engine/uzlasi.test.ts` | En büyük artık, ortak yüzdelik, ittifak içi tamamlama, tamsayı tablonun satır ve sütun toplamları ve en küçük kareler çözümü, hiç kazanılmamış hücrenin boş kalması (küçük örneklerde) |
| `src/lib/kilPayi.test.ts` | Kıl payı sırası: kesin bölge listede yok, yarı yarıya bölge önce, en çok dört parti |
| `src/lib/ozetle.test.ts` | Önceden hesaplanmış projeksiyon dosyası JSON üzerinden kayıpsız döner (bölge dizileri, uzlaşı meclisi, parti ve blok özetleri); girdisi ya da sürümü tutmayan dosya kullanılmaz |
| `src/engine/dhondt.test.ts` | 2023 Adana (15 sandalye), toplam korunur, oyu 0 olan sandalye almaz |
| `src/lib/dhondtAnaliz.test.ts` | D'Hondt ile aynı sonuç, son ve sıradaki bölüm, "gereken" oy gerçekten bir sandalye kazandırır ve bir eksiği kazandırmaz, baraj altı yarışa girmez, kıl payı |
| `src/lib/anketler.test.ts` | `ozet.json` toplamı 100 ve partiler varsayımlarla aynı; `anketler.json` aynı günün ortalaması, seri kırılmadan bugüne uzanır ve son değer ortalamaya eşit, anketler sıralı ve kırılmadan sonra |
| `pipeline/tests/test_anket.py` | Ayrıştırma, tanınmayan başlıkta hata, şirket anahtarı, çift kayıt, kırılma süzgeci, elle dışlama, orta tarih, ortalama ve ev etkisi, belirsizliğin makullüğü |

Build betiği ayrıca kendi içinde sınar (§2.2, §2.4): toplamlar, 87/87 bölge, 7 ortak liste bölgesi, 600 sandalye.

### 9.2 Geri testler (araştırma raporlarında)

| Konu | Sonuç | Kaynak |
|---|---|---|
| Bölgeye indirme yöntemi (2018 → 2023, 87 bölge) | TM (akış θ = 0) MAE 2,13 puan, 36 yanlış sandalye; UNS 2,50 / 43; düz dağıtım 6,46 / 132 | `docs/arastirma/oy-modeli-raporu.md` §4 |
| Tam yöntem, 11 parti (2018 → 2023) | Ortalama bölge MAE 1,50 puan, 37 yanlış sandalye; 2018'de olmayan partilerde göreli hata ulusal payın %23–90'ı | `docs/arastirma/demografik-model-raporu.md` §0, §3.1 |
| İYİ–MHP bölünmesi (2015 Kas. → 2018, 81 il) | İYİ: düz 3,69 puan, bölünme kuralı 2,40–2,45; kalan MHP 3,56–4,06 puan (en kötü tahmin edilen parti) | aynı, §3.3 |
| 2024 meclis eğimi (2018 + 2019 meclis → 2023; 2011 + 2014 meclis → 2015H) | Ortak eğim kazandırmıyor (Ort. MAE 1,50 → en iyi 1,49); YSP oran karışımı 1,83 → 0,85; BBP kendi meclis profiliyle 0,57 → 0,43; CHP ve İYİ'de her varyant zarar | `docs/arastirma/yerel-geri-test-raporu.md` |
| Gizli oy (birini dışarıda bırak) | Zafer 0,80 → 0,39 puan; TİP 0,83 → 0,74 | `docs/arastirma/scripts-model/gizli_oy_cv.py`, DEGISIKLIKLER.md |
| MC kapsaması (örneklem içi) | %80 aralık: %81,8 (şema A), %84,5 (şema C); %95 aralık: %91,5 / %93,4 | `oy-modeli-raporu.md` §6.3 |
| Referans MC (2023 tabanı, Python, 600 tur) | AKP 266 (224–300), P(Cumhur ≥ 301) = 0,80 | `oy-modeli-raporu.md` §6.4 |
| Seçmen eğilimi | Geriye dönük hata −%0,17 … +%0,48 | `secmen-verisi-raporu.md` §5.1 |
| Anket eğilim katsayısı | 0,20, bir sonraki anketin öngörü olabilirliğinde 0,5–6 kat aralığında en iyisi | DEGISIKLIKLER.md |

---

## 10. Bilinen sınırlar ve varsayımlar

Siyasi varsayımların sade dille listesi (ne, neden, değişirse etkisi): [`data/varsayimlar/VARSAYIMLAR.md`](data/varsayimlar/VARSAYIMLAR.md). Aşağıdakiler yöntemin teknik sınırlarıdır.

1. **Taban tek genel seçimdir (2023).** Bölge coğrafyası 2023 sonucundan gelir. 2024 yerel meclis oyu üç yerde kullanılır: aday gösterilmeyen bölgelerdeki gizli TİP ve Zafer oyu (§2.8), DEM tabanının eğimi (§5.2) ve SP, DEVA, GP'nin profili (§5.2, yeni). Öteki partilerde kullanılmaz: 2019 ve 2014 meclis oyuyla yapılan geri testte (`docs/arastirma/yerel-geri-test-raporu.md`) AKP, CHP, MHP ve İYİ'ye meclis eğimi örneklem dışında tutarlı kazanç vermedi; CHP ve İYİ'de hatayı her durumda büyüttü. (Önceki araştırmanın aynı yöndeki sonucu belediye başkanlığı oyuyla yapılmıştı; meclis oyuyla da doğrulandı.) Sınırlar: elde iki örnek var, ikincisi il düzeyinde; DEM kazancının nedeni ayrılamıyor; 2024'teki CHP konsolidasyonu ve YRP yükselişi testlerde yok.
2. **Bölünme ve yeni parti coğrafyası varsayımdır.** YENİ/CHP oranı η ve tek şirketin (Özdemir) yaş ve eğitim kırılımıyla eğilir; Anahtar ve ek partilerin donör ağırlıkları elle seçilmiştir. Kalan CHP için beklenen göreli hata büyüktür (İYİ–MHP örneğinde kalan partinin hatası ulusal payının %32–37'si).
3. **Kalan CHP'nin coğrafi şok sınıfı.** Araştırma bölünen partiler için "küçük/yeni" sınıfını (σ 0,30 / 0,50) öneriyor (`demografik-model-raporu.md` §5.6); kod sınıfı yalnızca T'ye göre belirliyor, CHP (%5,9) "orta" sınıfta (0,15 / 0,35). DEGISIKLIKLER.md bunu bilinen sınır olarak yazıyor.
4. **Demografik çarpan bölgenin bütün yetişkin nüfusunu kullanır**, 2023 CHP seçmeninin bileşimini değil. Yaş ve eğitim çarpanları bağımsız varsayılıp çarpılır.
5. **Seçim bölgesi şokları bağımsızdır**; demografik benzerliğe dayalı ortak faktör yok. Seçim bölgesi katmanı normal dağılımlı (%95 kapsaması hafif dar).
6. **Seçime kalan süre ulusal belirsizliğe girmez.** σ_k tarihsel anket hatası (seçim günü) ile anket ortalamasının bugünkü SD'sinin karesel toplamıdır; projeksiyon "seçim bugün olsa" sorusunu yanıtlar. `belirsizlik` çarpanı arayüzde yok (hep 1).
7. **Ev etkisi çapası sektör ortalamasıdır.** Bütün şirketlerin ortak hatası (Türkiye'de hükümet bloğunun eksik ölçülmesi) ortalamada kalır. Tarihsel sapma düğmesi bunun kaba bir senaryosudur ve resmî projeksiyonda kapalıdır.
8. **Yurt dışı katılımı sabit, yurt dışına coğrafi şok yok.** Yurt dışı satırı yalnızca akışla dönüşür.
9. **Seçmen tahmini sınanmamış il eğilimi içerir** (il başına ±%3). Geçerli oy oranı bölge sabitidir (2023).
10. **Sandalye dağılımı YSK 2026/109.** Seçim 2028'de olursa YSK dağılımı yeniden güncelleyebilir.
11. **İttifaklar 2023 yapısında varsayılmıştır** (CHP yerine YENİ). Diğer'in bileşimi (Memleket, küçük partiler, bağımsızlar) 2023 coğrafyasını izler.
12. **Uzlaşı meclisi tek bir seçim sonucu değildir.** Sayılar bütün turların ortancalarından 600'e tamamlanır (çoğu ortancasının 0–3 sandalye üstünde); gösterilen bölge oylarıyla D'Hondt yaklaşık 20 bölgede son sandalyeyi başka partiye verir (§7.4).
13. **D'Hondt eşitliği deterministik** (kura yok). Beklenen oylar ondalıklı olduğu için pratikte etkisiz.

### 10.1 Kodda dikkat çeken davranışlar (olası hata ya da tutarsızlık)

1. **Tarihsel sapma açıkken merkez sapmasız kalır.** `hesapla` sapmayı uygulamaz; yalnızca `simuleEt` uygular. Simülasyonda sapma açıkken parti tablosunun Oy yüzdesi ve oy sayısı (`PartiTablosu.svelte:27–29`) sapmasız, sandalyeler sapmalıdır. Sürgü oynarken gösterilen yedek sandalyeler (`simMerkez`, `durum.svelte.ts:201–203`) de sapmasızdır.
2. ~~Temsilî tur orta büyüklükteki partilerde ortancadan belirgin sapabilir.~~ v2'de uzlaşı meclisiyle giderildi (§7.4).
3. ~~Harita rengi temsilî turla çelişebilir.~~ v2'de harita rengi, bölge kartı ve bölge ayrıntısı aynı bölge oyu ortancasını kullanır.
4. **(Düzeltildi)** Anket ağırlığı artık rapordaki formülle aynı: R = (v + σ²_ns) × √k / rw, hem eğilimde hem ev etkisinde; son eğilim son yinelemenin ev etkileriyle hesaplanır.
5. —
6. ~~URL ile Diğer bir ittifaka konabilir.~~ 2026-12-06'dan beri `simCoz` Diğer'i ittifaktan çıkarır.
7. ~~Bölge ayrıntısında katılım temsilî turdan değil.~~ v2'de oylar merkezin bölge toplam oyuyla ölçeklendiği için katılımla tutarlı.
8. **Bölge ayrıntısının yedek oyu farklı kaynakta.** MC yokken merkezin bölge oyları, MC gelince ortanca paylar gösterilir (birkaç saniyelik geçiş; bölge toplamı aynı).
9. **Yorum–kod uyuşmazlıkları (davranışı etkilemez).** `gorunum.ts:117` "en az %35 doygunluk" diyor, formülün alt sınırı 0,28. `montecarlo.ts:5–13` adım sırası koddan farklı (§7.2).
10. **Test verisi eski.** 2026 testleri güncel `ozet.json` yerine sabit eski bir ortalamayla (`yardimci.test-util.ts`, CHP %6,4) çalışıyor.

---

## 11. Belgelerle çelişkiler

Kod esas alındı; belgeler değiştirilmedi.

1. ~~PRODUCT.md yurt dışı kuralı~~: PRODUCT.md 2026-12-06'da 94/B'ye göre düzeltildi.
2. ~~PRODUCT.md anket akışı~~: PRODUCT.md 2026-12-06'da güncellendi (günde iki kez otomatik güncelleme).
3. **DESIGN.md** (Tablolar): çubuktaki işaret "ortanca işareti". Gösterilen sayı ve işaret uzlaşı meclisinin değeridir (ortancaya yakın, ama 600'e tamamlanmış).
4. ~~PRODUCT.md tur sayısı~~: PRODUCT.md 2026-12-06'da güncellendi.
5. **pipeline/README.md** (`ortala.py` satırı): "Ağırlık = şirket puanı × √örneklem × 1/√(şirketin anket sayısı)" yalnızca sağlama amaçlı yedek ortalamanın ağırlığıdır; Kalman'da etkin ağırlık 1/R, R = (v + σ²_ns) × √k / rw (§3.4).
6. **docs/arastirma/anket-raporu.md** §4:
   - Günlük oynama katsayısı 0,10; kod 0,20 (DEGISIKLIKLER.md değişikliği yazıyor).
   - CHP iç anketi için "ağırlık ≤ 0,5"; kod tamamen dışlıyor (`ortala.py:41`).
   - Kırılmada "q += 3²" müdahalesi, ham kararsız oranının oransal dağıtımı, %15'ten yüksek kararsızda varyans artırımı ve 500'den küçük örneklem cezası kodda yok.
7. **docs/arastirma/oy-modeli-raporu.md**:
   - Bölünme eğimi "MC'de η ~ N(0; 0,3)"; kod CHP için N(−1; 0,5), YENİ sabit.
   - Yurt dışı "sandalyesi 0 olan 88. birim, yalnız barajda sayılır"; kod 94/B ile bölgelere ekler (KAYNAKLAR.md bunu da belirtiyor).
   - D'Hondt eşitliğinde "kura (rastgele)"; kod deterministik.
   - §7.4'teki MC adımlarında katılım şoku yok; kodda var.
8. **docs/arastirma/demografik-model-raporu.md** §5.6: bölünen partiler için "küçük/yeni" coğrafi şok sınıfı ve η ~ N(−0,4; 0,4) önerisi; kod T'ye göre sınıf ve CHP için η ~ N(−1; 0,5) kullanır.
9. **varsayimlar.json `$notlar`**: `yeni` tabanda "ağırlıklar toplamı 1" deniyor; kod toplamın 1 olmasını şart koşmaz, `ω_0 + Σ ω_j` ile normalize eder (`taban.ts:336, 351`).

## 12. Sürümler ve tahminin geçmişi

Model zamanla değişir: yeni anketler ortalamayı, siyasi gelişmeler varsayımları, düzeltmeler yöntemi değiştirir. Geçmişte ne tahmin edildiği kaybolmasın diye iki kayıt tutulur.

**Sürümler** (`data/surumler/surumler.json`, `src/lib/gecmis.ts`). Her sürümde kimlik (`v1`, `v2`; sonucu değiştiren küçük düzeltmeler için `v1.1`), yayım tarihi, ne değiştiği ve neden yazılır (TR ve EN). Listenin sonuncusu güncel sürümdür (`GUNCEL_SURUM`). İttifaklar değişen sürümde yeni kurulan blok "yeni" diye yazılır, dağılan bloklar listelenmez. Sürümün etkisi elle yazılmaz: aynı anket ortalamasıyla önceki sürümün ve yeni sürümün kayıtları karşılaştırılır (`surumEtkisi`, `blokFarklari`). İki kaydın anket tarihi farklıysa etki notu bunu söyler. `data/surumler/SURUMLER.md` aynı kaynaktan üretilir.

**Günlük kayıtlar** (`public/data/gecmis.json`). Anahtar: (anket ortalaması tarihi, sürüm). Her kayıtta girdi (ulusal ortalama) ve her senaryo için bloklar ile partiler saklanır: o gün ekranda gösterilen sayı (`s`; v1'de temsilî tur, v2'den beri uzlaşı meclisi), bütün turların ortancası ve %90 aralığı. Olasılık saklanmaz. Kayıt yalnızca girdi değişince (yeni anket ortalaması) ya da yeni sürüm çıkınca eklenir; aynı anahtar yeniden hesaplanırsa yerine yazılır, öbür kayıtlar değişmez. Geçmiş geriye dönük doldurulmaz: ilk kayıt v1'in 5 Aralık 2026 anket ortalamasıyla hesaplanan tahminidir.

**Hesap.** `npm run gecmis:kaydet` (`pipeline/scripts/gecmis.mjs`) uygulamanın kullandığı modülleri Vite'ın modül yükleyicisiyle Node'da çalıştırır: senaryo kurulumu `src/lib/projeksiyonKur.ts` (`projeksiyonGirdisi`; tarayıcıdaki projeksiyon da bunu kullanır), aynı tohum (20261205) ve 5.000 tur. Bu yüzden kayıt ekrandaki sayılarla aynıdır. Anket iş akışı (`anketler.yml`) yeni ortalama geldiğinde komutu çalıştırır, kayıt anket PR'ına girer ve özeti PR açıklamasına yazılır.

**Katı sürüm koruması** (`src/lib/gecmis.test.ts`). Test, güncel anket tarihi ve güncel sürüm için kayıt olmasını ve projeksiyonun yeniden hesabının bu kayda birebir eşit olmasını ister. Model kodu, varsayımlar ya da veri sonucu değiştirip yeni sürüm açılmazsa test düşer. Yeni sürüm: `surumler.json`'a kaydı ekle, `npm run gecmis:kaydet` çalıştır. Sonucu değiştirmeyen değişiklik (yuvarlamadan sonra aynı sayılar) sürüm istemez.

**Ekranda.** "Tahminin geçmişi" (`TahminGecmisi.svelte`): blok sandalyeleri anket tarihine göre (her tarih için en yeni sürümün kaydı), seçili bloğun %90 bandı, 301 çizgisi, sürüm değişiminde kesikli dikey çizgi. Bir güne gelince, dokununca ya da ok tuşlarıyla o günün özeti; tablo görünümü; sürüm listesi (ne, neden, etki). Kayıt ikiden azken çizelge yerine not ve tek günün özeti. Damga satırı ve yöntem notu güncel sürümü yazar.

**Paylaşım önizleme görseli** (`public/og.png`, `npm run og`, `pipeline/scripts/og.mjs`). En yeni günlük kayıt: sandalyesi olan partiler (sandalyeye göre, %90 aralığıyla), sayfadakiyle aynı meclis grafiği ve sitenin adresi; tarih ve senaryo satırı yok (`src/og/OgKart.svelte`, Svelte'in sunucu tarafı çizimiyle; tasarım belirteçleri `src/app.css`'ten), başsız Chrome ile 1200 × 630 PNG. Anket iş akışı yeni kayıtla birlikte yeniden çizer. `index.html`'deki og ve Twitter etiketleri tam adresi `site.json`'dan (ya da `SITE_URL`) alır; görsel adresine en yeni kaydın anket tarihi ve sürümü eklenir (`?v=`), böylece paylaşım siteleri eski görseli önbellekten göstermez. Bütün bağlantılar (senaryo ve simülasyon dahil) aynı görseli kullanır.
