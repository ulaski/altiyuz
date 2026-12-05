# Varsayım değişiklik günlüğü

Projeksiyonun varsayımlarında (partiler, ittifaklar, olaylar, baraj) yapılan her değişiklik buraya tarih ve gerekçesiyle yazılır. En yeni kayıt en üstte.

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
