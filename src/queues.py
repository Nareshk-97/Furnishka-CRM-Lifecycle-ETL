import os
import logging
import re

logger = logging.getLogger(__name__)

TEAM_NAMES = [
    "Inside Sales",
    "Enterprise Sales",
    "Customer Success (Onboarding)",
    "Service",
    "Renewals",
    "Win-back",
    "Account Management",
    "Marketing Nurture",
    "Reactivation"
]


def generate_team_queues(routed_leads):

    output_directory = "output/queues"

    os.makedirs(output_directory, exist_ok=True)

    generated_files = {}

    for team in TEAM_NAMES:

        team_data = routed_leads[
            routed_leads["assigned_team"] == team
        ].copy()

        # Sort by priority and lead score
        priority_order = {
            "HIGH": 1,
            "MEDIUM": 2,
            "LOW": 3
        }

        team_data["priority_rank"] = (
            team_data["priority"]
            .map(priority_order)
        )

        team_data = team_data.sort_values(
            ["priority_rank", "lead_score"],
            ascending=[True, False]
        )

        team_data = team_data.drop(
            columns=["priority_rank"]
        )

        # Generate safe filename
        filename = re.sub(
            r"[^a-z0-9]+",
            "_",
            team.lower()
        ).strip("_")

        filepath = os.path.join(
            output_directory,
            f"{filename}.csv"
        )

        team_data.to_csv(
            filepath,
            index=False
        )

        generated_files[team] = {
            "file": filepath,
            "records": len(team_data)
        }

        logger.info(
            "Generated queue for %s: %s records",
            team,
            len(team_data)
        )

    return generated_files