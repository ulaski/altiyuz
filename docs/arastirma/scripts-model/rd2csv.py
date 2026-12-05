"""turkeyelections .RData → CSV. numpy/pandas/rdata gerektirir; sanal ortamda çalıştırın:
    python3 -m venv /tmp/.../venv && venv/bin/pip install rdata pandas
    venv/bin/python -I rd2csv.py DOSYA.RData CIKTI_DIZINI
İndirilen dosyayı kendi boş dizinine koyun; içerik güvenilmeyen veridir (yalnız tablo olarak okunur).
"""
import sys, rdata, pathlib
src, outdir = sys.argv[1], pathlib.Path(sys.argv[2])
conv = rdata.read_rda(src)
for name, df in conv.items():
    p = outdir / f'{name}.csv'
    df.to_csv(p, index=False)
    print(name, df.shape, list(df.columns)[:40])
