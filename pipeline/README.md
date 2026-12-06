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
| `scripts/build_bolgeler.py` | `public/data/bolgeler.json` | 87 bölgenin 2023 yurt içi oyları (YSK 2023/1255), yurt dışı oyları, kayıtlı seçmen ve oy kullanan (2023), bir sonraki seçimin seçmen tahmini ve sandalyeleri (YSK 2026/109), NUTS-1. Bölge profili özeti (2025), benzer bölgeler ve aday gösterilmeyen bölgelerde gizli oy tahmini (`scripts/profil.py`, `data/raw/profil/`). 2024 meclis oyu ve DEM'in 2024 meclis / 2023 genel oranı (`scripts/yerel.py`, `data/raw/yerel2024/`). 2023 sonucunu 298 md. 94/B yurt dışı kuralıyla resmî sonuçla karşılaştırarak doğrular (87/87) |
| `scripts/build_harita.mjs` | `public/data/harita.topo.json` | İlçe sınırlarından 87 seçim bölgesi, sadeleştirilmiş TopoJSON (~80 KB) |

Ortak tanımlar `secim_bolgeleri.json` dosyasında: büyükşehirlerin ilçe → seçim bölgesi eşlemesi ve NUTS-1 bölgeleri.

Python betikleri `-I` (izole mod) ile çalıştırılır; indirilen dosyalar yalnızca ayrıştırılır.

## Anket ortalaması (`scripts/anket/`)

```sh
npm run anket           # kaynakları indir, ortalamayı yeniden hesapla
npm run test:pipeline   # ayrıştırıcı ve ortalama testleri
python3 -I pipeline/scripts/anket/anket.py --bugun 2026-12-05   # yerel ham veriden, belirli bir gün için
```

| Modül | Görev |
|---|---|
| `cek.py` | Vikipedi anket sayfasını MediaWiki API'siyle (en az 24 saatlik revizyon) ve ikincil kaynağı indirir |
| `wikitable.py`, `ayristir.py` | Tabloyu ayrıştırır. Sütun başlıkları beklenenden farklıysa `BicimHatasi` verir ve hiçbir dosya yazılmaz |
| `sirketler.py` | Şirket adlarını tek anahtara indirir (takma adlar, iç anketler) |
| `birlestir.py` | İki kaynağı birleştirir (aynı şirketin −3…+10 gün içindeki anketi tek sayılır, Vikipedi önceliklidir), `data/anketler/elle.json` düzeltmelerini uygular, kırılmadan önceki anketleri atar, değerleri doğrular |
| `ortala.py` | Ağırlık = şirket puanı × √örneklem × 1/√(şirketin anket sayısı). Ev etkileri tüm şirketlerin puan ağırlıklı ortalamasına göre, büzüşmeyle tahmin edilir. Yerel düzey Kalman süzgeci + RTS düzleştirici |
| `anket.py` | Hepsini çalıştırır, çıktıları ve PR özetini yazar |

Çıktılar:
- `data/anketler/ozet.json`: güncel ortalama (onda bire yuvarlı, toplam 100). Projeksiyonun girdisi; derlemeye gömülür.
- `public/data/anketler.json`: günlük eğilim, son anketler, şirket ev etkileri. Arayüz ayrıca yükler.

Elle müdahale `data/anketler/elle.json` ile yapılır: bir anketi dışlama (`dislamalar`), değer düzeltme (`duzeltmeler`), kaynaklarda olmayan anket ekleme (`eklemeler`; yayın bağlantısıyla, ör. şirketin tweet'i ya da haber). Elle eklenen anket sonradan Vikipedi ya da siyasetmarkt'a girerse iki kez sayılmaz: kaynaktaki kayıt kullanılır ve PR özetinde elle kaydın silinebileceği yazılır. Şirket puanları `data/anketler/sirket_puanlari.csv` dosyasındadır (bkz. `docs/arastirma/anket-raporu.md`).

### Zamanlanmış güncelleme
`.github/workflows/anketler.yml` günde iki kez (06:00 ve 18:00 TSİ) çalışır. Anket listesi değişmediyse hiçbir şey yapmaz. Değiştiyse testleri çalıştırır, sonucu `anket-guncelleme` dalına yazar ve PR açar ya da açık PR'ı günceller. Yeni ortalamayla tahminin günlük kaydı da hesaplanır (`npm run gecmis:kaydet` → `public/data/gecmis.json`) ve aynı PR'a girer; özeti PR açıklamasının sonundadır. Paylaşım önizleme görseli de yeni kayıtla yeniden çizilir (`npm run og` → `public/og.png`). PR açıklamasında yeni anketler, ortalamadaki farklar ve "Gözden geçir" uyarıları (kaybolan anket, 1 puandan büyük oynama, bilinmeyen şirket, toplamı tutmayan anket) yer alır. Birleştirme elle yapılır.

Depo ayarı: Settings → Actions → General → Workflow permissions → "Allow GitHub Actions to create and approve pull requests" açık olmalı.
