from pathlib import Path
import math

import pandas as pd


REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "product",
    "category",
    "region",
    "customer_id",
    "quantity",
    "unit_price",
]


def validate_file(file_path):
    """Return (valid_rows, invalid_rows) after validating a sales CSV."""
    df = pd.read_csv(file_path)

    missing_columns = [
        column for column in REQUIRED_COLUMNS if column not in df.columns
    ]
    if missing_columns:
        raise ValueError("Missing columns: " + ", ".join(missing_columns))

    data = df[REQUIRED_COLUMNS].copy()
    errors = pd.DataFrame(index=data.index)

    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce")
    data["quantity"] = pd.to_numeric(data["quantity"], errors="coerce")
    data["unit_price"] = pd.to_numeric(data["unit_price"], errors="coerce")

    text_columns = ["order_id", "product", "category", "region", "customer_id"]
    for column in text_columns:
        bad = data[column].isna() | (data[column].astype(str).str.strip() == "")
        errors.loc[bad, column] = "missing"

    errors.loc[data["order_date"].isna(), "order_date"] = "invalid date"

    quantity_finite = data["quantity"].map(
        lambda value: pd.notna(value) and math.isfinite(float(value))
    )
    quantity_invalid = (
        ~quantity_finite
        | (data["quantity"] <= 0)
        | ((data["quantity"] % 1) != 0)
    )
    errors.loc[quantity_invalid, "quantity"] = (
        "must be a finite positive whole number"
    )

    price_finite = data["unit_price"].map(
        lambda value: pd.notna(value) and math.isfinite(float(value))
    )
    price_invalid = ~price_finite | (data["unit_price"] < 0)
    errors.loc[price_invalid, "unit_price"] = (
        "must be a finite number that is 0 or greater"
    )

    invalid_mask = errors.notna().any(axis=1)
    invalid_rows = data.loc[invalid_mask].copy()
    valid_rows = data.loc[~invalid_mask].copy()

    if not invalid_rows.empty:
        invalid_rows["validation_errors"] = errors.loc[invalid_mask].apply(
            lambda row: "; ".join(
                f"{key}: {value}" for key, value in row.dropna().items()
            ),
            axis=1,
        )

    valid_rows["order_id"] = valid_rows["order_id"].astype(str)
    valid_rows["customer_id"] = valid_rows["customer_id"].astype(str)
    valid_rows["quantity"] = valid_rows["quantity"].astype(int)

    return valid_rows, invalid_rows


def ingest(incoming_folder, quarantine_folder):
    incoming_folder = Path(incoming_folder)
    quarantine_folder = Path(quarantine_folder)

    if not incoming_folder.is_dir():
        raise FileNotFoundError(
            f"Incoming data folder does not exist: {incoming_folder}"
        )

    quarantine_folder.mkdir(parents=True, exist_ok=True)
    csv_files = sorted(incoming_folder.glob("*.csv"))

    if not csv_files:
        raise FileNotFoundError(
            f"No CSV files found in {incoming_folder}"
        )

    valid_data = []
    invalid_count = 0

    for file in csv_files:
        valid, invalid = validate_file(file)
        valid_data.append(valid)

        if not invalid.empty:
            invalid_count += len(invalid)
            quarantine_file = quarantine_folder / f"{file.stem}_quarantine.csv"
            invalid.to_csv(quarantine_file, index=False)

    combined_data = pd.concat(valid_data, ignore_index=True)
    return combined_data, invalid_count
