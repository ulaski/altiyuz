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

Türkiye Büyük Millet Meclisi (600 sandalye) milletvekili genel seçimi için sandalye projeksiyonu ve simülatörü. Ulusal oy oranlarını 87 seçim bölgesine indirip yasal kurallarla (D'Hondt, %7 ülke barajı, ittifak kuralı, yurt dışı oylarının dağıtımı) sandalyeye çevirir ve sonucun belirsizliğini olasılık olarak gösterir.

İki mod:
- **Altıyüz Projeksiyonu**: anket ortalaması (şirketler 2023 isabetine göre ağırlıklı, sistematik sapmaları düzeltilmiş) ve Monte Carlo ile üretilen, kullanıcının değiştiremediği resmî tahmin. Zamanla yeni anketler ve siyasi gelişmelerle güncellenir.
- **Kendi Simülasyonun**: projeksiyondan başlayıp oy oranlarını, ittifakları ve barajı değiştirerek kullanıcının kendi senaryosunu kurması, projeksiyonla karşılaştırması ve linkle paylaşması.

Başarı: Kullanıcı "kim kaç sandalye alır, çoğunluk ne kadar olası, sonucu ne belirliyor" sorularına birkaç saniyede güvenilir bir cevap bulur ve kendi senaryosunu kurup paylaşabilir.

## Positioning

Mevcut Türk seçim simülatörleri oyları ya her ile düz dağıtıyor ya da yalnızca haritayı boyuyor. Altıyüz'ün farkları:
- 2018→2023 verisiyle geriye dönük test edilerek seçilmiş bir yöntem (geçiş modeli).
- 2023 sonucunu 87/87 bölgede ve 600/600 sandalyede birebir yeniden üreten bir motor.
- Tek bir sayı yerine olasılık ve koşullu sonuç. Örnek: "CHP barajı geçerse Cumhur'un çoğunluk ihtimali %26, geçemezse %64".
- Şirket isabetine göre ağırlıklı anket ortalaması.

## Operating Context

- Kullanıcıların büyük kısmı telefondan, sosyal medya bağlantısıyla gelir. Sonuç bir bakışta okunmalı ve kolayca paylaşılmalı.
- Simülasyon modunda kullanıcı sürgüleri oynatırken sonuç akıcı biçimde güncellenmeli. 5.000 turluk Monte Carlo yaklaşık 0,8 saniye sürer ve arka planda çalışır.
- Projeksiyon, varsayımlar dosyası (`data/varsayimlar/varsayimlar.json`) ve anket verisi güncellendikçe değişir. Varsayımlar geçicidir ve kesin bilgi gibi sunulmamalıdır.

## Capabilities and Constraints

- 87 seçim bölgesi, 600 sandalye, bölge bazında D'Hondt. %7 baraj: ittifak yalnızca barajda sayılır, sandalye partinin kendi oyuyla dağıtılır (7393 sayılı Kanun).
- Yurt dışı oyları her partinin yurt içi bölge oylarıyla orantılı olarak bölgelere eklenir.
- Girdi yurt içi oy payıdır, çünkü anketler yurt içi örneklemle yapılır.
- Çıktılar: parti sandalye medyanı ve %90 aralığı, barajı geçme olasılığı, blok/ittifak için 301 (salt çoğunluk), 360 (referandum) ve 400 (anayasa değişikliği) olasılıkları, bölge bazında birincilik olasılığı ve sandalye, barajdaki partiler için koşullu sonuçlar.
- Simülasyonda isteğe bağlı "tarihsel anket sapması" düğmesi. Varsayılan kapalı; resmî projeksiyonda kullanılmaz.
- Terimler: seçim bölgesi (87), il (81), NUTS-1 bölgesi (12), ittifak, baraj, sandalye, milletvekili.
- Partiler (2026 varsayımı): AK Parti, YEP (Yeni Parti), CHP, DEM Parti, MHP, İYİ Parti, Zafer, Anahtar Parti, YRP, TİP, BBP, Diğer.
- Henüz karar verilmedi: parti renklerinin kesin değerleri (varsayımlar dosyasındakiler geçici).

## Brand Commitments

- Ürün adı: **Altıyüz** (600 sandalyeye gönderme).
- Ses: **tarafsız veri gazeteciliği.** Ciddi ve güvenilir ama sade Türkçe. Net olasılık ifadeleri kullanılır ("%54 ihtimalle çoğunluk"). Belirsizlik açıkça söylenir; yorum ya da taraf tutma yok. Hiçbir parti görsel olarak kayırılmaz.
- Dil: **Türkçe + İngilizce.** Metinler baştan çevrilebilir yapıda tutulur (i18n anahtarları).
- Kaynak atfı: siyasetmarkt için atıf konmaz (kullanıcı kendileri ile görüşecek). Harita verisi için "© OpenStreetMap katkıda bulunanlar" ibaresi yasal zorunluluk (ODbL).

## Evidence on Hand

- 2023 seçim bölgesi sonuçları ve 87 bölgelik harita: `public/data/bolgeler.json`, `public/data/harita.topo.json`.
- Model ve anket araştırma raporları, geri test sonuçları ve şirket puanları: `docs/arastirma/`.
- 5 Aralık 2026 anket ortalaması (geçici olarak `src/lib/varsayilanSenaryo.ts` içinde). Otomatik anket akışı henüz yok (Faz 4).
- Kullanıcı yorumu, basın veya referans yok; uydurulmamalı.

## Product Principles

1. **Belirsizliği saklama.** Tek sayı yerine aralık ve olasılık göster; en kritik belirsizliği (ör. baraj) öne çıkar.
2. **Tarafsızlık görünür olmalı.** Hiçbir parti, ittifak ya da sonuç tasarım, sıra veya dil yoluyla kayırılmaz.
3. **Önce cevap, sonra ayrıntı.** "Kim kaç sandalye, çoğunluk ne kadar olası" ilk bakışta okunur; harita, bölge ve yöntem ayrıntısı isteyene açılır.
4. **Kurcalamak anında hissettirmeli.** Simülasyonda her değişiklik akıcı ve hızlı yansır.
5. **Yöntem şeffaf.** Varsayımlar ve yöntem her zaman bir tık uzakta; varsayımların geçici olduğu söylenir.

## Accessibility & Inclusion

- WCAG 2.2 AA. Parti renkleri tek başına bilgi taşımaz; etiket, kısaltma ya da desenle desteklenir. Renk körlüğüne dayanıklı ayrım gerekir.
- Dokunmatik hedefler en az 44 px. Sürgüler klavye ve ekran okuyucu ile kullanılabilir olmalı.
- Hareketi azaltma tercihine (`prefers-reduced-motion`) saygı gösterilir.
