from pathlib import Path
import pandas as pd


def pregunta_10():
    """Construya una tabla que contenga `c1` y una lista separada por ':' de los valores de `c2` para `tbl0.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    df = pd.read_csv(path, sep="\t")
    result = (
        df.sort_values("c2")
        .groupby("c1")["c2"]
        .apply(lambda s: ":".join(s.astype(str)))
        .to_frame()
    )
    return result