import polars as pl
import scipy as sp
import numpy as np
from sparse_dot_topn import awesome_cossim_topn


def compute_cooccurence(
    dataframes: list[pl.DataFrame, pl.DataFrame],
    target_key: str,
    level_key: str,
    top_k: int = 5,
    meta: list[str] | None = None,
    min_count: int = 2,
) -> pl.DataFrame:
    """Compute the co-occurrence of items in two dataframes."""
    a_df, b_df = dataframes
    df = (
        b_df.join(a_df.select(level_key).unique(), on=level_key, how="semi")
        .select([level_key, target_key])
        .drop_nulls()
        .unique()
    )
    df = df.filter(pl.len().over(target_key) >= min_count)
    df = df.with_columns(
        (pl.col(level_key).rank("dense") - 1).cast(pl.Int32).alias("a_idx"),
        (pl.col(target_key).rank("dense") - 1).cast(pl.Int32).alias("b_idx"),
    )

    a_v = df["a_idx"].to_numpy()
    b_v = df["b_idx"].to_numpy()
    a_n = int(a_v.max() + 1)
    b_n = int(b_v.max() + 1)

    U = sp.sparse.csr_matrix(
        (np.ones(len(df), dtype=np.float32), (a_v, b_v)), shape=(a_n, b_n)
    )
    uris = df.select("b_idx", target_key).unique().sort("b_idx")[target_key].to_numpy()

    top_pairs = _get_top_pairs(U, uris, top_k)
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
    _, b_df = dataframes
    meta_df = b_df.select([target_key] + meta).unique(subset=target_key, keep="first")
    for side in ("a", "b"):
        top_pairs = top_pairs.join(
            meta_df.rename({c: f"{c}_{side}" for c in meta}),
            left_on=f"track_{side}",
            right_on=target_key,
            how="left",
        )

    return top_pairs.sort("cosine", descending=True)


def _get_top_pairs(
    U: sp.sparse.csr_matrix,
    uris: np.ndarray,
    top_k: int,
    n_jobs: int = 4,
    lower_bound: float = 0.2,
) -> pl.DataFrame:
    """Compute the top pairs of items based on co-occurrence."""
    c = np.array(U.sum(axis=0)).ravel()
    Vn = (U @ sp.sparse.diags(1 / np.sqrt(c))).tocsr().astype(np.float32)
    V = Vn.T.tocsr()
    M = awesome_cossim_topn(
        V, Vn, ntop=top_k + 1, lower_bound=lower_bound, use_threads=True, n_jobs=n_jobs
    )
    C = sp.sparse.triu(M, k=1).tocoo()
    top = np.argpartition(C.data, -top_k)[-top_k:]
    top = top[np.argsort(C.data[top])[::-1]]
    top_pairs = pl.DataFrame(
        {
            "track_a": uris[C.row[top]],
            "track_b": uris[C.col[top]],
            "cosine": C.data[top],
        }
    )
    return top_pairs.sort("cosine", descending=True)
