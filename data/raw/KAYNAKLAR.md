# Ham veri kaynakları

| Dosya | İçerik | Kaynak | Lisans |
|---|---|---|---|
| `ysk2023/cevre.csv`, `ysk2023/cevre_parti.csv` | 2023 milletvekili seçimi, 87 seçim çevresi: kayıtlı seçmen, oy kullanan, geçerli/geçersiz oy, yurt dışı payı; 25 parti ve bağımsızların çevre ve yurt dışı oyu | YSK 2023/1255 kesin sonuç kararı, Resmî Gazete 30.05.2023 (32206 mük.), https://www.resmigazete.gov.tr/eskiler/2023/05/20230530M1-1.pdf. Taranmış PDF'ten OCR; tutarlılık testleri ve yeniden üretim: `docs/arastirma/scripts-secmen/` | Resmî belge |
| `secmen/sandalye_il.csv` | İl milletvekili sayıları: 2023 ve YSK 2026/109 (ADNKS 31.12.2025); ADNKS 2025 il nüfusu | YSK 2026/109, https://www.ysk.gov.tr/doc/karar/dosya/58015403/2026-109.pdf; büyükşehir bölge sayıları `build_bolgeler.py` içinde | Resmî belge |
| `secmen/secmen_tahmin_2028.csv` | Bölge başına kayıtlı seçmen: 2023 ve 7 Mayıs 2028 tahmini | YSK Seçim İstatistikleri 2020–2024 (kütük serisi) üzerinden hesap; yöntem `docs/arastirma/secmen-verisi-raporu.md` §5 | Türetilmiş |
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
