from src.extract import extract_all
from src.cleaning import clean_all
from src.pipeline import process_datasets
from src.database import load_datasets, create_connection


def main():

    raw_datasets = extract_all()
    cleaned_datasets = clean_all(raw_datasets)

    final_datasets, quarantine = process_datasets(
        cleaned_datasets
    )

    load_datasets(final_datasets)

    connection = create_connection()
    cursor = connection.cursor()

    print("\nDATABASE VERIFICATION")
    print("=" * 40)

    for table in [
        "leads",
        "activities",
        "opportunities",
        "orders",
        "tickets"
    ]:

        cursor.execute(
            f"SELECT COUNT(*) FROM {table}"
        )

        count = cursor.fetchone()[0]

        print(f"{table}: {count} records")

    cursor.execute("PRAGMA foreign_key_check")

    errors = cursor.fetchall()

    print("\nForeign key errors:", len(errors))

    connection.close()


if __name__ == "__main__":
    main()