from pathlib import Path
import pandas as pd


def pregunta_06():
    """Retorne los valores únicos de la columna `c4` de `tbl1.tsv` en mayúsculas y ordenados."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"
    df = pd.read_csv(path, sep="\t")
    return sorted(df["c4"].str.upper().unique().tolist())