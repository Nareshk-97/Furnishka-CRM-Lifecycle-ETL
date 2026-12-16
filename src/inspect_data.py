from src.extract import extract_all


def inspect_datasets():

    datasets = extract_all()

    for name, df in datasets.items():

        print("\n" + "=" * 60)
        print(f"DATASET: {name.upper()}")
        print("=" * 60)

        print("\n1. COLUMNS:")
        print(df.columns.tolist())

        print("\n2. DATA TYPES:")
        print(df.dtypes)

        print("\n3. MISSING VALUES:")
        print(df.replace("", float("nan")).isnull().sum())

        print("\n4. DUPLICATE ROWS:")
        print(df.duplicated().sum())

        print("\n5. SAMPLE RECORDS:")
        print(df.head(3).to_string(index=False))


if __name__ == "__main__":
    inspect_datasets()