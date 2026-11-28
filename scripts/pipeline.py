import json
from typing import Any
from scripts.constant import PARSED_DATA_DIR, PREPROCESSED_DATA_DIR
import pandas as pd
import pathlib as p
import dask.dataframe as dd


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


def parsing(path: str) -> None:  # reworked for dask iterator from_sequence
    """From a path, open and load a nested json, flatten its contents and store its contents into 2 parquets"""
    stem = p.Path(path).stem
    data = _load_json(path)
    playlist_l = []
    tracks_l = []
    for ss in data:
        pl_data, tr_data = _flatten_json(ss)
        playlist_l.extend(pl_data)
        tracks_l.extend(tr_data)
    pd.DataFrame(playlist_l).to_parquet(
        PARSED_DATA_DIR / "playlist" / f"{stem}.parquet"
    )
    pd.DataFrame(tracks_l).to_parquet(PARSED_DATA_DIR / "tracks" / f"{stem}.parquet")
    return None


def preprocessing(stem: str) -> None:
    ddf_pl = dd.read_parquet(PARSED_DATA_DIR / "playlist" / f"{stem}.parquet")
    ddf_tr = dd.read_parquet(PARSED_DATA_DIR / "tracks" / f"{stem}.parquet")

    # Preprocessing transformation
    ddf_pl["name"] = ddf_pl["name"].str.lower().str.strip()
    ddf_pl["stripped_name"] = (
        ddf_pl["name"]
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("ascii")
        .str.replace(r"[^a-z0-9]+", " ", regex=True)
    )
    ddf_tr["track_name"] = ddf_tr["track_name"].str.lower().str.strip()
    ddf_tr["stripped_track_name"] = (
        ddf_tr["track_name"]
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("ascii")
        .str.replace(r"[^a-z0-9]+", " ", regex=True)
    )
    ddf_tr["album_name"] = ddf_tr["album_name"].str.lower().str.strip()
    ddf_tr["stripped_album_name"] = (
        ddf_tr["album_name"]
        .str.normalize("NFKD")
        .str.encode("ascii", errors="ignore")
        .str.decode("ascii")
        .str.replace(r"[^a-z0-9]+", " ", regex=True)
    )
    # a cleaner via une fonction

    ddf_pl.to_parquet(PREPROCESSED_DATA_DIR / "playlist" / f"{stem}.parquet")
    ddf_tr.to_parquet(PREPROCESSED_DATA_DIR / "tracks" / f"{stem}.parquet")
    return None
