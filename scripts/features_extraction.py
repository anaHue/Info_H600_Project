import time
import requests
import polars as pl


def add_audio_features_reccobeats(
    df_tracks: pl.DataFrame,
    api_url: str = "https://api.reccobeats.com/v1/audio-features",
    batch_size: int = 40,
) -> pl.DataFrame:
    """
    Adds the ReccoBeats audio features of each track to a table of tracks.

    The Spotify id of each track is read from its ``track_uri``, and the unique ids are sent
    to the ReccoBeats API in batches. The features received are then joined to the input
    table on ``track_uri``.

    Args:
        df_tracks: Table with a ``track_uri`` column holding Spotify URIs such as
            ``spotify:track:<id>``. Other columns are kept untouched.
        api_url: URL of the ReccoBeats audio features endpoint.
        batch_size: Number of track ids sent in each request.

    Returns:
        A new table with all the rows and columns of ``df_tracks``, plus one column per
        audio feature returned by the API (for example ``danceability``, ``energy``,
        ``valence`` or ``tempo``). The API fields ``id``, ``href``, ``type``, ``track_href``,
        ``analysis_url`` and ``duration_ms`` are dropped; any other field, such as ``isrc``,
        is kept. Tracks for which no features were received have null values in the new
        columns. If no features were received at all, ``df_tracks`` is returned unchanged.
    """
    unique_ids = (
        df_tracks.select(pl.col("track_uri").str.split(":").list.last().alias("sid"))
        .unique()["sid"]
        .to_list()
    )
    print(f"Found {len(unique_ids)} unique tracks.")

    session = requests.Session()
    session.headers.update({"Accept": "application/json"})
    rows = []

    for i in range(0, len(unique_ids), batch_size):
        batch = unique_ids[i : i + batch_size]

        for attempt in range(5):
            r = session.get(api_url, params={"ids": ",".join(batch)}, timeout=30)
            if r.status_code == 429:
                wait = float(r.headers.get("Retry-After", 2**attempt))
                time.sleep(wait)
                continue
            break

        if r.status_code != 200:
            print(f"Batch {i}: HTTP {r.status_code} -> {r.text[:300]}")
            continue

        data = r.json()
        items = data.get("content", data) if isinstance(data, dict) else data
        for item in items or []:
            if not item:
                continue
            href = item.get("href") or ""
            sid = href.rstrip("/").split("/")[-1]  # Spotify ID from the Spotify URL
            item["track_uri"] = f"spotify:track:{sid}"
            rows.append(item)

        time.sleep(0.2)  # be polite

        print(i, len(unique_ids))

    if not rows:
        print("No audio features retrieved.")
        return df_tracks

    df_features = pl.DataFrame(rows, infer_schema_length=None)
    drop = ["id", "href", "type", "track_href", "analysis_url", "duration_ms"]
    df_features = df_features.drop([c for c in drop if c in df_features.columns])
    return df_tracks.join(df_features, on="track_uri", how="left")
