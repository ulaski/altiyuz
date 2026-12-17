# Altıyüz

TBMM milletvekili genel seçimi için sandalye projeksiyonu ve simülatörü. Ulusal anket ortalamasını 87 seçim bölgesine indirir, seçim kanunundaki kurallarla (bölge bazında D'Hondt, %7 ülke barajı, ittifak kuralı, yurt dışı oylarının dağıtımı) 600 sandalyeye çevirir ve sonucun belirsizliğini Monte Carlo ile hesaplar.

https://altiyuz.app adresinde yayında. Statik bir web uygulamasıdır, sunucu kodu yoktur: projeksiyon derleme sırasında önceden hesaplanır, kendi simülasyonun tarayıcıda (Web Worker'da) hesaplanır (bkz. [Yayın](#yayın)).

## Ne yapar

İki mod var:

- **Projeksiyon:** Güncel anket ortalamasıyla hesaplanan, kullanıcının değiştiremediği tahmin. İttifaklar henüz belli olmadığı için iki ittifak senaryosu ayrı ayrı hesaplanır, sayfanın başındaki seçiciyle değişir:
  - **A, YENİ ve İYİ ayrı (varsayılan):** Cumhur (AK Parti, MHP, YRP, BBP, CHP); İYİ–Zafer–Anahtar; YENİ tek başına; Emek ve Özgürlük (DEM, TİP).
  - **B, YENİ ve İYİ birlikte:** Cumhur aynı; Millet (YENİ, İYİ); Zafer–Anahtar–DEVA–Saadet; Emek ve Özgürlük.
- **Kendi simülasyonun:** Seçili senaryodan başlayıp oy oranlarını, ittifakları, barajı ve katılımı değiştirerek kendi senaryonu kurarsın. Anketlerde ayrı ölçülmeyen partileri (Saadet, DEVA, Gelecek, HÜDA PAR, DP, TKP, SOL, EMEP) ekleyebilir, "tarihsel sapma" seçeneğini açabilirsin: son dört seçimde anketler hükümet bloğunu düşük ölçtüğü için en büyük muhalefet partisinden 2 puan hükümet partilerine aktarılır. Sonuç projeksiyonla karşılaştırılır, bütün senaryo linke yazılır.

Ekranda:

| Bölüm | İçerik |
|---|---|
| Senaryo seçici | Projeksiyonun ittifak senaryosu (A/B) ve açıklaması |
| Sonuç şeridi | 600 sandalyelik çubuk, blok toplamları ve olası aralıkları, 301 çizgisi |
| Simülasyon (yalnız kendi simülasyonunda) | Oy sürgüleri ve kutuları, ittifak seçiciler, parti ekleme, baraj, katılım, tarihsel sapma |
| Harita | 87 bölge; tahminde önde olan partinin rengi, ikinciyle fark azaldıkça soluk. Bölgeye dokununca kart ve ayrıntı: tahmini oylar ve olası aralık, sandalyeler, D'Hondt tablosu, bölge profili, benzer bölgeler |
| Meclis dağılımı | Yarım daire, her nokta bir sandalye; üstüne gelince milletvekilinin seçim bölgesi |
| Çoğunluk | Her ittifakın sandalyesi, 301 / 360 / 400 eşiklerine uzaklığı ve olası aralığı |
| Partiler | Oy oranı, tahmini oy sayısı, sandalye ve olası aralık |
| Kıl payı | Son sandalyesi simülasyonlarda partiler arasında en çok gidip gelen bölgeler ve çekişen partilerin ortalama sandalyeleri. Tek hesabın "bir sandalye daha için gereken oy" bilgisi bölge ayrıntısındaki D'Hondt tablosunda |
| Anket eğilimi | Kırılmadan (24 Temmuz 2026, YENİ Parti'nin kuruluşu) bu yana günlük ortalama, son anketler, şirketlerin ev etkileri |
| Tahminin geçmişi | Blok sandalyelerinin anket tarihine göre seyri ve model sürüm notları |
| Varsayımlarımız | Modelin dayandığı varsayımlar: ne, neden, değişirse etkisi |
| Yöntem | Kısa yöntem özeti, anket tarihi, model sürümü, kaynak kodu linki |

Arayüz Türkçe ve İngilizce, açık ve koyu temalı, öncelikle telefon için tasarlandı. Telefonda simülasyon kontrolleri sonuç şeridinin hemen altında; sayfa aşağı kayınca sonuç ve Paylaş düğmesi alttaki yapışkan şeritte kalır. Harita tek parmakla sayfayı kaydırır, iki parmakla kaydırılıp yakınlaştırılır; parmak bir sürgünün üstünden başlayıp sayfayı kaydırırsa oy oranı değişmez.

### Sayılar nasıl okunur

- **Tek Meclis kuralı:** Sayfadaki bütün sandalye sayıları tek bir "uzlaşı meclisinden" gelir: her parti ve ittifakın sayısı bütün simülasyonların ortancasından alınır ve toplam 600'e tamamlanır; bölge sandalyeleri, aynı bölgede oyu yüksek parti daha az sandalye almayacak şekilde, bütün simülasyonların ortalamasına en yakın biçimde dağıtılır. Toplam her zaman 600'dür; parti, ittifak ve bölge sayıları birbiriyle tutarlıdır.
- **Olası aralık:** Anket hatası, bölgesel farklar ve katılım hesaba katılınca simülasyonların 10'da 9'unun düştüğü aralık (projeksiyonda 5.000, simülasyonda 3.000 tur). Aralıklar "seçim bugün yapılsa" belirsizliğidir; seçime kalan süre için genişletilmez.
- Olasılık yüzdesi gösterilmez. Belirsizlik aralıklarla ve haritadaki soluklukla anlatılır.

## Model

Ayrıntılı ve kod referanslı anlatım için: [YONTEM.md](YONTEM.md).

1. **Anket ortalaması** (`pipeline/scripts/anket/`): Vikipedi ve siyasetmarkt anketleri birleştirilir. Her anket şirketin 2023 isabetine ve örneklem büyüklüğüne göre ağırlıklandırılır, şirketlerin sistematik sapması (ev etkisi) düzeltilir, Kalman süzgeci ve RTS düzleştirici uygulanır.
2. **Taban:** YSK 2023 kesin sonuçları (87 bölge). 2023'te ortak liste ya da aday çıkarmama yüzünden görünmeyen oylar (CHP–İYİ ortak listesi olan 7 il, TİP'in girmediği bölgeler…) tahminle ayrıştırılır.
3. **Bölgelere indirme:** Önce 2023 partilerinden bugünkü parti listesine bir "yapısal adım" yapılır. YENİ ile CHP'nin bölünmesi bölgenin yaş ve eğitim yapısına göre eğilir. Yeni partilere donör partilerin coğrafyası verilir; DEM'in tabanı 2024 yerel meclis oyuna göre eğilir. Ardından bir geçiş (akış) modeli bölge paylarını ulusal hedefe taşır. Bu yöntem geçmiş seçimlerle yapılan geri testlerle seçildi.
4. **Oylar:** Bölge oyu = kayıtlı seçmen (7 Mayıs 2028 tahmini) × katılım × geçerli oy oranı. Yurt dışı oyları 298 sayılı Kanun md. 94/B'ye göre bölgelere eklenir.
5. **Sandalye:** %7 ülke barajı uygulanır; ittifak yalnızca barajda sayılır. Her bölgede barajı geçen partilerin kendi oylarına D'Hondt uygulanır. Sandalye sayıları YSK'nın 2026/109 sayılı kararındaki dağılıma göredir.
6. **Belirsizlik:** Ulusal, hükümet bloğu, NUTS-1 bölgesi, seçim bölgesi ve katılım şoklarıyla log-odds ölçeğinde Monte Carlo. Hesap Web Worker'da çalışır, arayüzü kilitlemez.

**Doğrulama:** Motor, 2023 sonucunu 87/87 bölgede ve 600/600 sandalyede birebir yeniden üretir. Bu, testlerle sürekli denetlenir (`src/lib/veri.test.ts`, `src/engine/projeksiyon.test.ts`).

### Varsayımlar

Değiştirilebilir bütün siyasi varsayımlar tek bir dosyadadır: [`data/varsayimlar/varsayimlar.json`](data/varsayimlar/varsayimlar.json). Bu dosya partileri, taban kurallarını, ek partileri, ittifak senaryolarını ve olayları içerir. Siyasi bir gelişmede yalnızca bu dosya güncellenir, değişiklik gerekçesiyle birlikte [`data/varsayimlar/DEGISIKLIKLER.md`](data/varsayimlar/DEGISIKLIKLER.md)'ye yazılır. Dosya yüklenirken doğrulanır; tutarsızlık varsa uygulama açılmaz.

Modelin dayandığı varsayımlar (ittifaklar, oyların bölgelere dağılımı, belirsizlik, kurallar) aynı dosyanın `varsayimlarimiz` listesinde, her biri için ne varsaydığımız, neden ve değişirse sonucun nasıl etkileneceğiyle birlikte yazılıdır. Uygulamada "Varsayımlarımız" bölümünde gösterilir, belge olarak [`data/varsayimlar/VARSAYIMLAR.md`](data/varsayimlar/VARSAYIMLAR.md)'ye üretilir.

## Veri kaynakları

| Veri | Kaynak | Lisans |
|---|---|---|
| 2023 seçim sonuçları, bölge düzeyi | YSK 2023/1255 kesin sonuç kararı (Resmî Gazete, 30.05.2023) | Resmî belge |
| 2026 sandalye dağılımı | YSK 2026/109 | Resmî belge |
| Seçmen tahmini (2028) | YSK seçmen kütüğü serisinden hesap | Türetilmiş |
| 2014, 2019, 2024 yerel seçimler | YSK Sonuç Bilgi Sistemi | Resmî veri |
| Bölge profili | TÜİK, SGK, YÖK, SEGE, Eurostat ve diğerleri | Resmî istatistik, türetilmiş |
| Anketler | Türkçe Vikipedi anket sayfası, siyasetmarkt.com | CC BY-SA 4.0 (yalnız sayısal veri) |
| Harita | geoBoundaries (OpenStreetMap) | ODbL 1.0, CC BY-SA 2.0 |

Harita © OpenStreetMap katkıda bulunanlar. Kaynakların tam listesi, sürümleri ve bilinen sorunlar: [`data/raw/KAYNAKLAR.md`](data/raw/KAYNAKLAR.md).

## Kurulum

Gerekenler: Node.js (24 ile denendi) ve Python 3 (3.14 ile denendi; yalnızca standart kütüphane, ek paket yok).

```sh
npm install
npm run dev        # http://localhost:5173
```

Uygulama gerekli bütün veriyi depodan okur (`public/data/`, `data/anketler/ozet.json`); veri hattını çalıştırmak gerekmez.

## Komutlar

| Komut | Ne yapar |
|---|---|
| `npm run dev` | Geliştirme sunucusu |
| `npm run build` / `npm run preview` | Üretim derlemesi (`dist/`) ve önizlemesi. Derleme projeksiyonu önceden hesaplar (`dist/data/projeksiyon-<senaryo>.json`), sayfa sonucu tarayıcıda yeniden hesaplamadan gösterir. Varsayılan senaryonun sonucu ayrıca `index.html`'e düz HTML özet olarak yazılır (aşağıda, Yayın) |
| `npm run check` | Svelte ve TypeScript tip denetimi |
| `npm test` / `npm run test:watch` | Motor ve veri testleri (Vitest) |
| `npm run olcum` | Modelin bugünkü sonucunu senaryo başına özetler (merkez hesap, Monte Carlo, %90 aralık); model değişikliğinin etkisini ölçmek için, dosya yazmaz |
| `npm run anket` | Anketleri indirip ortalamayı yeniden hesaplar |
| `npm run test:pipeline` | Anket ayrıştırıcı ve ortalama testleri |
| `npm run data:fetch` | Vikipedi anlık görüntüleri ve harita sınırlarını indirir (yalnızca güncellerken) |
| `npm run data:build` | `public/data/bolgeler.json` ve `harita.topo.json` dosyalarını yeniden üretir |
| `npm run gecmis:kaydet` | Güncel anket ortalaması ve model sürümüyle tahminin günlük kaydını ekler (`public/data/gecmis.json`, `data/surumler/SURUMLER.md`) |
| `npm run og` | Paylaşım önizleme görselini (`public/og.png`, 1200 × 630) tahminin en yeni kaydından üretir; başsız Chrome gerekir (yolu `CHROME` ile verilebilir). Sitenin tam adresi `site.json`'da |
| `npm run docs:varsayimlar` | `data/varsayimlar/VARSAYIMLAR.md` belgesini `varsayimlar.json`'dan yeniden üretir |

Veri hattının ayrıntıları: [`pipeline/README.md`](pipeline/README.md).

### Model sürümleri ve tahminin geçmişi

Her yeni anket ortalamasıyla resmî tahminin özeti `public/data/gecmis.json`'a kaydedilir; kayıtlar sonradan değiştirilmez. Sonucu değiştiren her model ya da varsayım değişikliği yeni bir sürümdür: `data/surumler/surumler.json`'a ne değiştiği ve nedeni yazılır, etkisi kayıtlardan hesaplanır. Bir test, kayıtlı sonuç ile bugünkü kodun sonucunu karşılaştırır; sürüm açılmadan sonuç değişirse düşer. Uygulamada "Tahminin geçmişi" bölümünde zaman çizelgesi ve sürüm notları görünür. Ayrıntı: [YONTEM.md §12](YONTEM.md).

### Anket güncellemesi

`.github/workflows/anketler.yml` günde iki kez (06:00 ve 18:00 TSİ) çalışır. Anket listesi değiştiyse testleri çalıştırır, sonucu `anket-guncelleme` dalına yazar ve bir PR açar. PR açıklamasında yeni anketler, ortalamadaki farklar ve gözden geçirilmesi gereken durumlar (kaybolan anket, 1 puandan büyük oynama, bilinmeyen şirket) listelenir. Birleştirme elle yapılır. Tek tek anketlerin düzeltilmesi ya da dışlanması `data/anketler/elle.json` ile yapılır.

### Yayın

Site https://altiyuz.app adresinde, Cloudflare Workers'ta statik dosya olarak durur (`wrangler.jsonc`, sunucu kodu yok; alan adı da orada tanımlı). Cloudflare'in GitHub bağlantısı main'e her push'ta `npm run build` ve `npx wrangler deploy` çalıştırır; öbür dallar (anket PR'ları dahil) için ayrı bir önizleme adresi açılır, PR birleştirilmeden önce sonuç tarayıcıda görülebilir. Node sürümü `.node-version`'da.

- `public/_headers`: güvenlik başlıkları (CSP, HSTS) ve önbellek kuralları. Satır içi tema betiğinin CSP özeti derlemede kendiliğinden yazılır (`vite.config.ts`).
- Cloudflare alan ayarları (kodda değil, panelde): http istekleri https'e, `www.altiyuz.app` istekleri `altiyuz.app`'e 301 ile yönlenir ("Always Use HTTPS" ve bir Redirect Rule); en düşük TLS 1.2.
- `index.html`'deki `#statik` bloğu: JavaScript çalıştırmayan tarayıcı ve botlar (bazı arama motorları, SEO araçları, link önizleyiciler) boş sayfa yerine başlık, kısa yöntem açıklaması ve varsayılan senaryonun sandalye tablosunu görür. Derlemede `pipeline/scripts/projeksiyon.mjs` doldurur; JavaScript açıkken hiç görünmez ve uygulama açılınca silinir (`src/main.ts`).
- Arama motorları için düz HTML sayfalar (`pipeline/scripts/sayfalar.mjs`, derlemenin son adımı, yalnız Türkçe): `/anketler` (anket ortalaması ve ortalamaya giren bütün anketler), `/bolgeler` (87 seçim bölgesi) ve her bölge için `/bolge/<ad>` (tahmin, oy payı aralığı, 2023 sonucu). Sayılar uygulamayla aynı hesaptan (varsayılan senaryonun uzlaşı meclisi); anket ortalaması güncellendikçe yenilenir. `sitemap.xml` bu adresleri anket tarihiyle listeler, ana sayfada JSON-LD (WebSite, Dataset) var. Adresler `src/lib/sayfalar.ts`'te; uygulama bölge ayrıntısından ve son anketler bölümünden bu sayfalara bağlanır.
- Google Search Console'da `altiyuz.app` alan adı mülkü DNS'teki `google-site-verification` TXT kaydıyla doğrulanır; kayıt silinirse doğrulama düşer.
- Ziyaretçi sayımı çerezsiz: Umami (analitik.geribesleme.com, yalnız üretim derlemesinde ve yalnız `site.json`'daki adreste sayar; sorgu dizesi kaydedilmez) ve Cloudflare Web Analytics (betiği yine derlemede eklenir, çünkü Cloudflare'in otomatik eklemesi Workers yanıtlarında çalışmıyor). Umami'ye yalnız hangi etkileşimin olduğu gider; simülasyonun içeriği (oy oranları, ittifaklar) gönderilmez (`src/lib/analitik.ts`). Olaylar:

  | Olay | Ne zaman | Ek bilgi |
  |---|---|---|
  | `paylasim-acildi` | Sayfa paylaşılmış bir linkle açılınca (projeksiyon linkleri bunun için `ref=paylas` taşır; adres çubuğunda kalmaz) | `tur`: simulasyon, projeksiyon, gecersiz |
  | `paylas` | Paylaş düğmesi | `mod`; `yontem`: menu, kopya, elle, iptal |
  | `mod` | Mod değişimi | `mod` |
  | `sim-degisti` | Simülasyonda her ayar türünün sayfa başına ilk kullanımı | `ayar`: oy, ittifak, ittifakAdi, parti, tamamla, baraj, katilim, sapma, sifirla |
  | `senaryo` | İttifak senaryosu seçimi | `senaryo` |
  | `bolge` | Bölge seçimi | `kaynak`: harita, arama, kilpayi, benzer; `bolge` |
  | `varsayim`, `ayrinti`, `gecmis` | Varsayımlar, D'Hondt / ev etkileri / bölge profili, tahmin geçmişi bölümleri ilk açılınca | `id` ya da `bolum` |
  | `dis-link` | Anket kaynağı ve kaynak kodu linkleri | `hedef` |
  | `duz-sayfa` | Uygulamadan anket ya da bölge sayfasına link | `hedef`: anketler, bolge |
  | `uygulamaya-gecis` | Anket, bölgeler ya da bölge sayfasından uygulamaya link | `sayfa`: anketler, bolgeler, bolge; `yer`: dugme, menu, marka, metin, altbilgi |

  Umami panelinde bu olaylar için hedefler (paylaşım, simülasyon kullanımı, paylaşımla geliş, bölge, düz sayfadan uygulamaya geçiş, uygulamadan düz sayfaya) ve dört huni (ziyaretten paylaşıma, paylaşım döngüsü, `/bolge/*` → uygulama, `/anketler` → uygulama) tanımlı.
- `public/404.html`: bilinmeyen adresler için.

## Paylaşım linki

Simülasyonun bütün durumu URL'de tutulur (eklenen partiler `o` içinde yer alır):

| Parametre | Anlamı | Örnek |
|---|---|---|
| `mod=sim` | Kendi simülasyonun | |
| `o` | Oy oranları, `parti_oy` | `akp_29.2-yep_23.5-…` |
| `i` | İttifaklar, `ittifak_parti.parti` | `cumhur_akp.mhp.yrp.bbp.chp-…` |
| `b` | Baraj (%) | `7` |
| `k` | Ulusal katılım (%) | `85` |
| `s=1` | Tarihsel sapma açık | |
| `senaryo` | Projeksiyon senaryosu (varsayılan dışında) | `b` |
| `dil=en` | İngilizce arayüz | |
| `ref=paylas` | Projeksiyonun paylaşım linki; açılışta paylaşımla geliş olarak sayılır, sonra adres çubuğundan silinir | |

## Klasörler

| Klasör | İçerik |
|---|---|
| `src/engine/` | Hesap motoru (TypeScript, arayüzden bağımsız): taban, yapısal adım, akış modeli, katılım, baraj ve D'Hondt, Monte Carlo, özetler; testleri yanında |
| `src/workers/` | Monte Carlo Web Worker'ı |
| `src/lib/` | Uygulama durumu (`durum.svelte.ts`), senaryolar, görünüm hesapları, çeviriler, veri yükleme |
| `src/ui/` | Svelte 5 bileşenleri |
| `src/og/` | Paylaşım önizleme görselinin bileşeni ve çizimi (`npm run og`) |
| `pipeline/` | Veri hattı (Python ve Node): ham veriden `public/data/*.json` ve anket ortalaması |
| `data/raw/` | Ham veri; büyük indirmeler git'e eklenmez, betiklerle yeniden üretilir |
| `data/anketler/` | Şirket puanları, elle düzeltmeler, güncel ortalama (`ozet.json`, derlemeye gömülür) |
| `data/varsayimlar/` | Siyasi varsayımlar ve değişiklik günlüğü |
| `data/surumler/` | Model sürümleri (`surumler.json`) ve sürüm notları |
| `public/data/` | Uygulamanın okuduğu üretilmiş veri |
| `docs/arastirma/` | Araştırma raporları ve onları üreten betikler |
| `.github/workflows/` | Anket güncelleme iş akışı |

## Belgeler

| Belge | Konu |
|---|---|
| [YONTEM.md](YONTEM.md) | Ham veriden ekrandaki her sayıya kadar hesap, kod referanslarıyla; bilinen sınırlamalar |
| [DESIGN.md](DESIGN.md) | Tasarım sistemi: renkler, tipografi, bileşenler, yerleşim |
| [PRODUCT.md](PRODUCT.md) | Kullanıcılar, amaç, konumlandırma |
| [pipeline/README.md](pipeline/README.md) | Veri hattı ve anket ortalaması |
| [data/raw/KAYNAKLAR.md](data/raw/KAYNAKLAR.md) | Ham veri kaynakları, lisanslar, doğrulanmış kurallar |
| [data/surumler/SURUMLER.md](data/surumler/SURUMLER.md) | Model sürümleri: ne değişti, neden, sonuca etkisi |
| [data/varsayimlar/VARSAYIMLAR.md](data/varsayimlar/VARSAYIMLAR.md) | Varsayımlarımız: ne varsayıyoruz, neden, değişirse sonuç nasıl etkilenir |
| [data/varsayimlar/DEGISIKLIKLER.md](data/varsayimlar/DEGISIKLIKLER.md) | Varsayım değişiklikleri ve gerekçeleri |
| `docs/arastirma/` | Anket ortalaması, oy modeli, seçmen verisi, bölge profili, demografik model, anket kırılımları, yerel seçim geri testi |

## İlkeler

- **Tarafsızlık:** Arayüz tek renklidir; renk yalnızca partileri gösterir. Hiçbir parti elle öne alınmaz; sıralar veriden gelir.
- **Kaynak gösterme:** Her sayı bir kaynağa ya da yazılı bir varsayıma dayanır. Varsayımların değişiklikleri tarihleriyle kayıt altındadır.
- **İndirilen veri:** İndirilen dosyalar yalnızca ayrıştırılır, çalıştırılmaz. Python betikleri izole modda (`python3 -I`) çalışır. Bir kaynağın biçimi beklenenden farklıysa hiçbir dosya yazılmaz.

## Lisans

Kod [GNU Affero Genel Kamu Lisansı, sürüm 3 ya da sonrası](LICENSE) (AGPL-3.0-or-later) ile lisanslanmıştır. Değiştirilmiş bir sürümü dağıtan ya da ağ üzerinden kullanıcılara sunan, değiştirilmiş kaynak kodu da aynı lisansla açmak zorundadır.

Copyright (C) 2026 ulaski

Lisans yalnızca kodu kapsar. Veri dosyaları kendi lisanslarıyla dağıtılır: harita verisi ODbL 1.0 ve CC BY-SA 2.0 (© OpenStreetMap katkıda bulunanlar), Vikipedi'den alınan veriler CC BY-SA 4.0; YSK ve TÜİK verileri resmî belgedir. Ayrıntı: [`data/raw/KAYNAKLAR.md`](data/raw/KAYNAKLAR.md).
