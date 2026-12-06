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
    """Compute the co-occurrence of items in two dataframes."""
    level_df, occurrence_df = dataframes

    # Step 1: list each (level, target) membership once, then number levels and targets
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

    # Step 2: size of the matrix (indices start at 0, so the count is the max + 1)
    level_indices = memberships["level_idx"].to_numpy()
    target_indices = memberships["target_idx"].to_numpy()
    n_levels = int(level_indices.max() + 1)
    n_targets = int(target_indices.max() + 1)

    # Step 3: membership matrix, one row per level and one column per target.
    membership_matrix = sp.sparse.csr_matrix(
        (np.ones(len(memberships), dtype=np.float32), (level_indices, target_indices)),
        shape=(n_levels, n_targets),
    )

    # Step 4: original id of the target in each column (to translate the results back)
    target_ids = (
        memberships.select("target_idx", target_key)
        .unique()
        .sort("target_idx")[target_key]
        .to_numpy()
    )

    # Step 5: strongest pairs of targets, then their metadata if requested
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
    """Retrieve metadata for the top pairs."""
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
    """Compute the top pairs of items based on co-occurrence."""

    # Step 1: normalize the columns.
    levels_per_target = np.array(membership_matrix.sum(axis=0)).ravel()
    normalized_matrix = (
        (membership_matrix @ sp.sparse.diags(1 / np.sqrt(levels_per_target)))
        .tocsr()
        .astype(np.float32)
    )
    transposed_matrix = normalized_matrix.T.tocsr()

    # Step 2: cosine between targets.
    similarities = awesome_cossim_topn(
        transposed_matrix,
        normalized_matrix,
        ntop=top_k + 1,
        lower_bound=lower_bound,
        use_threads=True,
        n_jobs=n_jobs,
    )

    # Step 3: keep each pair once.
    upper_triangle = sp.sparse.triu(similarities, k=1).tocoo()

    # Step 4: keep the top_k highest cosines overall.
    top_indices = np.argpartition(upper_triangle.data, -top_k)[-top_k:]
    top_indices = top_indices[np.argsort(upper_triangle.data[top_indices])[::-1]]

    # Step 5: translate the matrix indices back to the original target ids
    top_pairs = pl.DataFrame(
        {
            "track_a": target_ids[upper_triangle.row[top_indices]],
            "track_b": target_ids[upper_triangle.col[top_indices]],
            "cosine": upper_triangle.data[top_indices],
        }
    )

    return top_pairs.sort("cosine", descending=True)