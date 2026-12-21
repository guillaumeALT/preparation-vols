"""Exploration : liste les liens de la page AD 2 d'un terrain dans l'eAIP du SIA."""
import re, sys, datetime, urllib.request
BASE = "https://www.sia.aviation-civile.gouv.fr/media/dvd"
REF = datetime.date(2026, 11, 26)
MOIS = ["JAN","FEB","MAR","APR","MAY","JUN","JUL","AUG","SEP","OCT","NOV","DEC"]
def cycle(d):
    n = (d - REF).days // 28
    return REF + datetime.timedelta(days=28 * n)
def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=60).read()
c = cycle(datetime.date.today())
for d in (c, c - datetime.timedelta(days=28)):
    racine = f"{BASE}/eAIP_{d.day:02d}_{MOIS[d.month-1]}_{d.year}/FRANCE/AIRAC-{d.isoformat()}/html/eAIP/"
    u = racine + f"FR-AD-2.{sys.argv[1]}-fr-FR.html"
    try:
        h = get(u).decode("utf-8", "replace")
        print("OK", u, len(h))
        for l in sorted(set(re.findall(r'href="([^"]+)"', h))):
            print("LIEN", l)
        break
    except Exception as e:
        print("ERREUR", u, e)
