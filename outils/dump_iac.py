"""Exploration : affiche le texte (avec positions) de quelques cartes IAC."""
import sys, io, urllib.request, pdfplumber
R = "https://www.sia.aviation-civile.gouv.fr/media/dvd/eAIP_26_NOV_2026/FRANCE/AIRAC-2026-11-26/html/eAIP/Cartes/"
for nom in sys.argv[1:]:
    u = R + nom
    data = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    print("=" * 20, nom, len(data))
    with pdfplumber.open(io.BytesIO(data)) as pdf:
        for i, p in enumerate(pdf.pages):
            print("--- page", i, p.width, p.height)
            print(p.extract_text(layout=False))
            for t in p.find_tables():
                print("TABLE", t.bbox)
                for row in t.extract():
                    print("  ROW", row)
