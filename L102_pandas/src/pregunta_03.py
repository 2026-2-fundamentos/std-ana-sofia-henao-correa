from pathlib import Path
import pandas as pd


def pregunta_03():
    """Retorne la frecuencia de cada categoría de `c1`, ordenada alfabéticamente."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(path, sep="\t")
    return df["c1"].value_counts().sort_index()