from pathlib import Path
import pandas as pd


def pregunta_11():
    """Construya una tabla que contenga `c0` y una lista separada por ',' de los valores de `c4` para `tbl1.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl1.tsv"
    df = pd.read_csv(path, sep="\t")
    result = (
        df.sort_values("c4")
        .groupby("c0", as_index=False)["c4"]
        .apply(lambda s: ",".join(s))
    )
    return result