# Anketlerin demografik kırılımları: araştırma raporu

Tarih: 5 Aralık 2026. Kapsam: 2025–2026 anketlerinde parti tercihinin demografik kırılımları, 2023 seçmen profilleri, 2023 → bugün oy geçişleri, ilk kez oy kullanacak gençler ve gruplara göre katılım. Kod değiştirilmedi.

Veriler:

- Birleşik tablo: `docs/arastirma/scripts-kirilim/cikti/kirilimlar.csv` (2.578 satır).
- Kırılım türü başına kaynak sayısı: `cikti/kapsam.csv`.
- Elenen satırlar ve elenme nedenleri: `cikti/elenen.csv`.
- Ham girdiler: `cikti/ham/`.
- Betikler: `wiki_secmen_kitleleri.py`, `birlestir.py`, `calistir.sh`.

Rapordaki her sayı CSV'de bir satıra karşılık gelir ve satırda kaynak URL'si vardır. Ortalama, oran ya da çıkarım hesaplanmadı. Yalnızca §5'teki aralıklar (en küçük–en büyük) birden çok kaynağın yan yana konmasıyla elde edildi.

---

## 1. Kısa sonuç

1. **Bölünme sonrası (24.07.2026 ve sonrası) demografik kırılım çok az.**
   - YENİ ile CHP'yi ayrı gösteren tam bir yaş tablosu yalnızca Özdemir Araştırma'da var (Temmuz 2026). Tam bir eğitim tablosu da yalnızca yine Özdemir'de var (Eylül 2026).
   - BETİMAR iki dalgada yalnızca seçili yaş grupları için AKP ve YENİ değerlerini veriyor.
   - Bölünme sonrası şunlar için **hiçbir sayısal kırılım bulunamadı:** cinsiyet, meslek, gelir, yaşam tarzı, Kürt/Alevi kimliği, kent/kır, NUTS-1 ya da 7 bölge.
2. **Tam çapraz tablolar erişilemiyor.**
   - KONDA barometreleri (Temmuz–Kasım 2026, "Yeni Parti" bölümü dahil) ve MetroPOLL raporları abonelere özel.
   - Gündemar'ın rapor sayfalarında yalnızca başlık oranları, görsel grafikler ve 2023 geçiş satırları var. PDF yok.
   - Kalan sayıların neredeyse tamamı haberlerde ve köşe yazılarında aktarılan kırılımlardan geliyor.
3. **2023 → bugün geçişi en çok kaynağı olan bölünme sonrası kırılım (5 anket), ama değerler çok dağınık.**
   - 2023 CHP seçmeninin YENİ'ye geçen payı %46,8 ile %79,26 arasında.
   - CHP'de kalan payı %5,3 ile %49,4 arasında. SAROS hariç tutulursa en yüksek değer %29,5.
4. **Kalan CHP'nin profili hakkında sayısal kanıt yalnızca Özdemir'in iki tablosunda var.**
   - Yaş: kalan CHP en yüksek değerini 25–34 grubunda alıyor (%13,5), en düşük değerini 55+ grubunda (%5,4).
   - Eğitim: en yüksek değerler ortaokul ve lisede (%6,1 ve %7,0), en düşük değerler ilkokulda (%2,0) ve üniversitede (%3,4).
   - YENİ'nin profili tersine dönüyor: yaşla birlikte artıyor (55+ grubunda %37,0) ve eğitimle birlikte artıyor (üniversitede %23,7).
   - Bunlar tek şirketin ve tek dalganın değerleri. Alt örneklem büyüklükleri yayımlanmamış.
5. **Bölünme öncesi (2023 – Haziran 2026) birleşik CHP'nin profili iyi belgelenmiş.**
   - Kaynaklar: Vikipedi derlemesi (KONDA aylık, Toplum Çalışmaları Enstitüsü, Özdemir, Optimar), ORC'nin meslek gruplarına özel anketleri ve gençlik anketleri.
   - Bu tablolar YENİ ile kalan CHP'nin bölündüğü havuzun profilini veriyor, ama bölünmenin nasıl olduğunu göstermiyor.
6. **SiyasetMarkt API'si kırılım içermiyor.**
   - `GET https://siyasetmarkt.com/api/polls` yalnızca şu alanları döndürüyor: `id, pollDate, source, sampleSize, sourceUrl, parties[{partyId, percentage}]`. `include=demographics` gibi parametreler sonucu değiştirmiyor.
   - Sitedeki diğer `/api/...` yolları HTML döndürüyor. `/veriler` sayfası yalnızca bir terim sözlüğü.
   - Repodaki `data/raw/anketler/siyasetmarkt.json` dosyası da aynı alanları içeriyor.

---

## 2. Yöntem ve kaynak durumu

Üç paralel tarama yapıldı ve ayrıca Vikipedi derlemesi ayrıştırıldı:

- **A:** 2025–2026 kırılımları.
- **B:** 2023 profilleri ve geçiş matrisleri.
- **C:** gençler ve katılım.
- **Vikipedi derlemesi:** tr.wikipedia "Seçmen kitlelerine göre bir sonraki Türkiye genel seçimleri için yapılan anketler" sayfası, sürüm `oldid=37958285`. Sayfada şu tablolar var: 2023 oyuna göre geçiş, cinsiyet, çalışma durumu, eğitim, etnisite, ideoloji ve yaş.
  - Satırların çoğu bölünme öncesine ait. Bölünme sonrası satırlar şunlar: Özdemir ve BETİMAR yaş tabloları (Temmuz 2026) ile SAROS geçiş tablosu (Ağustos 2026).
  - Vikipedi satırlarında `url` sütunu tablodaki birincil kaynak bağlantısını gösterir, `not` sütunu Vikipedi sürümünü.
  - Bu satırlarda `orneklem` alt grubun büyüklüğüdür (sayfada öyle verilmiş).
  - İdeoloji tablosu kapsam dışı bırakıldı. "İslamcı" tablosunda iki satırın yılı kaynak URL'siyle çelişiyordu; bu tablo da dışarıda.
