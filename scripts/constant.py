import pathlib as p
import polars as pl

PROJECT_ROOT = p.Path(__file__).resolve().parents[1]

# PATH
DATA_DIR = p.Path(
    p.Path.home()
    / ".cache/kagglehub/datasets/himanshuwagh/spotify-million/versions/1/data"
)
PARSED_DATA_DIR = PROJECT_ROOT / "data/parsed"
PREPROCESSED_DATA_DIR = PROJECT_ROOT / "data/preprocessed"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data/processed"
ENRICHED_DATA_DIR = PROJECT_ROOT / "data/enriched"
FINAL_DATA_DIR = PROJECT_ROOT / "data/final"
MUSICBRAINZ_DATA_DIR = PROJECT_ROOT / "data/musicbrainz"
TEMP_DIR = PROJECT_ROOT / "data/temp/combined"


def parquet_path(path: p.Path) -> p.Path:
    """Check that the repository's data file was downloaded from Git LFS."""
    if path.is_file():
        with path.open("rb") as file:
            if file.read(4) == b"PAR1":
                return path
    name = path.relative_to(PROJECT_ROOT).as_posix()
    raise FileNotFoundError(f"Missing Parquet file {name}. Run 'git lfs pull --include={name}' from the repository root.")

# REGEX
SPOTIFY_REGEX = r"open\.spotify\.com/(?:intl-[a-z]+/)?artist/([A-Za-z0-9]{22})"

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

AR_SCHEMA = {
    "id": pl.String,
    "name": pl.String,
    "sort-name": pl.String,
    "type": pl.String,
    "gender": pl.String,
    "country": pl.String,
    "disambiguation": pl.String,
    "area": pl.Struct({"name": pl.String}),
    "life-span": pl.Struct(
        {
            "begin": pl.String,
            "end": pl.String,
            "ended": pl.Boolean,
        }
    ),
    "aliases": pl.List(pl.Struct({"name": pl.String})),
    "tags": pl.List(pl.Struct({"name": pl.String, "count": pl.Int64})),
    "genres": pl.List(pl.Struct({"name": pl.String, "count": pl.Int64})),
    "isnis": pl.List(pl.String),
    "relations": pl.List(
        pl.Struct(
            {
                "url": pl.Struct({"resource": pl.String}),
            }
        )
    ),
}
