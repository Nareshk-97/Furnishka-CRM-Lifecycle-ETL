from src.extract import extract_all
from src.cleaning import clean_all
from src.pipeline import process_datasets
from src.routing import classify_and_route
from src.queues import generate_team_queues


def main():

    # Extract and clean
    raw_datasets = extract_all()
    cleaned_datasets = clean_all(raw_datasets)

    # Validate, deduplicate and score
    final_datasets, quarantine = process_datasets(
        cleaned_datasets
    )

    # Lifecycle classification and routing
    routed_leads = classify_and_route(
        final_datasets["leads"],
        final_datasets["orders"],
        final_datasets["tickets"],
        final_datasets["opportunities"]
    )

    # Generate nine queues
    generated_files = generate_team_queues(
        routed_leads
    )

    print("\nTEAM QUEUE GENERATION RESULTS")
    print("=" * 55)

    total_records = 0

    for team, details in generated_files.items():

        print(f"\nTeam: {team}")
        print(f"File: {details['file']}")
        print(f"Records: {details['records']}")

        total_records += details["records"]

    print("\nFINAL VERIFICATION")
    print("=" * 55)

    print("Total routed leads:", len(routed_leads))
    print("Total queue records:", total_records)
    print("Total queue files:", len(generated_files))

    print(
        "Queue record validation:",
        total_records == len(routed_leads)
    )


if __name__ == "__main__":
    main()