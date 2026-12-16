from src.extract import extract_all
from src.cleaning import clean_all
from src.pipeline import process_datasets
from src.routing import classify_and_route
from src.database import load_datasets, get_table_counts


def main():

    print("\nRUNNING CRM PIPELINE")
    print("=" * 45)

    raw_datasets = extract_all()
    cleaned_datasets = clean_all(raw_datasets)

    final_datasets, quarantine = process_datasets(
        cleaned_datasets
    )

    routed_leads = classify_and_route(
        final_datasets["leads"],
        final_datasets["orders"],
        final_datasets["tickets"],
        final_datasets["opportunities"]
    )

    warehouse_datasets = {
        **final_datasets,
        "leads": routed_leads
    }

    print("\nFIRST DATABASE LOAD")
    print("=" * 45)

    load_datasets(warehouse_datasets)

    first_counts = get_table_counts()

    print(first_counts)

    print("\nSECOND DATABASE LOAD")
    print("=" * 45)

    load_datasets(warehouse_datasets)

    second_counts = get_table_counts()

    print(second_counts)

    print("\nIDEMPOTENCY VERIFICATION")
    print("=" * 45)

    print("First load:", first_counts)
    print("Second load:", second_counts)

    print(
        "Idempotency passed:",
        first_counts == second_counts
    )


if __name__ == "__main__":
    main()