# Varsayımlarımız

<!-- Bu dosya data/varsayimlar/varsayimlar.json dosyasından `npm run docs:varsayimlar` ile üretilir. Elle düzenlemeyin. -->

Bugünkü bilgimizle böyle olacağını düşünüyoruz; modeli bu yüzden böyle kurduk. Her birinin neden seçildiği ve değişirse sonucu nasıl etkilediği aşağıda. Gelişmelere göre güncellenir; değişiklikler gerekçeleriyle [DEGISIKLIKLER.md](DEGISIKLIKLER.md) dosyasındadır.

Son güncelleme: 2026-12-06. Etki rakamları o tarihteki anket ortalamasıyla, merkez hesaptan (Monte Carlo olmadan) hesaplandı; aralıklar "seçim bugün yapılsa" anlamındadır.

## İttifak senaryoları

İttifaklar yalnızca %7 barajında sayılır; sandalyeler her bölgede partinin kendi oyuyla dağıtılır. Senaryolar partilerin oyunu değiştirmez.

### A: YENİ ve İYİ ayrı (varsayılan)

YENİ Parti tek başına girer; İYİ, Zafer ve Anahtar Parti ittifak kurar; CHP Cumhur İttifakı'nda.

- **Cumhur İttifakı:** AK Parti, MHP, YRP, BBP, CHP
- **İYİ–Zafer–Anahtar İttifakı:** İYİ, ZP, A Parti
- **Emek ve Özgürlük İttifakı:** DEM, TİP

### B: YENİ ve İYİ birlikte

YENİ Parti ile İYİ Parti ittifak kurar; Zafer, Anahtar Parti, DEVA ve Saadet ayrı bir ittifakta; CHP Cumhur İttifakı'nda.

- **Cumhur İttifakı:** AK Parti, MHP, YRP, BBP, CHP
- **Millet İttifakı:** YENİ, İYİ
- **Zafer–Anahtar–DEVA–Saadet İttifakı:** ZP, A Parti, DEVA, SP
- **Emek ve Özgürlük İttifakı:** DEM, TİP
- **Bu senaryoda "Diğer"den ayrı gösterilen partiler:** DEVA, SP

## İttifaklar

### CHP, Cumhur İttifakı'nda

<a id="chp-cumhur"></a>

İki senaryoda da CHP (mutlak butlan kararı sonrası yönetim) seçime Cumhur İttifakı içinde girer.

**Neden:** CHP anketlerde %5,9 ile tek başına barajın altında. Barajın altında kalacak bir partinin meclise ittifakla girmeyi seçeceğini ve bunun Cumhur İttifakı olacağını düşünüyoruz.

**Değişirse:** CHP ittifaksız girse barajı geçemez ve sandalyesiz kalır; Cumhur yaklaşık 9 sandalye kaybeder.

### Zafer ve Anahtar Parti ittifakla girer; iki senaryo

<a id="zafer-anahtar"></a>

Zafer ve Anahtar Parti tek başına değil ittifakla girer. YENİ ile İYİ ayrı kalırsa İYİ ile (senaryo A), birlikte olurlarsa DEVA ve Saadet ile (senaryo B).

**Neden:** İkisi de anketlerde %3–4 ile tek başına barajın altında; meclise ittifakla gireceklerini düşünüyoruz. YENİ–İYİ ilişkisi henüz belli olmadığı için iki senaryo ayrı hesaplanır.

**Değişirse:** İttifaksız girseler ikisi de sandalyesiz kalır. A ile B'de parti sandalyeleri 1–2 içinde aynı; değişen blok yapısı (B'de YENİ + İYİ tek blok).

### İttifak oyları değiştirmez

<a id="ittifak-oy"></a>

Bir partinin ittifaka girmesi oy oranını artırmaz ya da azaltmaz; ittifak yalnızca barajda sayılır.

**Neden:** Kanuna göre sandalyeler partinin kendi oyuyla dağıtılır. İttifakın seçmeni artırdığına ('oyum boşa gitmez') ya da azalttığına (ortağını sevmeyen seçmen) dair güvenilir ölçüm yok.

**Değişirse:** Bilinmiyor; bu yüzden varsayılmıyor. Kendi simülasyonunda oyları elle değiştirerek deneyebilirsin.

### Ortak liste yok

<a id="ortak-liste"></a>

Her parti 87 bölgede kendi listesiyle girer; küçük partilerin adayları büyük partilerin listesinden girmez.

**Neden:** 2023'te DEVA, Saadet ve Gelecek adayları CHP listesinden girdi. Bugünkü ittifak ihtimallerinde böyle bir düzenleme beklemiyoruz.

**Değişirse:** Ortak liste olsaydı küçük partilerin oyu daha verimli sandalyeye dönüşürdü; Zafer ve Anahtar'ın sandalyesi belirgin artabilirdi.

## Oyların bölgelere dağılımı

### YENİ ve CHP, 2023 CHP oylarını bölüşür

<a id="yeni-chp"></a>

YENİ ile CHP, CHP'nin 2023 coğrafyasını paylaşır. CHP'de kalan oy ülkeye düz dağılır (batıda %6 civarı); yaşlı ve eğitim düzeyi düşük bölgelerde biraz daha güçlüdür. İki partinin toplamı ile aralarındaki oran ayrı ayrı belirsizdir.

**Neden:** YENİ Parti, CHP'den ayrılan kadrolarla kuruldu; iki partinin seçmeni büyük ölçüde 2023 CHP seçmeni. Geçmiş bölünmelerde ayrılan partiler ana partiden daha düz dağıldı. Yaş ve eğitim eğilimi tek anket şirketinin, partinin kurulduğu hafta alınmış kırılımından, çeyrek güçle alınır. Anketlerde ikisinin toplamı kararlı, ama CHP'nin bu toplamdaki payı %6 ile %34 arasında oynuyor; model bu oynaklığı ayrı bir belirsizlik olarak hesaba katar.

