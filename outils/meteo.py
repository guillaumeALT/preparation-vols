"""Robot météo : TAF et METAR des terrains français (aviationweather.gov) -> meteo.json.

Le site ne permet pas la lecture directe depuis une page web, d'où ce relais.
Pour chaque groupe du TAF, on précalcule la visibilité (m) et le plafond (ft,
1re couche BKN/OVC ou visibilité verticale) ; l'appli prend ensuite la valeur
la plus défavorable dans la fenêtre utile.
"""
import datetime, json, urllib.request

API = "https://aviationweather.gov/api/data/"
BBOX = "41,-5.5,51.5,10"  # France métropolitaine et Corse


def get(q):
    req = urllib.request.Request(API + q, headers={"User-Agent": "preparation-vols"})
    return json.loads(urllib.request.urlopen(req, timeout=60).read() or b"[]")


def vis_m(v):
    if v in (None, ""):
        return None
    if isinstance(v, str):
        if v.endswith("+"):
            return 10000
        v = float(v)
    return 10000 if v >= 6 else int(round(v * 1609.34 / 50.0)) * 50


def plafond(g):
    bases = [c["base"] for c in g.get("clouds") or [] if c.get("cover") in ("BKN", "OVC", "OVX") and c.get("base") is not None]
    if g.get("vertVis"):
        bases.append(g["vertVis"])
    return min(bases) if bases else None


def main():
    taf, metar = {}, {}
    for t in get(f"taf?bbox={BBOX}&format=json"):
        code = t.get("icaoId", "")
        if not code.startswith("LF"):
            continue
        fc = t.get("fcsts") or []
        groupes = []
        for i, g in enumerate(fc):
            fin = g["timeTo"]
            # les conditions d'avant un BECMG durent jusqu'à la fin de la transition
            for h in fc[i + 1:]:
                if h.get("fcstChange") == "BECMG" and h["timeFrom"] <= fin and h.get("timeBec"):
                    fin = max(fin, h["timeBec"])
            groupes.append({"de": g["timeFrom"], "a": fin, "type": g.get("fcstChange") or "",
                            "prob": g.get("probability"), "vis": vis_m(g.get("visib")), "plaf": plafond(g)})
        taf[code] = {"brut": t.get("rawTAF", ""), "emis": t.get("issueTime", ""), "groupes": groupes}
    for m in get(f"metar?bbox={BBOX}&format=json"):
        if m.get("icaoId", "").startswith("LF"):
            metar[m["icaoId"]] = m.get("rawOb", "")
    out = {"genere": datetime.datetime.utcnow().strftime("%Y-%m-%dT%H:%MZ"), "taf": taf, "metar": metar}
    json.dump(out, open("meteo.json", "w", encoding="utf-8"), ensure_ascii=False)
    print(len(taf), "TAF,", len(metar), "METAR")


if __name__ == "__main__":
    main()
