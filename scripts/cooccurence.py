import polars as pl
import scipy as sp
import numpy as np
from sparse_dot_topn import awesome_cossim_topn


# Given a table of "which target appears in which level" (for example: which track
# appears in which playlist), it finds the pairs of targets that appear together
# the most, and returns the `top_k` strongest pairs with their cosine similarity.
#
# Cosine similarity measures how much two items overlap, on a scale from 0 to 1
# 
#
# Vocabulary:
#   level   = the container      (level_key,  e.g. a playlist)
#   target  = the thing compared (target_key, e.g. a track or an artist)
#
# Idea: describe each target by the set of levels that contain it, then compare
# two targets with the cosine of these sets. For sets (0/1 vectors) it is:
#
#   cosine(A, B) = playlists containing both / sqrt(playlists with A × playlists with B)
#
#   Example: playlist 1 = {A, B}, playlist 2 = {A, B, C}
#     cosine(A, B) = 2 / sqrt(2 * 2) = 1.00   (always together)
#     cosine(A, C) = 1 / sqrt(2 * 1) = 0.71   (C only appears with A once)
# ─────────────────────────────────────────────────────────────────────────────
def compute_cooccurence(
    dataframes: list[pl.DataFrame, pl.DataFrame],
    target_key: str,
    level_key: str,
    top_k: int = 5,
    meta: list[str] | None = None,
    min_count: int = 2,
) -> pl.DataFrame:
    """Finds the pairs of targets that appear in the most similar sets of levels.

    Each target (e.g. a track) is described by the levels (e.g. playlists) that contain it.
    Two targets are compared with the cosine of these sets, and the ``top_k`` pairs with
    the highest cosine are returned.

    Args:
        dataframes: Two tables ``(level_df, occurrence_df)``.
            ``level_df`` has a ``level_key`` column and only selects which levels are used
            (for example a sample of the playlists).
            ``occurrence_df`` has one row per appearance of a target in a level, with the
            ``level_key``, ``target_key`` and ``meta`` columns.
        target_key: Column identifying the targets being compared, e.g. ``"track_uri"``.
        level_key: Column identifying the levels that contain them, e.g. ``"playlist_id"``.
        top_k: Number of pairs returned.
        meta: Optional columns of ``occurrence_df`` to attach to each pair (track name,
            audio features...). They do not take part in the similarity.
        min_count: Targets found in fewer levels than this are ignored.

    Returns:
        A table sorted by decreasing cosine, with the columns ``track_a`` and ``track_b``
        (the ids of the two targets, whatever the targets are), ``cosine``, and for each
        ``meta`` column ``c`` the columns ``c_a`` and ``c_b``.

    Raises:
        ValueError: If no target is left after the filtering, or if fewer than ``top_k``
            pairs have a cosine of at least 0.2 (see ``_get_top_pairs``).

    Note:
        Pairs with a cosine below 0.2 are never returned. Pairs tied at the same cosine,
        for example at 1.0, are not ranked: which of them make the top ``top_k`` is arbitrary.

    Example:
        top_pairs = compute_cooccurence(
            dataframes=(playlists, tracks),
            target_key="track_uri",
            level_key="playlist_id",
            top_k=20,
            meta=["track_name", "artist_name"],
            min_count=10,
        )
    """
    level_df, occurrence_df = dataframes

    memberships = (
        occurrence_df.join(level_df.select(level_key).unique(), on=level_key, how="semi")
        .select([level_key, target_key])
        .drop_nulls()
        .unique()
        .filter(pl.len().over(target_key) >= min_count)
        .with_columns(
            (pl.col(level_key).rank("dense") - 1).cast(pl.Int32).alias("level_idx"),
            (pl.col(target_key).rank("dense") - 1).cast(pl.Int32).alias("target_idx"),
        )
    )

    level_indices = memberships["level_idx"].to_numpy()
    target_indices = memberships["target_idx"].to_numpy()
    n_levels = int(level_indices.max() + 1)
    n_targets = int(target_indices.max() + 1)

    membership_matrix = sp.sparse.csr_matrix(
        (np.ones(len(memberships), dtype=np.float32), (level_indices, target_indices)),
        shape=(n_levels, n_targets),
    )

    target_ids = (
        memberships.select("target_idx", target_key)
        .unique()
        .sort("target_idx")[target_key]
        .to_numpy()
    )

    top_pairs = _get_top_pairs(membership_matrix, target_ids, top_k)
    if meta is not None:
        top_pairs = _retrieve_metadata(top_pairs, dataframes, target_key, meta)
    return top_pairs


