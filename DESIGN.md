---
name: Altıyüz
description: TBMM (600 sandalye, 87 seçim bölgesi) sandalye projeksiyonu ve simülatörü; tarafsız veri gazeteciliği arayüzü.
colors:
  zemin: "#f5f5f2"
  yuzey: "#ffffff"
  yuzey-2: "#efefea"
  murekkep: "#16181d"
  ikincil: "#575c66"
  soluk: "#656a74"
  cizgi: "#e3e3dd"
  cizgi-guclu: "#c8c8c0"
  odak: "#2f5bd3"
  uyari: "#b45309"
  hata: "#b42318"
  hata-zemin: "#fdecea"
  zemin-koyu: "#121417"
  yuzey-koyu: "#1a1d21"
  yuzey-2-koyu: "#24282e"
  murekkep-koyu: "#eceef1"
  ikincil-koyu: "#a9aeb7"
  soluk-koyu: "#8b909a"
  cizgi-koyu: "#2a2e35"
  cizgi-guclu-koyu: "#3d424b"
  secili-koyu: "#3a3f48"
  odak-koyu: "#82a8ff"
  uyari-koyu: "#f0a44b"
  hata-koyu: "#ff8a80"
  hata-zemin-koyu: "#3a1d1b"
  parti-akp: "#F28C00"
  parti-yep: "#E3262E"
  parti-chp: "#F2727C"
  parti-dem: "#8044A8"
  parti-mhp: "#8B2F4A"
  parti-iyi: "#2BA6DE"
  parti-zafer: "#56606E"
  parti-anahtar: "#2E5A9C"
  parti-yrp: "#2E8B45"
  parti-tip: "#A3161E"
  parti-bbp: "#A0702A"
  parti-diger: "#B4B8BF"
typography:
  display:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "clamp(1.625rem, 1.2rem + 1.8vw, 2.5rem)"
    fontWeight: 780
    lineHeight: 1.1
    letterSpacing: "-0.025em"
    fontFeature: "'tnum' 1"
  headline:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "clamp(1.375rem, 1.1rem + 1vw, 1.875rem)"
    fontWeight: 780
    lineHeight: 1.1
    letterSpacing: "-0.025em"
    fontFeature: "'tnum' 1"
  title:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.01em"
    fontFeature: "'tnum' 1"
  numeral:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 750
    lineHeight: 1.2
    letterSpacing: "-0.01em"
    fontFeature: "'tnum' 1"
  body:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "'tnum' 1"
  label:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 600
    lineHeight: 1.4
    fontFeature: "'tnum' 1"
  caption:
    fontFamily: "'Public Sans Variable', 'Public Sans', system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.4
    fontFeature: "'tnum' 1"
rounded:
  r-s: "6px"
  r-m: "10px"
  r-l: "14px"
spacing:
  "4": "4px"
  "8": "8px"
  "12": "12px"
  "16": "16px"
  "20": "20px"
  "24": "24px"
  "32": "32px"
components:
  button-primary:
    backgroundColor: "{colors.murekkep}"
    textColor: "{colors.zemin}"
    typography: "{typography.label}"
    rounded: "{rounded.r-m}"
    padding: "0 12px"
    height: "44px"
  button-ghost:
    backgroundColor: "transparent"
    textColor: "{colors.ikincil}"
    typography: "{typography.label}"
    rounded: "{rounded.r-m}"
    padding: "0 12px"
    height: "44px"
  button-ghost-hover:
    backgroundColor: "{colors.yuzey-2}"
    textColor: "{colors.murekkep}"
  button-secondary:
    backgroundColor: "{colors.yuzey}"
    textColor: "{colors.murekkep}"
    typography: "{typography.label}"
    rounded: "{rounded.r-m}"
    padding: "0 14px"
    height: "44px"
  button-icon:
    backgroundColor: "{colors.yuzey}"
    textColor: "{colors.murekkep}"
    rounded: "{rounded.r-m}"
    width: "44px"
    height: "44px"
  segmented-mode:
    backgroundColor: "{colors.yuzey-2}"
    textColor: "{colors.ikincil}"
    rounded: "12px"
    padding: "3px"
    height: "50px"
  segmented-mode-selected:
    backgroundColor: "{colors.yuzey}"
    textColor: "{colors.murekkep}"
    rounded: "9px"
    height: "44px"
  input-search:
    backgroundColor: "{colors.yuzey}"
    textColor: "{colors.murekkep}"
    typography: "{typography.body}"
    rounded: "{rounded.r-m}"
    padding: "0 40px 0 38px"
    height: "44px"
  input-number:
    backgroundColor: "{colors.yuzey}"
    textColor: "{colors.murekkep}"
    rounded: "{rounded.r-s}"
    padding: "0 8px"
    height: "44px"
  panel:
    backgroundColor: "{colors.yuzey}"
    rounded: "{rounded.r-l}"
    padding: "16px"
  map-card:
    backgroundColor: "{colors.yuzey}"
    textColor: "{colors.murekkep}"
    rounded: "{rounded.r-l}"
    padding: "14px"
  tooltip-ink:
    backgroundColor: "{colors.murekkep}"
    textColor: "{colors.zemin}"
    typography: "{typography.label}"
    rounded: "{rounded.r-m}"
    padding: "8px 12px"
---

# Design System: Altıyüz

## Overview

**Creative North Star: "Tarafsız Mürekkep"**

