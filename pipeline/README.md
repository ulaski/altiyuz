# Veri hazırlama

Betikler ham veriyi (`data/raw/`) okuyup uygulamanın kullandığı JSON dosyalarını `public/data/` altına yazar.

```sh
npm run data:fetch   # Vikipedi wikitext + geoBoundaries sınırları (yalnızca güncellerken)
npm run data:build   # bolgeler.json + harita.topo.json
```

| Betik | Çıktı | Açıklama |
|---|---|---|
| `scripts/fetch_wiki.py` | `data/raw/wiki/*.wiki` | 2023 sonuç sayfalarının wikitext anlık görüntüsü |
| `scripts/fetch_geo.sh` | `data/raw/geo/*.geojson` | İl ve ilçe sınırları (git'e eklenmez) |
| `scripts/build_bolgeler.py` | `public/data/bolgeler.json` | 87 bölgenin 2023 yurt içi oyları, yurt dışı oyları, sandalyeler, NUTS-1. 2023 sonucunu resmî sonuçla karşılaştırarak doğrular |
| `scripts/build_harita.mjs` | `public/data/harita.topo.json` | İlçe sınırlarından 87 seçim bölgesi, sadeleştirilmiş TopoJSON (~80 KB) |

Ortak tanımlar `secim_bolgeleri.json` dosyasında: büyükşehirlerin ilçe → seçim bölgesi eşlemesi ve NUTS-1 bölgeleri.

Python betikleri `-I` (izole mod) ile çalıştırılır; indirilen dosyalar yalnızca ayrıştırılır.
