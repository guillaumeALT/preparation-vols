# Fiche minimas IFR : contenu des cases (réponses de Guillaume)

1. AERODROME DE DEPART : code OACI du départ saisi dans l'appli (validé).
2. SID prévu : SID reprise de la route ForeFlight (donc remplie lors de la préparation du dossier par Claude, pas par l'appli hors ligne).
3. Minimas décollage Visi/RVR : visibilité/RVR mini de décollage publiée pour le départ (carte d'aérodrome SIA).
4. H mini OEI : champ à remplir à la main.
5. MTO à l'ETD Visi/RVR : visibilité prévue au départ à l'ETD, lue dans le TAF du départ.
6. MTO à l'ETD Plafond : plafond prévu à l'ETD (1re couche BKN/OVC, ft), TAF du départ.
   Règle couleur : cadre MTO encadré en VERT si minimas ≤ MTO respecté ; en ROUGE si aucun TAF au départ. (Cas inégalité non respectée : à confirmer, rouge supposé.)
7. AERODROME DGMT DEPART : code OACI du dégagement au départ saisi (vide si aucun).
10-11. MTO dgmt départ Visi/RVR et Plafond : TAF du dégagement au départ, ETA = ETD + 30 min, fenêtre ± 1 h. Même règle couleur (vert si respecté, rouge si pas de TAF / non respecté).
8-9. Minimas Approche dgmt départ (Visi/RVR, Plafond) : menu déroulant dans le cadre « Minimas approche » pour choisir la procédure d'approche du terrain de dégagement ; minimas remplis automatiquement selon la procédure et la catégorie avion.
APPLI DE SAISIE : ajouter « Catégorie avion » (A, B, C, D, E).
Point ouvert : source des minimas par procédure (cartes SIA) ; hors ligne, il faut une base de données des procédures.
12. APP prévue A/D DE DEST : menu déroulant des procédures d'approche de la destination.
13-14. Minimas approche destination : minimas publiés de la procédure (case 12) selon la catégorie, non majorés ; plafond = DH/MDH. (Proposé, pas d'objection.)
DGMT 1 et 2 (cases 17-26) : APP prévue = menu déroulant ; minimas MAJORÉS :
  - DH/MDH < 250 ft : +200 ft, RVR +800 m
  - DH/MDH > 250 ft : +400 ft, RVR +1500 m
  - Circling ou VPT : MDH +400 ft, VISI +1500 m
  Points à confirmer : cas = 250 ft ; planchers NCO de la fiche (1500 m / 3000 m / 5000 m).
  -> 250 ft exactement : +400 ft / +1500 m (règle : DH/MDH ≥ 250 ft).
APPLI DE SAISIE : ajouter menu déroulant « Exploitation : CAT ou NCO ».
  -> Planchers NCO (type B ≥ 1500 m, type A ≥ 3000 m, circling ≥ 5000 m / no approach : max(2000 ft, MSA IFR)) appliqués aux dgmt quand NCO est choisi.
15-16. MTO destination : TAF destination entre ETA-1h et ETA+1h, valeur la plus défavorable, encadré vert/rouge (validé).
20-21, 25-26. MTO dgmt arrivée : ETA dgmt = ETA destination + 45 min, fenêtre ± 1 h, TAF du dgmt, plus défavorable, encadré vert/rouge.
Schéma nombre de dégagements : on n'y touche pas (laissé tel quel).