Altıyüz'ün arayüzü bir veri gazetesinin sayfası gibi davranır: kâğıt tonunda bir zemin, tek bir mürekkep rengi ve bu sayfanın üzerine yalnızca partilerin renkleri düşer. Arayüzün kendi rengi yoktur; bu bilinçli bir tarafsızlık kararıdır. Bir düğmenin, vurgunun ya da başlığın rengi hiçbir partiyle karışamaz, hiçbir partiyi kayırıyormuş gibi okunamaz.

Yoğunluk orta-yüksektir: harita ana yüzeydir, sonuçlar (meclis yarım dairesi, çoğunluk çubukları, parti tablosu) onun yanında ya da altında sıkı tablolar halinde dizilir. Sayılar tablo hizalı (`tnum`) ve kalın ağırlıktadır; açıklamalar küçük ve ikincil gri tondadır. Belirsizlik olasılık yüzdesiyle değil aralık ve farkla söylenir: haritada ikinci partiyle farkı az olan bölgeler soldurulur, olası aralıklar (%90) bant ya da ince çizgi olarak çizilir, hesap sürerken sonuçlar yarı saydam bekler. Sayfada "%52 ihtimal" gibi olasılık yüzdesi yoktur; sayılar tahminin kendisidir.

Hareket kısa ve yumuşaktır (tek bir `--ease` eğrisi, 160–650 ms), her yerde `prefers-reduced-motion` ile susturulur. Açık ve koyu tema eşdeğerdir; koyu temada renklerle birlikte parti renklerinin soldurulma mantığı da değişir.

**Key Characteristics:**
- Tek mürekkep tonunda monokrom arayüz; renk yalnızca partilere ait.
- Parti renkleri siyasi konumu kodlar ve her zaman etiketle birlikte gelir.
- Public Sans Variable, tablo hizalı rakamlar, ince ayarlı ağırlıklar (600–850).
- Harita önde: telefonda tek sütun, geniş ekranda sabit kabuk (harita panosu yerinde durur) + 440 px kendi içinde kayan sonuç paneli.
- En az 44 px dokunma hedefi; odak halkası her yerde görünür.
- Düz yüzeyler; gölge yalnızca yüzen öğelerde.

## Colors

Kâğıt tonunda nötrler ve tek bir mürekkep; tüm kromatik renk partilere ayrılmıştır.

### Primary
- **Mürekkep** (`murekkep`): Metin, birincil düğme zemini (Paylaş), seçili harita bölgesinin çerçevesi, meclis 301 eşik çizgisi, açık anahtar, ipucu ve bildirim balonları. Arayüzün tek "vurgu" rengi budur. Koyu temada açık mürekkebe (`murekkep-koyu`) döner.

### Neutral
- **Kâğıt Zemin** (`zemin`): Sayfa zemini ve geniş ekranda sonuç çubuğunun zemini. Harita bölge sınırları da bu renkle çizilir, böylece bölgeler zemine "kesilmiş" gibi durur.
- **Beyaz Yüzey** (`yuzey`): Paneller, harita sahnesi, kartlar, girdiler, seçili mod parçası.
- **Taş Yüzey** (`yuzey-2`): Hover zemini, mod seçicinin rayı, arama listesinde etkin satır.
- **İkincil Gri** (`ikincil`): Açıklamalar, tablo başlıkları, fark değerleri, pasif düğme metni.
- **Soluk Gri** (`soluk`): Yer tutucu metin, barajın altındaki partinin sandalye sayısı, OSM atfı, devre dışı denetimler. Açık temada `yuzey-2` üzerinde de küçük metin için yeterli (4,7:1).
- **İnce Çizgi** (`cizgi`): Satır ayırıcıları, bölüm sınırları, boş çubuk ve sürgü rayı.
- **Güçlü Çizgi** (`cizgi-guclu`): Girdi kenarları, tablo başlık alt çizgisi, kart kenarı, kapalı anahtar, kaydırma çubuğu.
- Koyu tema karşılıkları (`*-koyu`) aynı rolleri taşır; seçili mod parçası koyu temada ayrı bir ton alır (`secili-koyu`).

### Durum renkleri (arayüzde kromatik olan tek istisna)
- **Odak Mavisi** (`odak`): Yalnızca klavye odak halkası (2 px, 2 px boşluk) ve arama kutusunun odak parıltısı (%30 karışım, 3 px). Erişilebilirlik için var; dekoratif kullanılmaz.
- **Uyarı Kehribarı** (`uyari`): Simülasyonda oy toplamı %100 değilken toplam değeri.
- **Hata Kırmızısı** (`hata` / `hata-zemin`): Veri yükleme hatası bandı.

### Parti renkleri (veri rengi)
Değerler `data/varsayimlar/varsayimlar.json` dosyasından gelir ve PRODUCT.md'ye göre hâlâ geçicidir; tek doğruluk kaynağı o dosyadır, bileşenler `partiHaritasi[id].renk` ile okur. Seçim ölçütü: partinin kendi ya da Vikipedi grafik rengi, sol–sağ konumu, haritada ayırt edilebilirlik ve iki temada okunabilirlik.
- **Sol kırmızılar, sola gittikçe koyulaşır:** CHP açık mercan (`parti-chp`) → YENİ Parti marka kırmızısı (`parti-yep`) → TİP koyu kırmızı (`parti-tip`).
- **DEM** mor (`parti-dem`).
- **AK Parti** turuncu (`parti-akp`).
- **MHP** bordo (`parti-mhp`): partinin kırmızısı mavi alt tonla koyulaştırıldı, sol kırmızılarla karışmasın diye.
- **İYİ** turkuaz (`parti-iyi`); **Anahtar Parti** lacivert-mavi (`parti-anahtar`, koyu temada görünsün diye açıldı); **Zafer** arduvaz gri (`parti-zafer`); **Yeniden Refah** yeşil (`parti-yrp`); **BBP** hardal-kahve (`parti-bbp`); **Diğer** açık gri (`parti-diger`).
- Bilinen en yakın çiftler YENİ–TİP (aynı aile, bilerek) ve Zafer–Anahtar; bu yüzden renk hiçbir yerde tek başına bilgi taşımaz.

