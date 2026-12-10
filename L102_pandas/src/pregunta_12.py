from pathlib import Path
import pandas as pd


def pregunta_12():
    """Construya una tabla que contenga `c0` y una lista separada por ',' de los valores de `c5a` y `c5b` para `tbl2.tsv`."""
    path = Path(__file__).resolve().parents[1] / "data" / "tbl2.tsv"
    df = pd.read_csv(path, sep="\t")
    df["c5"] = df["c5a"] + ":" + df["c5b"].astype(str)
    result = (
        df.sort_values("c5")
        .groupby("c0", as_index=False)["c5"]
        .apply(lambda s: ",".join(s))
    )
    return result