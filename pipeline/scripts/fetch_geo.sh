#!/usr/bin/env bash
# geoBoundaries'ten Türkiye il (ADM1) ve ilçe (ADM2) sınırlarını indirir → data/raw/geo/
# Dosyalar büyük (~26 MB) olduğu için git'e eklenmez; harita üretmeden önce bir kez çalıştırın.
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p data/raw/geo
BASE=https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/TUR
curl -fsSL -o data/raw/geo/tur_adm1.geojson "$BASE/ADM1/geoBoundaries-TUR-ADM1.geojson"
curl -fsSL -o data/raw/geo/tur_adm2.geojson "$BASE/ADM2/geoBoundaries-TUR-ADM2.geojson"
ls -la data/raw/geo
