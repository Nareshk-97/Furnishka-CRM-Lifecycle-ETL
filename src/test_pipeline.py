from src.extract import extract_all
from src.cleaning import clean_all
from src.pipeline import process_datasets

import os


def main():

    # Extract
    raw_datasets = extract_all()

    # Clean
    cleaned_datasets = clean_all(raw_datasets)

    # Validate, deduplicate and map
    final_datasets, quarantine = process_datasets(
        cleaned_datasets
    )

    print("\nFINAL CRM PIPELINE RESULTS")
    print("=" * 50)

    for name, dataframe in final_datasets.items():
        print(f"{name}: {len(dataframe)} valid records")

    print("\nQUARANTINE RESULTS")
    print("=" * 50)

    print("Total rejected records:", len(quarantine))

    if not quarantine.empty:
        print("\nRejection reasons:")
        print(
            quarantine.groupby(
                ["dataset", "rejection_reason"]
            ).size()
        )

    # Verify final lead references
    valid_lead_ids = set(
        final_datasets["leads"]["lead_id"]
    )

    print("\nFINAL REFERENTIAL INTEGRITY CHECK")
    print("=" * 50)

    for name in [
        "activities",
        "opportunities",
        "orders",
        "tickets"
    ]:

        unknown = (
            set(final_datasets[name]["lead_id"])
            - valid_lead_ids
        )

        print(f"{name}: {len(unknown)} unknown references")

    # Save quarantine
    os.makedirs("output", exist_ok=True)

    quarantine.to_csv(
        "output/rejected_records.csv",
        index=False
    )

    print("\nQuarantine saved successfully.")


if __name__ == "__main__":
    main()