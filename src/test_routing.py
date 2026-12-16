from src.extract import extract_all
from src.cleaning import clean_all
from src.pipeline import process_datasets
from src.routing import classify_and_route


def main():

    # Extract and clean
    raw_datasets = extract_all()
    cleaned_datasets = clean_all(raw_datasets)

    # Validate, deduplicate and score
    final_datasets, quarantine = process_datasets(
        cleaned_datasets
    )

    # Classify and route
    routed_leads = classify_and_route(
        final_datasets["leads"],
        final_datasets["orders"],
        final_datasets["tickets"],
        final_datasets["opportunities"]
    )

    print("\nLIFECYCLE ROUTING RESULTS")
    print("=" * 55)

    print("Total routed leads:", len(routed_leads))

    print("\nTEAM WORKLOAD")
    print("-" * 55)

    print(
        routed_leads["assigned_team"]
        .value_counts()
        .to_string()
    )

    print("\nLIFECYCLE DISTRIBUTION")
    print("-" * 55)

    print(
        routed_leads["lifecycle_stage"]
        .value_counts()
        .to_string()
    )

    print("\nPRIORITY DISTRIBUTION")
    print("-" * 55)

    print(
        routed_leads["priority"]
        .value_counts()
        .to_string()
    )

    print("\nSAMPLE ROUTED LEADS")
    print("-" * 55)

    print(
        routed_leads[
            [
                "lead_id",
                "lifecycle_stage",
                "assigned_team",
                "priority",
                "routing_reason"
            ]
        ].head(15).to_string(index=False)
    )

    # Validation checks
    print("\nROUTING QUALITY CHECK")
    print("-" * 55)

    required_columns = [
        "lifecycle_stage",
        "assigned_team",
        "priority",
        "routing_reason"
    ]

    for column in required_columns:
        print(
            f"{column}:",
            routed_leads[column].notna().all()
        )

    print(
        "Unique teams:",
        routed_leads["assigned_team"].nunique()
    )

    print(
        "Unique lifecycle stages:",
        routed_leads["lifecycle_stage"].nunique()
    )

    print(
        "Duplicate lead IDs:",
        routed_leads["lead_id"].duplicated().sum()
    )


if __name__ == "__main__":
    main()