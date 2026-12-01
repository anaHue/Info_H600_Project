import polars as pl
import scipy as sp
import numpy as np


def compute_cooccurence(
    dataframes: list[pl.DataFrame, pl.DataFrame],
    target_key: str,
    level_key: str,
    top_k: int = 5,
    meta: list[str] | None = None,
) -> pl.DataFrame:
    a_df, b_df = dataframes
    df = (
        a_df.join(b_df, on=level_key, how="right")
        .select([level_key, target_key])
        .drop_nulls()
        .unique()
        .with_columns(
            (pl.col(level_key).rank("dense") - 1).alias("a_idx"),
            (pl.col(target_key).rank("dense") - 1).alias("b_idx"),
        )
    )

    a_v = df["a_idx"].to_numpy()
    b_v = df["b_idx"].to_numpy()
    a_n = int(a_v.max() + 1)
    b_n = int(b_v.max() + 1)

    M = _get_cooccurence_matrix(df, a_v, b_v, a_n, b_n)
    top_pairs = _get_top_pairs(df, M, top_k, target_key)
    if meta is not None:
        top_pairs = _retrieve_metadata(top_pairs, dataframes, target_key, meta)
    return top_pairs


def _retrieve_metadata(
    top_pairs: pl.DataFrame,
    dataframes: list[pl.DataFrame],
    target_key: str,
    meta: list[str],
) -> pl.DataFrame:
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


def _get_cooccurence_matrix(
    df: pl.DataFrame, a_v: np.ndarray, b_v: np.ndarray, a_n: int, b_n: int
) -> sp.sparse.csr_matrix:
    U = sp.sparse.csr_matrix(
        (np.ones(len(df), dtype=np.float32), (a_v, b_v)), shape=(a_n, b_n)
    )
    V = (U.T @ U).tocsr()
    c = V.diagonal().copy()
    V.setdiag(0)
    V.eliminate_zeros()
    # Choix arbitraire de standardisation, a verifier
    D = sp.sparse.diags(1.0 / np.sqrt(c))
    M = (D @ V @ D).tocsr()
    return M


def _get_top_pairs(
    df: pl.DataFrame, M: sp.sparse.csr_matrix, top_k: int, target_key: str
) -> pl.DataFrame:
    uris = df.select("b_idx", target_key).unique().sort("b_idx")[target_key].to_numpy()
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
