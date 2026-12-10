from pathlib import Path
import pandas as pd


def pregunta_08():
    """Agregue una columna llamada `suma` con la suma de `c0` y `c2` a `tbl0.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(path, sep="\t")
    df["suma"] = df["c0"] + df["c2"]
    return df