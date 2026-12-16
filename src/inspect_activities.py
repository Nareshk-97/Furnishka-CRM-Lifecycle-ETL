from src.extract import extract_all
from src.cleaning import clean_all

def main():

    datasets = extract_all()
    cleaned = clean_all(datasets)

    activities = cleaned["activities"]

    print("\nACTIVITY TYPE COUNTS")
    print("=" * 40)

    print(
        activities["activity_type"]
        .value_counts(dropna=False)
    )

    print("\nACTIVITY DATE RANGE")
    print("=" * 40)

    print("Earliest:", activities["activity_date"].min())
    print("Latest:", activities["activity_date"].max())


if __name__ == "__main__":
    main()