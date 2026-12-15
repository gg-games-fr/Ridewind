# Ridewind 🚴💨

Application web (un seul `index.html`) pour savoir quel vent tu auras sur tes sorties à vélo : tu saisis ton itinéraire, la date, les heures d'aller et de retour, et Ridewind te montre le vent de face / de dos, la météo heure par heure et une carte colorée selon la difficulté.

## Utilisation

- **Trace GPX** : dans « Ma sortie », touche **Importer un GPX** (export Garmin Connect, Strava, Komoot…). La carte suit ta trace exacte, l'altitude vient du fichier et la météo est relevée en plusieurs points le long du parcours (environ un tous les 12 km). Une boucle (départ ≈ arrivée) désactive automatiquement l'aller-retour.

- **Résumé** : comparaison aller / retour, boussole, graphique altitude (orange) + vent (bleu), pire passage.
- **Vent** et **Météo** : tableau heure par heure, pour choisir la meilleure heure de départ.
- **Carte** : itinéraire coloré selon le vent de face.
- **Pneus** : pression conseillée avant / arrière selon ton poids, la largeur des pneus, tubeless ou chambre à air, confort ou performance, et la météo de ta sortie (route sèche, humide ou mouillée), avec l'explication des valeurs.
- **Carte, points d'eau et pizzerias** : 💧 fontaines, sources, robinets, ✝ cimetières, 🍕 pizzerias, 🍞 boulangeries à moins de 250 à 500 m du tracé, avec le km sur le parcours, l'écart, les horaires quand ils existent et un lien « Y aller ». Données OpenStreetMap (les mêmes que Don't die dry) via Overpass, interrogées par tronçons de ~12 km avec 3 serveurs interrogés en parallèle, résultats gardés 7 jours sur l'appareil (chargées dès le calcul de la sortie, 3 tronçons en parallèle, peuvent être lentes ou incomplètes ; fontaines souvent coupées l'hiver).

## Base préchargée des points d'intérêt (recommandé)

Interroger les serveurs publics d'OpenStreetMap depuis le téléphone est lent et parfois en échec. Le dépôt contient donc de quoi **préparer les données une fois pour toutes** : un script (`tools/build_poi.py`) télécharge les fontaines, sources, robinets, cimetières, pizzerias et boulangeries et les range en petits fichiers (`data/poi/`) servis par ton propre site. Ils s'affichent alors instantanément, et sont gardés sur le téléphone (hors-ligne aussi).

1. Mets à la racine du dépôt les dossiers `tools/` et `.github/` (le dossier `.github/workflows/poi.yml` est caché : sur le site GitHub, utilise **Add file → Create new file**, tape `.github/workflows/poi.yml` comme nom et colle le contenu).
2. **Settings → Actions → General → Workflow permissions** : choisis *Read and write permissions*, puis enregistre.
3. Onglet **Actions → Données points d'intérêt → Run workflow**. Par défaut : France métropolitaine (environ 1 à 2 h). Pour aller plus vite, remplace la zone par `sud,ouest,nord,est`, par exemple Nouvelle-Aquitaine : `42.7,-2.1,47.2,2.6`.
4. Quand c'est terminé, un dossier `data/poi/` apparaît dans le dépôt et le site se met à jour en une ou deux minutes. La mise à jour se refait toute seule le 1er de chaque mois.

Tant que cette base n'existe pas (ou hors zone couverte), l'appli interroge OpenStreetMap en direct.

## Partager un GPX vers Ridewind (Android)

1. Ouvre le site dans **Chrome** et installe-le : menu ⋮ → **Installer l'application**.
2. Dans n'importe quelle appli (Fichiers, Garmin Explore, Strava, Komoot, e-mail…), partage un **fichier GPX** : Ridewind apparaît dans le menu « Partager » et la trace se charge toute seule.

Limites : le partage vers une appli web n'existe pas sur iPhone/Safari. Et **Garmin Connect ne partage qu'un lien** vers le parcours (pas de fichier) : Ridewind ne peut pas le lire. Exporte plutôt le parcours en GPX (Garmin Connect sur ordinateur : ⋮ → Télécharger le fichier GPX, ou Garmin Explore → Partager) puis partage ce fichier.

## Publier sur GitHub Pages

1. Mets `index.html`, `sw.js`, `manifest.webmanifest`, `icon-192.png` et `icon-512.png` à la racine du dépôt.
2. Sur GitHub : **Settings → Pages → Build and deployment → Deploy from a branch**, branche `main`, dossier `/ (root)`.
3. Le site est disponible après une minute environ sur `https://<ton-pseudo>.github.io/<nom-du-depot>/`.

Sur téléphone : ouvre le lien, puis « Ajouter à l'écran d'accueil » pour l'utiliser comme une appli.

## Données et services utilisés (gratuits, sans clé)

- Prévisions et altitudes : [Open-Meteo](https://open-meteo.com/)
- Recherche de lieux : Nominatim (OpenStreetMap)
- Itinéraire vélo : routing.openstreetmap.de (OpenStreetMap)
- Carte : [Leaflet](https://leafletjs.com/), fonds Esri / OpenStreetMap France

Ces services sont gratuits mais limitent un usage intensif. La dernière sortie saisie est mémorisée uniquement dans le navigateur de chaque visiteur.
