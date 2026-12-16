import pandas as pd

from src.routing import classify_and_route


def create_empty_datasets():

    orders = pd.DataFrame(columns=[
        "lead_id",
        "order_date",
        "contract_end_date"
    ])

    tickets = pd.DataFrame(columns=[
        "lead_id",
        "status",
        "severity"
    ])

    opportunities = pd.DataFrame(columns=[
        "lead_id",
        "stage"
    ])

    return orders, tickets, opportunities


def create_lead():

    return pd.DataFrame([{
        "lead_id": "L001",
        "lead_score": 30,
        "company_size": 50,
        "lead_status": "Qualified"
    }])


def test_high_severity_ticket_routes_to_service():

    leads = create_lead()

    orders, tickets, opportunities = create_empty_datasets()

    tickets = pd.DataFrame([{
        "lead_id": "L001",
        "status": "Open",
        "severity": "High"
    }])

    result = classify_and_route(
        leads, orders, tickets, opportunities
    )

    assert result.iloc[0]["assigned_team"] == "Service"
    assert result.iloc[0]["lifecycle_stage"] == "Support Required"
    assert result.iloc[0]["priority"] == "HIGH"


def test_renewal_window_routes_to_renewals():

    leads = create_lead()

    orders, tickets, opportunities = create_empty_datasets()

    orders = pd.DataFrame([{
        "lead_id": "L001",
        "order_date": "2026-01-01",
        "contract_end_date": "2026-12-15"
    }])

    result = classify_and_route(
        leads, orders, tickets, opportunities
    )

    assert result.iloc[0]["assigned_team"] == "Renewals"
    assert result.iloc[0]["lifecycle_stage"] == "Renewal Due"


def test_expired_contract_routes_to_win_back():

    leads = create_lead()

    orders, tickets, opportunities = create_empty_datasets()

    orders = pd.DataFrame([{
        "lead_id": "L001",
        "order_date": "2025-01-01",
        "contract_end_date": "2026-10-01"
    }])

    result = classify_and_route(
        leads, orders, tickets, opportunities
    )

    assert result.iloc[0]["assigned_team"] == "Win-back"
    assert result.iloc[0]["lifecycle_stage"] == "Former Customer"


def test_open_opportunity_routes_to_inside_sales():

    leads = create_lead()

    orders, tickets, opportunities = create_empty_datasets()

    opportunities = pd.DataFrame([{
        "lead_id": "L001",
        "stage": "Proposal"
    }])

    result = classify_and_route(
        leads, orders, tickets, opportunities
    )

    assert result.iloc[0]["assigned_team"] == "Inside Sales"
    assert result.iloc[0]["lifecycle_stage"] == "Opportunity"


def test_enterprise_lead_routes_to_enterprise_sales():

    leads = create_lead()
    leads.loc[0, "company_size"] = 500

    orders, tickets, opportunities = create_empty_datasets()

    opportunities = pd.DataFrame([{
        "lead_id": "L001",
        "stage": "Negotiation"
    }])

    result = classify_and_route(
        leads, orders, tickets, opportunities
    )

    assert result.iloc[0]["assigned_team"] == "Enterprise Sales"


def test_each_lead_has_one_team_and_routing_reason():

    leads = create_lead()

    orders, tickets, opportunities = create_empty_datasets()

    result = classify_and_route(
        leads, orders, tickets, opportunities
    )

    assert len(result) == len(leads)
    assert result["assigned_team"].notna().all()
    assert result["lifecycle_stage"].notna().all()
    assert result["routing_reason"].notna().all()
    assert result["priority"].notna().all()