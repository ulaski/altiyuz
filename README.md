# Altıyüz

TBMM milletvekili genel seçimi için sandalye projeksiyonu ve simülatörü.

- **Altıyüz Projeksiyonu:** Anket ortalaması (şirket isabetine göre ağırlıklı, ev etkisi düzeltilmiş Kalman) ve Monte Carlo ile güncel sandalye tahmini.
- **Kendi Simülasyonun:** Oy oranlarını, ittifakları ve barajı değiştirerek kendi senaryonu kur, projeksiyonla karşılaştır, linkle paylaş.

## Model özeti
- 600 sandalye, 87 seçim bölgesi, bölge bazında D'Hondt.
- %7 ülke barajı. İttifak yalnızca barajda sayılır; sandalyeler partilerin kendi oyuna göre dağıtılır (7393 sayılı Kanun, 2022).
- Ulusal oyların bölgelere yansıtılması: geçiş (akış) modeli, 2023 tabanı.
- Belirsizlik: katmanlı log-odds Monte Carlo (ulusal, hükümet bloğu, NUTS-1, seçim bölgesi).

Ayrıntılar: `docs/arastirma/`.

## Klasörler
| Klasör | İçerik |
|---|---|
| `src/engine/` | Hesap motoru (TypeScript): D'Hondt, baraj, geçiş modeli, Monte Carlo |
| `src/workers/` | Web Worker'lar (Monte Carlo) |
| `src/ui/` | Svelte arayüzü |
| `pipeline/` | Veri hazırlama (Python): ham veriden `public/data/*.json` üretir |
| `data/raw/` | Ham veri kaynakları |
| `data/anketler/` | Anket ortalaması girdileri: şirket puanları, elle düzeltmeler, güncel özet |
| `data/varsayimlar/` | Partiler, ittifaklar, olaylar. Siyasi gelişmelerde güncellenen dosya |
| `public/data/` | Uygulamanın okuduğu üretilmiş veri |
| `docs/arastirma/` | Model ve anket araştırma raporları |

## Geliştirme
```sh
npm install
npm run dev     # yerel sunucu
npm test        # testler
npm run build   # üretim derlemesi
npm run anket   # anket ortalamasını yeniden hesapla (bkz. pipeline/README.md)
```

Anket ortalaması GitHub Actions ile günde iki kez güncellenir ve PR olarak gelir.
