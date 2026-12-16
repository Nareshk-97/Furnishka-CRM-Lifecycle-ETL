from src.extract import extract_all
from src.cleaning import clean_all


def main():

    datasets = extract_all()
    cleaned = clean_all(datasets)

    print("\nOPPORTUNITY STAGES")
    print("=" * 40)
    print(cleaned["opportunities"]["stage"].value_counts(dropna=False))

    print("\nTICKET STATUS")
    print("=" * 40)
    print(cleaned["tickets"]["status"].value_counts(dropna=False))

    print("\nTICKET SEVERITY")
    print("=" * 40)
    print(cleaned["tickets"]["severity"].value_counts(dropna=False))

    print("\nCOMPANY SIZE")
    print("=" * 40)
    print(cleaned["leads"]["company_size"].value_counts(dropna=False))

    print("\nLEAD STATUS")
    print("=" * 40)
    print(cleaned["leads"]["lead_status"].value_counts(dropna=False))


if __name__ == "__main__":
    main()