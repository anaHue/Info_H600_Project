import pathlib as p
import polars as pl

# PATH
DATA_DIR = p.Path(
    p.Path.home()
    / ".cache/kagglehub/datasets/himanshuwagh/spotify-million/versions/1/data"
)
PARSED_DATA_DIR = p.Path("../../data/parsed")
PREPROCESSED_DATA_DIR = p.Path("../../data/preprocessed")
ENRICHED_DATA_DIR = p.Path("../../data/enriched")
FINAL_DATA_DIR = p.Path("../../data/final")

# JSON SCHEMA
TR_SCHEMA = {
    "pos": pl.Int64,
    "artist_name": pl.String,
    "artist_uri": pl.String,
    "track_name": pl.String,
    "track_uri": pl.String,
    "album_name": pl.String,
    "album_uri": pl.String,
    "duration_ms": pl.Int64,
}
PL_SCHEMA = {
    "pid": pl.Int64,
    "name": pl.String,
    "collaborative": pl.String,
    "modified_at": pl.Int64,
    "num_tracks": pl.Int64,
    "num_albums": pl.Int64,
    "num_followers": pl.Int64,
    "num_edited": pl.Int64,
    "num_artists": pl.Int64,
    "duration_ms": pl.Int64,
    "description": pl.String,
    "tracks": pl.List(pl.Struct(TR_SCHEMA)),
}
