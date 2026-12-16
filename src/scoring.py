import pandas as pd
import logging

logger = logging.getLogger(__name__)

ACTIVITY_WEIGHTS = {
    "web_visit": 1,
    "email_open": 2,
    "form_submit": 5,
    "call": 6,
    "meeting": 8,
    "demo_request": 10
}


def calculate_lead_scores(leads, activities):

    activity_data = activities.copy()

    activity_data["activity_score"] = (
        activity_data["activity_type"]
        .map(ACTIVITY_WEIGHTS)
        .fillna(0)
    )

    # Calculate total score for each lead
    scores = (
        activity_data.groupby("lead_id")["activity_score"]
        .sum()
        .reset_index(name="lead_score")
    )

    # Include leads with no activities
    result = leads.merge(
        scores,
        on="lead_id",
        how="left"
    )

    result["lead_score"] = (
        result["lead_score"]
        .fillna(0)
        .astype(int)
    )

    logger.info(
        "Lead scoring completed for %s leads",
        len(result)
    )

    return result