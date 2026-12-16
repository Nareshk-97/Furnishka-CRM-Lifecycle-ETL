from src.extract import extract_all
from src.cleaning import clean_all
from src.deduplication import (
    deduplicate_leads,
    update_child_lead_ids
)


def main():

    datasets = extract_all()
    cleaned = clean_all(datasets)

    # Deduplicate leads
    canonical_leads, id_mapping = deduplicate_leads(
        cleaned["leads"]
    )

    # Update child dataset references
    child_datasets = {
        name: dataframe
        for name, dataframe in cleaned.items()
        if name != "leads"
    }

    updated_children = update_child_lead_ids(
        child_datasets,
        id_mapping
    )

    print("\nCRM DEDUPLICATION RESULTS")
    print("-" * 45)

    print("Original leads:", len(cleaned["leads"]))
    print("Canonical leads:", len(canonical_leads))
    print(
        "Duplicate leads:",
        len(cleaned["leads"]) - len(canonical_leads)
    )

    print("\nCHILD DATASET REFERENCE CHECK")
    print("-" * 45)

    valid_lead_ids = set(canonical_leads["lead_id"])

    for name, dataframe in updated_children.items():

        unknown_ids = set(dataframe["lead_id"]) - valid_lead_ids

        print(f"{name}:")
        print("  Total records:", len(dataframe))
        print("  Unknown lead references:", len(unknown_ids))


if __name__ == "__main__":
    main()