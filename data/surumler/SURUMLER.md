# Model sürümleri

<!-- Bu dosya data/surumler/surumler.json ve public/data/gecmis.json dosyalarından `npm run gecmis:kaydet` ile üretilir. Elle düzenlemeyin. -->

Modelin her sürümü: ne değişti, neden ve sonuca etkisi. Etki, aynı anket ortalamasıyla önceki sürümün ve yeni sürümün temsilî simülasyonları karşılaştırılarak hesaplanır. Varsayım değişikliklerinin ayrıntısı: [DEGISIKLIKLER.md](../varsayimlar/DEGISIKLIKLER.md).

## v1: İlk yayımlanan model (2026-12-06)

- Taban 2023 genel seçimi; ulusal oy, geçiş modeliyle 87 seçim bölgesine indirilir.
- Anket ortalaması şirketlerin 2023 isabetine göre ağırlıklı, ev etkisi düzeltilmiş.
- Belirsizlik 5.000 turluk Monte Carlo ile hesaplanır; aralıklar %90 ve "seçim bugün yapılsa" anlamında.
- İki ittifak senaryosu: A (YENİ ve İYİ ayrı, varsayılan) ve B (YENİ ve İYİ birlikte); CHP ikisinde de Cumhur İttifakı'nda.
- Sayfadaki bütün sandalye sayıları tek bir temsilî simülasyondan gelir.

**Neden:** Modelin ilk yayımlanan hali. Sonraki sürümler buna göre karşılaştırılır.

**Etki:** İlk sürüm.
