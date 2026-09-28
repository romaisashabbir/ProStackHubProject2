from pathlib import Path
import pandas as pd


REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "product",
    "category",
    "region",
    "customer_id",
    "quantity",
    "unit_price"
]


def validate_file(file_path):

    df = pd.read_csv(file_path)

    missing_columns = [
        column for column in REQUIRED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing columns: " + ", ".join(missing_columns)
        )

    data = df[REQUIRED_COLUMNS].copy()

    errors = pd.DataFrame(index=data.index)

    # Convert date
    data["order_date"] = pd.to_datetime(
        data["order_date"],
        errors="coerce"
    )

    # Convert numeric fields
    data["quantity"] = pd.to_numeric(
        data["quantity"],
        errors="coerce"
    )

    data["unit_price"] = pd.to_numeric(
        data["unit_price"],
        errors="coerce"
    )

    # Check text fields
    text_columns = [
        "order_id",
        "product",
        "category",
        "region",
        "customer_id"
    ]

    for column in text_columns:

        bad = (
            data[column].isna()
            |
            (data[column].astype(str).str.strip() == "")
        )

        errors.loc[bad, column] = "missing"

    # Date validation
    errors.loc[
        data["order_date"].isna(),
        "order_date"
    ] = "invalid date"

    # Quantity validation
    errors.loc[
        data["quantity"].isna() |
        (data["quantity"] <= 0),
        "quantity"
    ] = "must be greater than 0"

    # Price validation
    errors.loc[
        data["unit_price"].isna() |
        (data["unit_price"] < 0),
        "unit_price"
    ] = "must be 0 or greater"

    invalid_mask = errors.notna().any(axis=1)

    invalid_rows = data.loc[invalid_mask].copy()

    valid_rows = data.loc[~invalid_mask].copy()

    if not invalid_rows.empty:

        invalid_rows["validation_errors"] = (
            errors.loc[invalid_mask]
            .apply(
                lambda row:
                "; ".join(
                    f"{key}: {value}"
                    for key, value in row.dropna().items()
                ),
                axis=1
            )
        )

    valid_rows["order_id"] = (
        valid_rows["order_id"].astype(str)
    )

    valid_rows["customer_id"] = (
        valid_rows["customer_id"].astype(str)
    )

    valid_rows["quantity"] = (
        valid_rows["quantity"].astype(int)
    )

    return valid_rows, invalid_rows


def ingest(incoming_folder, quarantine_folder):

    incoming_folder = Path(incoming_folder)
    quarantine_folder = Path(quarantine_folder)

    quarantine_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    csv_files = sorted(
        incoming_folder.glob("*.csv")
    )

    if not csv_files:
        raise FileNotFoundError(
            "No CSV files found in data/incoming/"
        )

    valid_data = []
    invalid_count = 0

    for file in csv_files:

        valid, invalid = validate_file(file)

        valid_data.append(valid)

        if not invalid.empty:

            invalid_count += len(invalid)

            quarantine_file = (
                quarantine_folder /
                f"{file.stem}_quarantine.csv"
            )

            invalid.to_csv(
                quarantine_file,
                index=False
            )

    combined_data = pd.concat(
        valid_data,
        ignore_index=True
    )

    return combined_data, invalid_count