### Named Rules
**The Tarafsız Mürekkep Rule.** Arayüz kromu monokromdur. Düğme, başlık, vurgu, ikon ya da arka plan için kromatik renk kullanılmaz; kromatik renk yalnızca bir partiyi (ya da odak/uyarı/hata durumunu) temsil eder. Yeni bir bileşende "marka rengi" gerekiyorsa cevap mürekkeptir.

**The Konum Kodlar Rule.** Parti rengi siyasi konumu kodlar: aynı ailedeki partiler aynı ton ailesinde, konuma göre açıklık farkıyla ayrılır. Yeni bir parti eklenirken renk bu haritaya göre seçilir ve gerekçesi `DEGISIKLIKLER.md`'ye yazılır.

**The Gri'ye Solar Rule.** Belirsizlik soldurmayla gösterilir (`karistir`, `src/lib/gorunum.ts`). Açık temada renk zemine doğru açılır. Koyu temada zemine karıştırmak rengi karartıp başka partiye benzetir (turuncu kahveye, kırmızı bordoya döner); bu yüzden renk kendi açıklığındaki, en az orta açıklıktaki bir griye doğru soldurulur. Harita doygunluğu `0.28 + 0.72 × (p − 0.35) / 0.6` ile sınırlanır. Bu fonksiyon dışında elle renk karıştırılmaz.

**The Renk Asla Yalnız Rule.** Parti rengi her yerde ad, kısaltma ya da sayıyla birlikte görünür (lejant, tablo satırı, kart listesi). Renk körlüğüne dayanıklılık bu kurala dayanır.

## Typography

**Display Font:** Public Sans Variable (yedek: Public Sans, system-ui, sans-serif)
**Body Font:** Public Sans Variable (aynı aile)

**Character:** Tek bir kamusal, nötr grotesk; hiyerarşi aynı aile içinde değişken ağırlıkla (500–850) ve sıkı harf aralığıyla kurulur. Tüm sayfada `font-feature-settings: 'tnum' 1` açıktır, sayılar sütunlarda alt alta hizalanır.

### Hierarchy
Boyutlar `--t-*` ölçeğinden gelir: `--t-12` (0.75rem), `--t-13` (0.8125rem), `--t-15` (0.9375rem), `--t-17` (1.0625rem), `--t-20` (1.25rem), `--t-24`, `--t-32`, `--t-40`. Yeni boyut icat edilmez.
- **Display / Headline:** Şu an kullanılmıyor. Sayfa manşet cümlesiyle açılmaz; sayfanın `h1`'i görünmezdir ("Seçim anketleri ve milletvekili dağılımı tahmini · Altıyüz", sekme başlığıyla aynı). Cevap sonuç şeridinde, meclis grafiğinde ve çoğunluk tablosunda zaten okunur, manşet bunu tekrar edip haritanın yerini alıyordu.
- **Title** (700, `--t-17`, −0.01em): Bölüm başlıkları; bölge kartı başlığı 750.
- **Numeral** (750, `--t-20`, −0.01em, mürekkep): Tablolardaki ana sayı (sandalye). Meclis ortasındaki toplam 800, 30 px.
- **Body** (400, `--t-15`, 1.5): Tablo gövdesi, girdiler, arama listesi. Açıklama metinleri 52–62ch ile sınırlanır.
- **Label** (600–650, `--t-13`): Düğmeler, lejantlar, şerit etiketleri, ipuçları.
- **Caption** (500–650, `--t-12`, ikincil gri): Fark değerleri, aralıklar, ittifak adı, notlar, OSM atfı.
- **Marka** (800, `--t-20`, −0.03em): Üst çubuktaki "Altıyüz".

### Named Rules
**The Tablo Rakamı Rule.** Rakamlar her zaman tablo hizalıdır ve sayı, etiketinden en az bir ağırlık kademesi kalındır. Sayı mürekkep, birim ve açıklama ikincil gridir.

**The Tam Ad / Kısaltma Rule.** Parti adı kabın genişliğine göre seçilir: `.ad-kabi` sınıflı en yakın ata 380 px'ten genişse tam resmî ad ("Cumhuriyet Halk Partisi"), darsa kısaltma ("CHP", `title` ile tam ad). `PartiAdi` bileşeni ve app.css'teki container query bunu yapar; bileşenler parti adını elle kısaltmaz. Kısaltmalar resmî kullanıma göredir: "AK Parti" (AKP değil), "YENİ", "A Parti", "ZP".

## Layout

