
from pathlib import Path
import pandas as pd
import logging

# Project configuration
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def extract_csv(filename):
    """
    Extract a CSV file from the raw data directory.
    Returns a pandas DataFrame.
    """

    file_path = RAW_DATA_DIR / filename

    if not file_path.exists():
        raise FileNotFoundError(
            f"Required dataset not found: {file_path}"
        )

    df = pd.read_csv(
        file_path,
        dtype=str,
        keep_default_na=False
    )

    logger.info(
        "Extracted %s | Rows: %s | Columns: %s",
        filename,
        len(df),
        len(df.columns)
    )

    return df


def extract_all():
    """
    Extract all five CRM datasets.
    """

    datasets = {
        "leads": "leads.csv",
        "activities": "activities.csv",
        "opportunities": "opportunities.csv",
        "orders": "orders.csv",
        "tickets": "tickets.csv"
    }

    extracted_data = {}

    for name, filename in datasets.items():
        extracted_data[name] = extract_csv(filename)

    logger.info("All CRM datasets extracted successfully.")

    return extracted_data


if __name__ == "__main__":

    data = extract_all()

    print("\nCRM DATA EXTRACTION SUMMARY")
    print("-" * 40)

    for name, df in data.items():
        print(f"{name}: {len(df)} records")
