# «الأسرار الستة للإدارة الناجحة»: from PDF to the site's text pages

The PDF's text layer stores Arabic in visual order with split glyphs, so the generic
`book_contents.py` output was not readable. These scripts rebuild it (run from one folder holding the PDF):

1. `python3 g6_build_json.py BOOK.pdf toc.txt g6.json figs/` — lines reordered right-to-left from glyph positions (`rtl_extract.py`), tables via PyMuPDF, figures cropped.
2. `python3 g6_final.py g6_final.json` — ligature/parenthesis repairs (`g6_clean.py`), table row merging, references and toolkit cleaned.
3. Convert the kept figures to WebP into `tools/content/books/six-secrets-of-successful-management-figs/` and write the JSON to `tools/content/books/six-secrets-of-successful-management.json` (banner images, width ≥ 1040 px, and the award photo are skipped).

The Excel companion is built by `../g6_toolkit_xlsx.py`. Pages are rendered by `tools/book_text.py`.
