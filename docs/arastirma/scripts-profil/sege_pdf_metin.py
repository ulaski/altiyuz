"""SEGE PDF'lerinden sayfa sayfa metin çıkarır (ayrıştırma ara adımı).
pypdf içerik akışı sırasıyla okur; SEGE-2017 PDF'lerinde üst üste binmiş
sayfa katmanları pdfplumber'da karakter karışmasına yol açtığı için pypdf seçildi.
Kullanım: python -I sege_pdf_metin.py <pdf> <cikti.txt>"""
import sys
from pypdf import PdfReader
pdf, out = sys.argv[1], sys.argv[2]
r = PdfReader(pdf)
with open(out, "w", encoding="utf-8") as f:
    for i, pg in enumerate(r.pages, 1):
        f.write(f"\n=====PAGE {i}=====\n")
        try:
            f.write(pg.extract_text() or "")
        except Exception as e:
            f.write(f"[HATA {e}]")
