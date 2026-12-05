# Varsayım değişiklik günlüğü

Projeksiyonun varsayımlarında (partiler, ittifaklar, olaylar, baraj) yapılan her değişiklik buraya tarih ve gerekçesiyle yazılır. En yeni kayıt en üstte.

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