def _retrieve_metadata(
    top_pairs: pl.DataFrame,
    dataframes: list[pl.DataFrame],
    target_key: str,
    meta: list[str],
) -> pl.DataFrame:
    """Adds the metadata of both targets of each pair.

    Args:
        top_pairs: Table with the columns ``track_a``, ``track_b`` and ``cosine``.
        dataframes: The same two tables as in ``compute_cooccurence``; only the second one
            (``occurrence_df``) is used, to read the metadata.
        target_key: Column of ``occurrence_df`` identifying the targets.
        meta: Columns of ``occurrence_df`` to attach.

    Returns:
        ``top_pairs`` with, for each column ``c`` in ``meta``, the columns ``c_a`` (first
        target of the pair) and ``c_b`` (second target), sorted by decreasing cosine.

    Note:
        Each target takes the values of its first row in ``occurrence_df``, so the metadata
        is expected to be the same on every row of a target. The join is a left join: a
        pair is kept even if a target has no metadata.
    """
    _, occurrence_df = dataframes
    target_meta_df = occurrence_df.select([target_key] + meta).unique(
        subset=target_key, keep="first"
    )
    for side in ("a", "b"):
        top_pairs = top_pairs.join(
            target_meta_df.rename({column: f"{column}_{side}" for column in meta}),
            left_on=f"track_{side}",
            right_on=target_key,
            how="left",
        )

    return top_pairs.sort("cosine", descending=True)


def _get_top_pairs(
    membership_matrix: sp.sparse.csr_matrix,
    target_ids: np.ndarray,
    top_k: int,
    n_jobs: int = 4,
    lower_bound: float = 0.2,
) -> pl.DataFrame:
    """Finds the ``top_k`` pairs of targets with the highest cosine similarity.

    The columns of the matrix are scaled to length 1, so that the dot product of two
    columns is their cosine. ``awesome_cossim_topn`` then computes the targets x targets
    cosines and keeps, for each target, only its ``top_k + 1`` best neighbours (the target
    itself is always one of them). Finally each pair is kept once and the ``top_k``
    highest cosines overall are selected.

    Args:
        membership_matrix: Sparse matrix of shape (n_levels, n_targets) with a 1 where the
            target appears in the level and 0 elsewhere.
        target_ids: Original id of the target in each column of the matrix.
        top_k: Number of pairs returned.
        n_jobs: Number of threads used by ``awesome_cossim_topn``.
        lower_bound: Pairs with a cosine below this value are ignored.

    Returns:
        A table sorted by decreasing cosine, with the columns ``track_a``, ``track_b``
        (ids of the two targets) and ``cosine``.

    Raises:
        ValueError: If fewer than ``top_k`` pairs have a cosine of at least ``lower_bound``.
    """

    levels_per_target = np.array(membership_matrix.sum(axis=0)).ravel()
    normalized_matrix = (
        (membership_matrix @ sp.sparse.diags(1 / np.sqrt(levels_per_target)))
        .tocsr()
        .astype(np.float32)
    )
    transposed_matrix = normalized_matrix.T.tocsr()

    similarities = awesome_cossim_topn(
        transposed_matrix,
        normalized_matrix,
        ntop=top_k + 1,
        lower_bound=lower_bound,
        use_threads=True,
        n_jobs=n_jobs,
    )

    upper_triangle = sp.sparse.triu(similarities, k=1).tocoo()

    top_indices = np.argpartition(upper_triangle.data, -top_k)[-top_k:]
    top_indices = top_indices[np.argsort(upper_triangle.data[top_indices])[::-1]]

    top_pairs = pl.DataFrame(
        {
            "track_a": target_ids[upper_triangle.row[top_indices]],
            "track_b": target_ids[upper_triangle.col[top_indices]],
            "cosine": upper_triangle.data[top_indices],
        }
    )

    return top_pairs.sort("cosine", descending=True)
