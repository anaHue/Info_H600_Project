import glob
import polars as pl
import os
from scripts.constant import SPOTIFY_REGEX
import pathlib as p


def find_json_files(data_dir: str) -> list[str]:
    """Finds all Spotify slice JSON files or any JSON files in the directory."""
    json_files = glob.glob(os.path.join(data_dir, "mpd.slice.*.json"))
    if not json_files:
        json_files = glob.glob(os.path.join(data_dir, "*.json"))
    return sorted(json_files)


def load_slice(file_path: str) -> pl.DataFrame:
    """Reads a single JSON slice and extracts/unnests playlists."""
    print(f"Reading {os.path.basename(file_path)}...")
    df_temp = pl.read_json(file_path)
    return df_temp.select(pl.col("playlists")).explode("playlists").unnest("playlists")


def extract_tracks_flat(df_playlists: pl.DataFrame) -> pl.DataFrame:
    """Flattens tracks list of structs and links them to playlist_id."""
    return (
        df_playlists.select(["pid", "tracks"])
        .explode("tracks")
        .unnest("tracks")
        .rename({"pid": "playlist_id"})
    )


def load_spotify_dataset(
    data_dir: str, temp_dir: str
) -> tuple[pl.DataFrame, pl.DataFrame]:
    """
    Loads and processes all JSON slice files in a directory.

    Returns:
        df_playlists: Combined Polars DataFrame of playlists (without nested tracks)
        df_tracks: Combined Polars DataFrame of all tracks flattened with playlist_id
    """
    json_files = find_json_files(data_dir)
    print(f"Found {len(json_files)} JSON file(s) to process.")
    p.Path(temp_dir).mkdir(parents=True, exist_ok=True)

    playlists_dfs = []
    for i, file_path in enumerate(json_files):
        df_slice = load_slice(file_path)

        extract_tracks_flat(df_slice).write_parquet(
            f"{temp_dir}/part_{i:05d}.parquet", compression="zstd"
        )

        playlists_dfs.append(df_slice.drop("tracks"))
        del df_slice

    df_all_playlists = pl.concat(playlists_dfs)
    df_all_tracks = pl.scan_parquet(f"{temp_dir}/*.parquet")

    return df_all_playlists, df_all_tracks
