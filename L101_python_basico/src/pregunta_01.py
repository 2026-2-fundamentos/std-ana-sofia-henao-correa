import csv
import gzip
from pathlib import Path


def pregunta_01():
    """
    Calcule la suma de los valores de la segunda columna (`value`) del
    archivo `data/data.csv.gz` y retorne el resultado como un número entero.

    Ejemplo del formato de la respuesta:

        214
    """
    path = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"
    with gzip.open(path, "rt", encoding="utf-8") as file:
        sample = file.readline()
        delimiter = "\t" if "\t" in sample else ","
        file.seek(0)
        reader = csv.reader(file, delimiter=delimiter)
        total = 0
        for row in reader:
            if row:
                total += int(row[1])
    return total