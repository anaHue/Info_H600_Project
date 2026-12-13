# H600 – Spotify 1 Million Playlists Dataset

## 🚀 Setup

From the root of a Git clone, run these commands with Git LFS and uv installed.

```bash
git lfs install
git lfs pull --include="data/final/*.parquet,data/processed/spotify_playlists.parquet" --exclude=""
uv venv --python 3.13
uv pip install -r requirements.txt
```

Select the new `.venv` as the Jupyter kernel and run the notebooks in `notebooks/report` in order, from `t0_introduction` to `t6_conclusion`. Each notebook can run in its own kernel. For example, to run just T2 from a terminal:

```bash
uv run --no-project python -m nbconvert --to notebook --execute --ExecutePreprocessor.timeout=600 --output-dir=.venv/checks notebooks/report/t2_stats.ipynb
```

The report uses `data/final/playlists.parquet`, `data/final/tracks_unique.parquet`, and the edit counts from `data/processed/spotify_playlists.parquet`. These three files total about 527 MB. The default T1 run verifies the submitted data and audio coverage. Set `full_rerun = True` only to repeat the original external download and enrichment, which requires Kaggle access, the ReccoBeats API, and the enriched playlist intermediate from the Dask annex.

## 📓 Notebooks

The `notebooks/` folder contains several subfolders:

| Folder | Purpose |
|---|---|
| `exploration/` | "Sandbox" notebooks where everyone can explore and test things without constraints. By habit, each notebook is named after the person who uses it. |
| `report/` | The "polished" version of what we find during exploration, with context and analysis written in Markdown. The distinction matters: the final report is **generated from these notebooks**, whereas exploration only concerns us. |
| `annex/` | For now, only the parts done with Dask: we explored them, but they're not very efficient compared to Polars. If you build something cool that turns out not to be useful for the report, you can put it here. |

### 🏷️ Cell tags

In the notebooks, three cell tags may be useful (the "⋯" menu on the right of a cell → *Add cell tags*):

| Tag | Effect |
|---|---|
| `remove_input` | Only the cell's result is displayed, not the code. Useful for hiding matplotlib scripts while keeping the plot. |
| `remove_output` | The opposite: only the code is displayed, not its output. Useful for highlighting a transformation, or for hiding a huge table that's useful in exploration but not in the report. |
| `hide_cell` | The entire cell is excluded from the PDF. Useful for hiding uninteresting steps so the report isn't cluttered (mostly used for the imports at the top of a notebook). |

## 🗂️ Project structure

```bash
├── assets          # PNG and SVG files used in the report
├── cover           # LaTeX used to generate the cover page
├── data
│   └── final       # Important: from t2_stats onward, we all start from these two parquets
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
└── scripts         # Folder containing your functions
```

## 👥 Members

- **Maxime Vanden Haezevelde**
- **Anatole Huet**
- **Salomé Buchin**
- **Rémy Schiefer**
- **Mika Adourian**
- **Alexian De Plaen**

<!--
## 📝 Note

The `make_report` script currently crashes because some cells in t1 are set to "raw" instead of "python" (so they aren't executed). This makes the LaTeX conversion fail. It will be fixed once the t1 section is finalized.
-->
