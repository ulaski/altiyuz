# Varsayım değişiklik günlüğü

Projeksiyonun varsayımlarında (partiler, ittifaklar, olaylar, baraj) yapılan her değişiklik buraya tarih ve gerekçesiyle yazılır. En yeni kayıt en üstte.

## 2026-12-28 — Anket kayıtları (model aynı, v3)
- Vikipedi'de olmayan parti oranının siyasetmarkt'tan alınması için iki kaynağın AK Parti değeri en çok 1 puan ayrışabilir (önce 0,25). İm Global'in Kasım anketinde fark 0,5 puandı; BBP (%1,2) ve Anahtar (%3,8) "Diğer"de kalıyordu. Ortalamalar değişmedi.

## 2026-12-25 — Anket kayıtları (model aynı, v3)
- **Vikipedi tablosu değişti:** 23 Aralık'ta Yeni Parti sütununun başlığı "YEP" yerine "YP" oldu ve anket güncellemesi durdu; artık ikisi de tanınıyor.
- **Yalnız ay bilgisi olan anketler** (GENAR): siyasetmarkt'ta aynı ay içinde yayın günü varsa o kullanılıyor. Önceden ay sonu varsayıldığı için "Aralık" anketi geleceğe tarihleniyordu.
- **Çift kayıtlar:** MetroPOLL'ün 14–19 Kasım anketi siyasetmarkt'ta 6 Aralık tarihiyle de duruyordu, dışlandı. Özdemir'in Kasım anketi Vikipedi'ye karşılaştırma döneminin tarihiyle (22–27 Ekim) yazılmış; şirketin künyesindeki saha 23–28 Kasım, o kayıt dışlandı.
- **BBP oranı korunuyor:** Vikipedi'de BBP sütunu yok; bir anket oraya girince siyasetmarkt'taki BBP oranı kayboluyor ve ortalama, BBP'yi ölçen az sayıda ankete kalıyordu. Oran artık siyasetmarkt'tan alınıp "Diğer"den düşülüyor.
- Gündemar'ın elle eklenen 28–30 Kasım anketi kaynaklara girdiği için `elle.json`'dan silindi.

