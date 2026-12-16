import pandas as pd
import re
import logging

logger = logging.getLogger(__name__)

REFERENCE_DATE = pd.Timestamp("2026-11-16")


def clean_text(value):
    """Normalize text values."""

    if pd.isna(value):
        return None

    value = str(value).strip()

    if not value:
        return None

    return value


def clean_email(email):
    """Validate and normalize email addresses."""

    email = clean_text(email)

    if email is None:
        return None

    email = email.lower()

    pattern = r"^[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}$"

    if not re.match(pattern, email):
        return None

    return email


def clean_phone(phone):
    """Normalize phone numbers."""

    phone = clean_text(phone)

    if phone is None:
        return None

    digits = re.sub(r"\D", "", phone)

    if len(digits) < 10 or len(digits) > 15:
        return None

    return digits


def clean_date(value):
    """Parse supported mixed date formats."""

    value = clean_text(value)

    if value is None:
        return None

    date = pd.to_datetime(
        value,
        format="mixed",
        dayfirst=True,
        errors="coerce"
    )

    if pd.isna(date):
        return None

    return date.normalize()


def clean_amount(value):
    """Convert currency strings into numeric amounts."""

    value = clean_text(value)

    if value is None:
        return None

    value = value.replace("$", "").replace(",", "").strip()

    try:
        amount = float(value)

        if amount < 0:
            return None

        return amount

    except ValueError:
        return None


def clean_leads(leads):

    df = leads.copy()

    # Normalize text fields
    text_columns = [
        "first_name",
        "last_name",
        "company",
        "industry",
        "country",
        "source",
        "owner"
    ]

    for column in text_columns:
        df[column] = df[column].apply(clean_text)

    # Normalize email
    df["email"] = df["email"].apply(clean_email)

    # Normalize phone
    df["phone"] = df["phone"].apply(clean_phone)

    # Normalize dates
    df["created_date"] = df["created_date"].apply(clean_date)

    # Normalize lead status
    df["lead_status"] = (
        df["lead_status"]
        .str.strip()
        .str.lower()
        .str.capitalize()
    )

    # Normalize company size
    df["company_size"] = pd.to_numeric(
        df["company_size"],
        errors="coerce"
    )

    logger.info("Lead cleaning completed: %s rows", len(df))

    return df


def clean_activities(activities):

    df = activities.copy()

    df["activity_type"] = (
        df["activity_type"]
        .str.strip()
        .str.lower()
    )

    df["activity_date"] = df["activity_date"].apply(clean_date)

    logger.info("Activity cleaning completed: %s rows", len(df))

    return df


def clean_opportunities(opportunities):

    df = opportunities.copy()

    df["stage"] = df["stage"].apply(clean_text)

    df["amount"] = df["amount"].apply(clean_amount)

    df["close_date"] = df["close_date"].apply(clean_date)

    logger.info("Opportunity cleaning completed: %s rows", len(df))

    return df


def clean_orders(orders):

    df = orders.copy()

    df["amount"] = df["amount"].apply(clean_amount)

    df["order_date"] = df["order_date"].apply(clean_date)

    df["contract_end_date"] = (
        df["contract_end_date"].apply(clean_date)
    )

    logger.info("Order cleaning completed: %s rows", len(df))

    return df


def clean_tickets(tickets):

    df = tickets.copy()

    df["status"] = (
        df["status"]
        .str.strip()
        .str.capitalize()
    )

    df["severity"] = (
        df["severity"]
        .str.strip()
        .str.capitalize()
    )

    df["opened_date"] = tickets["opened_date"].apply(clean_date)

    logger.info("Ticket cleaning completed: %s rows", len(df))

    return df


def clean_all(datasets):

    cleaned = {
        "leads": clean_leads(datasets["leads"]),
        "activities": clean_activities(datasets["activities"]),
        "opportunities": clean_opportunities(datasets["opportunities"]),
        "orders": clean_orders(datasets["orders"]),
        "tickets": clean_tickets(datasets["tickets"])
    }

    logger.info("All CRM datasets cleaned successfully.")

    return cleaned