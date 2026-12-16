import sqlite3
import logging
import os

logger = logging.getLogger(__name__)

DATABASE_PATH = "output/crm_database.db"


TABLES = [
    "activities",
    "opportunities",
    "orders",
    "tickets",
    "leads"
]


def create_connection():

    os.makedirs("output", exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_tables(connection):

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE leads (
            lead_id TEXT PRIMARY KEY,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            company TEXT,
            company_size REAL,
            industry TEXT,
            country TEXT,
            source TEXT,
            lead_status TEXT,
            created_date TEXT,
            owner TEXT,
            lead_score INTEGER,
            lifecycle_stage TEXT NOT NULL,
            assigned_team TEXT NOT NULL,
            priority TEXT NOT NULL,
            routing_reason TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE activities (
            activity_id TEXT PRIMARY KEY,
            lead_id TEXT NOT NULL,
            activity_type TEXT,
            activity_date TEXT,
            FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE opportunities (
            opp_id TEXT PRIMARY KEY,
            lead_id TEXT NOT NULL,
            stage TEXT,
            amount REAL,
            close_date TEXT,
            FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            lead_id TEXT NOT NULL,
            order_date TEXT,
            amount REAL,
            contract_end_date TEXT,
            FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE tickets (
            ticket_id TEXT PRIMARY KEY,
            lead_id TEXT NOT NULL,
            opened_date TEXT,
            status TEXT,
            severity TEXT,
            FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
        )
    """)

    logger.info("Database tables created successfully.")


def load_dataframe(connection, dataframe, table_name):

    dataframe.to_sql(
        table_name,
        connection,
        if_exists="append",
        index=False
    )

    logger.info(
        "Loaded %s records into %s",
        len(dataframe),
        table_name
    )


def load_datasets(datasets):

    connection = create_connection()

    try:

        # Transactional full refresh
        connection.execute("BEGIN")

        cursor = connection.cursor()

        # Drop child tables before parent table
        for table_name in TABLES:
            cursor.execute(
                f"DROP TABLE IF EXISTS {table_name}"
            )

        # Recreate tables with the latest schema
        create_tables(connection)

        # Load parent table first
        load_dataframe(
            connection,
            datasets["leads"],
            "leads"
        )

        # Load child tables
        for table_name in [
            "activities",
            "opportunities",
            "orders",
            "tickets"
        ]:

            load_dataframe(
                connection,
                datasets[table_name],
                table_name
            )

        connection.commit()

        logger.info(
            "Database full refresh completed successfully."
        )

    except Exception:

        connection.rollback()

        logger.exception(
            "Database loading failed. Transaction rolled back."
        )

        raise

    finally:

        connection.close()


def get_table_counts():

    connection = create_connection()

    try:

        cursor = connection.cursor()

        counts = {}

        for table_name in [
            "leads",
            "activities",
            "opportunities",
            "orders",
            "tickets"
        ]:

            cursor.execute(
                f"SELECT COUNT(*) FROM {table_name}"
            )

            counts[table_name] = cursor.fetchone()[0]

        return counts

    finally:

        connection.close()