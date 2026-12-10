from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def build_cohort_analysis() -> pd.DataFrame:
    """
    Una tienda quiere saber si sus clientes vuelven a comprar después de su
    primera compra. Para responder, agrupe a los clientes en cohortes según
    el mes de su primera compra y mida, mes a mes, qué proporción de cada
    cohorte vuelve a comprar. Use `data/sales.csv.gz`, que tiene una fila por
    orden con su cliente (`CustomerID`) y su fecha (`OrderDate`).

    Use estas definiciones:

    - `cohort_month`: el mes de la primera compra del cliente, escrito como
      `AAAA-MM`.
    - `period_index`: los meses transcurridos desde `cohort_month`; es 0 en el
      mes de la primera compra, 1 en el mes siguiente, y así sucesivamente.
    - `active_customers`: la cantidad de clientes distintos de la cohorte que
      compraron en ese período.
    - `cohort_size`: la cantidad de clientes de la cohorte, es decir, sus
      clientes activos en el período 0.
    - `retention_rate`: `active_customers` sobre `cohort_size`.

    Genere dos archivos en `submission/`:

    1. `cohort_retention.csv`, sin el índice de Pandas, con las columnas
       `cohort_month`, `period_index`, `active_customers`, `cohort_size` y
       `retention_rate`, y una fila por cada combinación cohorte–período
       observada, ordenadas por cohorte y período.

    2. `cohort_retention_heatmap.png`, un mapa de calor de `retention_rate`
       con una fila por cohorte (eje vertical) y una columna por período
       (eje horizontal). Muestre los valores como porcentajes. Los períodos
       que todavía no se pueden observar para una cohorte no significan
       retención cero: déjelos vacíos en el mapa.

    La función también debe retornar la tabla de retención.

    Ejemplo del formato de `cohort_retention.csv`:

        cohort_month,period_index,active_customers,cohort_size,retention_rate
        2022-01,0,100,100,1.0
        2022-01,1,26,100,0.26
        ...
    """
    root = Path(__file__).resolve().parents[1]
    source_file = root / "data" / "sales.csv.gz"
    submission_dir = root / "submission"
    submission_dir.mkdir(exist_ok=True)

    df = pd.read_csv(source_file, parse_dates=["OrderDate"])
    df = df.dropna(subset=["CustomerID", "OrderDate"]).copy()

    df["order_month"] = df["OrderDate"].dt.to_period("M")
    df["cohort_month_period"] = df.groupby("CustomerID")["order_month"].transform("min")

    df["period_index"] = (df["order_month"] - df["cohort_month_period"]).apply(
        lambda x: x.n
    )
    df["cohort_month"] = df["cohort_month_period"].dt.strftime("%Y-%m")

    retention = (
        df.groupby(["cohort_month", "period_index"], as_index=False)
        .agg(active_customers=("CustomerID", "nunique"))
        .sort_values(["cohort_month", "period_index"])
    )

    cohort_sizes = retention.loc[
        retention["period_index"] == 0, ["cohort_month", "active_customers"]
    ].rename(columns={"active_customers": "cohort_size"})

    retention = retention.merge(cohort_sizes, on="cohort_month")
    retention["retention_rate"] = (
        retention["active_customers"] / retention["cohort_size"]
    )

    retention_out = retention[
        [
            "cohort_month",
            "period_index",
            "active_customers",
            "cohort_size",
            "retention_rate",
        ]
    ].sort_values(["cohort_month", "period_index"], ignore_index=True)

    retention_out.to_csv(submission_dir / "cohort_retention.csv", index=False)

    retention_pivot = retention_out.pivot(
        index="cohort_month", columns="period_index", values="retention_rate"
    )

    fig, ax = plt.subplots(figsize=(14, 10))
    data = retention_pivot.to_numpy(dtype=float)
    im = ax.imshow(data, cmap="Blues", aspect="auto", vmin=0.0, vmax=1.0)

    ax.set_xticks(np.arange(len(retention_pivot.columns)))
    ax.set_xticklabels(retention_pivot.columns)
    ax.set_yticks(np.arange(len(retention_pivot.index)))
    ax.set_yticklabels(retention_pivot.index)

    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            val = data[i, j]
            if not np.isnan(val):
                color = "white" if val > 0.5 else "black"
                ax.text(j, i, f"{val:.1%}", ha="center", va="center", color=color)

    fig.colorbar(im, ax=ax)
    ax.set_title("Tasa de Retención por Cohorte (%)")
    ax.set_ylabel("Mes de Cohorte")
    ax.set_xlabel("Índice de Período")
    fig.tight_layout()
    fig.savefig(submission_dir / "cohort_retention_heatmap.png")
    plt.close(fig)

    return retention_out