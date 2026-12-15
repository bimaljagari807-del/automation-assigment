
from src.inventory import (
    read_stock_csv,
    generate_low_stock_report
)

INPUT_FILE = "data/stock.csv"
OUTPUT_FILE = "reports/low_stock_report.csv"


def main():

    print("SUPERMARKET AUTOMATION SYSTEM")
    print("=" * 35)

    try:

        results = read_stock_csv(INPUT_FILE)

        print("\nLOW STOCK PRODUCTS")

        for product in results["low_stock"]:
            print(
                f'{product["product_name"]}: '
                f'{product["available_quantity"]} available'
            )

        print("\nSUFFICIENT STOCK PRODUCTS")

        for product in results["sufficient_stock"]:
            print(product["product_name"])

        print("\nINVALID RECORDS")

        for error in results["errors"]:
            print(error)

        generate_low_stock_report(
            results["low_stock"],
            OUTPUT_FILE
        )

        print("\nAutomation completed successfully!")
        print("Report saved:", OUTPUT_FILE)

    except (OSError, ValueError) as error:
        print("Error:", error)


if __name__ == "__main__":
    main()
