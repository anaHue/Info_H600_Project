# H600 - Spotify 1 million playlists dataset
## Mise en place
Première étape, dans le terminal de votre IDE, il faut executer la commande suivante pour installer toutes les librairies utilisées dans les notebooks (et notamment celles de Dask)
```bash
uv venv
uv pip install -r requirements.txt
```

En deuxième lieu, vous allez devoir récupérer les données brutes et les faire passer par le pipeline de preprossing présent dans le notebook [q1_etl](./notebooks/report/q1_etl.ipynb)

Normalement, une fois qu'il a tourné vous devriez avoir un dossier data avec les différents parquets.  
Le pipe au complet met environ 1 heure; le temps de télécharger l'archive de 5,2 Go, la décompresser (35Go) et faire le preprocessing (estimation large sur base de mon ressenti, ça dependra aussi de votre pc pour la partie dask)

A partir de là, on travaille tous sur les mêmes données "enriched" . Dans le dossier notebooks, il ya deux sous dossiers:
- Exploration: en gros, notebook bac à sable ou chacun peut explorer/tester des trucs. Par habitude, je lui donne le prénom de la personne qui l'utilise.
- Report: globalement la version "polie" des découvertes en exploration avec des explications/contextes/etc en markdown. L'objectif c'est qu'à la fin, on genère le rapport final en regroupant les notebooks avant de les convertir en pdf. 

## à faire
- [ ] full pipeline pour les autres
- [ ] reorg dir/nb en raw/processed/enriched
- [ ] aggregated stats on all db
- [ ] sampled subset de playlist enrichi des features
- [ ] corr tracks / playlsit (empiete sur les q3 et 4, alternative si difficle d'avoir les extra features)