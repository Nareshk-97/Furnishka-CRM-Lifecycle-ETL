import logging

from src.validation import validate_all
from src.deduplication import (
    deduplicate_leads,
    update_child_lead_ids
)
from src.scoring import calculate_lead_scores

logger = logging.getLogger(__name__)


def process_datasets(cleaned_datasets):

    # STEP 1: Validate
    valid_datasets, quarantine = validate_all(
        cleaned_datasets
    )

    logger.info("Validation completed.")

    # STEP 2: Deduplicate leads
    canonical_leads, id_mapping = deduplicate_leads(
        valid_datasets["leads"]
    )

    # STEP 3: Update child references
    child_datasets = {
        name: dataframe
        for name, dataframe in valid_datasets.items()
        if name != "leads"
    }

    updated_children = update_child_lead_ids(
        child_datasets,
        id_mapping
    )

    # STEP 4: Calculate scores after mapping
    scored_leads = calculate_lead_scores(
        canonical_leads,
        updated_children["activities"]
    )

    # STEP 5: Prepare final datasets
    final_datasets = {
        "leads": scored_leads,
        **updated_children
    }

    logger.info("CRM processing pipeline completed.")

    return final_datasets, quarantine