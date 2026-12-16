import logging
import os

from src.extract import extract_all
from src.cleaning import clean_all
from src.pipeline import process_datasets
from src.routing import classify_and_route
from src.queues import generate_team_queues
from src.database import load_datasets, get_table_counts


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

os.makedirs("output", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("output/pipeline.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# MAIN ETL PIPELINE
# --------------------------------------------------

def run_pipeline():

    try:
        logger.info("=" * 60)
        logger.info("CRM LIFECYCLE ETL PIPELINE STARTED")
        logger.info("=" * 60)

        # 1. EXTRACT
        logger.info("STEP 1: Extracting source CSV files...")

        raw_datasets = extract_all()

        # 2. CLEAN
        logger.info("STEP 2: Cleaning source datasets...")

        cleaned_datasets = clean_all(raw_datasets)

        # 3. VALIDATE, QUARANTINE, DEDUPLICATE AND SCORE
        logger.info("STEP 3: Validating and processing records...")

        final_datasets, quarantine = process_datasets(cleaned_datasets)

        # Save rejected records
        quarantine_path = "output/rejected_records.csv"

        quarantine.to_csv(quarantine_path, index=False)

        logger.info(
            "Quarantined records saved: %s",
            len(quarantine)
        )

        # 4. ROUTE LEADS
        logger.info("STEP 4: Classifying and routing leads...")

        routed_leads = classify_and_route(
            final_datasets["leads"],
            final_datasets["orders"],
            final_datasets["tickets"],
            final_datasets["opportunities"]
        )

        logger.info("Total routed leads: %s", len(routed_leads))

        # 5. GENERATE TEAM QUEUES
        logger.info("STEP 5: Generating team queues...")

        generate_team_queues(routed_leads)

        # 6. LOAD DATA INTO DATABASE
        logger.info("STEP 6: Loading data into relational warehouse...")

        warehouse_datasets = {
            **final_datasets,
            "leads": routed_leads
        }

        load_datasets(warehouse_datasets)

        # 7. VERIFY DATABASE COUNTS
        logger.info("STEP 7: Verifying database records...")

        database_counts = get_table_counts()

        for table_name, count in database_counts.items():
            logger.info("%s: %s records", table_name, count)

        # 8. FINAL SUMMARY
        logger.info("=" * 60)
        logger.info("CRM ETL PIPELINE COMPLETED SUCCESSFULLY")
        logger.info("=" * 60)

        logger.info("Total source leads: %s", len(raw_datasets["leads"]))
        logger.info("Final clean leads: %s", len(routed_leads))
        logger.info("Rejected records: %s", len(quarantine))

        logger.info("Team queues: output/queues/")
        logger.info("Rejected records: %s", quarantine_path)
        logger.info("Database: output/crm_database.db")
        logger.info("Execution log: output/pipeline.log")

        return True

    except Exception:
        logger.exception("CRM ETL PIPELINE FAILED")
        return False


# --------------------------------------------------
# EXECUTION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":

    success = run_pipeline()

    if not success:
        raise SystemExit(1)