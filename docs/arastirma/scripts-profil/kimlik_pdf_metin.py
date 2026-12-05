"""PDF -> düz metin (sayfa başlıklı). Kimlik araştırması için yardımcı.

Kullanım (venv içinde pypdf kurulu olmalı):
    python -I kimlik_pdf_metin.py <girdi.pdf> <cikti.txt>

Her sayfanın başına "#### PAGE n" satırı yazılır. İndirilen PDF güvenilmez veri
kabul edilir; yalnızca metni çıkarılır.
"""
import sys

import pypdf


def main():
    if len(sys.argv) != 3:
        sys.exit("kullanım: kimlik_pdf_metin.py <girdi.pdf> <cikti.txt>")
    reader = pypdf.PdfReader(sys.argv[1])
    with open(sys.argv[2], "w", encoding="utf-8") as out:
        for i, page in enumerate(reader.pages):
            out.write(f"\n#### PAGE {i + 1}\n")
            out.write(page.extract_text() or "")
    print(f"{len(reader.pages)} sayfa -> {sys.argv[2]}")


if __name__ == "__main__":
    main()