**Değişirse:** Çoğunluğu en çok bu oran belirliyor: CHP'nin oyu YENİ'den 1 puan artarsa Cumhur yaklaşık 10 sandalye kazanır; 1 puan azalırsa 6, 2 puan azalırsa 12 sandalye kaybeder. Oran belirsizliği yüzünden CHP'nin olası aralığı geniş (bugün 2–48 sandalye). Demografik eğilim kapatılırsa toplamlar değişmez, CHP sandalyelerinin yeri değişir.

### Anahtar Parti'nin coğrafyası

<a id="anahtar"></a>

Anahtar Parti'nin oyu yarı yarıya ülkeye eşit dağılır ve İYİ, Zafer ve MHP'nin 2023 coğrafyasını izler; genç nüfusu fazla bölgelerde görece güçlüdür. Eşit dağılan yarı, DEM'in güçlü olduğu bölgelerde o oranda küçülür.

**Neden:** 2023'te seçime girmediği için kendi sonucu yok. Anketler seçmeninin büyük kısmının bu partilerden geldiğini ve genç seçmende güçlü olduğunu gösteriyor. Milliyetçi bir partinin DEM'in %60 aldığı Hakkâri ya da Batman'da ülke ortalaması kadar oy alması beklenmez.

**Değişirse:** Toplam sandalyesini değil, sandalyelerin hangi bölgelerden geldiğini etkiler.

### DEM'in tabanı 2024 yerel seçimine eğilir

<a id="dem-yerel"></a>

DEM'in bölgesel tabanı, 2024 yerel seçimindeki meclis oyuna doğru %30 eğilir.

**Neden:** Geçmiş seçimlerle yapılan testte (2018 + 2019 → 2023) bu eğim HDP → YSP'de bölge hatasını yarıya indirdi; öteki partilerde işe yaramadığı için yalnız DEM'e uygulanır.

**Değişirse:** Bugünkü anketlerle DEM'in sandalye sayısını değiştirmiyor; birkaç bölgede oy payını kaydırıyor.

### 2023'te aday çıkarılmayan bölgelerde gizli oy

<a id="gizli-oy"></a>

2023'te bazı bölgelerde aday göstermeyen partilere (TİP 33 bölgede, Zafer 12 doğu ilinde) orada da oy verilir.

**Neden:** Aday çıkarmamak orada seçmeni olmadığı anlamına gelmez; oy, benzer bölgelerdeki oranlardan ve 2024 yerel seçiminden tahmin edilir. TİP'in payı önce 2023 YSP oyundan alınır, ama YSP, DEM'in 2024 yerel seçimindeki oyunun altına düşürülmez; sığmayan kısım CHP'den gelir. Aynı mantıkla İYİ'nin 2023'te liste vermediği 9 ilde (Adıyaman, Bartın, Batman, Çorum, Düzce, Erzincan, Hakkâri, Rize, Van) CHP listesine giden İYİ oyu, 2018 oranıyla İYİ'ye geri verilir.

**Değişirse:** Küçük: birkaç bölgede 1–2 sandalyelik denge (ör. DEM ile TİP arasında).

## Belirsizlik

### Aralıklar 'seçim bugün yapılsa' belirsizliği

<a id="bugun"></a>

Olası aralık anket hatasını, bölgesel farkları ve katılımı içerir; seçime kadar kamuoyunun değişmesini içermez.

**Neden:** Seçime yaklaşık 17 ay var ve bu sürede oyların ne kadar değişeceğini kestirecek güvenilir veri yok. Değişim, modeli güncelledikçe sürüm geçmişinde görünür.

**Değişirse:** Seçime kalan süre hesaba katılsaydı aralıklar belirgin genişlerdi: Cumhur'un olası aralığı yaklaşık 100 yerine 160 sandalye genişliğinde olurdu.

### Anketlerin geçmişteki yanılgısı kaydırılmaz

<a id="anket-sapma"></a>

Son dört seçimin üçünde anketler hükümet bloğunu 3–7 puan düşük ölçtü. Projeksiyonda bu bir kayma olarak değil, rastgele hata olarak ele alınır.

**Neden:** Dört seçim kalıcı bir eğilim demek için az; şirketler de yöntemlerini düzeltiyor.

**Değişirse:** Kaydırma uygulansa Cumhur'un ortancası yaklaşık 18 sandalye artardı. Kendi simülasyonunda 'tarihsel anket sapması' ile deneyebilirsin.

## Kurallar ve veri

### Seçmen 2028, sandalyeler YSK'nın 2026 dağılımı

<a id="secmen-sandalye"></a>

Kayıtlı seçmen 7 Mayıs 2028 için tahmin edilir, katılım 2023 düzeyindedir; sandalyeler YSK'nın 2026/109 sayılı kararındaki dağılımdır.

**Neden:** 7 Mayıs 2028 olağan takvimdeki son seçim tarihi; YSK sandalye dağılımını her yıl nüfusa göre yeniler, bugün geçerli olan 2026 kararı. Bütün partilerin seçime katılma yeterliliği alıp 87 bölgede liste verdiği varsayılır.

**Değişirse:** Sandalye dağılımı 2028'e kadar birkaç ilde ±1 değişebilir (son sandalyeyi Tunceli, Hatay'ın önünde yaklaşık 480 kişilik farkla alıyor). Ulusal katılım %80'e düşse Cumhur yaklaşık 1 sandalye kaybeder.
