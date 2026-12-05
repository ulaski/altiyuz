# Ham veri kaynakları

| Dosya | İçerik | Kaynak | Lisans |
|---|---|---|---|
| `ysk2023/cevre.csv`, `ysk2023/cevre_parti.csv` | 2023 milletvekili seçimi, 87 seçim çevresi: kayıtlı seçmen, oy kullanan, geçerli/geçersiz oy, yurt dışı payı; 25 parti ve bağımsızların çevre ve yurt dışı oyu | YSK 2023/1255 kesin sonuç kararı, Resmî Gazete 30.05.2023 (32206 mük.), https://www.resmigazete.gov.tr/eskiler/2023/05/20230530M1-1.pdf. Taranmış PDF'ten OCR; tutarlılık testleri ve yeniden üretim: `docs/arastirma/scripts-secmen/` | Resmî belge |
| `secmen/sandalye_il.csv` | İl milletvekili sayıları: 2023 ve YSK 2026/109 (ADNKS 31.12.2025); ADNKS 2025 il nüfusu | YSK 2026/109, https://www.ysk.gov.tr/doc/karar/dosya/58015403/2026-109.pdf; büyükşehir bölge sayıları `build_bolgeler.py` içinde | Resmî belge |
| `secmen/secmen_tahmin_2028.csv` | Bölge başına kayıtlı seçmen: 2023 ve 7 Mayıs 2028 tahmini | YSK Seçim İstatistikleri 2020–2024 (kütük serisi) üzerinden hesap; yöntem `docs/arastirma/secmen-verisi-raporu.md` §5 | Türetilmiş |
| `profil/bolge_profili.csv`, `profil/profil_meta.csv` | 87 seçim bölgesinin profili (2018, 2023, 2025): yaş grupları, eğitim, hane büyüklüğü, nüfusun kayıtlı olduğu il, yoğunluk, yükseköğretim öğrencisi, SGK 4/a-4/b-4/c ve emekli payı, SEGE, tarım katma değeri, Kürt nüfus tahminleri; değişken tanımları `profil_meta.csv`'de | TÜİK ADNKS ve Ulusal Eğitim İstatistikleri (MEDAS), SGK İstatistik Yıllıkları, YÖK Tablo 102, Sanayi ve Teknoloji Bakanlığı İl ve İlçe SEGE, Eurostat (TÜİK il GSYH, HİA, doğum), geoBoundaries ADM2 (OSM, ODbL) alanları, Mutlu 1996, 1965 sayımı, KONDA 2006. Üretim `docs/arastirma/scripts-profil/`, rapor `docs/arastirma/bolge-profili-veri-raporu.md` | Resmî istatistik; türetilmiş |
| `secim_sonuclari_2023_2018.csv` | 2023 ve 2018 genel seçim ile cumhurbaşkanlığı sonuçları, ilçe bazında (yüzde) | https://github.com/liberbey/secim-sonuclari | MIT |

Bilinen sorunlar (bkz. `docs/arastirma/oy-modeli-raporu.md`):
- Yurt dışı ve gümrük satırı yok.
- Samsun 19 Mayıs'ın 2018 satırı bozuk ("19-May", geçerli oy 50.059.249).
- Hakkari Derecik'in 2018 verisi yok.
- 2018'deki EYÜP, 2023'te EYÜPSULTAN olarak geçiyor.
- 2023'te CHP'nin İYİ listesinden girdiği 7 il var: Aksaray, Bayburt, Bitlis, Çankırı, Gümüşhane, Muş, Yozgat.

## Vikipedi (`wiki/`)
`pipeline/scripts/fetch_wiki.py` ile indirilen wikitext anlık görüntüleri; revizyon numaraları `wiki/meta.json` dosyasında. İçerik CC BY-SA 4.0.
- `tr_2023_genel_secim.wiki`: "2023 Türkiye genel seçimleri". Bölge bazlı YSK kesin sonuçları ("İllere göre sonuçlar") ve parti bazlı yurt içi/yurt dışı toplamlar ("Tüm sonuçlar").
- `tr_2023_yurt_disi.wiki`, `tr_2023_gumruk.wiki`: Yurt dışı ve gümrük sonuçları, ülke kırılımıyla. Şu an kullanılmıyor.

