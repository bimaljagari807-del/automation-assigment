
import csv

from src.inventory import (
    process_stock_records,
    read_stock_csv,
    generate_low_stock_report
)


def make_record(product_id="P001",
                product_name="Rice",
                quantity="4",
                reorder="10"):

    return {
        "product_id": product_id,
        "product_name": product_name,
        "available_quantity": quantity,
        "reorder_level": reorder
    }


def test_low_stock_product():

    result = process_stock_records([make_record()])

    assert len(result["low_stock"]) == 1
    assert result["low_stock"][0]["product_name"] == "Rice"


def test_sufficient_stock_product():

    record = make_record(quantity="15", reorder="10")

    result = process_stock_records([record])

    assert len(result["sufficient_stock"]) == 1
    assert len(result["low_stock"]) == 0


def test_equal_reorder_level():

    record = make_record(quantity="5", reorder="5")

    result = process_stock_records([record])

    assert len(result["low_stock"]) == 0
    assert len(result["sufficient_stock"]) == 1


def test_negative_quantity():

    record = make_record(quantity="-5")

    result = process_stock_records([record])

    assert len(result["errors"]) == 1


def test_non_numeric_quantity():

    record = make_record(quantity="abc")

    result = process_stock_records([record])

    assert len(result["errors"]) == 1


def test_missing_product_name():

    record = make_record(product_name="")

    result = process_stock_records([record])

    assert len(result["errors"]) == 1


def test_duplicate_product_id():

    records = [
        make_record(),
        make_record(product_name="Sugar")
    ]

    result = process_stock_records(records)

    assert len(result["low_stock"]) == 1
    assert len(result["errors"]) == 1


def test_invalid_record_does_not_block_valid_duplicate_id():

    records = [
        make_record(quantity="-2"),
        make_record(quantity="4")
    ]

    result = process_stock_records(records)

    assert len(result["errors"]) == 1
    assert len(result["low_stock"]) == 1


def test_generate_low_stock_report(tmp_path):

    records = [make_record()]

    result = process_stock_records(records)

    report = tmp_path / "low_stock_report.csv"

    generate_low_stock_report(
        result["low_stock"],
        report
    )

    assert report.exists()

    with open(report, newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 1
    assert rows[0]["product_name"] == "Rice"


def test_read_stock_csv():

    result = read_stock_csv("data/stock.csv")

    assert len(result["low_stock"]) == 4
    assert len(result["sufficient_stock"]) == 4
    assert len(result["errors"]) == 0
