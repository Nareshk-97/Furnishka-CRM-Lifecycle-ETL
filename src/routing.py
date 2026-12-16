import pandas as pd
import logging

logger = logging.getLogger(__name__)

REFERENCE_DATE = pd.Timestamp("2026-11-16")

RENEWAL_WINDOW_DAYS = 90
ONBOARDING_WINDOW_DAYS = 30
SQL_SCORE_THRESHOLD = 25
ENTERPRISE_SIZE_THRESHOLD = 250

OPEN_TICKET_STATUSES = {"open", "pending", "escalated"}

OPEN_OPPORTUNITY_STAGES = {
    "qualification",
    "proposal",
    "negotiation"
}


def prepare_customer_data(orders, tickets, opportunities):

    order_data = orders.copy()
    ticket_data = tickets.copy()
    opportunity_data = opportunities.copy()

    for column in ["order_date", "contract_end_date"]:
        order_data[column] = pd.to_datetime(
            order_data[column],
            errors="coerce"
        )

    ticket_data["status"] = (
        ticket_data["status"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    ticket_data["severity"] = (
        ticket_data["severity"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    opportunity_data["stage"] = (
        opportunity_data["stage"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.lower()
    )

    return order_data, ticket_data, opportunity_data


def get_customer_context(lead_id, orders, tickets, opportunities):

    lead_orders = orders[orders["lead_id"] == lead_id]
    lead_tickets = tickets[tickets["lead_id"] == lead_id]
    lead_opportunities = opportunities[
        opportunities["lead_id"] == lead_id
    ]

    active_tickets = lead_tickets[
        lead_tickets["status"].isin(OPEN_TICKET_STATUSES)
    ]

    high_severity_ticket = (
        not active_tickets[
            active_tickets["severity"] == "high"
        ].empty
    )

    escalated_ticket = (
        "escalated" in set(active_tickets["status"])
    )

    open_opportunities = lead_opportunities[
        lead_opportunities["stage"].isin(
            OPEN_OPPORTUNITY_STAGES
        )
    ]

    lost_opportunities = lead_opportunities[
        lead_opportunities["stage"] == "closed lost"
    ]

    valid_orders = lead_orders[
        lead_orders["contract_end_date"].notna()
    ]

    latest_order = None

    if not valid_orders.empty:
        latest_order = valid_orders.sort_values(
            "order_date",
            ascending=False
        ).iloc[0]

    return {
        "active_tickets": active_tickets,
        "high_severity_ticket": high_severity_ticket,
        "escalated_ticket": escalated_ticket,
        "open_opportunities": open_opportunities,
        "lost_opportunities": lost_opportunities,
        "latest_order": latest_order
    }


def classify_and_route(leads, orders, tickets, opportunities):

    orders, tickets, opportunities = prepare_customer_data(
        orders,
        tickets,
        opportunities
    )

    routed_leads = []

    for _, lead in leads.iterrows():

        lead_id = lead["lead_id"]
        score = int(lead["lead_score"])

        company_size = pd.to_numeric(
            lead["company_size"],
            errors="coerce"
        )

        lead_status = str(
            lead["lead_status"]
        ).strip().lower()

        context = get_customer_context(
            lead_id,
            orders,
            tickets,
            opportunities
        )

        lifecycle_stage = ""
        assigned_team = ""
        priority = "LOW"
        reason = ""

        latest_order = context["latest_order"]

        # RULE 1: Active high-severity or escalated ticket
        if (
            context["high_severity_ticket"]
            or context["escalated_ticket"]
        ):

            lifecycle_stage = "Support Required"
            assigned_team = "Service"
            priority = "HIGH"

            reason = (
                "Customer has an active high-severity "
                "or escalated support ticket."
            )

        # RULE 2: Contract approaching expiry
        elif latest_order is not None:

            contract_end = latest_order["contract_end_date"]

            days_remaining = (
                contract_end - REFERENCE_DATE
            ).days

            if 0 <= days_remaining <= RENEWAL_WINDOW_DAYS:

                lifecycle_stage = "Renewal Due"
                assigned_team = "Renewals"
                priority = "HIGH"

                reason = (
                    f"Customer contract expires in "
                    f"{days_remaining} days."
                )

            # RULE 3: Expired contract
            elif days_remaining < 0:

                lifecycle_stage = "Former Customer"
                assigned_team = "Win-back"
                priority = "HIGH"

                reason = (
                    "Customer contract has already expired."
                )

            # RULE 4: Recent customer onboarding
            elif (
                0 <= (REFERENCE_DATE - latest_order["order_date"]).days
                <= ONBOARDING_WINDOW_DAYS
            ):

                lifecycle_stage = "New Customer"
                assigned_team = "Customer Success (Onboarding)"
                priority = "HIGH"

                reason = (
                    "Customer placed an order recently "
                    "and requires onboarding."
                )

            # RULE 5: Existing active customer
            else:

                lifecycle_stage = "Active Customer"
                assigned_team = "Account Management"
                priority = "MEDIUM"

                reason = (
                    "Customer has an active subscription "
                    "outside the renewal window."
                )

        # RULE 6: Open sales opportunity
        elif not context["open_opportunities"].empty:

            if (
                pd.notna(company_size)
                and company_size >= ENTERPRISE_SIZE_THRESHOLD
            ):

                assigned_team = "Enterprise Sales"

            else:

                assigned_team = "Inside Sales"

            lifecycle_stage = "Opportunity"
            priority = "HIGH"

            reason = (
                "Lead has an active sales opportunity."
            )

        # RULE 7: Previously lost opportunity
        elif not context["lost_opportunities"].empty:

            lifecycle_stage = "Lost"
            assigned_team = "Win-back"
            priority = "MEDIUM"

            reason = (
                "Lead has a previously closed-lost opportunity."
            )

        # RULE 8: Qualified lead
        elif (
            lead_status == "qualified"
            and score >= SQL_SCORE_THRESHOLD
        ):

            if (
                pd.notna(company_size)
                and company_size >= ENTERPRISE_SIZE_THRESHOLD
            ):

                assigned_team = "Enterprise Sales"

            else:

                assigned_team = "Inside Sales"

            lifecycle_stage = "Sales Qualified"
            priority = "HIGH"

            reason = (
                f"Qualified lead with activity score {score}."
            )

        # RULE 9: Disqualified lead
        elif lead_status == "disqualified":

            lifecycle_stage = "Disqualified"
            assigned_team = "Reactivation"
            priority = "LOW"

            reason = (
                "Lead is marked disqualified and "
                "requires future requalification."
            )

        # RULE 10: Remaining leads
        else:

            lifecycle_stage = "Marketing Nurture"
            assigned_team = "Marketing Nurture"
            priority = "MEDIUM" if score >= 10 else "LOW"

            reason = (
                f"Lead requires further engagement. "
                f"Current activity score: {score}."
            )

        routed_record = lead.to_dict()

        routed_record.update({
            "lifecycle_stage": lifecycle_stage,
            "assigned_team": assigned_team,
            "priority": priority,
            "routing_reason": reason
        })

        routed_leads.append(routed_record)

    result = pd.DataFrame(routed_leads)

    logger.info(
        "Lifecycle classification completed for %s leads.",
        len(result)
    )

    return result