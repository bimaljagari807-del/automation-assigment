
import csv
from pathlib import Path

REQUIRED_FIELDS = [
    "product_id",
    "product_name",
    "available_quantity",
    "reorder_level"
]


def process_stock_records(records):

    low_stock = []
    sufficient_stock = []
    errors = []

    seen_ids = set()

    for row_number, record in enumerate(records, start=2):

        # Check missing fields
        missing = [
            field for field in REQUIRED_FIELDS
            if not str(record.get(field) or "").strip()
        ]

        if missing:
            errors.append({
                "row": row_number,
                "reason": f"Missing fields: {missing}"
            })
            continue

        product_id = str(record["product_id"]).strip()
        product_name = str(record["product_name"]).strip()

        # Check duplicate product ID
        if product_id in seen_ids:
            errors.append({
                "row": row_number,
                "reason": "Duplicate product ID"
            })
            continue

        # Validate quantities
        try:
            quantity = int(record["available_quantity"])
            reorder = int(record["reorder_level"])

            if quantity < 0 or reorder < 0:
                raise ValueError

        except (ValueError, TypeError):
            errors.append({
                "row": row_number,
                "reason": "Invalid or negative quantity"
            })
            continue

        # Register ID after successful validation
        seen_ids.add(product_id)

        product = {
            "product_id": product_id,
            "product_name": product_name,
            "available_quantity": quantity,
            "reorder_level": reorder
        }

        # Compare stock quantity
        if quantity < reorder:
            low_stock.append(product)
        else:
            sufficient_stock.append(product)

    return {
        "low_stock": low_stock,
        "sufficient_stock": sufficient_stock,
        "errors": errors
    }


def read_stock_csv(file_path):

    with open(file_path, "r", newline="", encoding="utf-8") as file:

        reader = csv.DictReader(file)

        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing headers")

        missing_headers = [
            field for field in REQUIRED_FIELDS
            if field not in reader.fieldnames
        ]

        if missing_headers:
            raise ValueError(
                f"Missing CSV headers: {missing_headers}"
            )

        return process_stock_records(reader)


def generate_low_stock_report(low_stock, output_path):

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=REQUIRED_FIELDS
        )

        writer.writeheader()
        writer.writerows(low_stock)

    return output_path
