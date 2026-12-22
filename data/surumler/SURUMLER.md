# Model sürümleri

<!-- Bu dosya data/surumler/surumler.json ve public/data/gecmis.json dosyalarından `npm run gecmis:kaydet` ile üretilir. Elle düzenlemeyin. -->

Modelin her sürümü: ne değişti, neden ve sonuca etkisi. Etki, aynı anket ortalamasıyla önceki sürümün ve yeni sürümün gösterilen sandalyeleri karşılaştırılarak hesaplanır (v2 ve sonrasında uzlaşı meclisi, v1 içinde temsilî simülasyon). Varsayım değişikliklerinin ayrıntısı: [DEGISIKLIKLER.md](../varsayimlar/DEGISIKLIKLER.md).

## v3: Tek ittifak senaryosu, beş ittifak (2026-12-22)

- İki senaryo yerine tek tahmin var. Beklediğimiz ittifaklar: AK Parti–MHP–BBP, YENİ–TİP, DEM–CHP, İYİ–Zafer–Anahtar ve Saadet–DEVA–YRP.
- CHP ve YRP artık Cumhur İttifakı'nda sayılmıyor. Saadet–DEVA–YRP ittifakı bugünkü oylarla barajın altında kaldığı için sandalye almıyor.
- Saadet ve DEVA'nın oyu "Diğer"e sığmazsa artık yalnız bu iki parti küçülüyor; anketlerde ölçülen partilerin oranı anket ortalamasıyla aynı kalıyor.

**Neden:** Son siyasi gelişmeler ittifakların böyle kurulacağını düşündürüyor. Hiçbiri resmen açıklanmadı; bu bir varsayım ve gelişmelere göre değişecek.

**Etki** (2026-12-22 anket ortalamasıyla):

- Cumhur İttifakı 304 → 286, YENİ–TİP İttifakı 184 (yeni), DEM–CHP İttifakı 82 (yeni), İYİ–Zafer–Anahtar İttifakı 47 → 48, Saadet–DEVA–YRP İttifakı 0 (yeni)

## v2.3: Şirket ağırlıkları birbirine yaklaştı (2026-12-22)

- Anket şirketlerinin 2023 isabetine göre aldığı ağırlıklar arasındaki fark yarı yarıya azaldı: GENAR 1,32 yerine 1,15, MetroPOLL 0,70 yerine 0,84, 2023 puanı olmayan şirketler 0,79 yerine 0,89 ağırlık alıyor.
- ORC'nin yanlış adla kaydedilmiş üç anketi ORC'ye bağlandı, ANK-AR'ın iki kez sayılan anketi teke indi, Gündemar'ın 28–30 Kasım anketi eklendi.

**Neden:** Şirket puanları neredeyse yalnız 2023 seçimine dayanıyor. O seçimde anketler genel olarak muhalefeti yüksek ölçtüğü için AK Parti'yi yüksek gösteren şirketler iyi puan aldı; bunun beceri mi şans mı olduğu tek seçimle ayırt edilemiyor. Son aylarda daha dar ağırlıklar bir sonraki anketleri de biraz daha iyi öngördü; fark küçük.

**Etki** (2026-12-22 anket ortalamasıyla):

- A (YENİ ve İYİ ayrı): Cumhur İttifakı 306 → 304, YENİ 178 → 180
- B (YENİ ve İYİ birlikte): Cumhur İttifakı 306 → 304, Millet İttifakı 208 → 210

## v2.2: Yükselen partilerin kazancı kendi coğrafyalarına yöneliyor (2026-12-06)

- Anketlerde oyu artan öbür partilerin (YENİ, CHP, YRP, BBP) kazancı da artık kısmen partinin güçlü olduğu bölgelere yöneliyor. En belirgin etki YENİ'de: kazancı batıda toplanıyor, iç ve doğu bölgelerde azalıyor.

**Neden:** Zafer için yapılan geri test öbür kazananlarda da aynı sonucu verdi. Model kazancı her yere eşit puan olarak dağıtıyordu; geçmiş seçimlerde büyüyen partilerin kazancı ise kısmen zaten güçlü oldukları yerlere gitti. 2018 → 2023 bölge testinde de bölge hatası ve yanlış sandalye sayısı azalıyor.

**Etki** (2026-12-06 anket ortalamasıyla):

- A (YENİ ve İYİ ayrı): YENİ 172 → 173, Emek ve Özgürlük İttifakı 71 → 70
- B (YENİ ve İYİ birlikte): Millet İttifakı 205 → 206, Emek ve Özgürlük İttifakı 71 → 70

## v2.1: Zafer'in kazancı kendi coğrafyasına yöneliyor (2026-12-06)

- Zafer'in anketlerdeki yükselişi artık daha çok partinin güçlü olduğu bölgelere dağılıyor; Kürt ve doğu illerinde Zafer'in oyu tabanının 3–4 katına çıkmıyor (Muş %1,9 yerine %1,3).

**Neden:** Model, yükselen bir partinin kazancını her bölgede kaybeden partilerin payıyla orantılı dağıtıyordu; AK Parti'nin güçlü olduğu illerde Zafer bu yüzden fazla görünüyordu. 1995–2024 arasındaki 13 yükselen parti örneğinde bu yöntem partinin zayıf olduğu yerlerde oyu ortalama 1,9 kat fazla tahmin ediyor; kazancın yaklaşık yarısını partinin kendi tabanına göre dağıtmak hatayı azaltıyor.

**Etki** (2026-12-06 anket ortalamasıyla):

- A (YENİ ve İYİ ayrı): blok sandalyeleri değişmedi
- B (YENİ ve İYİ birlikte): blok sandalyeleri değişmedi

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
