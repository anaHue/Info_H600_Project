import pathlib as p

DATA_DIR = p.Path(
    p.Path.home()
    / ".cache/kagglehub/datasets/himanshuwagh/spotify-million/versions/1/data"
)
PARSED_DATA_DIR = p.Path("../../data/parsed")
PREPROCESSED_DATA_DIR = p.Path("../../data/preprocessed")
