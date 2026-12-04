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


def extract_musicbrains_metadata(file, json_schema, output_loc):
    lf = (
        pl.scan_ndjson(file, schema=json_schema)
        .select(
            pl.col("id").alias("mbid"),
            "name",
            pl.col("sort-name").alias("sort_name"),
            "type",
            "gender",
            "country",
            pl.col("area").struct.field("name").alias("area"),
            pl.col("life-span").struct.field("begin").alias("begin"),
            pl.col("life-span").struct.field("end").alias("end"),
            pl.col("life-span").struct.field("ended").alias("ended"),
            pl.when(pl.col("disambiguation") != "")
            .then(pl.col("disambiguation"))
            .alias("disambiguation"),
            pl.col("aliases").list.eval(pl.element().struct.field("name")),
            pl.col("tags").list.eval(
                pl.element()
                .sort_by(pl.element().struct.field("count"), descending=True)
                .struct.field("name")
            ),
            pl.col("genres").list.eval(pl.element().struct.field("name")),
            "isnis",
            # new: Spotify artist IDs pulled from the URL relations
            pl.col("relations")
            .list.eval(
                pl.element()
                .struct.field("url")
                .struct.field("resource")
                .str.extract(SPOTIFY_REGEX, 1)
                .drop_nulls()
            )
            .list.unique()
            .alias("spotify_ids"),
        )
        .with_columns(
            pl.col("spotify_ids")
            .list.eval(pl.lit("spotify:artist:") + pl.element())
            .alias("spotify_uris")
        )
    )

    lf.sink_parquet(output_loc, compression="zstd")
    return lf
