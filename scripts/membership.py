import numpy as np
import polars as pl
from scipy import sparse


def track_playlist_matrix(tracks_path, min_playlists, metadata=()):
    """Build a binary track-by-playlist CSR matrix and return aligned metadata."""
    tracks = (
        pl.scan_parquet(tracks_path)
        .select("track_uri", "playlist_id", *metadata)
        .with_columns(pl.col("playlist_id").list.drop_nulls().list.unique())
        .filter(pl.col("playlist_id").list.len() >= min_playlists)
        .sort("track_uri")
        .collect()
    )
    memberships = tracks["playlist_id"]
    lengths = memberships.list.len().to_numpy()
    playlist_ids = memberships.explode().to_numpy()
    # Spotify playlist IDs are nonnegative integers. Compact the IDs so every
    # matrix column corresponds to a playlist with at least one retained track.
    present = np.flatnonzero(np.bincount(playlist_ids))
    column_for_id = np.empty(int(present[-1]) + 1, dtype=np.int32)
    column_for_id[present] = np.arange(len(present), dtype=np.int32)
    columns = column_for_id[playlist_ids]
    offsets = np.empty(len(lengths) + 1, dtype=np.int64)
    offsets[0] = 0
    np.cumsum(lengths, out=offsets[1:])
    matrix = sparse.csr_matrix(
        (np.ones(len(columns), dtype=np.float32), columns, offsets),
        shape=(len(lengths), len(present)),
    )
    return matrix, tracks.drop("playlist_id").with_columns(pl.Series("n_playlists", lengths)), present
