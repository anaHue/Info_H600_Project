import json
from typing import Any
from scripts.constant import PARSED_DATA_DIR, PREPROCESSED_DATA_DIR
import pathlib as p
import dask.dataframe as dd
import pandas as pd
import polars as pl
from scripts.constant import TR_SCHEMA, PL_SCHEMA
from scripts.features_extraction import *


def _flatten_json(
    playlist: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Retrieve 1 playlist in a nested json and flatten its content into 2 lists (playlist and tracks with pid as unique key)"""
    tracks = [{"pid": playlist["pid"]} | track for track in playlist.get("tracks", [])]
    playlist = {key: value for key, value in playlist.items() if key != "tracks"}
    return [playlist], tracks


def _load_json(path: str) -> list[dict[str, Any]]:
    """From a path, open and load a json and return its content 'playlists'"""
    with open(path) as f:
        return json.load(f)["playlists"]


# V2 Trying the decrease the Dask execution time
def parsing(path: str) -> None:
    stem = p.Path(path).stem
    data = _load_json(path)
    full_df = pl.from_dicts(data, schema=PL_SCHEMA)
    pl_df = full_df.drop("tracks")
    tr_df = full_df.select("pid", "tracks").explode("tracks").unnest("tracks")
    for name, df in (("playlist", pl_df), ("tracks", tr_df)):
        df.write_parquet(PARSED_DATA_DIR / name / f"{stem}.parquet")


# # V1
# def parsing(path: str) -> None:  # reworked for dask iterator from_sequence
#     """From a path, open and load a nested json, flatten its contents and store its contents into 2 parquets"""
#     stem = p.Path(path).stem
#     data = _load_json(path)
#     playlist_l = []
#     tracks_l = []
#     for ss in data:
#         pl_data, tr_data = _flatten_json(ss)
#         playlist_l.extend(pl_data)
#         tracks_l.extend(tr_data)
#     pd.DataFrame(playlist_l).to_parquet(
#         PARSED_DATA_DIR / "playlist" / f"{stem}.parquet"
#     )
#     pd.DataFrame(tracks_l).to_parquet(PARSED_DATA_DIR / "tracks" / f"{stem}.parquet")
#     return None


def _clean_string(s: pd.Series, full: bool = False) -> pd.Series:
    """clean a serie to be lowercase and without trailing characters. if full=True, enforce str to be only [a-z0-9] (some unicode not handled)"""
    s = s.str.lower().str.strip()
    if full:
        return (
            s.str.normalize("NFKD")
            .str.encode("ascii", errors="ignore")
            .str.decode("ascii")
            .str.replace(r"[^a-z0-9]+", " ", regex=True)
            .str.strip()
        )
    else:
        return s


def preprocessing(stem: str, extract_features: bool = False) -> None:
    ddf_pl = pl.read_parquet(PARSED_DATA_DIR / "playlist" / f"{stem}.parquet")
    ddf_tr = pl.read_parquet(PARSED_DATA_DIR / "tracks" / f"{stem}.parquet")

    # Preprocessing transformation
    # ddf_pl["name"] = _clean_string(ddf_pl["name"])
    # ddf_pl["stripped_name"] = _clean_string(ddf_pl["name"], full=True)
    # ddf_tr["track_name"] = _clean_string(ddf_tr["track_name"])
    # ddf_tr["stripped_track_name"] = _clean_string(ddf_tr["track_name"], full=True)

    # Extract additional feature
    if extract_features:
        ddf_tr = add_audio_features_reccobeats(ddf_tr)
    else:
        pass

    ddf_pl.to_parquet(PREPROCESSED_DATA_DIR / "playlist" / f"{stem}.parquet")
    ddf_tr.to_parquet(PREPROCESSED_DATA_DIR / "tracks" / f"{stem}.parquet")
    return None
