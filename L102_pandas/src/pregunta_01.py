from pathlib import Path
import pandas as pd


def pregunta_01():
    """Retorne la cantidad de registros de `tbl0.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(path, sep="\t")
    return len(df)