Harita önde düzen (`AnaGorunum`):
- **Telefon (< 1024 px):** Tek sütun. Üstte beyaz harita sahnesi (projeksiyonda senaryo seçici, sonuç şeridi, arama, harita), altında sonuç kutuları 20 px × 16 px iç boşlukla ve aralarında ince çizgiyle dizilir. Simülasyon modunda kontroller sonuç şeridinin hemen altında, haritanın üstündedir (kullanıcının işi sürgüler). Alttan yapışkan şerit (%94 yüzey + 10 px bulanıklık, 160 ms aşağıdan kayarak) üstteki sonuç şeridi ekrandan çıkınca sonucu tekrar gösterir; Paylaş düğmesi blok listesinin sağ altına oturur. Toplam %100 değilse şerit sonuç görünürken de açılır ve uyarıyla "100'e tamamla" düğmesini taşır. Şeridin yüksekliği `--alt-serit-y` olarak yazılır; bildirim balonu onun üstünde çıkar. Kıl payı ve benzer bölgeler listesinden seçilen bölge için sayfa haritaya kayar.
- **Kenar boşluğu:** İçerik ve üst çubuk `max(16px, env(safe-area-inset-*))` (≥ 720 px'te 24 px); yatay telefonda çentiğe girmez, alt şerit `safe-area-inset-bottom` kadar yükselir.
- **Büyük metin:** Tarayıcı ya da sistem yazı boyutu %200'e çıkınca sayfa yatay kaymaz: üst çubuk sarılır, Paylaş yalnız simgeye düşer (adı `aria-label`'da), iki mod alt alta iner, simülasyon satırında ittifak listesi kendi satırına geçer, sayı kutusu yazıyla büyür, alt şerit en büyük iki bloğu gösterir, parti tablosu kendi kutusunda kayar.
- **Yatay telefon:** Harita, arama kutusuyla birlikte tek ekrana sığacak kadar daralır.
- **Tablet (768 px):** Tek sütun; meclis grafiği en fazla 520 px.
- **Geniş ekran (≥ 1024 px), sabit kabuk:** Sayfa kaymaz. İki pano `minmax(0, 1fr) 440px`, yükseklik `100dvh − --ust-y`.
  - Sol pano (harita sahnesi) yerinde durur. Senaryo seçici ve sonuç şeridi üstte; harita kalan yüksekliğe 2:1 oranında sığar (`HaritaBolumu doldur`).
  - Sağ panel kendi içinde kayar (`overflow-y: auto`, `overscroll-behavior: contain`, `position: relative`; görünmez başlıklar taşmasın diye).
  - Bölge seçilince ayrıntı tablosu sağ panelin başında açılır ve panel başa kayar. Harita 400 px'ten kısaysa nokta kartı haritanın üstüne değil bu panele konur.
- **Üst çubuk:** Telefonda 52 px satır + altında tam genişlik mod seçici, yapışkan değil. ≥ 720 px'te 64 px yapışkan, üç sütun (marka · 380 px mod seçici · araçlar), `--ust-y: 65px`.
- **Kırılımlar:** 520 px (tablolar aralık sütununu bırakır), 720 px (yapışkan üst çubuk, panel 20 px iç boşluk, sayfa kenarı 16 → 24 px), 1024 px (iki sütun). Kap sorguları: 380 px (parti adı), 560 px (simülasyon satırı tek satıra açılır).
- **Ritim:** 4 px tabanlı; en sık adımlar 4, 8, 12, 16, 20, 24. Bileşen içi boşluklar 6–14 px.
- **Kaydırma:** `scroll-padding-top` ve bölümlerde `scroll-margin-top` yapışkan üst çubuğu hesaba katar.


## Elevation & Depth

Sistem düzdür: derinlik tonla (zemin / yüzey / yüzey-2) ve 1 px çizgilerle kurulur. Tek gölge tokenı `--golge` yalnızca yüzen ya da seçili öğelerde kullanılır. Yarı saydam bulanık katmanlar yalnızca yapışkan çubuklarda.

### Shadow Vocabulary
- **Yüzen Gölge** (`--golge`; açık: `0 1px 2px rgb(22 24 29 / 0.05), 0 4px 16px rgb(22 24 29 / 0.06)`, koyu: `0 1px 2px rgb(0 0 0 / 0.3), 0 4px 16px rgb(0 0 0 / 0.35)`): Harita üstü bölge kartı, harita denetimleri, ipucu balonu, arama listesi, bildirim, seçili mod parçası.
- **Denetim Kabartısı** (`0 1px 3px rgb(22 24 29 / 0.2)` sürgü topuzu; `0 1px 2px rgb(22 24 29 / 0.25)` anahtar topuzu): Yalnızca tutulan form parçaları.

### Named Rules
**The Kâğıt Düzlüğü Rule.** Paneller ve kutular dinlenirken gölgesizdir; gölge yalnızca bir öğenin içeriğin üzerinde yüzdüğünü göstermek için kullanılır.

## Shapes

Yumuşak ama sıkı köşeler: `r-s` (6 px) sayı kutusu ve açılır liste, `r-m` (10 px) düğmeler, arama, harita sahnesi ve ipuçları, `r-l` (14 px) panel ve kartlar. Mod seçici rayı 12 px, içindeki parça 9 px. Renk göstergeleri iki biçimdedir: daire (meclis koltuğu, şerit ve meclis lejantı, bölge kartındaki sandalye noktaları) ve 3 px köşeli kare (tablo satırı, kart listesi, sürgü satırı). İttifak renkleri 6 × 14 px dikey çubuklar halinde yan yana durur. Kenarlar her zaman 1 px; odak halkası 2 px.

## Components