## Anketler (`anketler/`)
`pipeline/scripts/anket/cek.py` ile indirilen anlık görüntüler; zamanlanmış iş akışı günde iki kez yeniler.
- `wikipedia.wiki`, `wikipedia.json`: Türkçe Vikipedi "Bir sonraki Türkiye genel seçimleri için yapılan anketler" sayfası ve kullanılan revizyon. Vandalizme karşı en az 24 saat önceki revizyon alınır. İçerik CC BY-SA 4.0; yalnızca sayısal veriler kullanılır.
- `siyasetmarkt.json`: siyasetmarkt.com herkese açık `/api/polls` ucu. Vikipedi'de olmayan anketleri tamamlar; aynı anket iki kaynakta varsa Vikipedi kaydı kullanılır. Buradan gelen anketler de arayüzde kayıttaki bağlantıya (yayın ya da siyasetmarkt sayfası) gider; ayrıca genel bir atıf konmaz.

## Harita (`geo/`, git'e eklenmez)
`pipeline/scripts/fetch_geo.sh` ile indirilir.
- `tur_adm2.geojson`: geoBoundaries TUR ADM2 (ilçe), 2021. Kaynağı OpenStreetMap, lisansı **ODbL 1.0**.
- `tur_adm1.geojson`: geoBoundaries TUR ADM1 (il), 2021. Kaynağı OpenStreetMap, lisansı **CC BY-SA 2.0**.
- Uygulamada OSM lisansı gereği "© OpenStreetMap katkıda bulunanlar" ibaresi gösterilmelidir.

