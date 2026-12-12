# Ridewind 🚴💨

Application web (un seul `index.html`) pour savoir quel vent tu auras sur tes sorties à vélo : tu saisis ton itinéraire, la date, les heures d'aller et de retour, et Ridewind te montre le vent de face / de dos, la météo heure par heure et une carte colorée selon la difficulté.

## Utilisation

- **Résumé** : comparaison aller / retour, boussole, graphique altitude (orange) + vent (bleu), pire passage.
- **Vent** et **Météo** : tableau heure par heure, pour choisir la meilleure heure de départ.
- **Carte** : itinéraire coloré selon le vent de face.

## Publier sur GitHub Pages

1. Mets `index.html`, `manifest.webmanifest`, `icon-192.png` et `icon-512.png` à la racine du dépôt.
2. Sur GitHub : **Settings → Pages → Build and deployment → Deploy from a branch**, branche `main`, dossier `/ (root)`.
3. Le site est disponible après une minute environ sur `https://<ton-pseudo>.github.io/<nom-du-depot>/`.

Sur téléphone : ouvre le lien, puis « Ajouter à l'écran d'accueil » pour l'utiliser comme une appli.

## Données et services utilisés (gratuits, sans clé)

- Prévisions et altitudes : [Open-Meteo](https://open-meteo.com/)
- Recherche de lieux : Nominatim (OpenStreetMap)
- Itinéraire vélo : routing.openstreetmap.de (OpenStreetMap)
- Carte : [Leaflet](https://leafletjs.com/), fonds Esri / OpenStreetMap France

Ces services sont gratuits mais limitent un usage intensif. La dernière sortie saisie est mémorisée uniquement dans le navigateur de chaque visiteur.
