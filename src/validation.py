import pandas as pd
import logging

logger = logging.getLogger(__name__)

REFERENCE_DATE = pd.Timestamp("2026-11-16")


def validate_leads(df):

    valid = []
    rejected = []

    seen_ids = set()

    for _, row in df.iterrows():

        reasons = []

        lead_id = row["lead_id"]

        if not lead_id:
            reasons.append("Missing lead_id")

        elif lead_id in seen_ids:
            reasons.append("Duplicate lead_id")

        else:
            seen_ids.add(lead_id)

        if not row["first_name"]:
            reasons.append("Missing first_name")

        if not row["last_name"]:
            reasons.append("Missing last_name")

        if not row["email"] and not row["phone"]:
            reasons.append("Missing both email and phone")

        if pd.isna(row["created_date"]):
            reasons.append("Invalid created_date")

        if reasons:
            record = row.to_dict()
            record["rejection_reason"] = "; ".join(reasons)
            rejected.append(record)
        else:
            valid.append(row.to_dict())

    return pd.DataFrame(valid), pd.DataFrame(rejected)


def validate_child_records(df, dataset_name, valid_lead_ids, id_column):

    valid = []
    rejected = []

    seen_ids = set()

    for _, row in df.iterrows():

        reasons = []

        record_id = row[id_column]
        lead_id = row["lead_id"]

        if not record_id:
            reasons.append(f"Missing {id_column}")

        elif record_id in seen_ids:
            reasons.append(f"Duplicate {id_column}")

        else:
            seen_ids.add(record_id)

        if lead_id not in valid_lead_ids:
            reasons.append("Unknown lead_id")

        if dataset_name == "activities":

            if pd.isna(row["activity_date"]):
                reasons.append("Invalid activity_date")

            elif row["activity_date"] > REFERENCE_DATE:
                reasons.append("Future-dated activity")

        elif dataset_name == "opportunities":

            if row["amount"] is None or pd.isna(row["amount"]):
                reasons.append("Invalid opportunity amount")

            if pd.isna(row["close_date"]):
                reasons.append("Invalid close_date")

        elif dataset_name == "orders":

            if row["amount"] is None or pd.isna(row["amount"]):
                reasons.append("Invalid order amount")

            if pd.isna(row["order_date"]):
                reasons.append("Invalid order_date")

            if pd.isna(row["contract_end_date"]):
                reasons.append("Invalid contract_end_date")

        elif dataset_name == "tickets":

            if pd.isna(row["opened_date"]):
                reasons.append("Invalid opened_date")

        if reasons:

            record = row.to_dict()
            record["rejection_reason"] = "; ".join(reasons)
            record["dataset"] = dataset_name

            rejected.append(record)

        else:
            valid.append(row.to_dict())

    return pd.DataFrame(valid), pd.DataFrame(rejected)


def validate_all(datasets):

    valid_leads, rejected_leads = validate_leads(
        datasets["leads"]
    )

    valid_lead_ids = set(valid_leads["lead_id"])

    results = {
        "leads": valid_leads,
        "activities": None,
        "opportunities": None,
        "orders": None,
        "tickets": None
    }

    rejects = [rejected_leads]

    configurations = {
        "activities": "activity_id",
        "opportunities": "opp_id",
        "orders": "order_id",
        "tickets": "ticket_id"
    }

    for dataset_name, id_column in configurations.items():

        valid, rejected = validate_child_records(
            datasets[dataset_name],
            dataset_name,
            valid_lead_ids,
            id_column
        )

        results[dataset_name] = valid
        rejects.append(rejected)

    quarantine = pd.concat(
        rejects,
        ignore_index=True,
        sort=False
    )

    logger.info(
        "Validation completed. Valid leads: %s",
        len(results["leads"])
    )

    logger.info(
        "Quarantined records: %s",
        len(quarantine)
    )

    return results, quarantine