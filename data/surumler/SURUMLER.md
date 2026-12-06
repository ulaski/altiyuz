# Model sürümleri

<!-- Bu dosya data/surumler/surumler.json ve public/data/gecmis.json dosyalarından `npm run gecmis:kaydet` ile üretilir. Elle düzenlemeyin. -->

Modelin her sürümü: ne değişti, neden ve sonuca etkisi. Etki, aynı anket ortalamasıyla önceki sürümün ve yeni sürümün gösterilen sandalyeleri karşılaştırılarak hesaplanır (v2 ve sonrasında uzlaşı meclisi, v1 içinde temsilî simülasyon). Varsayım değişikliklerinin ayrıntısı: [DEGISIKLIKLER.md](../varsayimlar/DEGISIKLIKLER.md).

## v2: Model incelemesi düzeltmeleri (2026-12-06)

- CHP ile YENİ'nin toplamı ve aralarındaki oran ayrı ayrı belirsiz sayılıyor; CHP'nin olası aralığı genişledi.
- Kalan CHP oyu ülkeye daha düz dağılıyor; yaş ve eğitim eğilimi çeyrek güçte.
- İYİ'nin 2023'te liste vermediği 9 ilde CHP listesine giden İYİ oyu İYİ'ye geri veriliyor.
- TİP'in gizli oyu YSP'yi DEM'in 2024 yerel seçimindeki oyunun altına düşürmüyor; Anahtar Parti'nin eşit dağılan oyu DEM'in güçlü olduğu bölgelerde küçülüyor.
- Güdül, YSK kararıyla Ankara III'te sayılıyor.
- Sayfadaki meclis artık tek bir simülasyon değil: her parti ve ittifakın sayısı bütün simülasyonların ortancasından gelir, toplam 600'e tamamlanır (uzlaşı meclisi); bölge sandalyeleri de bütün simülasyonların ortalamasına en yakın biçimde dağıtılır. Kıl payı listesi bütün simülasyonlardan hesaplanıyor; Çoğunluk bölümünde Cumhur'un CHP'siz sandalyesi de yazıyor.

**Neden:** Modelin ayrıntılı incelemesinde bulunan sorunlar: anketlerde CHP–YENİ oranı modelin varsaydığından çok daha fazla oynuyor, 2023 tabanında ortak listelerden kalan çarpıklıklar var, bazı küçük partiler beklenmedik bölgelerde fazla görünüyordu. Tek bir simülasyonu göstermek ise sayıları ortancalardan 10 sandalyeye kadar uzaklaştırıyor ve rastgele tohuma göre değişiyordu.

**Etki** (2026-12-06 anket ortalamasıyla):

- A (YENİ ve İYİ ayrı): Cumhur İttifakı 304 → 307, YENİ 175 → 172, Emek ve Özgürlük İttifakı 70 → 71, İYİ–Zafer–Anahtar İttifakı 51 → 50
- B (YENİ ve İYİ birlikte): Cumhur İttifakı 301 → 306, Millet İttifakı 211 → 205, Emek ve Özgürlük İttifakı 73 → 71, Zafer–Anahtar–DEVA–Saadet İttifakı 15 → 18

## v1: İlk yayımlanan model (2026-12-06)

- Taban 2023 genel seçimi; ulusal oy, geçiş modeliyle 87 seçim bölgesine indirilir.
- Anket ortalaması şirketlerin 2023 isabetine göre ağırlıklı, ev etkisi düzeltilmiş.
- Belirsizlik 5.000 turluk Monte Carlo ile hesaplanır; aralıklar %90 ve "seçim bugün yapılsa" anlamında.
- İki ittifak senaryosu: A (YENİ ve İYİ ayrı, varsayılan) ve B (YENİ ve İYİ birlikte); CHP ikisinde de Cumhur İttifakı'nda.
- Sayfadaki bütün sandalye sayıları tek bir temsilî simülasyondan gelir.

**Neden:** Modelin ilk yayımlanan hali. Sonraki sürümler buna göre karşılaştırılır.

**Etki:** İlk sürüm.