### Buttons
Sakin ve araç gibi: renk değil ton ve kenar değişir.
- **Şekil:** 10 px köşe, 44 px yükseklik, `--t-13` 650 ağırlık.
- **Birincil (Paylaş):** Mürekkep zemin, zemin rengi metin; hover'da mürekkep %85 + zemin karışımı. Ekranda tek birincil düğme vardır.
- **Hayalet (üst çubuk metin düğmeleri):** Saydam, ikincil gri metin; hover'da taş yüzey ve mürekkep metin.
- **İkincil (simülasyonda sıfırla vb.):** Beyaz yüzey, güçlü çizgi kenar; hover'da kenar mürekkebe döner.
- **İkon düğmesi:** 44 × 44 px, satır içi SVG ikon; harita denetimleri 1 px aralıkla birleşik grup halinde, `--golge` ile.
- **Odak:** Global 2 px odak mavisi halka, 2 px boşluk.

### Mod Seçici (segmented control)
Taş yüzey rayında 3 px iç boşluk, iki eşit parça ("Altıyüz Projeksiyonu" / "Kendi Simülasyonun"). Seçili parça `aria-pressed="true"`, yüzey zemin, mürekkep metin ve `--golge`; geçiş 200 ms `--ease`.

### Inputs / Fields
- **Arama kutusu (`AramaKutusu`):** 44 px, beyaz yüzey, güçlü çizgi kenar, solda büyüteç SVG'si, sağda 44 px temizle düğmesi; en fazla 320 px. Odakta kenar mürekkep olur ve odak mavisinin %30'u kadar 3 px parıltı çıkar. Öneri listesi 6 px aşağıda, `--golge` ile, 160 ms aşağı kayarak açılır; eşleşen harfler 750 ağırlıkla (vurgu rengi yok), satırlar en az 44 px.
- **Sürgü:** 44 px dokunma alanı, 6 px ray partinin rengiyle dolar (`--renk` / `--dolu`), topuz beyaz ve 2 px mürekkep kenarlı. Sürgünün dolgusu partiye aittir, topuzu arayüze. Dokunmatikte parmak sürgünün üstünden başlayıp sayfayı kaydırırsa değer dokunuştan önceki haline döner (`kaydirmaKorumasi`); dokunup bırakmak ve yatay sürüklemek değeri değiştirir.
- **Simülasyon satırı:** Dar kapta ad · sayı kutusu · ittifak listesi, altında tam genişlik sürgü. Ad sütunu kısaltma kadar, ittifak listesi kalan yeri alır ("İYİ–Zafer–Anahtar" kesilmez); sütunlar satırlar arasında hizalıdır. Sayı kutusu en az 72 px, büyük metinde `4,5ch` ile büyür.
- **Sayı kutusu ve açılır liste:** 44 px, 6 px köşe, güçlü çizgi kenar; açılır listenin oku ikincil gri SVG. Dokunmatikte (`pointer: coarse`) metin girişleri ve açılır listeler en az 16 px yazıyla çizilir: iOS odaklanınca sayfayı büyütmesin.
- **Anahtar:** 44 × 26 px; kapalıyken güçlü çizgi, açıkken mürekkep.
- **Parti ekle:** Sürgü listesinin altında en fazla 280 px açılır liste ("+ Parti ekle", tam ad ve kısaltma). Eklenen parti Diğer'in hemen üstüne gelir; adının yanında 32 px'lik ikincil gri × düğmesi onu çıkarır (oy Diğer'e döner). Listede eklenecek parti kalmayınca gizlenir.

### Cards / Containers
- **Kutu (sonuç çubuğu bölümleri):** Kart değil; 20 px dikey iç boşluk ve alt çizgiyle ayrılan şerit. Her kutu `.ad-kabi` kabıdır.
- **Panel:** Beyaz yüzey, 1 px ince çizgi, 14 px köşe, 16 px (≥ 720 px'te 20 px) iç boşluk, gölgesiz.
- **Harita kartı:** Beyaz yüzey, güçlü çizgi, 14 px köşe, `--golge`, 14 px iç boşluk; geniş ekranda bölgenin yanında yüzer (en fazla 320 px), dar ekranda haritanın altında açılır.

### Harita (`Harita`, imza bileşen)
87 bölgelik SVG; bölgeler tahminde (bütün simülasyonlarda bölge oyunun ortancası) önde olan partinin rengiyle boyanır, ikinci partiyle fark azaldıkça soldurulur (fark 0'da %28, 10 puan ve üstünde tam doygunluk), sınırlar 0,9 px zemin rengiyle çizilir. Hover %82 opaklık, seçili bölge 2,4 px mürekkep çerçeveyle ve 420 ms'lik "çizilme" animasyonuyla vurgulanır.
- **İşbirlikçi yakınlaştırma:** Fare tekerleği yalnızca Ctrl/⌘ ile yakınlaştırır (dokunmatik yüzey kıstırması da bu yoldan gelir); dokunmatikte harita iki parmakla kaydırılır ve yakınlaştırılır; tek parmak her zaman sayfayı kaydırır (`touch-action: pan-y`). Yakınken tek parmakla kaydırmaya çalışılırsa oturumda bir kez "iki parmakla" ipucu çıkar. Ctrl/⌘ olmadan tekerlek çevrilirse sayfa kayar ve oturumda bir kez mürekkep bir ipucu balonu tuşu söyler (2,6 sn). + / − / sıfırla düğmeleri ve çift tıklama da yakınlaştırır.
- **Seçim:** Haritadan ya da aramadan seçilen bölgeye harita hafifçe yakınlaşır (bölge ekranın yaklaşık üçte biri, 1,6–6 kat, 650 ms), yanında sandalye noktalı bölge kartı (`BolgeKarti`) açılır. Kart önce bölgenin üstüne ya da altına konur; ölçülen yüksekliği ikisine de sığmıyorsa bölgenin yanına geçer ve haritanın içine sıkıştırılır (en fazla harita yüksekliği, gerekirse kendi içinde kayar).
- **Geri dönüş:** Dışarı tıklamak ya da dokunmak (kaydırmak değil) ya da Esc kartı kapatır ve haritayı seçimden önceki dönüşüme geri götürür.
- **Lejant:** Önde olunan her parti için soldan sağa koyulaşan renk ölçeği, ad ve `--t-13` ikincil "59 bölgede önde · 242 sandalye": bölge sayısı renkten, sandalye uzlaşı meclisinden (ikisi karışmasın diye ikisi birden yazılır).
- **Atıf:** Haritanın altında `--t-12` soluk gri "© OpenStreetMap katkıda bulunanlar" (ODbL gereği zorunlu).

### Bölge Kartı (`BolgeKarti`)
Başlık (`--t-17`, 750), altında ikincil gri bilgi satırı, sağ üstte 44 px kapat düğmesi. Bölgenin sandalyeleri 14 px parti renkli noktalar olarak 320 ms'de ölçeklenerek belirir; altında iki sütunlu parti listesi (10 px kare, ad, sayı). Noktalar ve sayılar meclis grafiğiyle aynı uzlaşı meclisinin o bölgedeki sandalyeleridir; bölge tablosu bunu "Sandalye" sütununda yazar, simülasyon ortalamasını altında "ort." olarak ikincil gösterir.

### Bölge ayrıntısı (`BolgeDetay`, `DhondtTablosu`, `BolgeProfili`)
- **Tablo:** Oy (bütün simülasyonların bölge oyu ortancası; yüzde, altında `--t-12` ikincil oy sayısı), Olası aralık (%90; %10'un altında bir ondalık) ve Sandalye (uzlaşı meclisi, altında "ort."), oya göre sıralı. Oylar D'Hondt tablosuyla aynı sayılar. Birincilik ihtimali gösterilmez. Ortanca oylarla D'Hondt son sandalyeyi bazı bölgelerde başka partiye verir; D'Hondt tablosu bunu "son sandalye başa baş" notuyla açıkça yazar.
- **Seçmen satırı:** `--t-12` ikincil: kayıtlı seçmen tahmini, beklenen katılım, oyların kaynağı.
- **D'Hondt hesabı:** Kapalı `details`; özet satırında bölgenin kıl payı her zaman görünür. Açılınca bölen tablosu: sütunlar ÷1…÷(en çok sandalye + 1), sandalye kazanan bölümler kalın mürekkep, kazanamayanlar ikincil gri. Son kazanan bölüm düz, kazanamayan en büyük bölüm kesikli alt çizgiyle işaretlenir (renk yok). Barajı geçemeyen partiler altta soluk, bölümsüz. Son sütun "Bir sandalye daha için" ek oy. Tablo panel içinde yatay kayar, parti sütunu yapışkan.

### Bölge profili (`BolgeProfili`)
Bölge ayrıntısının en altında, D'Hondt hesabı gibi kapalı `details`; özet satırında yükseköğretim mezunu ve 55+ payı (Türkiye ile) ve SEGE sırası. Açılınca yaş (5 grup) ve eğitim (4 grup) satırları: etiket, yatay çubuk (mürekkep %72, yalnızca veri ucu 4px yuvarlak, `--cizgi` zemin), Türkiye ortalaması çubuğu kesen 2px mürekkep çizgi (yüzey renginde 1,5px halka), değer kalın, "Türkiye %x" `--t-12` ikincil. Altında tanım listesi (öğrenci, emekli, nüfusu başka ilde kayıtlı, SEGE sırası, yoğunluk), benzer üç bölge alt çizgili düğme (basınca o bölge seçilir) ve kaynak satırı. Renk yok: profil parti verisi değil.

### Kıl payı bölgeler (`KilPayi`)
Parti tablosunun altında. Son sandalyesi bütün simülasyonlarda en çok el değiştiren bölgeler (bölge × parti ortalama sandalyelerinin tam sayıdan uzaklığı), belirsizliğe göre azalan. Satır: bölge adı, altında sandalyesi belirsiz en çok dört parti ortalama sandalyeleriyle; olasılık yüzdesi yok. Satıra basınca bölge seçilir. İlk 8, "Tümünü göster" ile hepsi.

### Senaryo Seçici (`SenaryoSecici`)
Yalnız projeksiyon modunda, harita sahnesinin en üstünde, sonuç şeridinin üstünde. `--t-12` ikincil "İttifak senaryosu" etiketi; yanında (≥ 560 px kapta) ya da altında mod seçiciyle aynı dilde ama daha küçük segmented control: taş yüzey rayı, 3 px iç boşluk, 11 px köşe, parçalar en az 40 px yüksek, `--t-13` 650. Altında seçili senaryonun tek cümlelik açıklaması `--t-13` ikincil (`aria-live="polite"`). Senaryo adları ve açıklamaları `varsayimlar.json` `senaryolar`dan (İngilizcesi `en`). Açıklamanın sonunda mürekkep renkli, altı çizili "Bu bir varsayım. Neden böyle düşünüyoruz?" bağlantısı: Varsayımlarımız bölümüne kaydırır (hareketi azaltma tercihinde anında) ve ittifak varsayımlarını açar.

### Sonuç Şeridi (`SonucSeridi`)
12 px yüksek, 4 px köşeli, partiler arasında 1 px boşluklu 600 sandalyelik yatay çubuk; 301'de 2 px mürekkep eşik çizgisi. Altında blok toplamları ve yanında `--t-12` ikincil %90 aralık ("258–356"). Alt çizgi (2 px, renkle değil) yalnızca aralığın tamamı 301'in üstündeyse. Simülasyonda altında `--t-12` ikincil satır: "Senin senaryon · projeksiyonla farkları küçük rakamlarla". Projeksiyonda bu satır ve blok yanında etiket yok (2026-12-06): tarih, senaryo ve model sürümü sayfanın başka yerlerinde.

### Meclis (`Meclis`, `MeclisBolumu`)
600 koltuklu yarım daire; koltuk renkleri 240 ms'de geçer. 301 eşiği 1,6 px düz mürekkep çizgi, 360 ve 400 eşikleri noktalı ve %55 opak. Ortada toplam (800, 30 px). Sıra veriden gelir: bloklar ve blok içi partiler sandalyeye göre büyükten küçüğe; hiçbir parti elle öne alınmaz. Koltuklar açıya göre doldurulur; 24 ve daha az sandalyeli parti açı sırasında sıralar arasına dağılan dar bir ışın olacağından kendi ışınının ortasında (uçtaki parti dış köşede) toplu bir küme olur, kümenin aldığı yerler komşu partilere ışının kalanından verilir.

**The Tek Meclis Rule.** Sayfadaki bütün sandalye sayıları (şerit, meclis, parti tablosu, çoğunluk tablosundaki blok sayısı, bölge kartı noktaları ve bölge tablosundaki "Sandalye" sütunu) aynı uzlaşı meclisinden okunur (bütün simülasyonların ortancaları, 600'e tamamlanmış; bölge sandalyeleri oy sırasına uyan, ortalamalara en yakın tamsayılar); toplamı her zaman 600'dür ve hiçbir yerde başka bir sayı yazmaz. Aralıklar ve bölge oyu ortancası tüm simülasyonlardan gelir; olasılık yüzdesi gösterilmez.

Koltuklar uzlaşı meclisinin bölge dağılımını taşır (`koltukBolgeleri`); parti içinde aynı bölgenin koltukları yan yana durur.
- Fareyle üstüne gelince ya da dokununca (dokunup 10 px'ten az kaydırınca; kaydırma ipucu açmaz) mürekkep zeminli bir ipucu açılır: "TİP · İstanbul III · Bu bölgeden 1 vekil · partinin toplamı 6".
- Aynı parti ve bölgenin koltukları dolu kalır, diğerleri %18 opaklığa iner.
- Bölge haritada 2,6 px mürekkep çizgiyle vurgulanır; varsa İstanbul ekinde de.

### Çoğunluk (`CogunlukTablosu`)
Üstte tek hükümlü tek cümle, en büyük blok için: aralığın tamamı 301'in üstünde ("salt çoğunluğu alıyor"), iki yanında ("başa baş") ya da altında ("hiçbir ittifak ulaşmıyor"); cümle aralığı da söyler. Altında ortak eksen (301 mürekkep kalın, 360 ve 400 ikincil; 400 etiketi çizginin sağında başlar) ve her blok için satır: renk şeritleri ve ad, sağda Numeral sandalye (simülasyonda projeksiyona göre fark `--t-12` ikincil). 0–600 ölçekli 14 px çubuk partilere bölünür (ayraç 2 px zemin rengi, genişliğin içinde: çubuğun ucu eşiğe göre kaymaz); 301 düz 2 px, 360/400 kesikli çizgi çubuğu keser; çubuğun altında 4 px ikincil gri olası aralık. Altında `--t-13` ikincil durum cümlesi ("Salt çoğunluğun 4 üstünde · olası aralık 249–354"). Bloklar sandalyeye göre sıralı, 0 sandalyeli blok yok.

### Tahminin Geçmişi (`TahminGecmisi`)
Sağ panelde anket bölümlerinin altında. Blok lejantı 32 px yüksek hap düğmeler (`aria-pressed`, seçili: taş yüzey ve güçlü çizgi); seçilen bloğun %90 bandı gösterilir. Çizelge: 2 px blok çizgileri (rengi bloğun ilk partisi), 40 günden azsa 2,5 px noktalar, %16 opak bant, 0–100–200–400 ızgarası ve eksende kalın "301" ile 1,5 px mürekkep çoğunluk çizgisi, sürüm değişiminde ikincil kesikli dikey çizgi ve "v2" etiketi. Yükseklik ekran daraldıkça artar (`60 + 140 × ölçek`). SVG `role="slider"`: ok tuşları, Home ve End günler arasında gezer, imleç mürekkep dikey çizgi. Altında çizgili kutuda o günün özeti (blok sayısı, `--t-12` aralık, parti satırı); "Tablo olarak" açılır tablo (yatay kayar); "Model sürümleri" açılır kapanır listesi (başlık `--t-15` 600, tarih ve "güncel" ikincil). Kayıt ikiden azken çizelge yerine not.

### Parti tablosu (`PartiTablosu`)
Parti tablosunun Oy sütununda yüzdenin altında `--t-12` ikincil tahmini oy sayısı (merkez senaryo, yurt dışı dahil; "17,2 mn"). Başlıklar `--t-12` ikincil gri ve sağa yaslı, alt çizgisi güçlü; satırlar ince çizgiyle ayrılır. Ana sayı Numeral stilinde. %90 aralık, 1 px rayın üzerinde partinin renginde %35 opak bant ve 4 × 10 px ortanca işaretiyle çizilir; 520 px altında ya da sıkışık modda metne düşer. Barajın altındaki parti (merkez senaryoda kendisi ya da ittifakı %7'nin altında) soluk griyle yazılır; baraj olasılığı sütunu yoktur. Artı fark mürekkep, diğer farklar ikincil gri; yeşil/kırmızı yön rengi kullanılmaz.

### Anket bölümleri (`AnketEgilimi`, `SonAnketler`, `EvEtkileri`)
Sağ panelde kıl payı bölgelerin altında; `anketler.json` gelmezse hiç görünmezler (projeksiyonu bekletmez).
- **Eğilim:** Yapısal kırılmadan bugüne günlük ortalama, iki panelde ortak zaman ekseniyle: üstte en az bir gün %15'i geçen büyük partiler (dar aralık, sol altta eksen kırığı işareti), altta öbürleri 0'dan ve %7 baraj ikincil gri kesikli (eksende kalın "7"). Bir puan iki panelde aynı yükseklikte (24 birim), eğimler karşılaştırılabilir. Parti başına 2 px çizgi, sağ uçta panel içinde çakışmayı önleyen kısa ad + değer etiketi, gerekirse kılavuz çizgi. Etiketler odak düğmesidir (`role=button`, `aria-pressed`, klavyeyle de); sağ uçtaki etiketler sık dizildiği için grafiğin altında aynı işi yapan hap düğmeler de vardır (32 px, dokunmatikte 44 px, renk noktası + kısa ad): seçilen partinin %90 bandı (±1,645 SD, %16 opak) ve ham anketleri görünür, panelin dışına düşen anket kenarda küçük okla; diğerleri %18 opaklığa iner. İmleç iki panelde dikey mürekkep çizgi ve o günün tüm değerlerini büyükten küçüğe sıralayan yüzey ipucu açar. Yazılar `--olcek` ile ekranda sabit boyutta kalır.
- **Son anketler:** İlk 8 anket, "Tümünü göster" ile hepsi. Şirket adı yayına ya da anketin kaynak sayfasına bağlanır (yalnızca http/https), altında tarih ve örneklem. Sütunlar ortalamada en yüksek altı parti; satırın önde gideni kalın mürekkep, diğerleri ikincil gri.
- **Ev etkileri:** Kapalı `details`. İşaretli değerler gerçek eksi (−) ile; |x| ≥ 2 kalın, |x| < 0,5 ikincil gri. Yön rengi yok. 2023 puanı olmayan şirketin ağırlığı gri ve yıldızlı. Dar ekranda tablo yatay kayar, şirket sütunu yapışkan.

### Katılım sürgüsü (`SimKontrolleri`)
Baraj sürgüsünün altında, aynı biçimde: %70–95, 0,5 adım. Kullanıcı değiştirmedikçe değer 2023 bölge katılımlarının ulusal karşılığıdır ve URL'ye yazılmaz (`k`). Değiştirilince altında "2023 düzeyi" metin düğmesi belirir.

### Bekleme durumu
Hesap sürerken (`aria-busy`) sonuç bileşenleri %55–60 opaklığa iner (250 ms). İskelet ya da dönen çark kullanılmaz.

## Do's and Don'ts

### Do:
- **Do** arayüz kromunu mürekkep, gri ve kâğıt tonlarıyla kurun; kromatik rengi yalnızca partilere (ve odak/uyarı/hata durumlarına) bırakın.
- **Do** parti rengini her zaman `partiHaritasi` üzerinden okuyun ve soldurmayı `karistir` ile yapın; koyu temada soldurma griye doğru gider.
- **Do** parti adını `PartiAdi` ile yazın ve kabına `.ad-kabi` verin; 380 px altında kısaltma kendiliğinden çıkar.
- **Do** her etkileşimli öğeyi en az 44 px yapın ve global odak halkasını koruyun.
- **Do** boyutları `--t-*`, köşeleri `--r-*`, geçişleri `var(--ease)` ile verin; yeni animasyon `prefers-reduced-motion` altında susmalı (CSS geçişleri app.css'teki genel kuralla susar; d3 ve Svelte geçişleri `Harita`'daki gibi `prefers-reduced-motion` sorgusuyla süreyi kısaltmalı).
- **Do** haritada işbirlikçi yakınlaştırmayı koruyun: sayfa kaydırması tek parmak ve düz tekerlekle her zaman çalışmalı.
- **Do** harita altında "© OpenStreetMap katkıda bulunanlar" atfını koruyun.

### Don't:
- **Don't** düğme, bağlantı, başlık ya da vurgu için kromatik "marka rengi" kullanmayın; bir partinin rengine benzeyen her arayüz rengi tarafsızlığı bozar.
- **Don't** artı/eksi farkları yeşil/kırmızıyla boyamayın; yön ağırlık ve mürekkep/gri ayrımıyla söylenir.
- **Don't** rengi tek bilgi taşıyıcısı yapmayın; her renk göstergesinin yanında ad, kısaltma ya da sayı olsun.
- **Don't** partileri elle sıralamayın ya da öne çıkarmayın; sıra her zaman veriden (sandalye) gelir.
- **Don't** OpenStreetMap dışında bir veri kaynağı atfı eklemeyin (anket kaynakları için atıf konmaz).
- **Don't** "AKP", "YEP" gibi resmî olmayan kısaltmalar kullanmayın.
- **Don't** dinlenen panellere gölge vermeyin; `--golge` yüzen öğeler içindir.
