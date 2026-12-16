import sqlite3
import pandas as pd
import os
import logging

from src.database import DATABASE_PATH

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

SQL_FILE = "sql/analytics.sql"
OUTPUT_DIR = "output/analytics"


def run_analytics():

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    try:

        with open(SQL_FILE, "r", encoding="utf-8") as file:
            sql_content = file.read()

        queries = [
            query.strip()
            for query in sql_content.split(";")
            if query.strip()
        ]

        query_number = 0

        for query in queries:

            # Skip comment-only sections
            if not any(
                line.strip() and not line.strip().startswith("--")
                for line in query.splitlines()
            ):
                continue

            query_number += 1

            result = pd.read_sql_query(
                query,
                connection
            )

            print("\n" + "=" * 65)
            print(f"ANALYTICS QUERY {query_number}")
            print("=" * 65)

            print(result.to_string(index=False))

            output_file = os.path.join(
                OUTPUT_DIR,
                f"analytics_{query_number}.csv"
            )

            result.to_csv(
                output_file,
                index=False
            )

            logger.info(
                "Saved analytics result: %s",
                output_file
            )

        print("\nAll analytics queries executed successfully.")

    finally:
        connection.close()


if __name__ == "__main__":
    run_analytics()