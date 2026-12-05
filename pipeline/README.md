# Veri hazırlama

Python betikleri ham veriyi (`data/raw/`) ve varsayımları (`data/varsayimlar/`) okuyup uygulamanın kullandığı JSON dosyalarını `public/data/` altına yazar.

Planlanan çıktılar (Faz 1):
- `bolgeler.json`: 87 seçim bölgesi, sandalye sayıları, NUTS-1 bölgesi, 2023 taban oy payları, geçerli oy.
- `harita.topo.json`: 87 bölgelik sadeleştirilmiş TopoJSON.
- `anketler.json`: anket ortalaması ve ham anketler (Faz 4).

Betikler `python3 -I pipeline/scripts/<betik>.py` ile çalıştırılır.
