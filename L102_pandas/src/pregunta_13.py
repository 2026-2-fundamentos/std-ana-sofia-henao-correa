from pathlib import Path
import pandas as pd


def pregunta_13():
    """Si la columna `c0` es la clave en los archivos `tbl0.tsv` y `tbl2.tsv`, compute la suma de `tbl2.c5b` por cada valor en `tbl0.c1`."""
    base_dir = Path(__file__).resolve().parents[1] / "data"
    tbl0 = pd.read_csv(base_dir / "tbl0.tsv", sep="\t")
    tbl2 = pd.read_csv(base_dir / "tbl2.tsv", sep="\t")
    merged = pd.merge(tbl0, tbl2, on="c0")
    return merged.groupby("c1")["c5b"].sum()