import pandas as pd
import logging

logger = logging.getLogger(__name__)


def deduplicate_leads(leads):
    df = leads.copy()

    df["normalized_email"] = (
        df["email"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    df["created_date"] = pd.to_datetime(
        df["created_date"],
        errors="coerce"
    )

    id_mapping = {}
    canonical_leads = []

    for email, group in df[df["normalized_email"] != ""].groupby(
        "normalized_email"
    ):
        group = group.sort_values(
            ["created_date", "lead_id"],
            na_position="last"
        )

        canonical_id = group.iloc[0]["lead_id"]

        merged_record = group.iloc[0].copy()

        # Preserve non-empty values from duplicate records
        for column in df.columns:
            if column == "normalized_email":
                continue

            values = group[column].dropna()
            values = values[values.astype(str).str.strip() != ""]

            if len(values) > 0:
                merged_record[column] = values.iloc[0]

        merged_record["lead_id"] = canonical_id
        canonical_leads.append(merged_record)

        for lead_id in group["lead_id"]:
            id_mapping[lead_id] = canonical_id

    # Leads without email are retained individually
    no_email = df[df["normalized_email"] == ""]

    for _, row in no_email.iterrows():
        canonical_leads.append(row)
        id_mapping[row["lead_id"]] = row["lead_id"]

    result = pd.DataFrame(canonical_leads)

    result = result.drop(
        columns=["normalized_email"],
        errors="ignore"
    )

    result = result.reset_index(drop=True)

    logger.info(
        "Original leads: %s | Canonical leads: %s | Duplicates: %s",
        len(df),
        len(result),
        len(df) - len(result)
    )

    return result, id_mapping


def update_child_lead_ids(datasets, id_mapping):

    updated_datasets = {}

    for dataset_name, dataframe in datasets.items():

        df = dataframe.copy()

        if "lead_id" in df.columns:
            df["lead_id"] = df["lead_id"].map(
                lambda lead_id: id_mapping.get(lead_id, lead_id)
            )

        updated_datasets[dataset_name] = df

        logger.info(
            "Updated lead references in %s",
            dataset_name
        )

    return updated_datasets