- **Denetimler:**
  - Vikipedi'deki X (Twitter) kaynak bağlantılarının gönderi kimliklerinden tarih çıkarıldı (595 satır). Bu tarihler atanan saha yılıyla karşılaştırıldı; uyuşmazlık çıkmadı.
  - Örnek olarak iki birincil haberle karşılaştırma yapıldı. Özdemir'in Temmuz 2026 yaş tablosu (gazetepencere) ve Eylül 2026 eğitim tablosu (Yeniçağ) yeniden okundu; değerler CSV'deki değerlerle aynı.
  - Optimar'ın Vikipedi'deki Mart 2026 cinsiyet satırları ile internethaber'deki Optimar cinsiyet rakamları **farklı**: başka dalga ya da başka ölçü. İkisi de ayrı satır olarak tutuldu.
- **`olcu` sütunu:**
  - `grup_ici`: gruptaki seçmenlerin partilere dağılımı (satır %). Satırların neredeyse tamamı bu türde.
  - `parti_ici`: partinin seçmenlerinin gruplara dağılımı. 3 satır, KONDA Nisan 2023.
  - `katilim`: katılım oranları.
  - `belirsiz`: 21 satır. BETİMAR Kasım'da AKP 18–24 değeri ve Optimar'ın haberdeki rakamları.
- **Erişilemeyenler:**
  - KONDA'nın tüm 2023–2026 rapor bölümleri.
  - MetroPOLL Türkiye'nin Nabzı.
  - t24.com.tr, halktv, medyascope, ege7gun ve bazı haber sayfaları (403 ya da 410 hatası).
  - X gönderilerinin çoğu (402 hatası).

---

## 3. Hangi kırılım modelde kullanılabilir?

