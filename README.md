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
Dans les notebooks deux tags de cellules pourraient vous interesser ("..." à droite de la cellule, "add cell tags"): 
  - *"remove_input"* : uniquement le résultat de la cellule sera affichée, pas le code en lui même (utile pour cacher les scripts de matplotlib par exemple tout en gardant le plot)
  - *"remove_output"*: l'inverse, n'affiche que le code est pas son output - utile pour mettre en évidence des transformations sans que l'input soit utile (ou si c'est un tableau gigantesque utile en exploration mais pas dans le rapport)
  - *"hide_cell"* : la c'est tout la cellule qui ne sera pas incluse dans le pdf, utile pour cacher des étapes vraiment peut interessantes et pas surcharger le rapport (je l'utilise majoritairement pour cacher les imports au début)
- **Annex**: à l'heure actuelle, c'est juste les parties à l'aide de dask qu'on a exploré mais qu'est pas vraiment efficace face à polars... Si jamais vous faites un truc sympa mais que vous vous rendez compte que ça n'a pas d'interet, vous pouvez le mettre la xD


## Architecture

```bash
├── assets # FYI: là ou sont les PNG et SVG utilisés dans le rapport 
├── cover # FYI: Latex pour générer la page de couverture 
├── data
│   └── final # Important, on part tous de ces deux parquets à partir de t2_stats
├── notebooks
│   ├── annex
│   ├── exploration
│   └── report
│       ├── t0_introduction.ipynb
│       ├── t1_processing.ipynb
│       ├── t2_stats.ipynb
│       ├── t3_tracks_sim.ipynb
│       ├── t4_playlist_sim.ipynb
│       └── t5_continuation.ipynb
└── scripts # dossiers avec vos fonctions
```

## Membres
- **[Maxime Vanden Haezevelde](https://github.com/MVDHaeze)** - MA2, Master en statistique *(MA Ingénieur de Gestion 2017)*
- **[Anatole Huet](https://github.com/anaHue)** - ?
- **Salomé Buchin** - ?
- **Rémy Schiefer** - ?
- **Mika Adourian** - ?
- **Alexian De Plaen** - ?

## Note
<!-- - Le script make_report plante à l'heure actuelle pcq certaines cellules en t1 sont en "raw" au lieu de python (pour pas les executer). Du coups ça crash au niveau de la conversion en Latex. Une fois que j'aurais fini la partie t1 définitivement ça sera reglé :)
   -->