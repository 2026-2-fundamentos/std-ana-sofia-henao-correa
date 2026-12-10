from pathlib import Path
import pandas as pd


def pregunta_04():
    """Calcule el promedio de `c2` por cada letra de la columna `c1` de `tbl0.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(path, sep="\t")
    return df.groupby("c1")["c2"].mean()