## 2026-12-22 — Model v3 (tek senaryo, beş ittifak)
- **İki senaryo yerine tek senaryo** (proje sahibinin kararı, son siyasi gelişmelere göre): AK Parti–MHP–BBP (Cumhur), YENİ–TİP, DEM–CHP, İYİ–Zafer–Anahtar, Saadet–DEVA–YRP. Arayüzden A/B seçici kalktı; sayfanın başında beklenen ittifaklar ve bunun bir varsayım olduğu yazıyor. Kullanıcı simülasyonda ittifakları değiştirebilir.
- **Dayanak (22 Aralık 2026):** Saadet, DEVA ve YRP görüşüyor, Ali Babacan aynı ittifakta buluşma ihtimalini yüksek gördüğünü söyledi ([Millî Nizam](https://www.millinizam.com/politika/babacan-deva-saadet-yeniden-refah-ittifak/50095/)). DEM–CHP yalnız kulis iddiası ([12punto](https://12punto.com.tr/siyaset/chp-dem-parti-ittifaki-iddiasi-kilicdaroglundan-baskasi-yapamaz-172351)), CHP yönetiminden gerçekçi bulmayan var ([Elips Haber](https://www.elipshaber.com/kilicdaroglunun-kurmayindan-cumhur-ve-dem-parti-ittifaki-aciklamasi)). YENİ–TİP için haber bulunamadı. Hiçbiri resmen açıklanmadı; metinler bunu söylüyor.
- **Saadet–DEVA–YRP barajın altında.** Toplamı %4,7; model 0 sandalye veriyor (olası aralık 0–14). Barajı geçmesi için yaklaşık 2,5 puan gerekiyor. YRP Cumhur'da kalsaydı yaklaşık 5 sandalye alırdı.
- **Ek partilerin oyu.** Saadet (%1,2) ve DEVA'nın (%1,1) toplamı Diğer'i (%1,8) aşıyordu; önceden bütün partiler biraz küçülüyor, sayfadaki oranlar anket ortalamasından 0,1–0,2 puan sapıyordu. Artık yalnız ek partiler Diğer'e sığacak kadar küçülüyor (ikisi de %0,9).
- **Etki** (22 Aralık ortalaması): Cumhur 304 → 286 (CHP ve YRP çıktı), YENİ–TİP 184, DEM–CHP 82, İYİ–Zafer–Anahtar 47 → 48. Parti sandalyeleri az değişti; YRP sandalyesiz kaldı.
- **Linkler:** `senaryo=b` içeren eski linkler bugünkü senaryoyu açar; eski simülasyon linklerindeki ittifaklar aynı kalır ve kendi adlarıyla görünür.

## 2026-12-22 — Model v2.3 (şirket ağırlıkları daraldı, anket kayıtları düzeltildi)
- **Çarpan artık puanın karekökü.** GENAR 1,32 → 1,15, ASAL 1,27 → 1,13, MetroPOLL 0,70 → 0,84, puansız şirket 0,79 → 0,89; siyasetmarkt'ın kendi anketi 0,5'te kalıyor. Puanlar neredeyse yalnız 2023'e dayanıyor: sektör o seçimde muhalefeti yüksek ölçtüğü için AK Parti'yi yüksek gösteren şirketler iyi puan aldı, bunun beceri mi şans mı olduğu ayırt edilemiyor.
- **Kanıt:** kırılma sonrası 55 anketi 1–4 gün önceden öngörme sınamasında altı partinin ortalama RMSE'si puanla 1,852, karekökle 1,834, eşit ağırlıkla 1,819. Fark küçük ve sınama seçim isabetini değil, anketlerin birbirini öngörmesini ölçüyor; bu yüzden puan tümden kaldırılmadı.
- **Son anketlere duyarlılık değişmedi.** Günlük oynama katsayısı 0,05–0,30 arasında denendi; bugünkü 0,20 en düşük hatayı veriyor.
- **Kayıt düzeltmeleri:** siyasetmarkt'ta "OCR" diye geçen üç anket ORC'ye bağlandı (bağlantıları ORC'nin hesabına gidiyor); ANK-AR'ın 2003 kişilik anketi 30 Eylül ve 8 Ekim tarihleriyle iki kez sayılıyordu, teke indi. Gündemar'ın 22 Aralık'ta yayımlanan 28–30 Kasım anketi elle eklendi.
- **"Diğer"i %8'i aşan anketler** artık PR açıklamasında uyarılıyor. Yön'ün 12 Aralık anketinde yayımlanan partiler 87,4 ediyor, kalan 12,6 puanın ne olduğu kaynaklarda yazmıyor; değer değiştirilmedi.

## 2026-12-14 — Arama motorları için sayfalar (sonuca etkisi yok)
- Arayüz ve yayın değişikliği; varsayım ve sonuç değişmedi. Sekme başlığı "Seçim anketleri ve milletvekili dağılımı tahmini · Altıyüz" oldu. Derleme artık `/anketler`, `/bolgeler` ve 87 bölge sayfasını (`/bolge/istanbul-3` gibi; tahmin, oy payı aralığı, 2023 sonucu) düz HTML olarak üretiyor, `sitemap.xml` ve JSON-LD yazıyor. Sayılar sayfadaki meclisle aynı hesaptan.

## 2026-12-07 — Bölge sandalyeleri oy sırasına uyuyor (ülke sayıları değişmedi)
- **Sorun:** bölge tablosunda bazı bölgelerde oyu yüksek parti daha az sandalye alıyordu: İstanbul III'te MHP (%4,2) 1, Zafer (%3,9) 2; Ankara I'de Zafer (%4,0) 0, Anahtar (%3,7) 1. 6 Aralık ortalamasıyla A'da 16, B'de 14 böyle çift vardı. Sebep: bölge oyları (bütün turların ortancası), bölge sandalyeleri (ortalama) ve ülke sayıları farklı istatistiklerden geliyor; bölge tablosu yalnız ortalamaya yakınlığa bakıyor, oy sırasını hiç gözetmiyordu.
- **Yeni kurallar** (YONTEM §7.4): aynı bölgede oyu yüksek parti daha az sandalye almaz; her sayı o bölgede simülasyonların makul aralığında (iki uçtan en az %25, olmazsa %15/%10/%5 olasılıkla görülen); bu koşullar içinde ortalamaya en yakın tablo. Ters çift A'da ve B'de 0; her hücre ortalamasından en çok 0,85 sandalye uzakta.
- **Seçilmeyen yol:** ortanca oylara bölge bölge D'Hondt. Küçük partilerin yalnız bazı turlarda kazandığı sandalyeleri siliyor (A'da Cumhur 307 → 319, Zafer 9 → 3), meclis simülasyonları özetlemekten çıkıyor.
- **Etki:** parti ve ittifak sayıları aynı. A'da 21, B'de 23 bölgede sandalye yer değiştirdi. Örnekler (A): İstanbul III Zafer 2 → 1, DEM 4 → 5; Ankara I Zafer 0 → 1, Anahtar 1 → 0; Giresun İYİ 1 → 0, AK Parti 2 → 3; Muğla Anahtar 1 → 0, İYİ 1 → 2. B'de Sivas MHP 0 → 1, AK Parti 3 → 2 (BBP 1 kalıyor).

## 2026-12-06 — Telefon deneyimi (sonuca etkisi yok)
- Arayüz değişikliği; varsayım ve sonuç değişmedi. Telefonda simülasyon kontrolleri haritanın üstüne taşındı, alttaki yapışkan şerit Paylaş ve "100'e tamamla" düğmelerini taşıyor. Sayfayı kaydırırken sürgüye değmek oy oranını artık değiştirmiyor; harita tek parmakla sayfayı kaydırıyor. Anket eğiliminin altına parti düğmeleri, büyük metin ve yatay ekran için düzenlemeler eklendi.

## 2026-12-06 — Sonuç şeridi sadeleşti (sonuca etkisi yok)
- Projeksiyondaki damga satırı ("Seçim bugün yapılsa · … anket ortalaması · senaryo · model") ve blok yanındaki "başa baş" etiketi kaldırıldı. Varsayım değişmedi: aralıkların "seçim bugün yapılsa" anlamı (varsayım `bugun`) Varsayımlarımız bölümünde, anket tarihi ve model sürümü altbilgide yazıyor. Çoğunluk bölümünün özet cümlesi aralık 301'in iki yanındaysa "başa baş" demeye devam ediyor.

## 2026-12-06 — Model v2.2 (öbür kazananlara θ = 0,5)
- **YENİ, CHP, YRP ve BBP'ye akış modelinde θ = 0,5** (DEM ve TİP zaten 0,5, Zafer 1). Bugün kaybeden ya da sabit partilerde (AK Parti, MHP, İYİ, Anahtar) θ etkisiz.
- **Kanıt:** 2018 → 2023, 87 bölge (`docs/arastirma/scripts-kazanc/theta_87bolge.py`): bütün kazananlara 0,5 ortalama bölge hatasını 1,504 → 1,478 puan, yanlış sandalyeyi 37 → 35 indiriyor (θ = 1: 1,507 / 34). Bu testte büyüyen tek büyük parti CHP; CHP hatası 2,10 → 1,96, YSP 1,83 → 1,44, AK Parti 2,79 → 3,05. Geri test örneklerinde büyük kazananlarda θ = 0,5 beşin dördünde daha iyi (CHP 2023 → 2024 yerel 6,78 → 5,99; tek kötüleşen AKP 2002 → 07 3,53 → 3,73). Küçük kazananlarda (YRP, BBP) iyileşme küçük. Kanıt zayıf ama aynı yönde.
- **Etki:** YENİ'nin kazancı batıda toplanıyor (İzmir II %37,4 → %38,5, Ankara I %36,9 → %38,0; Konya %14,2 → %12,8, Şanlıurfa %8,2 → %6,4); BBP Sivas %10,7 → %11,5. Merkez: YENİ A'da 179 → 175, AK Parti 247 → 251. Sayfadaki meclis: A'da YENİ 172 → 171, AK Parti 243 → 244 (Cumhur 307 → 308); B'de Cumhur 306 → 307, Emek ve Özgürlük 71 → 70 (CHP +1, DEM −1). Ölçüm: `scripts-kazanc/theta_bugun.mjs`.

## 2026-12-06 — Model v2.1 (Zafer'in kazancı kendi coğrafyasına)
- **Zafer'e akış modelinde θ = 1.** Geçiş modeli kazanan partinin kazancını her bölgede kaybedenlerin payıyla orantılı dağıtır; Zafer'in +1,75 puanının %19'u her yerde AK Parti, MHP ve İYİ kaybından geliyordu. AK Parti'nin güçlü olduğu illerde Zafer tabanının 3–4 katına çıkıyordu (Muş %0,52 → %1,89, Adıyaman %0,61 → %2,41; ülke geneli 1,8 kat).
- **Kanıt:** 1995–2024 arasında 13 yükselen parti örneğinde (il ve bölge düzeyi) saf geçiş modeli partinin zayıf olduğu yerlerde oyu ortalama 1,87 kat fazla, tam oranlı büyüme ise eksik tahmin ediyor. Zafer'in büyüklüğünde θ = 1 (κ = 0,02) kazancın yaklaşık yarısını tabanla orantılı dağıtır; hata geçiş modelinin 0,86–0,88'i, 13 örneğin 11–12'sinde daha iyi. Büyük partilerde zarar verdiği için YENİ ve CHP'ye uygulanmadı. Rapor: `docs/arastirma/kazanc-dagilimi-raporu.md`.
- **Etki:** Kürt ve doğu illerinde Zafer: Muş %1,89 → %1,34, Adıyaman %2,41 → %1,71, Diyarbakır %1,27 → %1,00; Ankara I %4,50 → %4,73. Merkez hesapta Zafer A'da 6 → 8, B'de 5 → 8. Sayfadaki meclis: A'da Zafer 9 → 10, İYİ 34 → 33; B'de değişmez; ittifak toplamları aynı.
- **Zafer'in aday göstermediği illerdeki taban** (2024 yerel payının yaklaşık iki katı) ayrıca sınandı: yerel ağırlık 0,5 ile 0,75 arasındaki fark gürültü düzeyinde, değiştirilmedi.

## 2026-12-06 — Model v2 (model incelemesi düzeltmeleri)
Etkiler 6 Aralık 2026 anket ortalamasıyla, her madde bir öncekinin üstüne ayrı ölçüldü (o: bütün turların ortancası, m: merkez hesap; A senaryosu, B ayrıca belirtildi).
- **CHP–YENİ toplamı ve oranı ayrı belirsizlik.** Monte Carlo'da iki parti artık bağımsız şoklanmıyor: toplamları tek parti gibi, aralarındaki oran ayrıca logit σ = 0,45 ile şoklanıyor. Gerekçe: 15 Ekim'den beri 19 ankette CHP / (CHP + YENİ) 0,06–0,34 (logit SD 0,61); v1 bunu dolaylı olarak ≈ 0,28 veriyordu. Etki: CHP aralığı 7–33 → 3–48, YENİ 140–208 → 128–211; ortancalar Cumhur +2, YENİ −2.
- **Uzlaşı meclisi (temsilî turun yerine).** Sayfadaki meclis artık 5.000 turdan seçilmiş tek bir tur değil (YONTEM §7.4). Parti ve ittifak sayıları bütün turların ortancasından gelir; parti ortancalarının toplamı 600 etmediği için (küçük partilerin dağılımı sağa çarpık; A'da 589, B'de 587) bütün bloklar aynı yüzdeliğe kaydırılarak 600'e tamamlanır, ittifak içinde de aynı yol izlenir. Bölge sandalyeleri, satırları bölge kontenjanına, sütunları parti sayısına eşit ve bütün turlardaki bölge ortalamasına en yakın tamsayı tablodan gelir. Gerekçe: 5.000 tur içinde bütün parti ve ittifak ortancalarına aynı anda uyan tur yok; temsilî tur ortancalardan 10 sandalyeye kadar sapıyor ve 12 farklı tohumda Cumhur 18–19 sandalye oynuyordu. Uzlaşı mecliste tohumlar arası fark 0–2, her sayı ortancasının birkaç sandalye yakınında. Benzer uygulama: Europe Elects (ortancalar, toplamı meclis büyüklüğüne eşitleme). Sınır: gösterilen bölge oyları (bütün turların ortanca payı) D'Hondt'a sokulduğunda 87 bölgenin yaklaşık 20'sinde son sandalye farklı partiye düşüyor; D'Hondt tablosu bunu "son sandalye başa baş" diye yazıyor. Bölge ayrıntısındaki "Tahmin" sütunu "Olası aralık" oldu, Oy sütunu ortanca payı gösteriyor.
- **Kıl payı listesi bütün simülasyonlardan.** Tek turun "66 oy" gibi tesadüfü yerine bölgede partilerin ortalama sandalyesi; tam sayıdan uzak ortalama, sandalyenin simülasyonlar arasında gidip geldiğini gösterir. Sandalye etkisi yok.
- **TİP gizli oyu için YSP tabanı.** TİP'in payı alındıktan sonra YSP, DEM'in 2024 meclis payının altına inmez (`kaynakTabani`); kalan kısım CHP'den. Kocaeli YSP %2,0 → %2,7, İzmir I %5,1 → %5,6. Sandalye etkisi yok.
- **Güdül Ankara III'te.** YSK 2026/109 (RG 03.03.2026, 33185) ile Güdül 2. bölgeden 3. bölgeye geçti (birincil kaynaktan doğrulandı; büyükşehirlerdeki tek ilçe değişikliği). 2023 oyu ve katılımı gelecek seçim hesabında taşınıyor, harita yeni sınırla çiziliyor. Ölçülebilir sandalye etkisi yok.
- **İYİ'nin liste vermediği 9 il.** YSK 2023/643'e göre İYİ Adıyaman, Bartın, Batman, Çorum, Düzce, Erzincan, Hakkâri, Rize ve Van'da liste vermedi; İYİ seçmeni CHP listesine oy verdi (beşinde İYİ il başkanı CHP listesinde). CHP oyunun 2018 İYİ / (CHP + İYİ) oranı kadarı İYİ'ye geri veriliyor (Çorum 2023 tabanı: İYİ %0 → %9,2, CHP %31,0 → %21,8). Etki: İYİ m −1 / o −2 (ulusal oyu sabitken tabanı bu illere yayılıyor), YENİ m +2.
- **CHP coğrafyası η −0,4 → −1, Monte Carlo'da σ 0,25 → 0,5.** Kalan CHP oyu daha düz: batıda %6 civarı, Kürt illerinde %2–3. Etki: AK Parti m −3, YENİ m −2 / o −1, DEM m +2.
- **CHP demografi gücü 0,5 → 0,25.** Yaş kırılımı partinin kurulduğu hafta alınmış tek tablo; genç Kürt nüfusunu CHP'ye yazıyordu. Etki: ortancalarda ≤ 1.
- **Anahtar'ın düz bileşeni × (1 − bölgenin 2023 YSP payı).** Hakkâri %2,4 → %1,2, Diyarbakır %2,3 → %1,1. Etki: ≤ 1. Zafer'e uygulanmadı: Zafer 2023 partisi, düz bileşeni yok; Kürt illerindeki payı (Hakkâri %1,5) geçiş modelinden geliyor, ayrıca ele alınmalı.
- **Çoğunluk bölümünde "CHP hariç N".** CHP'nin Cumhur'da olması bir varsayım; satırda Cumhur'un CHP'siz sandalyesi de yazıyor.
- **Toplam (v1 → v2, aynı anket ortalaması):** A: Cumhur ortanca 302 → 306 (aralık 254–351 → 252–360), YENİ 173 → 171; sayfada gösterilen (v1 temsilî tur → v2 uzlaşı meclisi) Cumhur 304 → 307, YENİ 175 → 172, Emek 70 → 71, İYİ–Zafer–Anahtar 51 → 50. B: Cumhur ortanca 301 → 305, Millet 208 → 205; gösterilen Cumhur 301 → 306, Millet 211 → 205.

## 2026-12-06 — Varsayımlar yazıya döküldü
- **Yeni liste `varsayimlarimiz`:** modelin dayandığı 11 varsayım dört grupta (ittifaklar, oyların bölgelere dağılımı, belirsizlik, kurallar ve veri); her birinde ne varsaydığımız, neden ve değişirse sonucun nasıl etkileneceği. Hesap değişmedi; yalnızca yazılı hale geldi.
- Uygulamada "Varsayımlarımız" bölümünde gösterilir; `npm run docs:varsayimlar` aynı listeden `VARSAYIMLAR.md` belgesini üretir.
- **Aralıkların anlamı:** "seçim bugün yapılsa". Seçime kalan süre için aralık genişletilmez (varsayım `bugun`); ekranda damga satırıyla söylenir.
- Etki rakamları 5 Aralık 2026 anket ortalamasıyla merkez hesaptan, sandalye farkı olarak verildi (ör. CHP ittifaksız → Cumhur ≈ −9; CHP'nin oyu YENİ'den +1 puan → Cumhur ≈ +10).

## 2026-12-06 — İttifak senaryoları
- **Tek ittifak yapısı yerine iki senaryo** (`senaryolar`; projeksiyonda seçiciyle değişir, A varsayılan). Eski yapı (Cumhur: AKP, MHP, YRP, BBP; Millet: YENİ, İYİ; Emek; Ata: Zafer tek başına) kaldırıldı.
- **Ortak varsayım:** CHP (mutlak butlan sonrası yönetim; anketlerde %5,9), Zafer (%3,9) ve Anahtar Parti (%3,6) tek başına baraj riskine girmez, ittifakla meclise girer. CHP iki senaryoda da Cumhur İttifakı'nda.
- **A (YENİ ve İYİ ayrı):** YENİ tek başına; İYİ, Zafer ve Anahtar ittifak kurar. DEVA ve Saadet Diğer içinde kalır (ayrı modellenmez).
- **B (YENİ ve İYİ birlikte):** Millet İttifakı (YENİ, İYİ); Zafer, Anahtar, DEVA ve Saadet ayrı ittifak (toplam ≈ %9,8, baraj üstü). DEVA (%1,1) ve Saadet (%1,2) projeksiyona katılır, oyları Diğer'den alınır (Diğer 3,2 → 0,9). Anketlerde yalnız siyasetmarkt ölçtüğü için belirsizlikleri `sd` 0,5 puan.
- **İttifak oy etkisi yok:** ittifak yalnızca barajı etkiler; ittifaka giren partinin oyu değişmez ("oyum boşa gider" kaygısının kalkması ya da ortağı sevmeyen seçmenin kaçması varsayılmaz; kanıtı zayıf).
- **Sonuç (5 Aralık verisi, 5.000 tur):** iki senaryoda parti sandalyeleri neredeyse aynı (Cumhur ortancası A 307, B 306; olası aralık ≈ 256–357), çünkü ilgili bütün partiler iki senaryoda da barajı geçiyor ve sandalyeler partinin kendi oyuyla dağıtılıyor. Eski yapıya göre CHP 0 → ≈ 17, Zafer 0 → ≈ 5–8, Anahtar 0 → ≈ 3–6 sandalye; AK Parti ve YENİ'den gidiyor. DEVA ve Saadet çoğu turda sandalye kazanamıyor (0–5).

## 2026-12-05 — 2024 yerel meclis oyu: DEM tabanı ve ek parti profilleri
- **Geri test.** 2024 meclis oyunun tabanın genelinde kullanılıp kullanılmayacağı 2019 ve 2014 meclis oyuyla sınandı (`docs/arastirma/yerel-geri-test-raporu.md`; veri `data/raw/yerel2019/`, `data/raw/yerel2014/`, YSK Sonuç Bilgi Sistemi; 2019 Türkiye toplamları Resmî Gazete'deki kesin sonuçla birebir).
  - 2018 genel + 2019 meclis → 2023, 87 bölge: bütün partilere ortak bir eğim ortalama bölge hatasını 1,50'den en iyi 1,49 puana indiriyor (gürültü düzeyi). CHP ve İYİ'de her varyant hatayı büyütüyor; AKP'nin küçük kazancı 2014 testinde zarara dönüyor; MHP'nin kazancı büyükşehirlerde liste vermemesinden doğan ölçüm yapaylığı.
  - İstisna 1, HDP → YSP: oran karışımı YSP bölge hatasını 1,83'ten 0,85 puana indiriyor; 2011 + 2014 → 2015 Haziran testinde de aynı yönde.
  - İstisna 2, önceki genel seçimde listesi olmayan parti: BBP'nin 2019 meclis coğrafyası 2023 hatasını 0,57'den 0,43 puana indiriyor.
  - Önceki araştırmanın "yerel seçim hatayı büyütüyor" sonucu belediye başkanlığı oyuyla yapılmıştı; meclis oyuyla da genel olarak doğrulandı.
- **DEM tabanı 2024 meclis coğrafyasına eğiliyor.** Her bölgede DEM'in 2024'te listesi olan ilçelerde 2024 meclis payı / 2023 YSP payı oranı r hesaplanır (bu ilçeler bölge oyunun yarısından azıysa eğim yok: 58 bölgede var, İstanbul'da yok). q' = 0,7·q + 0,3·ρ·q·r; Monte Carlo'da λ ~ U(0; 0,5). Testteki en iyi değer 0,5; kazancın nedeni (2018 emanet oyunun dönmesi mi, stratejik aday çıkarmama mı) ayrılamadığı için 0,3.
  - Oran en düşük Niğde 0,27, Karaman 0,32, Ankara I 0,35; en yüksek Van 1,02, Iğdır 1,01, Diyarbakır 1,01.
  - Bugünkü senaryoda etkisi küçük: merkez DEM 68 → 67 sandalye (AK Parti 260 → 261); Adıyaman'daki DEM sandalyesi gidiyor. Ulusal DEM oyu değişmiyor.
- **Saadet, DEVA, Gelecek (yalnız simülasyonda "Parti ekle") profilleri.** SP ve DEVA: yarısı düz, yarısı kendi 2024 meclis coğrafyası (önce AKP/YRP ve AKP/CHP donörleri). Gelecek yalnız 51 bölgede listeli olduğu için: düz 0,4, AKP 0,25, YRP 0,1, 2024 meclis 0,25.
- AKP, CHP, MHP, İYİ, YRP: 2024 meclis eğimi yok.

## 2026-12-05 — Anket ortalaması düzeltmesi, ulusal belirsizlik, bölge tahmin aralığı
- **Anket ağırlığı tasarımdaki gibi.**
  - Kalman süzgecinde şirket puanı ve aynı şirket cezası (√k) yalnızca örnekleme varyansını ölçekliyordu. Örneklem dışı varyans (σ²_ns) ölçeksiz ekleniyordu; büyük partilerde bu, puanın etkisini sulandırıyordu.
  - Artık R = (örnekleme varyansı + σ²_ns) × √k / puan; şirket sapması (ev etkisi) tahmininde de aynı R kullanılıyor (`docs/arastirma/anket-raporu.md` §4.3).
  - Ayrıca son eğilim artık yayımlanan son ev etkileriyle hesaplanıyor; önceden bir yineleme geriden geliyordu.
  - Etki: YENİ 23,6 → 23,5, İYİ 7,8 → 7,7, Anahtar 3,5 → 3,6, BBP 1,7 → 1,6, Diğer 3,0 → 3,2; ötekiler aynı.
- **Monte Carlo'da anket ortalamasının belirsizliği.**
  - Ulusal parti şoku yalnızca tarihsel anket hatasıydı (σ = 0,05 / √(T(1−T)), log-odds). Artık ortalamanın kendi SD'si (`ozet.json` `sd`) karesel olarak ekleniyor.
  - Etki: Cumhur %90 aralığı 250–353 → 247–354, P(≥ 301) %51,8 → %51,4.
- **Bölge ayrıntısında tahmin aralığı.**
  - Temsilî simülasyonun oyunun yanında, bütün simülasyonlardaki bölge oyunun ortancası ve %80 aralığı gösteriliyor. Örnek, Ankara I'de TİP: "%3,8 · tahmin %2,9 (%1,3–6,5)".
  - Birincilik ihtimali gösterilmiyor (harita renginde kullanılmaya devam ediyor). Parti listesi oya göre sıralı.

## 2026-12-05 — 2024 yerel seçimi: gizli TİP ve Zafer oyu
- **Veri:** 31 Mart 2024 yerel seçimi, 973 ilçe, dört seçim türü, YSK Sonuç Bilgi Sistemi (`data/raw/yerel2024/`, rapor `docs/arastirma/yerel2024-veri-raporu.md`). Parti gücü ölçüsü olarak meclis oyu kullanılıyor: büyükşehirde belediye meclisi, öteki illerde il genel meclisi. Başkanlık oyu aday etkisi taşıyor; örneğin Çankaya'da TİP'in başkan adayı %6,1, meclis listesi %3,3 aldı.
- **Neden:** TİP 2023'te Ankara I'de aday göstermediği için bu bölgedeki tabanı dolaylı tahmin ediliyordu (%2,6). 2024'te ise Ankara I, TİP'in Ankara'daki açık ara en güçlü yeriydi: meclis oyu %1,74; Ankara III'te %0,35, Ankara II'de %0,17. Oysa 2023'te Ankara III'te %2,46 almıştı.
- **Kural:**
  - Gizli oy, eski tahmin ile "2024 meclis payı × ρ24" ortalaması. ρ24, partinin iki seçimde de girdiği bölgelerde 2023 oyunun 2024 meclis oyuna oranı: TİP ≈ 3,8, Zafer ≈ 0,93.
  - TİP'in gizli oyu önce YSP'den alınıyor (en fazla %65'i), sığmayan kısım CHP'den (en fazla %10'u).
- **Doğrulama** (birini-dışarıda-bırak; partinin 2023'te girdiği bölgeler):
  - TİP: oy ağırlıklı hata 0,74 → 0,67 puan, tahminle gerçek arasındaki korelasyon 0,64 → 0,87.
  - Zafer: hata 0,54 → 0,44 puan.
  - Betik: `docs/arastirma/scripts-model/yerel2024_cv.py`.
- **2023 tabanında TİP:**

  | Bölge | Önce | Şimdi |
  |---|---:|---:|
  | Ankara I | %2,6 | %4,9 |
  | İzmir I | %3,3 | %4,0 |
  | Kocaeli | %1,6 | %4,5 |
  | Tunceli | %1,7 | %4,2 |
  | Türkiye | %2,11 | %2,26 |

- **Ortadaki tahminde Ankara I:** TİP %2,0 → %3,5 (yaklaşık 53 bin oy), DEM %1,9 → %2,1.
- **Not:** Önceki araştırmanın "yerel seçim tahmini kötüleştirir" bulgusu, belediye başkanlığı oylarından oluşan bir il dosyasına dayanıyordu; dosya yanlışlıkla meclis oyu sanılmıştı. Bu sonuç 2019 meclis oyuyla yeniden sınanmalı. O zamana kadar 2024 yereli tabanın genelinde kullanılmıyor.

## 2026-12-05 — Bölge profili ve demografik eğilimler
- **Bölge profili.** 87 bölge için yaş, eğitim, öğrenci, emekli, göç, SEGE, yoğunluk ve istihdam verisi derlendi (TÜİK ADNKS ve Ulusal Eğitim İstatistikleri/MEDAS, SGK, YÖK, SEGE-2022; `data/raw/profil/`, rapor `docs/arastirma/bolge-profili-veri-raporu.md`). Bölge ayrıntısında "Bölge profili" olarak görünüyor; Türkiye ortalaması ve en çok benzeyen üç bölgeyle.
- **CHP'de kalan oyun coğrafyası.** Önceden kalan CHP, 2023 CHP oyunun her bölgede aynı oranıydı (CHP'nin güçlü olduğu yerde kalan CHP de güçlü). Artık iki eğilim var:
  - Eğim η = −0,4: ayrılan partilerin ana partiden daha düz dağıldığı geçmişten (İYİ −0,45, Memleket ≈ −0,3, Zafer ≈ −1; `docs/arastirma/demografik-model-raporu.md`). Kalan CHP oyu CHP'nin güçlü olduğu yerlerde orantıdan az.
  - Yaş ve eğitim çarpanı: Özdemir kırılımında CHP / (CHP + YENİ) 18–24'te 0,37, 25–34'te 0,53, 55+'da 0,13; eğitimde ilkokul 0,12, ortaokul–lise ~0,25, üniversite 0,13. Bölgenin yaş ve eğitim yapısıyla ağırlıklanıyor, tek şirket olduğu için yarım güçle.
  - Ulusal CHP ve YENİ payı değişmiyor; yalnızca bölgeler arasındaki dağılım. Monte Carlo'da η ~ N(−0,4; 0,25), çarpan gücü ~ U(0; 1).
  - Ortadaki tahmin, CHP payı: İzmir I %9,7 → %8,5; Ankara I %9,7 → %8,4; Denizli %7,7 → %7,4; Diyarbakır %2,1 → %2,8.
- **Anahtar Parti:** yaş eğilimi (Özdemir, Temmuz 2026: 25–34'te %5,5, 55+'da %2,2), yarım güçle.
- **Aday gösterilmeyen bölgelerde gizli oy.** Bölge profili modeli eklendi (partinin aday gösterdiği bölgelerde logit pay ~ 11 profil değişkeni, ridge). Birini-dışarıda-bırak doğrulaması (`docs/arastirma/scripts-model/gizli_oy_cv.py`):
  - Zafer: hata 0,80 → 0,39 puan; artık yalnızca profil modeli.
  - TİP: en iyisi NUTS-1 oranıyla ortalaması (oy ağırlıklı hata 0,83 → 0,74). Tavan YSP oyunun %50'sinden %65'ine çıktı: TİP'in girdiği batı bölgelerinde TİP / (TİP + YSP) 0,43–0,63, Ankara III'te 0,50. Ankara I'de TİP tabanı %2,0 → %2,6 (YSP %2,0 → %1,4), Aydın %3,6 → %2,3.
  - Ortadaki tahminde Ankara I: TİP %1,5 → %2,0, DEM %2,6 → %1,9.
- **Etki:** ulusal sandalyelerde ±1 (merkez: AK Parti +1, YENİ −1, DEM +1, İYİ −1).
- **Bilinen sınır:** bölge düzeyindeki rastgele sapma (Monte Carlo, %5–20 sınıfında σ 0,35 log-odds; 2018→2023 artıklarından) değişmedi. Meclis grafiğindeki simülasyon tek bir tur olduğu için bazı bölgelerde kalan CHP hâlâ %12–15 görünebilir; 400 turda Denizli'de medyan %7,0, %97,5'lik %13,6.

## 2026-12-05 — Seçmen, katılım ve yeni sandalye dağılımı
- **Veri kaynağı.** 2023 bölge oyları artık doğrudan YSK 2023/1255 kesin sonuç kararından (her bölge için kayıtlı seçmen, oy kullanan, geçerli oy ve 25 partinin oyu). Küçük partiler için önceki ilçe verisinden tahmin (IPF) kalktı.
- **Yurt dışı oyları düzeltildi.** 298 sayılı Kanun md. 94/B'ye göre her bölgenin geçerli oyu aynı oranda artırılır, ek oy partilere yurt dışı paylarıyla bölünür. Önceki kural (partinin yurt içi bölge oyuyla orantılı) yanlıştı; 2023 sandalyeleri iki kuralla da tuttuğu için fark edilmemişti. Bölge oyları parti başına birkaç bin oy düzeldi (YSP'de en çok 18 bin); CHP–İYİ ortak liste illerinde CHP'ye düşen hayali ~1.500 oy kalktı.
- **Sandalyeler YSK 2026/109 dağılımıyla** (ADNKS 31.12.2025): İstanbul 98→96 (2. bölge 27→25); Ankara III, Antalya, Bursa I, Eskişehir, Muğla, Şanlıurfa, Tunceli +1; Erzurum, Hatay, Kütahya, Yozgat, Karabük −1. 2023 oylarıyla etkisi: AKP −2, MHP −1, CHP +1, İYİ +2. Seçim 2028'de olursa YSK dağılımı bir kez daha güncelleyebilir.
- **Oy = kayıtlı seçmen × katılım × geçerli oy oranı.** Seçmen 7 Mayıs 2028 için tahmin: yurt içi 65,1 milyon (2015–2024 kütük trendi, geriye dönük hata < %0,5), yurt dışı 3,81 milyon. İl ve bölge payları 2023 genel seçim dağılımından sönümlü trendle (sınanmadı, il başına ±%3 belirsizlik).
- **Katılım:** varsayılan her bölgenin 2023 katılımı (ulusal ≈ %88,8). Simülasyonda ulusal sürgü; bölgeler ortak bir log-odds kaymasıyla taşınır, aralarındaki fark korunur (2018–2023 bölge katılımı korelasyonu 0,90). Monte Carlo'da ulusal (σ 0,10) ve bölge (σ 0,18, log-odds; ≈ ±1 ve ±1,8 puan) katılım şoku. Yurt dışı katılımı 2023 düzeyinde (%53,8) sabit.
- Ayrıntı: `docs/arastirma/secmen-verisi-raporu.md`.

## 2026-12-05 — Aday gösterilmeyen bölgeler ve daha çevik anket ortalaması
- **Aday gösterilmeyen bölgeler (`girmedigiBolgeler`).**
  - TİP 2023'te 33 bölgede ittifak ortağı YSP lehine aday göstermedi; bunlardan bazıları Ankara I, İzmir I, Aydın, Kocaeli ve doğu illeri. Model bu bölgelerde TİP tabanını sıfır sayıyordu, o yüzden TİP'in oyu ne kadar artırılırsa artırılsın orada büyümüyordu.
  - Artık gizli TİP oyu şöyle tahmin ediliyor: bölgedeki CHP oyu × aynı NUTS-1 bölgesinde TİP'in girdiği yerlerdeki TİP/CHP oranı. Tahmin edilen oy YSP'nin oyundan alınıyor, en fazla yarısı.
  - Örnek değerler (2023 tabanı): Ankara I %0 → %2,1, İzmir I %0 → %4,2, Aydın %0 → %3,6, Diyarbakır %0 → %0,8. Ülke geneli TİP tabanı %1,7 → %2,2.
  - Aynı kural Zafer'in aday göstermediği 12 doğu ilinde de uygulanıyor; gizli oy MHP + İYİ'den alınıyor.
  - Etki: TİP %6 senaryosunda Ankara I'den milletvekili çıkıyor (önce çıkmıyordu). Varsayılan projeksiyonda TİP'in sandalyesi azalıyor, çünkü oyu artık daha fazla bölgeye yayılıyor.
  - 2023'ü birebir yeniden üretme testleri bu düzeltme kapalıyken çalışıyor.
- **Anket ortalaması eğilim parametresi.**
  - Kalman süzgecinin günlük oynama payı 0,10 × √(oy/25) idi, 0,20 × √(oy/25) oldu. Katsayı, kırılma sonrası anketlerde her bir sonraki anketi en iyi öngören değer olarak seçildi (öngörü olabilirliği; 0,5–6 aralığı denendi, en iyisi 2 kat).
  - Eski değer CHP'nin düşüşünü 1–1,5 ay geriden izliyordu: aylık ortancalar Temmuz %8,7 → Ekim %5,3 iken ortalama %6,4'te kalıyordu.
  - Yeni ortalama: AK Parti 29,9 → 29,2; CHP 6,4 → 5,9; İYİ 7,6 → 7,8; Diğer 2,2 → 3,0; öteki partilerde ±0,1.

## 2026-12-05 — Simülasyona eklenebilir partiler
- `ekPartiler` listesi eklendi. Bu partiler anketlerde ayrı ölçülmüyor (son dört ayda Saadet 19, DEVA 3 ankette; diğerleri hiç). Projeksiyonda "Diğer" içinde kalıyorlar. Simülasyonda "Parti ekle" ile etkinleşiyorlar ve başlangıç oyları Diğer'den alınıyor.
- Hiçbiri 2023'te kendi listesiyle girmediği için bölge sonucu yok. Coğrafi profiller tahmini: oyun bir kısmı her yere eşit dağılıyor, kalanı yakın partilerin 2023 coğrafyasını izliyor.

| Parti | Başlangıç | Her yere eşit | Yakın partilerin 2023 coğrafyası |
|---|---:|---:|---|
| Saadet (SP) | %1,2 (anket ortancası) | 0,3 | YRP 0,4 · AK Parti 0,3 |
| DEVA | %1,1 (anket ortancası) | 0,4 | AK Parti 0,3 · CHP 0,3 |
| Gelecek (GP) | %0,5 | 0,3 | AK Parti 0,5 · YRP 0,2 |
| HÜDA PAR | %0,5 | 0,1 | YSP (DEM) 0,5 · AK Parti 0,4 |
| Demokrat Parti (DP) | %0,5 | 0,4 | İYİ 0,4 · AK Parti 0,2 |
| TKP | %0,3 | 0,3 | TİP 0,5 · CHP 0,2 |
| SOL Parti | %0,3 | 0,3 | TİP 0,4 · CHP 0,3 |
| EMEP | %0,3 | 0,2 | YSP (DEM) 0,4 · TİP 0,4 |

- Renkler mevcut paletle karışmaması için seçildi; parti marka renkleri çoğunlukla kırmızı olduğundan birebir izlenmedi.

## 2026-12-05 — Projeksiyon gerçek anket ortalamasına bağlandı
- Elle girilen geçici oy oranlarının yerine `pipeline/scripts/anket/` hattının ürettiği ortalama kullanılıyor (`data/anketler/ozet.json`). 25 Temmuz 2026 sonrası 31 şirketin 72 anketi.
- Kırılma tarihi `olaylar` içindeki YENİ Parti kuruluşundan (2026-07-24) okunur; ortalama ertesi günden başlar.
- Değişen değerler: BBP %1,0 → %1,8, Diğer %3,0 → %2,2. Öteki partiler önceki elle girilmiş değerlerle aynı.
- Ortalama günde iki kez otomatik yeniden hesaplanır ve PR olarak gelir; bu günlüğe yalnızca yöntem ya da parametre değişiklikleri yazılır.

## 2026-12-05 — Parti adları ve renkleri siyasi konuma göre yeniden düzenlendi
- **Adlar.** Geniş alanlarda tam resmî ad, dar alanlarda kısaltma kullanılıyor. Kısaltmalar resmî kullanıma göre seçildi:
  - AK Parti tüzükte resmî; "AKP" resmî değil.
  - YENİ Parti'nin resmî bir kısaltması yok. Basında "YENİ" yazılıyor; "YEP" kaynaksız olduğu için bırakıldı.
  - Anahtar Parti'nin Yargıtay kaydındaki kısa adı "A Parti".
  - Zafer Partisi için Türkçe Vikipedi'deki "ZP" kullanılıyor.
  - DEM ve İYİ için basındaki yaygın kısa biçim alındı.
- **Renkler.** Ölçüt: partinin kendi rengi ya da Vikipedi grafik rengi, sol–sağ konumu ve haritada ayırt edilebilirlik. Hepsi açık ve koyu temada okunabilir açıklıkta.
  - **Sol kırmızılar, sola gittikçe koyulaşır:**
    - CHP açık mercan (#F2727C).
    - YENİ Parti marka kırmızısı (#E3262E).
    - TİP koyu kırmızı (#A3161E).
  - DEM mor (#8044A8).
  - AK Parti turuncu (#F28C00).
  - MHP bordo (#8B2F4A). Partinin kırmızısı mavi alt tonla koyulaştırıldı, sol kırmızılarla karışmasın diye.
  - İYİ turkuaz (#2BA6DE).
  - Anahtar Parti lacivert-mavi (#2E5A9C). Marka laciverti koyu temada görünsün diye açıldı.
  - Zafer arduvaz gri (#56606E). Vikipedi'deki koyu gri geleneği izlendi.
  - Yeniden Refah yeşil (#2E8B45). Marka kırmızısı kalabalık olduğu için İslamcı partilerin yaygın yeşili seçildi.
  - BBP hardal-kahve (#A0702A).
  - Diğer açık gri (#B4B8BF).
- **Ayırt edilebilirlik.** Lab ΔE ile ölçüldü; en yakın çiftler YENİ–TİP (aynı aile, bilerek) ve Zafer–Anahtar.

## 2026-12-05 — Parti renkleri ayrıştırıldı
- Dört parti aynı kırmızı tonlarındaydı (YEP, CHP, MHP, TİP). Haritada ve grafikte ayırt edilebilsinler diye CHP açık gül (#E0738A), MHP bordo (#6B1F2A), TİP kiremit (#C2410C), Diğer gri (#A1A1AA) yapıldı. Renkler hâlâ geçici.

## 2026-12-05 — Motor uyumu
- Parti kodları 2023 bölge verisiyle aynı yapıldı (`iyip` → `iyi`, `yrefah` → `yrp`).
- `theta: 0.5` eklendi: DEM ve TİP (bölgesel olarak yoğun partiler; araştırma önerisi).
- `hukumet: true` eklendi: AKP, MHP, YRP, BBP (Monte Carlo'daki ortak hükümet bloğu hatası için).

## 2026-12-05 — İlk sürüm
- Partiler: 2026 anketlerinde ayrı ölçülen partiler. YEP ve CHP, CHP'nin 2023 coğrafyasını paylaşan iki parti olarak tanımlandı. Anahtar Parti için 2023 tabanı olmadığından yarı düz, yarı İYİ/Zafer/MHP profili kullanılıyor.
- İttifaklar: 2023'teki yapı varsayıldı, CHP'nin yerine YEP konuldu. Seçim ortamı henüz uzak olduğu için geçici.
- Olaylar: YEP'in kuruluşu (2026-07-24) anket eğiliminde yapısal kırılma olarak işlendi.