## Yurt dışı oyları hakkında doğrulanmış kural
298 sayılı Kanun md. 94/B: her seçim çevresinin geçerli oyu, yurt dışı geçerli oyunun yurt içi geçerli oya oranında (2023'te %3,448) artırılır; bu ek oy partilere yurt dışı oydaki payları oranında bölünür: `yd[p, c] = YD[p] × geçerli[c] / Σ geçerli`. YSK kesin sonuç tablosuyla 1.526 hücrede ±1 oy içinde doğrulandı. Bu kuralla 2023 sonucu 87/87 bölgede ve 600/600 sandalyede birebir yeniden üretiliyor (`pipeline/scripts/build_bolgeler.py`, `src/lib/veri.test.ts`).

Not: Bu dosyanın önceki sürümünde yazan "partinin yurt içi bölge oylarıyla orantılı" kural yanlıştı; sandalyeler iki kuralla da tuttuğu için fark edilmemişti. `docs/arastirma/oy-modeli-raporu.md` yurt dışını "yalnızca barajda sayılan birim" olarak modelliyor; o da yanlış.

## Anket kırılımları (`data/varsayimlar/varsayimlar.json` → `demografi`)
Yaş ve eğitime göre parti oyları; derleme `docs/arastirma/anket-kirilimlari-raporu.md`, tablo `docs/arastirma/scripts-kirilim/cikti/kirilimlar.csv`. Projeksiyonda kullanılanlar:
- Özdemir Araştırma, yaş kırılımı (saha Temmuz 2026): https://www.gazetepencere.com/siyaset/son-anket-yeni-partinin-oy-orani-belli-oldu-iki-parti-baraj-sinirinda-710537h
- Özdemir Araştırma, eğitim kırılımı (Eylül 2026): https://www.yenicaggazetesi.com/ozdemir-arastirma-egitim-seviyesine-gore-secmen-tercihlerini-arastirdi-1084365h.htm

## 2024 yerel seçim, ilçe düzeyi (`yerel2024/`)
`docs/arastirma/scripts-yerel2024/` ile üretilir; rapor `docs/arastirma/yerel2024-veri-raporu.md`.
- `ham/` ve `ilce_tam.csv` git'e eklenmez (`.gitignore`); `docs/arastirma/scripts-yerel2024/` ile yeniden indirilir ve üretilir.
- `ham/ysk/`: YSK Sonuç Bilgi Sistemi'nin herkese açık API'si (https://sonuc.ysk.gov.tr/api/), 31 Mart 2024 Mahalli İdareler Genel Seçimi, dört seçim türü, il başına ilçe ve belde satırları. İndirme 2026-12-05. Resmî veri; açık lisans beyanı yok.
- `ham/ysk_kesin_pdf/`: YSK kesin sonuç PDF'leri (Türkiye geneli, tür başına). Doğrulama için.
- `ham/wikipedia/`: tr.wikipedia "2024 Türkiye yerel seçimleri", revizyon 38677355 (CC BY-SA 4.0). Yalnız Türkiye geneli karşılaştırması için.
- `ilce.csv`, `ilce_tam.csv`, `bolge.csv`, `resmi_ulusal.csv`, `kapsam_parti.csv`, `kucuk_parti_bolge.csv`: türetilmiş tablolar.
- Not: `docs/arastirma/scripts-model/veri/turkeyelections/yerel_secim_2024_il.csv` belediye başkanlığı (YSK tür 2) oylarıdır, meclis oyu değildir (891 hücre birebir aynı).

## 2019 ve 2014 yerel seçimleri, ilçe düzeyi (`yerel2019/`, `yerel2014/`)
`docs/arastirma/scripts-yerel2019/` ile üretilir (2024 betiklerinin seçim kimliği ve parti listesi parametreli kopyaları); kullanım ve geri test: `docs/arastirma/yerel-geri-test-raporu.md`.
- `ham/ysk/`: YSK Sonuç Bilgi Sistemi herkese açık API'si (https://sonuc.ysk.gov.tr/api/). 31 Mart 2019 Mahalli İdareler Genel Seçimi (secim_ID 16400) ve 30 Mart 2014 (secim_ID 11979); dört seçim türü, il başına ilçe ve belde satırları. İndirme 2026-12-05. Resmî veri; açık lisans beyanı yok. İstanbul'un 23 Haziran 2019 yenilemesi (secim_ID 16643) yalnız büyükşehir başkanlığıdır, indirilmedi; meclis oyları 31 Mart'tandır.
- `ham/resmi_gazete/`: YSK kesin sonuç kararları, Resmî Gazete 22.05.2019 sayı 30781 (mükerrer) ekli listeler (https://www.resmigazete.gov.tr/eskiler/2019/05/20190522M1-1.pdf) ve 06.05.2014 sayı 28992 (mükerrer) (https://www.resmigazete.gov.tr/eskiler/2014/05/20140506M1-1.pdf). Taranmış görüntü; Türkiye geneli sayılar elle okunup OCR ile karşılaştırılarak `resmi_ulusal.csv` dosyasına yazıldı (belediye meclisi ve il genel meclisi; 2019'da belediye başkanlığı da). Doğrulama için.
- `ilce.csv`, `ilce_tam.csv`, `bolge.csv`, `kapsam_parti.csv`, `resmi_ulusal.csv`: türetilmiş tablolar; biçim `yerel2024/` ile aynı (`meclis` = büyükşehirde belediye meclisi, diğer illerde il genel meclisi).
- Not: `docs/arastirma/scripts-model/veri/turkeyelections/yerel_secim_2019_il.csv` belediye başkanlığı (YSK tür 2) oylarıdır, meclis oyu değildir (81 il × 5 ana parti = 405 hücre API il toplamlarıyla birebir aynı). Aynı şey `yerel_secim_2014_il.csv` için de geçerli (405/405 hücre 2014 belediye başkanlığı il toplamı).
- 2014'te 970 ilçe var; Sultanhanı (Aksaray), Kemalpaşa (Artvin) ve Derecik (Hakkari) sonradan kuruldu. Üçü de bölünmemiş illerde olduğundan bölge toplamı etkilenmez.
