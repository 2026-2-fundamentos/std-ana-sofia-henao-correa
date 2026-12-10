from pathlib import Path
import pandas as pd

ACTIVITY_DIR = Path(__file__).resolve().parents[1]
INPUT_FILE = ACTIVITY_DIR / "data" / "ventas.csv"
OUTPUT_FILE = ACTIVITY_DIR / "submission" / "ventas.csv"

SUPPLIER_REPLACEMENTS = {
    "amazon web services colombia": "Amazon Web Services Colombia",
    "BANCOLOMBIA S.A.": "Bancolombia S.A.",
    "Cementos Argos SA": "Cementos Argos S.A.",
    "cementos argos s.a.": "Cementos Argos S.A.",
    "Corona SAS": "Corona S.A.S.",
    "Ecopetrol  S.A.": "Ecopetrol S.A.",
    "GOOGLE COLOMBIA LTDA.": "Google Colombia Ltda.",
    "Grupo  Éxito  S.A.": "Grupo Éxito S.A.",
    "IBM Colombia SAS.": "IBM Colombia S.A.S.",
    "ibm colombia s.a.s.": "IBM Colombia S.A.S.",
    "MICROSOFT COLOMBIA INC.": "Microsoft Colombia Inc.",
    "Nutresa SA": "Nutresa S.A.",
    "nutresa s.a.": "Nutresa S.A.",
    "oracle colombia ltda.": "Oracle Colombia Ltda.",
    "POSTOBÓN S.A.": "Postobon S.A.",
    "SAP Colombia SAS": "SAP Colombia S.A.S.",
    "Schneider  Electric": "Schneider Electric",
    "SIEMENS S.A.S.": "Siemens S.A.S.",
    "siemens s.a.s.": "Siemens S.A.S.",
    "Sura  S.A.": "Sura S.A.",
    "Telefónica  Colombia": "Telefónica Colombia",
}


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )
    return df


def clean_supplier_column(df: pd.DataFrame) -> pd.DataFrame:
    replacements = {
        " ".join(key.split()).casefold(): value
        for key, value in SUPPLIER_REPLACEMENTS.items()
    }

    def clean_value(value):
        if pd.isna(value):
            return value
        normalized = " ".join(str(value).split())
        return replacements.get(normalized.casefold(), normalized)

    df["supplier"] = df["supplier"].map(clean_value)
    return df


def clean_country_column(df: pd.DataFrame) -> pd.DataFrame:
    df["country"] = "COL"
    return df


def clean_city_column(df: pd.DataFrame) -> pd.DataFrame:
    replacements = {
        "bogotá": "Bogotá",
        "medellin": "Medellín",
        "medellín": "Medellín",
        "sopó": "Sopó",
        "tenjo": "Tenjo",
    }

    df["city"] = df["city"].map(
        lambda value: replacements.get(value.strip().casefold(), value.strip())
        if isinstance(value, str)
        else value
    )
    return df


def clean_purchase_date_column(df: pd.DataFrame) -> pd.DataFrame:
    def parse_date(value):
        if pd.isna(value):
            return pd.NA

        text = str(value).strip()
        if len(text) >= 5 and text[:4].isdigit() and text[4] in "-/.":
            date = pd.to_datetime(text, format="mixed", errors="raise", yearfirst=True)
        elif "-" in text and len(text.split("-")[-1]) == 2:
            date = pd.to_datetime(text, format="%d-%m-%y", errors="raise")
        elif "." in text:
            date = pd.to_datetime(text, format="%d.%m.%Y", errors="raise")
        elif "/" in text:
            parts = text.split("/")
            first, second, _ = map(int, parts)
            if first > 12:
                fmt = "%d/%m/%Y"
            elif second > 12:
                fmt = "%m/%d/%Y"
            else:
                fmt = "%d/%m/%Y"
            date = pd.to_datetime(text, format=fmt, errors="raise")
        else:
            raise ValueError(f"Fecha no reconocida: {value}")

        return date.strftime("%Y-%m-%d")

    df["purchase_date"] = df["purchase_date"].map(parse_date)
    return df


def _parse_locale_number(raw_text: str) -> float:
    cleaned = raw_text.replace("COP", "").replace("$", "").strip().replace(" ", "")
    if "," in cleaned and "." in cleaned:
        if cleaned.rfind(",") > cleaned.rfind("."):
            cleaned = cleaned.replace(".", "").replace(",", ".")
        else:
            cleaned = cleaned.replace(",", "")
    elif "," in cleaned:
        parts = cleaned.split(",")
        if len(parts) > 1 and all(len(p) == 3 for p in parts[1:]) and parts[0].isdigit():
            cleaned = cleaned.replace(",", "")
        else:
            cleaned = cleaned.replace(",", ".")
    elif "." in cleaned:
        parts = cleaned.split(".")
        if len(parts) > 1 and all(len(p) == 3 for p in parts[1:]) and parts[0].isdigit():
            cleaned = cleaned.replace(".", "")
        elif len(parts) > 2:
            cleaned = "".join(parts[:-1]) + "." + parts[-1]
    return float(cleaned)


def clean_amount_column(df: pd.DataFrame) -> pd.DataFrame:
    def clean_amount(value):
        if pd.isna(value):
            return pd.NA

        text = str(value).strip()
        multiplier = 1
        if text.upper().endswith("K"):
            multiplier = 1000
            text = text[:-1].strip()
        elif text.upper().endswith("M"):
            multiplier = 1_000_000
            text = text[:-1].strip()

        number = _parse_locale_number(text) * multiplier
        return int(round(number))

    df["amount"] = df["amount"].map(clean_amount).astype("Int64")
    return df


def clean_discount_column(df: pd.DataFrame) -> pd.DataFrame:
    def clean_discount(value):
        if pd.isna(value):
            return pd.NA

        text = str(value).strip().replace(",", ".")
        if text.endswith("%"):
            return float(text[:-1].strip()) / 100

        number = float(text)
        if 1 < number <= 100:
            return number / 100
        if 0 <= number <= 1:
            return number

        raise ValueError(f"Descuento fuera de rango: {value}")

    df["discount"] = df["discount"].map(clean_discount)
    return df


def clean_weight_column(df: pd.DataFrame) -> pd.DataFrame:
    def clean_weight(value):
        if pd.isna(value):
            return pd.NA

        text = str(value).strip().lower()
        if text.endswith("ton"):
            num = _parse_locale_number(text[:-3])
            return num * 1000
        if text.endswith("kg"):
            return _parse_locale_number(text[:-2])
        if text.endswith("g"):
            return _parse_locale_number(text[:-1]) / 1000

        return _parse_locale_number(text)

    df["weight"] = df["weight"].map(clean_weight)
    return df


def clean_unit_price_column(df: pd.DataFrame) -> pd.DataFrame:
    def clean_unit_price(value):
        if pd.isna(value):
            return pd.NA
        return _parse_locale_number(str(value))

    df["unit_price"] = df["unit_price"].map(clean_unit_price)
    return df


def main():
    df = pd.read_csv(INPUT_FILE)

    df = clean_column_names(df)
    df = clean_supplier_column(df)
    df = clean_country_column(df)
    df = clean_city_column(df)
    df = clean_purchase_date_column(df)
    df = clean_amount_column(df)
    df = clean_discount_column(df)
    df = clean_weight_column(df)
    df = clean_unit_price_column(df)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_FILE, index=False)


if __name__ == "__main__":
    main()