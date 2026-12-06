# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

Delegated: Vite + Svelte 5 + TypeScript. Harita d3-geo + TopoJSON ile SVG; Monte Carlo Web Worker'da. Statik site, Cloudflare'de yayınlanacak (wrangler). Gerekçe: küçük paket ve düşük çalışma zamanı yükü, mobilde akıcılık.

## Users

Öncelik sırasıyla:
1. **Siyaset meraklıları**: senaryo kurup ittifakları, oy oranlarını ve barajı kurcalayan, ayrıntı seven kullanıcılar.
2. **Genel kamuoyu**: siyaseti takip eden, çoğunlukla telefondan bakan, sonucu sosyal medyada paylaşan kullanıcılar. Hızlı bakış ve kolay paylaşım önemli.
3. **Siyasi ekipler**: parti ve kampanya ekipleri; bölge bazında kritik sandalyeleri ve senaryoları inceler.

## Product Purpose

Türkiye Büyük Millet Meclisi (600 sandalye) milletvekili genel seçimi için sandalye projeksiyonu ve simülatörü. Ulusal oy oranlarını 87 seçim bölgesine indirip yasal kurallarla (D'Hondt, %7 ülke barajı, ittifak kuralı, yurt dışı oylarının dağıtımı) sandalyeye çevirir. Sonucun belirsizliğini Monte Carlo ile hesaplar ve olası aralık olarak gösterir.

İki mod:
- **Altıyüz Projeksiyonu**: anket ortalaması (şirketler 2023 isabetine göre ağırlıklı, sistematik sapmaları düzeltilmiş) ve Monte Carlo ile üretilen, kullanıcının değiştiremediği resmî tahmin. İttifaklar belli olmadığı için iki ittifak senaryosu ayrı hesaplanır, kullanıcı aralarında geçiş yapar. Zamanla yeni anketler ve siyasi gelişmelerle güncellenir.
- **Kendi Simülasyonun**: seçili senaryodan başlayıp oy oranlarını, ittifakları, barajı ve katılımı değiştirerek, anketlerde ölçülmeyen partileri ekleyerek kullanıcının kendi senaryosunu kurması, projeksiyonla karşılaştırması ve linkle paylaşması.

Başarı: Kullanıcı "kim kaç sandalye alır, hangi ittifak çoğunluğa ne kadar yakın, sonuç ne kadar belirsiz" sorularına birkaç saniyede güvenilir bir cevap bulur ve kendi senaryosunu kurup paylaşabilir.

## Positioning

Mevcut Türk seçim simülatörleri oyları ya her ile düz dağıtıyor ya da yalnızca haritayı boyuyor. Altıyüz'ün farkları:
- 2018→2023 verisiyle geriye dönük test edilerek seçilmiş bir yöntem (geçiş modeli); bölge tabanında yalnızca geri testte işe yarayan düzeltmeler (2024 yerel meclis oyu yalnızca DEM için) kullanılır.
- 2023 sonucunu 87/87 bölgede ve 600/600 sandalyede birebir yeniden üreten bir motor.
- Tek sayı yerine olası aralık, ama tutarlı tek bir meclis: sayfadaki bütün sandalye sayıları aynı uzlaşı meclisinden gelir (bütün simülasyonların ortancaları, toplamı 600'e tamamlanmış), toplam her zaman 600.
- Şirket isabetine göre ağırlıklı, ev etkisi düzeltilmiş anket ortalaması; günde iki kez güncellenir.

## Operating Context

- Kullanıcıların büyük kısmı telefondan, sosyal medya bağlantısıyla gelir. Sonuç bir bakışta okunmalı ve kolayca paylaşılmalı.
- Simülasyon modunda kullanıcı sürgüleri oynatırken sonuç akıcı biçimde güncellenmeli. 5.000 turluk Monte Carlo yaklaşık 1 saniye sürer ve Web Worker'da, arka planda çalışır.
- Projeksiyon, varsayımlar dosyası (`data/varsayimlar/varsayimlar.json`) ve anket verisi güncellendikçe değişir. Varsayımlar geçicidir ve kesin bilgi gibi sunulmamalıdır.

## Capabilities and Constraints

- 87 seçim bölgesi, 600 sandalye, bölge bazında D'Hondt. %7 baraj: ittifak yalnızca barajda sayılır, sandalye partinin kendi oyuyla dağıtılır (7393 sayılı Kanun).
- Yurt dışı oyları 298 sayılı Kanun md. 94/B'ye göre eklenir: her bölgenin geçerli oyu aynı oranda artırılır, ek oy partilere yurt dışı oydaki payları oranında bölünür.
- Girdi yurt içi oy payıdır, çünkü anketler yurt içi örneklemle yapılır.
- Çıktılar: uzlaşı meclisinin parti ve ittifak sandalyeleri ve %90 olası aralıkları; ittifakların 301 (salt çoğunluk), 360 (referandum) ve 400 (anayasa değişikliği) eşiklerine uzaklığı; bölge bazında tahmini oy (ortanca ve aralık), sandalye, D'Hondt tablosu, kıl payı bölgeler; anket eğilimi ve şirket ev etkileri.
- Olasılık yüzdesi (çoğunluk, baraj, birincilik olasılığı) arayüzde gösterilmez; motor hesaplar, testlerde kullanılır. Sebep: kullanıcıya gösterilen sayılar zaten tahmindir; "%54 ihtimal" gibi ifadeler kafa karıştırıyor (kullanıcı kararı).
- İttifak senaryoları (`varsayimlar.json` → `senaryolar`): A, YENİ ve İYİ ayrı (varsayılan); B, YENİ ve İYİ birlikte. CHP iki senaryoda da Cumhur İttifakı'nda. İttifak yalnızca barajı etkiler, partilerin oyunu değiştirmez. Ortak liste modellenmez.
- Model sürümlüdür: her yeni anket ortalamasıyla tahminin özeti kaydedilir ve sonradan değiştirilmez; varsayım ya da yöntem değişince ne değiştiği, neden ve etkisiyle yeni sürüm (v1, v2…) yayımlanır. Arayüzde tahminin zaman çizelgesi ve sürüm notları gösterilir. Geçmiş geriye dönük doldurulmaz.
- Simülasyonda isteğe bağlı "tarihsel anket sapması" düğmesi. Varsayılan kapalı; resmî projeksiyonda kullanılmaz.
- Terimler: seçim bölgesi (87), il (81), NUTS-1 bölgesi (12), ittifak, baraj, sandalye, milletvekili.
- Partiler (2026 varsayımı): AK Parti, YENİ Parti, CHP, DEM Parti, MHP, İYİ Parti, Zafer, Anahtar Parti, YRP, TİP, BBP, Diğer. B senaryosunda ayrıca DEVA ve Saadet. Simülasyonda eklenebilenler: Saadet, DEVA, Gelecek, HÜDA PAR, DP, TKP, SOL, EMEP.
- Henüz karar verilmedi: parti renklerinin kesin değerleri (varsayımlar dosyasındakiler geçici).

## Brand Commitments

- Ürün adı: **Altıyüz** (600 sandalyeye gönderme).
- Ses: **tarafsız veri gazeteciliği.** Ciddi ve güvenilir ama sade Türkçe. Olasılık yüzdesi yerine sayının kendisi ve sade ifade kullanılır ("Salt çoğunluğun 8 üstünde · olası aralık 256–357", "başa baş"). Belirsizlik açıkça söylenir; yorum ya da taraf tutma yok. Hiçbir parti görsel olarak kayırılmaz.
- Dil: **Türkçe + İngilizce.** Metinler baştan çevrilebilir yapıda tutulur (i18n anahtarları).
- Kaynak atfı: siyasetmarkt için genel atıf konmaz (kullanıcı kendileri ile görüşecek); tek tek anketler kendi bağlantısına (yayın ya da siyasetmarkt sayfası) gider. Harita verisi için "© OpenStreetMap katkıda bulunanlar" ibaresi yasal zorunluluk (ODbL).

## Evidence on Hand

- 2023 seçim bölgesi sonuçları (YSK kesin sonuç), 2028 seçmen tahmini, YSK 2026 sandalye dağılımı, bölge profili ve 87 bölgelik harita: `public/data/bolgeler.json`, `public/data/harita.topo.json`.
- 2014, 2019 ve 2024 yerel seçimlerinin ilçe düzeyi meclis oyları: `data/raw/yerel*/`.
- Model ve anket araştırma raporları, geri test sonuçları ve şirket puanları: `docs/arastirma/`; hesabın tamamı `YONTEM.md`.
- Anket ortalaması `data/anketler/ozet.json`; GitHub Actions günde iki kez yeniden hesaplar ve PR açar.
- Kullanıcı yorumu, basın veya referans yok; uydurulmamalı.

## Product Principles

1. **Belirsizliği saklama, ama olasılık diliyle boğma.** Sayının yanında olası aralığı göster; belirsizliği sade sözle ("başa baş") ve haritada soluklukla anlat. Olasılık yüzdesi gösterme.
2. **Tarafsızlık görünür olmalı.** Hiçbir parti, ittifak ya da sonuç tasarım, sıra veya dil yoluyla kayırılmaz.
3. **Önce cevap, sonra ayrıntı.** "Kim kaç sandalye, kim çoğunluğa ne kadar yakın" ilk bakışta okunur; harita, bölge ve yöntem ayrıntısı isteyene açılır.
4. **Kurcalamak anında hissettirmeli.** Simülasyonda her değişiklik akıcı ve hızlı yansır.
5. **Yöntem şeffaf.** Varsayımlar ve yöntem her zaman bir tık uzakta; varsayımların geçici olduğu söylenir.

## Accessibility & Inclusion

- WCAG 2.2 AA. Parti renkleri tek başına bilgi taşımaz; etiket, kısaltma ya da desenle desteklenir. Renk körlüğüne dayanıklı ayrım gerekir.
- Dokunmatik hedefler en az 44 px. Sürgüler klavye ve ekran okuyucu ile kullanılabilir olmalı.
- Hareketi azaltma tercihine (`prefers-reduced-motion`) saygı gösterilir.
