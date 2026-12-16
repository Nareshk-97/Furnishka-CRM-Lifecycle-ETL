from src.extract import extract_all
from src.cleaning import clean_all
from src.validation import validate_all


def main():

    print("\nSTARTING CRM VALIDATION")

    raw_data = extract_all()

    print("\nSTEP 1: EXTRACTION COMPLETED")

    cleaned_data = clean_all(raw_data)

    print("\nSTEP 2: CLEANING COMPLETED")

    valid_data, quarantine = validate_all(cleaned_data)

    print("\nSTEP 3: VALIDATION COMPLETED")

    print("\nVALID RECORD COUNTS")

    for name, df in valid_data.items():
        print(f"{name}: {len(df)}")

    print("\nQUARANTINE SUMMARY")

    if not quarantine.empty:
        print(
            quarantine.groupby("dataset")["rejection_reason"]
            .count()
        )

        quarantine.to_csv(
            "output/rejected_records.csv",
            index=False
        )

        print("\nRejected records saved successfully.")

    else:
        print("No rejected records.")

    print("\nCRM VALIDATION FINISHED")


if __name__ == "__main__":
    main()