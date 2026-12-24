# Dossiers de vol complets

Le bouton **Valider** de l'appli copie la demande et ouvre le projet Claude. Une fois le
travail fini (NOTAM SOFIA, cartes Aeroweb, vol ForeFlight), Claude dépose ici :

- `Dossier_vol_DEP-ARR_AAAA-MM-JJ_HHMMZ.pdf` : le dossier complet ;
- `Dossier_vol_DEP-ARR_AAAA-MM-JJ_HHMMZ.json` : `{"dossier": true, "accessibilite": true}`.

L'appli vérifie ce fichier toutes les minutes : les boutons Dossier de vol et Accessibilité
passent du rouge au vert, et Dossier de vol télécharge le PDF.
