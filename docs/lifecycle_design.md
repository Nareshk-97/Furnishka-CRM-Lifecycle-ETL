# CRM Lifecycle Design

## 1. Overview

The CRM Lifecycle ETL Pipeline processes customer and lead
data, identifies lifecycle stages, calculates engagement scores,
and routes leads to the appropriate business teams.

Reference Date: 16 November 2026

## 2. Lifecycle Stages and Team Ownership

| Lifecycle Stage | Assigned Team |
|---|---|
| Support Required | Service |
| Renewal Due | Renewals |
| Former Customer | Win-back |
| New Customer | Customer Success (Onboarding) |
| Active Customer | Account Management |
| Opportunity | Inside Sales / Enterprise Sales |
| Lost | Win-back |
| Sales Qualified | Inside Sales / Enterprise Sales |
| Disqualified | Reactivation |
| Marketing Nurture | Marketing Nurture |

## 3. Routing Precedence

The pipeline applies routing rules in the following order:

1. Active high-severity or escalated support ticket.
2. Contract approaching expiry within 90 days.
3. Expired contract.
4. Recent customer onboarding within 30 days.
5. Existing active customer.
6. Open sales opportunity.
7. Previously lost opportunity.
8. Qualified lead meeting the activity score threshold.
9. Disqualified lead.
10. Remaining leads assigned to Marketing Nurture.

The first matching rule determines the lead's lifecycle stage
and assigned team.

## 4. Lead Scoring

Activity-based scoring is used to measure engagement.

| Activity | Score |
|---|---:|
| Web Visit | 1 |
| Email Open | 2 |
| Form Submit | 5 |
| Call | 6 |
| Meeting | 8 |
| Demo Request | 10 |

The total lead score is calculated by summing the weights
of valid activities associated with each lead.

A qualified lead with a score of at least 25 is treated
as Sales Qualified.

## 5. Enterprise Classification

Leads with company size of at least 250 employees are
assigned to Enterprise Sales when they meet the applicable
sales routing conditions.

Other sales-qualified leads are assigned to Inside Sales.

## 6. Priority Assignment

- HIGH: Support issues, renewal opportunities, expired
  contracts, onboarding, active opportunities and
  sales-qualified leads.
- MEDIUM: Active customer management, lost opportunities
  and engaged nurture leads.
- LOW: Disqualified leads and low-engagement nurture leads.

## 7. Data Quality

The pipeline performs:

- Email normalization and validation.
- Phone number normalization.
- Date parsing and validation.
- Currency and amount conversion.
- Duplicate lead identification.
- Duplicate child-record validation.
- Unknown lead-reference validation.
- Future-dated activity validation.
- Quarantine of invalid records with rejection reasons.

## 8. Output

The pipeline generates:

- A relational SQLite warehouse.
- Nine team-specific CSV queues.
- A rejected-records CSV.
- Five SQL analytics result CSVs.
- Execution logs.

## 9. Routing Explainability

Each routed lead contains:

- Lifecycle stage.
- Assigned team.
- Priority.
- Human-readable routing reason.

This makes routing decisions transparent and auditable.