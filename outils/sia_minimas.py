"""Robot des minimas SIA.

Télécharge les cartes d'approche aux instruments (IAC) de l'eAIP France du cycle
AIRAC en vigueur, lit le tableau des minimas par OCR et écrit minimas.json,
que l'appli charge dès qu'un aérodrome est saisi.

Les PDF du SIA n'ont pas de texte exploitable (polices sans correspondance
Unicode), d'où l'OCR. Les valeurs lues sont contrôlées (cohérence altitude /
hauteur, pas de 50 m) ; celles qui paraissent douteuses sont signalées.

Usage : python3 sia_minimas.py [LFML LFMV ...]   (sans argument : tous les terrains)
"""
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

BASE = "https://www.sia.aviation-civile.gouv.fr/media/dvd"
REF = datetime.date(2026, 11, 26)  # un cycle AIRAC connu
MOIS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
SORTIE = os.environ.get("SORTIE", "minimas.json")
CATS = "ABCDE"


def get(url, essais=3):
    for i in range(essais):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (preparation-vols)"})
            return urllib.request.urlopen(req, timeout=90).read()
        except urllib.error.HTTPError:
            raise
        except Exception:
            if i == essais - 1:
                raise
            time.sleep(3)


def racine_eaip():
    """Dossier eAIP du cycle en vigueur (ou du précédent s'il n'est pas encore publié)."""
    c = REF + datetime.timedelta(days=28 * ((datetime.date.today() - REF).days // 28))
    for d in (c, c - datetime.timedelta(days=28)):
        r = f"{BASE}/eAIP_{d.day:02d}_{MOIS[d.month - 1]}_{d.year}/FRANCE/AIRAC-{d.isoformat()}/html/eAIP/"
        try:
            get(r + "FR-AD-2.LFPG-fr-FR.html", essais=1)
            return d, r
        except Exception as e:
            print("Cycle indisponible", d, e)
    raise SystemExit("Aucun cycle AIRAC trouvé sur le site du SIA")


def liste_terrains(r):
    for page in ("FR-menu-fr-FR.html", "FR-AD-1.3-fr-FR.html", "FR-AD-0.6-fr-FR.html"):
        try:
            h = get(r + page).decode("utf-8", "replace")
        except Exception:
            continue
        codes = sorted(set(re.findall(r"AD-2\.(LF[A-Z]{2})", h)))
        if codes:
            print(f"{len(codes)} terrains trouvés dans {page}")
            return codes
    raise SystemExit("Liste des terrains introuvable")


def cartes_iac(r, ad):
    h = get(r + f"FR-AD-2.{ad}-fr-FR.html").decode("utf-8", "replace")
    liens = sorted(set(re.findall(rf'href="(Cartes/{ad}/AD_2_{ad}_IAC_[^"]+\.pdf)"', h)))
    noms = {l.rsplit("/", 1)[1][:-4] for l in liens}
    if os.environ.get("DEBUG"):
        print(ad, "toutes les IAC :", [l.rsplit("/", 1)[1] for l in liens], flush=True)
    retenus = []
    for l in liens:
        n = l.rsplit("/", 1)[1][:-4]
        if "_INA_" in n:
            continue  # approches initiales : pas de minimas
        if n + "_MINIMA" in noms:
            continue  # les minimas sont sur la planche dédiée
        retenus.append(l)
    return retenus


def ocr(pdf, bas=True):
    """OCR à 300 dpi ; pour une carte IAC, seule la moitié basse (tableau des minimas) est lue."""
    with tempfile.TemporaryDirectory() as t:
        p = os.path.join(t, "c.pdf")
        open(p, "wb").write(pdf)
        cmd = ["pdftoppm", "-r", "300", "-png", "-singlefile"]
        if bas:
            info = subprocess.run(["pdfinfo", p], capture_output=True, text=True).stdout
            m = re.search(r"Page size:\s*([\d.]+) x ([\d.]+)", info)
            if m:
                w, h = (float(x) * 300 / 72 for x in m.groups())
                cmd += ["-x", "0", "-y", str(int(h * 0.5)), "-W", str(int(w) + 1), "-H", str(int(h * 0.5) + 1)]
        subprocess.run(cmd + [p, os.path.join(t, "c")], check=True)
        out = subprocess.run(["tesseract", os.path.join(t, "c.png"), "-", "--psm", "4"],
                             capture_output=True, text=True, check=True).stdout
    return out


COL = re.compile(r"LNAV\s*[-/]\s*VNAV|LPV|GLS|ILS|PAR|LNAV|LOC|VOR|NDB|TACAN|SRA|RNP|MVL|Circling|VPT", re.I)
TYPE = {"LPV": "B", "LNAV/VNAV": "B", "ILS": "B", "GLS": "B", "PAR": "B",
        "RNP": "B", "LNAV": "A", "LOC": "A", "VOR": "A", "NDB": "A", "TACAN": "A", "SRA": "A",
        "MVL": "C", "VPT": "V"}
LIGNE = re.compile(r"^(?:\d+(?:[.,]\d)?\s*%\s*)?\W{0,3}([A-E])\s*[|\]\)}:;.,]*\s+(.*)$")
TRIPLE = re.compile(r"(\d{2,5})\s*[\(\[{]\s*(\d{2,5})\s*[\)\]}]?[\s|\]\)}.,;:—_-]{0,6}(\d{3,4})")


def colonnes(lignes, nom):
    if "_VPT" in nom:
        return ["VPT"]
    meilleur = []
    for l in lignes:
        if LIGNE.match(l) and TRIPLE.search(l):
            break
        cols = []
        for m in COL.finditer(l):
            k = m.group(0).upper().replace(" ", "").replace("-", "/")
            k = "MVL" if k == "CIRCLING" else k
            if cols and cols[-1] == k:
                continue
            cols.append(k)
        if len(cols) >= len(meilleur) and cols:
            meilleur = cols
    return meilleur


def lire_minimas(texte, nom):
    lignes = [l.strip() for l in texte.splitlines() if l.strip()]
    cols = colonnes(lignes, nom)
    vus = {}
    for l in lignes:
        m = LIGNE.match(l)
        if not m or m.group(1) in vus:
            continue
        triples = [tuple(int(x) for x in t) for t in TRIPLE.findall(m.group(2))]
        if triples:
            vus[m.group(1)] = triples
    if not vus:
        return []
    n = max(len(v) for v in vus.values())
    if not cols:
        cols = ["?"] * n
    procs = []
    for i in range(min(n, len(cols) if cols[0] != "VPT" else 1)):
        ligne = {c: v[i] for c, v in vus.items() if len(v) > i}
        if not ligne:
            continue
        ecart = Counter(a - h for a, h, _ in ligne.values()).most_common(1)[0][0]
        m, doute = {}, []
        for c in CATS:
            if c not in ligne:
                continue
            a, h, v = ligne[c]
            if a - h != ecart:
                doute.append(c)
                prev = [m[x]["h"] for x in CATS if x in m]
                if prev and h < prev[-1] or h > a:
                    h = a - ecart
            if v % 50 or v < 350 or v > 9000 or abs(v - h) <= 20:
                # visibilité illisible ou cellule fusionnée avec la ligne du dessus
                doute.append(c)
                prev = [m[x]["v"] for x in CATS if x in m]
                if not prev:
                    continue
                v = prev[-1]
            m[c] = {"h": h, "v": v}
        if len(cols) != n and cols[0] != "VPT":
            doute = list(m)  # colonnes mal reconnues : tout est à vérifier
        if m:
            procs.append({"col": cols[i], "m": m, "doute": sorted(set(doute))})
    return procs


def nom_procedure(fichier, col):
    n = fichier.rsplit("/", 1)[1][:-4]
    n = re.sub(r"^AD_2_LF[A-Z]{2}_IAC_", "", n).replace("_MINIMA", "")
    rwy = re.match(r"(RWY[0-9LRC-]*)_?(.*)$", n)
    piste, reste = (rwy.group(1), rwy.group(2)) if rwy else ("", n)
    reste = reste.replace("FNA_", "").replace("_", " ").strip()
    nom = " ".join(x for x in (piste, reste) if x)
    return nom if col in ("?", "VPT") else f"{nom} - {col}"


def traiter(args):
    r, ad = args
    res, err = [], []
    try:
        cartes = cartes_iac(r, ad)
    except Exception as e:
        return ad, [], [f"{ad} : page AD 2 illisible ({e})"]
    for c in cartes:
        try:
            texte = ocr(get(r + urllib.parse.quote(c)), bas=not c.endswith("_MINIMA.pdf"))
            if os.environ.get("DEBUG"):
                print("=" * 10, c, "\n" + "\n".join(texte.splitlines()[-60:]), flush=True)
            for p in lire_minimas(texte, c):
                if p["col"] == "?" and "_VPT" not in c:
                    err.append(f"{c} : colonne non identifiée")
                t = TYPE.get(p["col"], "V" if "_VPT" in c else "A")
                d = {"n": nom_procedure(c, p["col"]), "t": t, "m": p["m"], "carte": r + c}
                if p["doute"]:
                    d["doute"] = p["doute"]
                res.append(d)
        except Exception as e:
            err.append(f"{c} : {e}")
    print(ad, len(cartes), "cartes,", len(res), "procédures", flush=True)
    return ad, res, err


def main():
    cycle, r = racine_eaip()
    ancien = {}
    if os.path.exists("minimas.json"):
        ancien = json.load(open("minimas.json", encoding="utf-8"))
    terrains = sys.argv[1:] or liste_terrains(r)
    if os.environ.get("SHARD"):  # découpage en lots traités en parallèle : "i/n"
        i, n = map(int, os.environ["SHARD"].split("/"))
        terrains = terrains[i::n]
    if os.environ.get("SOUS_LOT"):  # redécoupage d'un lot trop long : "j/m"
        j, m = map(int, os.environ["SOUS_LOT"].split("/"))
        terrains = terrains[j::m]
    if ancien.get("airac") == cycle.isoformat() and not sys.argv[1:] and not os.environ.get("FORCER"):
        print("Cycle", cycle, "déjà traité, rien à faire")
        return
    ad, erreurs = {}, []
    with ThreadPoolExecutor(max_workers=4) as ex:
        for code, res, err in ex.map(traiter, [(r, a) for a in terrains]):
            if res:
                ad[code] = res
            erreurs += err
    out = {"airac": cycle.isoformat(), "genere": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
           "source": r, "ad": dict(sorted(ad.items())), "erreurs": erreurs}
    json.dump(out, open(SORTIE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(ad)} terrains, {sum(len(v) for v in ad.values())} procédures, {len(erreurs)} erreurs")
    for e in erreurs[:50]:
        print("ERREUR", e)


def fusion(parties):
    """Assemble les lots en un seul minimas.json."""
    ad, erreurs, base = {}, [], None
    ancien = json.load(open("minimas.json", encoding="utf-8")) if os.path.exists("minimas.json") else {}
    for f in parties:
        d = json.load(open(f, encoding="utf-8"))
        base = base or d
        ad.update(d["ad"])
        erreurs += d["erreurs"]
    if not base:
        print("Aucun lot à fusionner")
        return
    if ancien.get("airac") == base["airac"]:  # même cycle : on garde les terrains non retraités
        ad = {**ancien.get("ad", {}), **ad}
    out = {**base, "ad": dict(sorted(ad.items())), "erreurs": erreurs}
    json.dump(out, open(SORTIE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(ad)} terrains, {sum(len(v) for v in ad.values())} procédures, {len(erreurs)} erreurs")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--fusion"]:
        fusion(sys.argv[2:])
    else:
        main()
