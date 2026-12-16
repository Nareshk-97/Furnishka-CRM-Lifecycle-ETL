# Design Decisions and Assumptions

## 1. Overview

This document describes the key business assumptions, technical decisions, data-quality policies, and operational considerations used in the CRM Lifecycle ETL pipeline.

The pipeline processes CRM leads and related activities, opportunities, orders, and support tickets to classify leads into lifecycle stages and route them to the appropriate business teams.

**Reference Date:** 16 November 2026

## 2. Business Assumptions

### 2.1 Reference Date
A fixed reference date of 16 November 2026 is used to ensure deterministic lifecycle classification and reproducible results.

In production, this date should be configurable for each pipeline execution.

### 2.2 Renewal Window
Customers whose contract expiration date falls within the next 90 days are classified as Renewal Due and assigned to the Renewals team.

### 2.3 Onboarding Window
Customers with an order placed within the previous 30 days are classified as New Customer and assigned to Customer Success (Onboarding).

### 2.4 Enterprise Classification
Companies with 250 or more employees are considered enterprise customers and are routed to Enterprise Sales when applicable.

### 2.5 Lead Scoring
Lead scores are calculated using activity-based engagement weights.

| Activity | Score |
|---|---:|
| Web Visit | 1 |
| Email Open | 2 |
| Form Submit | 5 |
| Call | 6 |
| Meeting | 8 |
| Demo Request | 10 |

A score of 25 or higher is used as the threshold for Sales Qualified classification when other routing conditions do not take precedence.

### 2.6 Customer Lifetime Value
Customer lifetime value is estimated using the sum of available historical order amounts.

This is a revenue-based proxy, not a complete profitability calculation, because cost, margin, and discount information is unavailable.

### 2.7 SQL-or-Better Definition
For lead source performance analysis, SQL-or-better includes:

- Sales Qualified
- Opportunity
- Active Customer
- New Customer
- Renewal Due
- Support Required

This definition is an analytical assumption used consistently in the SQL query.

## 3. Data Quality Decisions

### 3.1 Email Validation
- Convert emails to lowercase.
- Remove unnecessary whitespace.
- Reject invalid email formats.

### 3.2 Phone Validation
- Remove formatting characters.
- Retain valid phone numbers containing 10–15 digits.
- Reject invalid phone numbers.

### 3.3 Date Validation
- Convert supported date formats into a consistent date representation.
- Reject invalid dates.
- Quarantine future-dated activities relative to the reference date.

### 3.4 Amount Validation
- Remove currency symbols and thousand separators.
- Convert valid amounts into numeric values.
- Reject negative or invalid amounts.

### 3.5 Duplicate Lead Handling
Email addresses are used as the primary deduplication key.

When duplicate leads are identified:
- Retain the earliest-created lead as the canonical record.
- Preserve available information from duplicate records.
- Update child-record references to the canonical lead ID.

### 3.6 Quarantine Policy
Records that fail validation are excluded from the clean processing datasets and saved with rejection reasons.

This allows invalid data to be reviewed without silently losing information.

## 4. Lifecycle Routing Decisions

The routing engine applies precedence rules to assign each clean lead to exactly one lifecycle stage and one responsible team.

The main routing priorities are:

1. High-severity or escalated support issues are prioritized for Service.
2. Contracts expiring within 90 days are routed to Renewals.
3. Expired contracts are routed to Win-back.
4. Recently purchased customers are routed to Customer Success (Onboarding).
5. Existing customers are routed to Account Management.
6. Open opportunities are routed to Inside Sales or Enterprise Sales.
7. Closed-lost opportunities are routed to Win-back.
8. Qualified leads are routed to the appropriate sales team.
9. Disqualified leads are routed to Reactivation.
10. Remaining leads are assigned to Marketing Nurture.

The precedence order prevents a lead from being assigned to multiple teams.

## 5. Priority Decisions

| Priority | Business Interpretation |
|---|---|
| HIGH | Requires immediate sales, renewal, onboarding, or support attention |
| MEDIUM | Requires regular follow-up |
| LOW | Suitable for long-term nurturing or reactivation |

Priority is assigned using the lifecycle classification and business rules.

## 6. Pipeline Engineering Decisions

### 6.1 Modular Architecture
The pipeline is divided into independent modules for extraction, cleaning, validation, deduplication, scoring, routing, queue generation, and database loading.

This improves maintainability and makes individual components easier to test.

### 6.2 Relational Warehouse
SQLite is used to store leads, activities, opportunities, orders, and tickets with relational references.

### 6.3 Idempotency
The warehouse uses transactional full-refresh loading.

Repeated pipeline executions produce consistent database record counts instead of accumulating duplicate records.

### 6.4 Team Queues
Nine separate CSV queues are generated for the responsible business teams.

Records are organized by priority and lead score to help teams identify important follow-up activities.

## 7. Production Operations

### 7.1 Nightly Execution
In production, the pipeline can be scheduled to execute nightly using Windows Task Scheduler, cron, or an orchestration platform.

### 7.2 Monitoring and Failure Detection
The pipeline should maintain execution logs containing:

- Pipeline start and completion timestamps.
- Source and processed row counts.
- Validation and quarantine counts.
- Deduplication statistics.
- Database loading results.
- Execution errors.

A production scheduler should treat a non-zero process exit code as a failed run and notify the responsible team.

Unexpected row-count changes, unusually high quarantine rates, and database loading failures should trigger investigation.

### 7.3 Recovery
A failed run should not publish incomplete team queues or analytics outputs.

The production workflow should validate the run before publishing its results and retain the previous successful outputs until the new run succeeds.

## 8. Rule Changes and Historical Reproducibility

Business rules may change over time, including renewal windows, enterprise thresholds, activity weights, and routing precedence.

To preserve historical accuracy, a production implementation should:

- Maintain version-controlled routing and scoring configurations.
- Assign a rule version to every pipeline execution.
- Record execution IDs and processing timestamps.
- Preserve historical run outputs.
- Apply new rules to future runs without rewriting previous results.

The current implementation provides deterministic processing using a fixed reference date and repeatable database loading. Full historical run versioning is a recommended production enhancement.

## 9. Known Limitations

- Lead scoring weights are heuristic and may require business calibration.
- Email-based deduplication may require manual review when multiple people share an email address.
- Customer lifetime value uses historical order revenue rather than profit.
- The current warehouse uses transactional full-refresh loading rather than maintaining historical snapshots.
- Production alerting and automated scheduling are operational recommendations, not implemented features.

## 10. Conclusion

The design prioritizes data quality, deterministic processing, explainable lifecycle classification, single-team ownership, and reliable analytics.

The modular pipeline provides a foundation for CRM lifecycle management and can be extended with configurable business rules, historical tracking, and production orchestration.