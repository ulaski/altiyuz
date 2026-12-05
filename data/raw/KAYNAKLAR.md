# Ham veri kaynakları

| Dosya | İçerik | Kaynak | Lisans |
|---|---|---|---|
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
YSK, her partinin yurt dışı ve gümrük oylarını o partinin yurt içi bölge oylarıyla orantılı olarak seçim bölgelerine ekler. Sandalyeler bu toplam üzerinden dağıtılır. Vikipedi'deki bölge tablosunun toplamı genel toplama (54.442.588) eşittir. Bu kuralla 2023 sonucu 87/87 bölgede ve 600/600 sandalyede birebir yeniden üretiliyor. Bkz. `pipeline/scripts/build_bolgeler.py` ve `src/lib/veri.test.ts`.

Not: `docs/arastirma/oy-modeli-raporu.md` yurt dışını "sandalye seçmeyen, yalnızca barajda sayılan birim" olarak modelliyor. Bu yaklaşım yanlış; yukarıdaki kural geçerli.
