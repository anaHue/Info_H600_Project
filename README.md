# H600 - Spotify 1 million playlists dataset
## Mise en place
Première étape, dans le terminal de votre IDE, il faut executer la commande suivante pour installer toutes les librairies utilisées dans les notebooks
```bash
uv venv
uv pip install -r requirements.txt
```

Les données finales a utilisées pour répondre aux différentes questions sont présentes dans le dossier data/final. Il s'agit de deux parquets (tracks et playlists) pré-nettoyés pour faciliter l'exploration des données et lié par la clé unique "playlist_id". 

## Notebooks:
Dans le dossier notebooks, il y a plusieurs sous dossiers:
- **Exploration**: en gros, des notebooks bac à sable où chacun peut explorer/tester des trucs sans "contrainte". Par habitude/facilité, je lui donne le prénom de la personne qui l'utilise.
- **Report**: Globalement la version "polie" des découvertes en exploration avec des explications/contextes/analyses écrites en markdown. La distinction avec l'exploration est importante: l'objectif c'est qu'à la fin, le rapport à remettre soit générés depuis ces notebooks - la ou exploration ne nous concernent que nous :\) 
- **Annex**: à l'heure actuelle, c'est juste les parties à l'aide de dask qu'on a exploré mais qu'est pas vraiment efficace face à polars... Si jamais vous faites un truc sympa mais que vous vous rendez compte que ça n'a pas d'interet, vous pouvez le mettre la xD
- 
## Architecture
_à faire à la fin_
```bash
│   README.md
│   report.ipynb
```

## Membres
- **[Maxime Vanden Haezevelde](https://github.com/MVDHaeze)** - MA2, Master en statistique *(MA Ingénieur de Gestion 2016)*
- **[Anatole Huet](https://github.com/anaHue)** - ?
- **Salomé Buchin** - ?
- **Rémy Schiefer** - ?
- **Mika Adourian** - ?
- **Alexian De Plaen** - ?

## A faire
- [ ] 