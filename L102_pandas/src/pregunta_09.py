from pathlib import Path
import pandas as pd


def pregunta_09():
    """Agregue el año como una columna llamada `year` a `tbl0.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(path, sep="\t")
    df["year"] = df["c3"].str.split("-").str[0]
    return df