| Kırılım | Bölünme sonrası kaynak (anket / şirket) | Bölünme öncesi kaynak | Değerlendirme |
|---|---|---|---|
| **2023 → bugün geçiş** | 5 / 5: Ank-Ar Ağu; Gündemar Tem; Kontak Eki; MetroPOLL Kas (yalnızca kararsız payı); SAROS Ağu (ikincil kaynak) | 13 / 8 | **Kullanılabilir, ama belirsizlik bandıyla.** Tam satır yalnızca Ank-Ar'da (2023 CHP için) ve SAROS'ta (tüm partiler) var. Değer aralığı çok geniş. |
| **Yaş** | 3 / 2: Özdemir Tem (tam tablo); BETİMAR Tem ve Kas (kısmi) | 7 / 5 | **Yön tutarlı, ama tek tam kaynak var.** İki şirket de YENİ'nin 55+ ve 65+ gruplarında en yüksek olduğunu gösteriyor. CHP'nin yaş profili yalnızca Özdemir'de var. |
| **Eğitim** | 1 / 1: Özdemir Eyl | 6 / 3 | **Tek kaynak.** Kararsızlar dağıtılmamış; bazı hücreler eksik. |
| **İl / seçim bölgesi** | 4 / 3: BAYETAV İzmir; Kontak Diyarbakır; Kızılboğa İstanbul 2. ve 3. bölge, Diyarbakır | – | **Tek tek kullanılabilir.** Kızılboğa paylaşımlarında saha, n ve yöntem yok. Kızılboğa'nın İstanbul paylaşımlarında CHP ayrı verilmemiş. |
| **Gençler (18–30)** | 1 / 1: Arayüz (kampanya kuruluşu) | 5 / 3 | Tek kaynak; profesyonel anket şirketi değil. |
| **İlk kez oy** | 1 / 1: Kontak "yeni seçmen" (alt örneklem n'i yok) | 2 / 2 | Tek kaynak. |
| **Cinsiyet** | 0 | 8 / 3 | Bölünme sonrası yok. |
| **Meslek / çalışma durumu** | 0 | 21 / 4 | Bölünme sonrası yok. Bölünme öncesi veri iyi. |
| **Kimlik (Kürt/Zaza, Türk, Arap)** | 0 | 13 / 3 | Bölünme sonrası yok. Alevi kırılımı hiçbir kaynakta yok. |
| **Gelir, yaşam tarzı, kent/kır, NUTS-1 / 7 bölge** | 0 | 0 (bir istisnayla, aşağıda) | Bulunamadı. |
| **Katılım (yaş, cinsiyet, eğitim)** | – | YSK 2023 (yaş × cinsiyet, grafikten okundu); ERF 2024 | Yalnızca 2023 resmî yaş × cinsiyet katılımı var. Eğitime göre güncel katılım verisi yok. |

İstisna: Vikipedi'nin "İllere göre…" sayfasında (oldid=37245449) 7 coğrafi bölge için tek bir bölünme öncesi kaynak var. Özdemir/USPUM, 8–14 Eylül 2025; bölge başına n ≈ 250 (örneğin Akdeniz n=257). YENİ sütunu yok, bu yüzden CSV'ye alınmadı.

---

## 4. YENİ ve kalan CHP: bölünme sonrası bulunanlar

### 4.1 Yaş

**Özdemir Araştırma.**

- Saha: 22–26 Temmuz 2026. n=2.007. CATI, 31 il.
- Kararsızlar dağıtılmış. Değerler grup içindeki paylar (satır %). Yaş alt örneklemlerinin büyüklüğü yayımlanmamış.
- Kaynak: <https://www.gazetepencere.com/siyaset/son-anket-yeni-partinin-oy-orani-belli-oldu-iki-parti-baraj-sinirinda-710537h>

| Yaş | AKP | YENİ | CHP | DEM | MHP | İYİ | ZP | YRP | A Parti | TİP |
|---|---|---|---|---|---|---|---|---|---|---|
| 18–24 | 49,3 | 16,5 | 9,8 | 10,6 | 2,4 | 4,6 | 1,2 | 1,2 | 2,5 | 1,9 |
| 25–34 | 27,1 | 12,2 | 13,5 | 13,5 | 7,7 | 6,2 | 9,2 | 3,3 | 5,5 | 0,2 |
| 35–44 | 39,8 | 16,5 | 10,1 | 6,8 | 9,4 | 0,9 | 3,1 | 4,4 | 3,8 | 3,1 |
| 45–54 | 39,2 | 23,5 | 8,0 | 8,6 | 7,5 | 2,1 | 1,0 | 5,4 | 2,4 | 0,5 |
| 55+ | 30,2 | 37,0 | 5,4 | 2,3 | 7,1 | 8,2 | 1,9 | 2,3 | 2,2 | 1,2 |

**BETİMAR Temmuz 2026.**

- n≈3.000, 26 il. Yalnızca AKP ve YENİ değerleri verilmiş.
- Kaynak: <https://www.memurlar.net/haber/1174230/betimar-in-temmuz-anketi-aciklandi-yeni-parti-nin-oyu-ne-kadar.html>

| Yaş | AKP | YENİ |
|---|---|---|
| 18–24 | 36,5 | 13,8 |
| 25–34 | 41,3 | 10,3 |
| 55–64 | 27,1 | 30,1 |
| 65+ | – | 40,7 |

**BETİMAR Kasım 2026.**

- Saha: 16–21 Kasım. n verilmemiş.
- Kaynak: Zafer Şahin'in Milliyet köşe yazısı: <https://www.milliyet.com.tr/yazarlar/zafer-sahin/anketlerdeki-emekli-detayi-7713915>
- YENİ değerleri: 18–24 grubunda 25,2; 65+ grubunda 37,4.
- AKP değerleri: 25–34 grubunda 33,2; 35–44'te 35,4; 45–54'te 34,1; 55–64'te 30,9; 65+'ta 29,4.
- AKP'nin 18–24 değeri (26,6) metinde "AKP seçmenlerinin %26,6'sı 18–24 yaşta" diye yazılmış. Bu nedenle bu satır `belirsiz` olarak işaretlendi.

**ANK-AR (Mert Uzunsoy; haberler 5 Aralık 2026).**

- Yüzde verilmemiş. Nitel bulgular:
  - YENİ seçmeninin yaş ortalaması yaklaşık 48; bu en yaşlı taban.
  - Gençlerde sıralama: 1. AKP, 2. YENİ, 3. Zafer.
  - "Emeklilerde YENİ açık ara önde."
- Kaynaklar: <https://www.haber3.com/guncel/ank-ar-arastirmasi-aciklandi-en-genc-ve-en-yasli-secmenin-tercihleri-belli-oldu-haberi-6270459> ve <https://www.yenicaggazetesi.com/ank-ar-arastirmasi-acikladi-genc-secmende-birinci-parti-ak-parti-oldu-1096132h.htm>

**GENAR Kasım 2026.** Yalnızca nitel bilgi: AKP gençlerde genel oranına yakın ya da daha yüksek, 55+ grubunda düşük. CSV'ye satır girmedi.

**Emekli kırılımı.** Bölünme sonrası sayısal bir emekli kırılımı bulunamadı.

- Milliyet'teki köşe yazısı 55+ yaşı emekliliğe vekil olarak kullanıyor.
- "YENİ seçmeninin %40'ı emekli" iddiası bir siyasetçinin beyanı; anket değil, kaydedilmedi.

### 4.2 Eğitim

**Özdemir Araştırma.**

- Saha "Eylül 2026" (haber 23 Ekim 2026). n ve yöntem haberde yok.
- "Kararsız bloğu" ayrı satır; kararsızlar dağıtılmamış. "–" haberde verilmemiş demek.
- Kaynak: <https://www.yenicaggazetesi.com/ozdemir-arastirma-egitim-seviyesine-gore-secmen-tercihlerini-arastirdi-1084365h.htm>

| Eğitim | AKP | YENİ | CHP | DEM | MHP | İYİ | ZP | TİP | Kararsız |
|---|---|---|---|---|---|---|---|---|---|
| İlkokul / diplomasız | 32,8 | 14,7 | 2,0 | 5,8 | 2,5 | 9,0 | – | – | 27,1 |
| Ortaokul | 37,1 | 18,9 | 6,1 | 10,9 | 11,8 | – | – | – | 9,5 |
| Lise | 21,2 | 20,0 | 7,0 | 8,1 | (haberde kesik) | – | – | – | 23,9 |
| Üniversite ve üstü | 22,0 | 23,7 | 3,4 | 4,5 | – | 5,9 | 8,0 | 2,9 | 18,4 |

### 4.3 2023 → bugün geçiş (2023'te CHP'ye oy verenler bugün)

| Şirket | Saha | n | YENİ | CHP | Kararsız/protesto | Diğer | Kaynak |
|---|---|---|---|---|---|---|---|
| Gündemar | 28–31.07.2026 | 2.300 | 79,26 | yayımlanmamış | yayımlanmamış | – | [gundemar.com](https://www.gundemar.com/arastirmalarimiz/milletvekili-secim-anketi-temmuz-2026) |
| Ank-Ar | Ağustos 2026 | yok | 62,0 | 5,3 | 20,6 | İYİ 5,6; ZP 3,2; AKP 1,1; A 0,8; TİP 0,5; DEM 0,5; diğer 0,3 | [sariyersoz (T24'ten)](https://www.sariyersoz.com.tr/son-anket-sonuclari-aciklandi-secmen-hangi-partiyi-iktidarda-gormek-istiyor-4254187) |
| SAROS | 24–29.08.2026 | yok | 48,6 | 49,4 | yok (satır toplamı 100) | her biri ≤0,3 | Vikipedi; birincil X gönderisi açılamadı |
| Kontak | 29.09–04.10.2026 | 1.773, yüz yüze | 46,8 | 29,5 | yayımlanmamış | – | [yeniankara](https://www.yeniankara.com.tr/guncel/kontak-arastirma-ekim-2026-secim-anketi-ak-parti-yeni-parti-ve-chpnin-oy-oranlari-185542) |
| MetroPOLL | 14–19.11.2026 | 1.206 | yayımlanmamış | yayımlanmamış | 16,4 | – | [Yeniçağ](https://yenicaggazetesi.com/metropoll-anketine-gore-kararsiz-ve-protesto-secmen-orani-yuzde-30a-ulasti-1096126h.htm) |

Diğer 2023 seçmen grupları:

- **Gündemar,** 2023 seçmenlerinden YENİ'yi seçenlerin payı: TİP 71,57; İYİ 34,16; MHP 16,52; AKP 10,30. Sayfa düşük alt örneklem uyarısı yapıyor.
- **Kontak,** 2023 AKP seçmenleri: AKP 68,4; YENİ 7,8; CHP 5,0.
- **SAROS** (ikincil kaynak), 2023 seçmenlerinden YENİ'yi seçenlerin payı: İYİ 17,1; Zafer 7,9; AKP 6,0; MHP 4,5; oy kullanmayanlar 54,9. 2023 oy kullanmayanların 10,1'i CHP'yi seçiyor.

Ters yön ve senaryo soruları:

- **Rawest / IstanPol / FES** (3–10 Temmuz 2026, n=1.985, yüz yüze; parti kurulmadan önce sorulmuş senaryo).
  - "Özel'in partisine oy verir" diyenlerin payı, 2023 oyuna göre: CHP 69, İYİ 39, MHP 18, DEM 20, AKP 9, oy kullanmayan 22, yeni seçmen 26.
  - Kılıçdaroğlu'nun CHP'si için aynı soru: 2023 CHP seçmenlerinde 8, diğer gruplarda 0–2.
  - Kaynak: <https://istanpol.org/Uploads/ContentManagementFile/butlan_arastimasi_temmuz2026_v2.pdf>
- **Özdemir** (24–28 Eylül 2026, n=2.006): bugünkü kararsızların 2023 oyu.
  - MHP 26; AKP 14,2; CHP 11,4; İYİ 8; DEM 4,3. Toplam 97,4.
- **Bugünkü YENİ ve CHP seçmenlerinin 2023 kökeni:** okunabilir bir tablo bulunamadı.
  - Ank-Ar'ın ters tablosu yalnızca arama özetlerinde görüldü (YENİ seçmeninin 2023 oyu: CHP 60,9; oy kullanmadı 17,1; İYİ 7,3). Yeniçağ haberi kaldırılmış (410), bu yüzden doğrulanamadı ve CSV'ye girmedi.
- **Tanımı belirsiz "CHP seçmeni" anketleri** (`gecis_belirsiz`):
  - Asosyal (24–27 Temmuz 2026, n=3.050): YENİ 63, CHP 22, kararsız 15.
  - SAMER (çevrim içi, ağırlıksız, n=800; örneklemin %77,6'sı lisans ve üstü): YENİ'ye "kesinlikle oy veririm" 82, "muhtemelen" 10.
- **Parti yöneticisi beyanı** (CSV dışında): CHP'li Burhan Eptemli'ye göre ilk ölçümde 2023 CHP seçmeninin 1/4'ü CHP'de kaldı, 1/2'si YENİ'ye gitti, 1/4'ü kararsızdı; son aylarda üçte bir oranlarında. Anket adı, n ve tarih verilmemiş. <https://superhaber.com/bunu-chp-yoneticisi-burhan-eptemli-acikladi-yeni-partiye-giden-secmen-kitlesi-geri-590779>

### 4.4 İl ve seçim bölgesi düzeyi (bölünme sonrası)

| Kaynak | Saha | n | Yer | AKP | YENİ | CHP | DEM |
|---|---|---|---|---|---|---|---|
| BAYETAV İzmir Barometresi | 4–10.08.2026 | 604, CATI | İzmir (kararsızlar dağıtılmamış) | 21 | 39 | 4 | – |
| Kontak | 29.09–04.10.2026 | yok | Diyarbakır | 17,4 | 10,8 | 5,4 | 50,0 |
| Kızılboğa / Türkiye'nin Veri Haritası | Ağu 2026 | yok | Diyarbakır | 15,4 | 7,9 | – | 62,9 |
| Kızılboğa | Eki 2026 | yok | İstanbul 2. bölge | 32,8 | 38,6 | – | 9,4 |
| Kızılboğa | Eki 2026 | yok | İstanbul 3. bölge | 32,0 | 39,4 | – | 9,8 |

Gündemar Ekim 2026 yalnızca nitel bilgi veriyor ve yüzde içermiyor:

- YENİ Ege, Marmara ve Akdeniz kıyısında birinci; AKP İç Anadolu ve Karadeniz'de; DEM Doğu ve Güneydoğu'da.
- 87 seçim çevresinin 40'ında AKP, 34'ünde YENİ, 13'ünde DEM birinci.

### 4.5 Özet: kalan CHP hakkında bilinen ve bilinmeyen

Bilinenler (sayısal, tek kaynaklı):

- Yaşa göre CHP, Özdemir Temmuz anketinde gençlerde ve orta yaşlarda (%8–13,5) yaşlılardan (%5,4) yüksek. YENİ'de durum tersi.
- Eğitime göre CHP, Özdemir Eylül anketinde ortaokul ve lisede (%6–7) üniversite (%3,4) ve ilkokuldan (%2,0) yüksek.
- 2023 CHP seçmeninin CHP'de kalma oranı şirketten şirkete çok değişiyor (%5,3 – %49,4).
- Kontak, 2023 AKP seçmenlerinin %5'inin bugün CHP'yi seçtiğini ölçmüş. Bu, CHP'nin 2023 dışı bir kökeni olabileceğine dair tek sayı.
- Diyarbakır'da CHP %5,4 (Kontak). İzmir'de %4 (BAYETAV, kararsızlar dağıtılmamış).

Bulunamayanlar:

- Kalan CHP'nin cinsiyet, meslek (emekli, ev kadını vb.), gelir, yaşam tarzı, Alevi/Kürt kimliği, kent/kır ve bölge dağılımı.
- Bugünkü CHP seçmeninin 2023 kökeni (ters geçiş tablosu).
- Bir arama özetinde t24'ün bir analizine göre "ev hanımları görece Kılıçdaroğlu'na yakın" deniyordu. Sayfa açılmadı ve rakam yok; doğrulanamadı.

---

## 5. Bölünme öncesi birleşik CHP'nin profili (Haziran 2023 – Haziran 2026)

Bu bölüm YENİ ile kalan CHP'nin bölündüğü havuzun profilini veriyor. Değerler grup içindeki CHP payıdır (satır %), CSV satırlarının en küçük–en büyük aralığıdır ve ortalama değildir.

Kaynaklar şirketten şirkete farklı: kararsızların ele alınışı, grup tanımları ve dönemleri aynı değil. Ayrıntı CSV'de (`saha_bitis < 2026-07`).

| Kırılım | Grup | Satır sayısı | CHP | AKP | DEM | TİP | Kaynaklar |
|---|---|---|---|---|---|---|---|
| Cinsiyet | Erkek | 6 | 22,7–29 | 22–26,8 | 9,1–14,1 | 0,6–3 | Optimar, Toplum Çlş. Ens., Özdemir |
| Cinsiyet | Kadın | 6 | 31,3–37,3 | 34,9–39,8 | 4,4–9,8 | 0,5–1,9 | aynı |
| Eğitim | İlkokul ve altı | 5 | 21,6–30,9 | 35,5–42,4 | 10,1–12,4 | 0–2,6 | Toplum Çlş. Ens., Özdemir |
| Eğitim | Ortaokul | 5 | 23,5–34,6 | 31,1–42,8 | 9,5–14,2 | 0–1 | aynı |
| Eğitim | Lise | 5 | 31,9–36,1 | 24,6–31,3 | 3,7–7,6 | 0,9–3,7 | aynı |
| Eğitim | Üniversite ve üstü | 5 | 25,1–43,2 | 15,5–25,4 | 5–6,9 | 2,8–5,5 | aynı |
| Yaş | 18–24 | 3 | 30–45,7 | 21,8–27,3 | 10,6–14,5 | 1–4,5 | Toplum Çlş. Ens. |
| Yaş | 25–34 | 4 | 26,3–34,6 | 29,9–37,5 | 9,4–10,6 | 1,4–2,6 | Toplum Çlş. Ens., Özdemir |
| Yaş | 35–44 | 4 | 25,1–29,1 | 30–33,9 | 7,9–12,5 | 0,5–4 | aynı |
| Yaş | 45–54 | 4 | 26,2–34,1 | 24–35,5 | 7,4–9,7 | 1,2–2 | aynı |
| Yaş | 55–64 | 3 | 28–36 | 27,7–35,8 | 6,2–7,6 | 0–1,8 | Toplum Çlş. Ens. |
| Yaş | 65+ | 3 | 34,8–42,7 | 22,1–30,7 | 1,3–2,9 | 0–1,7 | Toplum Çlş. Ens. |
| Meslek | Emekli | 6 | 34,7–44 | 20–30,1 | 2,9–8 | 0–3,9 | ORC, Toplum Çlş. Ens., Yöneylem |
| Meslek | Ev kadını | 15 | 14,3–27,6 | 42–58,9 | 5,2–13,1 | 0–1,7 | KONDA (aylık, Eki 2023 – Eki 2024), Toplum Çlş. Ens. |
| Meslek | Ev hanımı (ORC'nin ayrı anketi) | 1 | 34,9 | 32 | 4,4 | – | ORC Oca 2026 |
| Meslek | Öğrenci | 4 | 33,7–53,6 | 17,6–25,1 | 0–8,8 | 0–8,5 | Toplum Çlş. Ens. |
| Meslek | Özel sektör çalışanı | 4 | 25,1–38,2 | 20,3–25,5 | 8,3–12,5 | 1,2–4,8 | Toplum Çlş. Ens. |
| Meslek | Devlet memuru | 4 | 10,6–30,1 | 14,7–32,8 | 3,7–9 | 0–11,6 | Toplum Çlş. Ens. |
| Meslek | Kamu sektöründe çalışan | 4 | 16,2–39,6 | 21,3–42,3 | 1,6–8,3 | 0–9,6 | Toplum Çlş. Ens. |
| Meslek | Memur (ORC'nin ayrı anketi) | 1 | 36,1 | 29,6 | 2,2 | – | ORC Oca 2026 |
| Meslek | Kendi hesabına | 4 | 16,7–25,4 | 27,3–30,8 | 9–14,8 | 0–4,1 | Toplum Çlş. Ens. |
| Meslek | Esnaf (ORC) | 2 | 34,3–35,5 | 29,4–29,8 | 5,5–5,9 | 1,7 | ORC |
| Meslek | Gündelik işçi | 4 | 9,7–22,6 | 22–48,3 | 15,1–21,5 | 0–2,1 | Toplum Çlş. Ens. |
| Meslek | İşsiz | 16 | 18,7–41,5 | 17,4–34,9 | 5,5–27,6 | 0,6–2,4 | KONDA, ORC, Toplum Çlş. Ens. |
| Meslek | Çiftçi (ORC) | 1 | 22,5 | 35,3 | – | – | ORC Oca 2026 |
| Kimlik | Kürt/Zaza | 13 | 8,6–18,5 | 17,1–29,6 | 41,9–61,8 | 0–2,7 | KONDA (aylık), Toplum Çlş. Ens., Özdemir/USPUM |
| Kimlik | Türk | 2 | 29–34,8 | 29–32,6 | 1,8–3,8 | 1,3–2,3 | Toplum Çlş. Ens., Özdemir/USPUM |
| Kimlik | Arap | 1 | 11,9 | 66,3 | 0 | – | Toplum Çlş. Ens. (alt örneklem n=24) |

Notlar:

- ORC'nin meslek satırları kesitsel kırılım değil. Her biri yalnızca o grupla yapılmış ayrı bir anket: memur, çiftçi, emekli, esnaf, ev hanımı, işsiz, asgari ücretli (Eylül 2025 – Ocak 2026). Kararsızlar çıkarılmış ya da dağıtılmış görünüyor.
- KONDA'nın aylık "ev kadını / çalışan / işsiz / Kürt" satırları Vikipedi'de arşiv bağlantısıyla verilmiş (kontent.konda.com.tr). Birincil sayfa abonelere özel.
- Alevi kırılımı hiçbir kaynakta bulunamadı.

---

## 6. 2023 seçimi: seçmen profilleri

- **KONDA, Mayıs'23 Barometresi "Seçmen Profilleri"** (seçim sonrası, 20–21 Mayıs 2023, n=3.607).
  - Yaş, cinsiyet, eğitim ve gelir profilleri **yalnızca abonelere açık**. <https://kontent.konda.com.tr/report/YToyOntzOjE6InIiO2k6MjEzO3M6MToicyI7aToxMzMyO30/preview?l=tr>
  - Ücretsiz özette yalnızca nitel bilgi var: "Eğitim ve modernleşme arttıkça, yaş azaldıkça Kılıçdaroğlu oyu artıyor."
  - KONDA'nın eski konda.com.tr/uploads PDF bağlantıları artık 404 veriyor.
- **KONDA, Nisan'23 Barometresi** (seçim öncesi oy niyeti; ücretsiz özet; `parti_ici`).
  - MHP seçmeninin %73'ü erkek.
  - İYİ seçmeninin ~10'da 9'u Türk; HDP seçmeninin ~10'da 9'u Kürt.
  - CHP seçmeninin "yarıdan fazlası modern" (oran verilmemiş).
  - Kılıçdaroğlu seçmeninin ~1/4'ü, Erdoğan seçmeninin ~1/10'u Kürt. Bu yalnızca notta var, CSV'ye girmedi.
- **KONDA / GoFor "Gençlerin Politik Tercihleri 2024"** (7–18 Şubat 2024, n=1.864, 18–30 yaş, yüz yüze). 14 Mayıs 2023 milletvekili oyu hatırlama.
  - Geçerli oy: CHP 49,7; AKP 22,1; DEM 7,0; İYİ 5,5; MHP 3,7; ZP 3,4; TİP 3,0.
  - Tüm yanıtlar: CHP 34,7; AKP 15,4; oy kullanmadı 12,0; boş 10,2.
  - Kaynak: <https://www.stgm.org.tr/sites/default/files/2024-04/genclerin-politik-tercihleri-arastirmasi-2024.pdf>
- **Spectrum House** (Ağustos 2023, n=1.351, 15 doğu ve güneydoğu ili, Kürt seçmen). 2023 milletvekili oyu: YSP 51; AKP 21,8; CHP 14,1; oy kullanmadı 5,8. <https://artigercek.com/politika/spectrum-houseun-kurt-secmen-arastirmasi-2018de-hdpye-oy-veren-secmenin-yuzde-97si-2023te-chpye-gecis-yapti-268213h>
- **Bulunamayanlar:**
  - 2023 için Ipsos sandık sonrası anketi (yalnızca 2015 ve 2018 sürümleri var).
  - MetroPOLL Haziran 2023 (ücretli).
  - İstanbul Ekonomi, SODEV, Türkiye Raporu, Areda ve Gezici için 2023 sonrası profil yayını.
  - CSES Modül 6 Türkiye 2023 mikro verisi var (25 Ağustos – 4 Ekim 2023, seçim sonrası; <https://cses.org/wp-content/uploads/2024/12/TUR_2023_Design.pdf>). Yayımlanmış profil tablosu bulunamadı; mikro veriden hesap yapılmadı. 2023 parti profillerini (yaş, eğitim, din, etnisite) üretmek için en doğrudan açık kaynak bu.
- **Bölünme öncesi geçiş matrisleri** (2023 oyu → o günkü tercih; CSV'de `gecis_2023`, YEP öncesi): MetroPOLL Ekim 2023, ADA, Toplum Çlş. Ens., SAROS (Şubat 2025 – Ocak 2026), Optimar Mart 2026 ve diğerleri. Bu dönemde 2023 CHP seçmeninin CHP'de kalma oranı 11 ankette %72,6–98,8 aralığında. En düşük değer MetroPOLL Ekim 2023'te, en yüksek SAROS Ocak 2026'da.

---

## 7. TİP, DEM ve A Parti profilleri

Hiçbiri için ayrı bir profil çalışması bulunamadı. Mevcut satırlar:

- **Bölünme sonrası:** Özdemir'in yaş tablosu (§4.1) ve eğitim tablosu (§4.2).
  - TİP: üniversitede 2,9. Yaş gruplarında 0,2–3,1.
  - DEM: 25–34 grubunda en yüksek (13,5), 55+ grubunda en düşük (2,3).
  - A Parti: 25–34 grubunda en yüksek (5,5).
- **Diyarbakır:** DEM 50,0 (Kontak) ve 62,9 (Kızılboğa).
- **Gündemar:** 2023 TİP seçmenlerinin %71,57'si bugün YENİ'yi seçiyor.
- **SAROS (ikincil):** 2023 YSP seçmenlerinin %96,9'u bugün DEM'i seçiyor.
- **Bölünme öncesi** (§5 tablosu):
  - DEM ilkokul, ortaokul, Kürt/Zaza, gündelik işçi ve işsiz gruplarında yüksek.
  - TİP öğrenci (0–8,5), üniversite (2,8–5,5) kamu sektörü çalışanı (0–9,6) ve devlet memuru (0–11,6) gruplarında yüksek.
- **SAMER (CHP seçmeni örneklemi):** YENİ'ye oy vermeyecekler arasında DEM 56,3, TİP 34,4. Örneklem temsilî değil.

---

## 8. İlk kez oy kullanacak gençler

**Bölünme sonrası:**

| Kaynak | Saha | n | Grup | AKP | YENİ | CHP | DEM | İYİ | ZP | MHP | Kararsız |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Arayüz Kampanyası (kampanya kuruluşu, CATI, 33 il) | 27–31.07.2026 | 1.255 | 18–30, ham | 22,8 | 25,1 | 5,2 | 4,0 | 5,3 | 5,3 | 3,6 | 23,4 |
| aynı | aynı | aynı | 18–30, kararsızlar dağıtılmış | 29,9 | 32,9 | 6,7 | 5,2 | 6,9 | 6,9 | 4,7 | – |
| Özdemir | 22–26.07.2026 | 2.007 (alt örneklem yok) | 18–24 | 49,3 | 16,5 | 9,8 | 10,6 | 4,6 | 1,2 | 2,4 | dağıtılmış |
| BETİMAR | Temmuz 2026 | ≈3.000 | 18–24 | 36,5 | 13,8 | – | – | – | – | – | – |
| BETİMAR | 16–21.11.2026 | yok | 18–24 | (26,6, belirsiz) | 25,2 | – | – | – | – | – | – |
| Kontak | 29.09–04.10.2026 | yok | "yeni seçmen" | – | 32,9 | – | – | – | 34,7 | – | – |

Kaynaklar:

- Arayüz: <https://www.haberler.com/guncel/arayuz-kampanyasi-ndan-genclerin-siyasi-tercih-20144215-haberi/>
- Kontak: <https://www.yeniankara.com.tr/guncel/kontak-arastirma-ekim-2026-secim-anketi-ak-parti-yeni-parti-ve-chpnin-oy-oranlari-185542>

Gençlerde YENİ ile AKP'nin sıralaması kaynaklar arasında tutarsız:

- Arayüz ve Kontak'ta YENİ ya da Zafer önde.
- Özdemir, BETİMAR ve ANK-AR'da AKP önde.

**Bölünme öncesi (CHP birleşik):**

- ORC, 17–26 yaş: Ocak 2026'da CHP 33,0, AKP 25,6; 1–3 Temmuz 2026'da CHP 34,1, AKP 27,5.
- PİAR (9–12 Şubat 2026, n=1.180, 15–20 yaş, "2028'de ilk kez oy kullanacak"): CHP 38,4; AKP 24,6; ZP 11,5.
- KONDA / GoFor (Şubat 2024), 2023'te yaşı tutmayan alt grup: CHP 16, AKP 7. Yaklaşık üçte biri kararsız ya da oy kullanmayacak.
- 2023 öncesi: Yöneylem (Mayıs 2022, 18–22 yaş): CHP 36,9; AKP 21,2; HDP 9. KAS Turkish Youth Study 2023 (18–25): CHP 33,8; AKP 7,1; "söylemek istemeyen" 33,6.

**Yeni seçmen sayısı:**

- YSK 2023 istatistiklerinde ilk kez oy kullanacak seçmen 4.918.240 (askı öncesi). <https://www.ysk.gov.tr/doc/dosyalar/docs/14Mayis2023CBSecimIstatistik.pdf>
- 2024 yerel seçimde 1.032.610. Bu yalnızca haber başlıklarında görüldü, sayfa açılmadı.
- 2028 için "≈6,5 milyon" tahmini resmî değil: BUPAR'dan Onur Alp Yılmaz, <https://www.korkusuz.com.tr/2028-de-6-5-milyon-genc-ilk-kez-oy-kullanacak-p28602>.
- Resmî YSK ya da TÜİK projeksiyonu bulunamadı. TÜİK ADNKS tek yaş nüfus tablosundan hesaplanabilir; bu yapılmadı.

---

## 9. Gruplara göre katılım

- **YSK 2023 resmî katılımı (yurt içi, yaş × cinsiyet; aynı YSK PDF'i, s.41).**
  - Yalnızca çizgi grafik var ve sayı etiketi yok. Değerler grafikten okundu (±0,5 puan).
  - En düşük katılım: erkeklerde 18–34 yaş (~80,5) ve kadınlarda 65+ (~81,2).
  - Kadınlarda: 18–34 yaşta ~87,0; 35–64 yaşta ~90,7–90,9.
- **Akarca, Tansel ve Üçdoğruk Birecikli (ERF 2024).**
  - Resmî istatistiklere göre 2011'den beri kadın katılımı erkeklerden 1,4 puan yüksek; bu 65+ dışındaki her yaş grubunda geçerli.
  - Eğitimle ilişki ters U biçiminde (2013 TNSA verisi, 22–49 yaş kadınlar, 2011 seçimi beyanı): eğitimsiz 95,0; 8–9 yıl eğitimde tepe 96,5; 22 yıl eğitimde 93,5.
  - Kaynak: <https://erf.org.eg/app/uploads/2024/03/1711264441_694_552632_erf30_pole_akarca_tansel_152.pdf>
- **Gençlerde beyan edilen katılım:**
  - Arayüz 2026: %74 sandığa gidecek; siyasetle ilgilenmeyenlerde %65.
  - KAS 2023: %79,6. Türkiye Raporu Nisan 2023: %89.
  - KONDA / GoFor 2024'te "oy kullanmaz" diyenler: kadınlarda 13, erkeklerde 17.
- **Güncel genel anketler** grup kırılımı yayımlamıyor. ASAL Kasım 2026'da yalnızca toplam var: "oy kullanmayacak" %13,6.
- KONDA'nın 2023 "oy kullanmayanlar" profili abonelere özel.

---

## 10. Kürt ve Alevi nüfus tahmini kaynakları (yalnızca liste)

Bu konuda asıl toplama başka bir çalışmada yapılıyor. Burada yalnızca kaynaklar listeleniyor:

| Kaynak | Yıl | Düzey | URL |
|---|---|---|---|
| KONDA, "Biz Kimiz? Toplumsal Yapı Araştırması" (n=48.000) | 2006 | 12 bölge (NUTS-1); anadil, etnik köken, mezhep (Alevi dahil) | <https://konda.com.tr/report/97/who-are-we-social-structure-survey> |
| KONDA, "Kürt Meselesini Yeniden Düşünmek" (s.19–20) | 2010 | 12 bölge | <http://www.konda.com.tr/tr/raporlar/2010_12_KONDA_Kurt_Meselesini_Yeniden_Dusunmek.pdf> |
| KONDA, "Toplumsal Hayat Tarzları" | 2008, 2018 | ulusal (2018: Kürt %16, Alevi %5, öz beyan); bölge tablosu raporun tamamında olabilir | <https://konda.com.tr/uploads/2008-04-konda-life-styles-0c57437d49f63363fb59d8299bad2796421e16b8a40bb47c95ed4e5e18f6080f.pdf> |
| S. Mutlu, "Ethnic Kurds in Turkey: A Demographic Study", IJMES 28(4) | 1996 | il (1965 sayımı anadil verisinden) | <https://www.cambridge.org/core/journals/international-journal-of-middle-east-studies/article/abs/ethnic-kurds-in-turkey-a-demographic-study/690C9730D65FA10C4D3D9C30546097CB> |
| S. Mutlu, "Population of Turkey by Ethnic Groups and Provinces", NPT 12 | 1995 | il | <https://www.cambridge.org/core/journals/new-perspectives-on-turkey/article/population-of-turkey-by-ethnic-groups-and-provinces/87A5981CB9F54D31DCD03C58CC54FCA6> |
| IDE-JETRO ekleri (Kürt %, Alevi köy endeksi) | 2003 | il | <https://ir.ide.go.jp/record/28763/files/ZDE200309_005.pdf> |
| P. A. Andrews (ed.), *Ethnic Groups in the Republic of Turkey* | 1989 / 2002 | köy ve ilçe (Alevi köyleri dahil) | kitap, çevrim içi değil |
| 1965 sayımı anadil tabloları (F. Dündar 1999 derlemesi) | 1965 | il, ilçe | URL doğrulanmadı |
| Koç, Hancıoğlu ve Cavlin (TNSA 2003, anadil) | 2008 | ulusal ve 5 bölge | <https://ideas.repec.org/a/kap/poprpr/v27y2008i4p447-457.html> |

İl düzeyinde güvenilir bir Alevi nüfus payı tahmini bulunamadı. Yalnızca köy sayısı gibi dolaylı ölçüler var.

---

## 11. Modelde kullanım için değerlendirme

Bu bölüm siyasi bir yorum değil; verinin elverişliliği üzerine yöntemsel notlar içeriyor.

1. **Geçiş matrisi (2023 → bugün)** en çok kaynağı olan bölünme sonrası kırılım.
   - Ulusal düzeyde "2023 CHP oyunun ne kadarı YENİ, ne kadarı CHP" sorusu için bir aralık veriyor: YENİ 47–79, CHP 5–49.
   - Aralık çok geniş. SAROS'un %49,4'lük değeri ikincil bir kaynaktan geliyor ve doğrulanmadı.
   - Kullanılırsa bir MC belirsizlik parametresi olarak taşınması kaynaklarla uyumlu olur.
   - Bölgeye göre geçiş matrisi yok.
2. **Yaş:** YENİ'nin ileri yaşta yoğunlaştığını iki şirket (Özdemir, BETİMAR) ve ANK-AR'ın nitel açıklaması gösteriyor. CHP'nin yaş profili tek kaynaklı (Özdemir).
   - Yaş profilini coğrafyaya taşımak için il ya da bölge yaş yapısı (TÜİK ADNKS) gerekir. Bu veri bu çalışmada toplanmadı.
3. **Eğitim:** tek kaynak. Kararsızlar dağıtılmamış ve bazı hücreler eksik. Model girdisi olarak zayıf.
4. **Bölge ve il:** bölünme sonrası yalnızca beş il ya da seçim bölgesi değeri var (İzmir, Diyarbakır ×2, İstanbul 2. ve 3. bölge). Bunların üçünde CHP verilmemiş. NUTS-1 tabloları bulunamadı. `oy-modeli-raporu.md` §5.3'teki "bölgesel kırılım yok" tespiti geçerliliğini koruyor.
5. **Kalan CHP'nin coğrafi yoğunlaşması** konusunda doğrudan kanıt yok.
   - Mevcut tek sayılar CHP'nin İzmir'de (%4) ve Diyarbakır'da (%5,4) düşük olduğunu gösteriyor. İzmir CHP'nin 2023'teki en güçlü illerinden biri.
   - Bunlar yalnızca iki il ve iki farklı kaynak. Genelleme yapmaya yetmez.

---

## 12. Boşluklar ve açılamayan kaynaklar

- **KONDA:**
  - Temmuz 2026 barometresi (no. 177; saha 11–12 Temmuz, n=1.895, yüz yüze; "Ekonomik Moral, Erdoğan'ın Karne Notu ve Yeni Parti" bölümü).
  - Ağustos, Eylül (178), Ekim (179) ve Kasım (180) barometreleri.
  - Mayıs'23 "Seçmen Profilleri".
  - Hepsi abonelere özel. KONDA aboneliği bu boşlukların çoğunu kapatabilir: yaşam tarzı, kimlik ve eğitim kırılımları, bölünme öncesi ve sonrası.
- **MetroPOLL:** Türkiye'nin Nabzı Temmuz ve Kasım 2026 tam raporları ücretli.
- **Gündemar:** Ağustos–Ekim 2026 sayfalarında yalnızca grafik görselleri var. Kasım raporu henüz yayımlanmamış.
- **Açılamayan sayfalar:**
  - t24.com.tr'nin tamamı: ANK-AR videosu, CHP tabanı analizi, SAMER galerisi.
  - halktv ("Hangi yaş grubu hangi partiye oy veriyor?", İzmir anketi).
  - medyascope (Aydın Erdem, "YENİ Parti hangi seçmen grubunda zorlanıyor", 31.07.2026; Hatem Ete / Panorama söyleşisi).
  - ege7gun, Yeniçağ 1069444h ve 1074407h (410), haber7 (429).
- **Yalnızca arama özetlerinde görülenler** (CSV'ye girmedi):
  - MetroPOLL Nisan 2026 senaryosu: 2023 CHP seçmeninin %65,8'i Özel'in olası partisi.
  - AREA Ağustos 2026: İYİ, CHP ve DEM seçmenlerinin YENİ'ye "oy verebilirim" oranları.
  - Ank-Ar'ın ters geçiş tablosu.
  - Ank-Ar Kasım 2026: "oy kullanmayacak" %18.
- **Hiç bulunamayanlar:**
  - Bölünme sonrası cinsiyet, meslek, gelir, yaşam tarzı, kimlik, kent/kır ve bölge kırılımları.
  - Alevi kırılımı (herhangi bir dönemde).
  - Bugünkü CHP seçmeninin 2023 kökeni.
  - 2024 yerel seçim → bugün geçiş tablosu.
  - Resmî 2028 yeni seçmen projeksiyonu.

---

## 13. Dosyalar ve CSV şeması

```
docs/arastirma/scripts-kirilim/
  calistir.sh                Vikipedi'yi indirip ayrıştırır, ham CSV'lerle birleştirir
  wiki_secmen_kitleleri.py   tr.wikipedia derleme sayfası -> CSV (oldid=37958285)
  birlestir.py               denetim, kurum adı birleştirme, tekrar ayıklama, olcu sütunu
  cikti/kirilimlar.csv       birleşik tablo (2.578 satır)
  cikti/kapsam.csv           kirilim_turu x dönem (YEP öncesi/sonrası) kaynak sayıları
  cikti/elenen.csv           elenen 437 satır ve nedenleri (tekrar, kapsam dışı, parti beyanı)
  cikti/ham/                 a_ (2025-26 taraması), b_ (2023 + geçiş), c_ (genç/katılım), wiki_
```

Sütunlar: `sirket, saha_bitis, orneklem, kirilim_turu, grup, parti, yuzde, url, olcu, not`. İstenen 8 sütuna `olcu` ve `not` eklendi.

- **kirilim_turu:** yas, egitim, cinsiyet, meslek, kimlik, il, genc, ilk_kez_oy, gecis_2023, gecis_2023_ters, gecis_2023_potansiyel, gecis_belirsiz, 2023_yas, 2023_cinsiyet, 2023_kimlik, 2023_ilk_kez_oy, katilim_yas, katilim_cinsiyet, katilim_egitim.
- **Geçiş satırları:** `grup` = "2023:CHP" gibi 2023 oyu; `parti` = bugünkü tercih.
- **parti:** akp, yep, chp, dem (2023'te YSP), mhp, iyi, zafer, anahtar, yrp, tip, bbp, diger, kararsiz, oy_kullanmadi, katilim, katilmama.
- **"YEP sonrası"** (kapsam.csv'de): saha 24.07.2026 veya sonrası, ya da Temmuz 2026'da YENİ'yi ölçmüş. Gündemar Mayıs ve Rawest Temmuz senaryoları "öncesi" sayıldı.
