# Furnishka CRM Lifecycle ETL Pipeline

A Python-based CRM data engineering solution designed to extract, clean, validate, deduplicate, score, classify, and route customer leads through a structured lifecycle management pipeline.

The project transforms raw CRM datasets into reliable, structured, and analytics-ready data to support business operations and decision-making.

---

## 1. Project Overview

The Furnishka CRM Lifecycle ETL Pipeline automates the processing of CRM data across multiple business entities.

It processes customer leads, activities, opportunities, orders, and support tickets through a modular ETL workflow.

The system identifies duplicate records, validates data quality, calculates lead scores, assigns lifecycle stages, routes leads to appropriate teams, and generates analytical reports.

### Key Objectives

- Automate CRM data extraction and transformation.
- Improve data quality and consistency.
- Identify and eliminate duplicate lead records.
- Calculate lead scores using business rules.
- Classify leads based on lifecycle stages.
- Route leads to appropriate business teams.
- Generate operational analytics using SQL.
- Maintain structured and reliable data storage.

---

## 2. Key Features

- Multi-source CSV data extraction.
- Automated data inspection.
- Data cleaning and normalization.
- Data validation and quarantine handling.
- Duplicate lead detection and deduplication.
- Lead scoring and lifecycle classification.
- Intelligent team routing.
- Queue management.
- SQLite database integration.
- SQL-based business analytics.
- Automated pipeline execution.
- Unit testing using Pytest.
- Modular and maintainable Python architecture.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Pandas | Data extraction and manipulation |
| NumPy | Numerical operations |
| SQLite | Structured data storage |
| SQL | Business analytics and reporting |
| Pytest | Automated testing |
| Git | Version control |

---

## 4. Project Architecture

The application follows a modular ETL architecture.

```text
Raw CRM Data
     |
     v
Data Extraction
     |
     v
Data Inspection
     |
     v
Data Cleaning
     |
     v
Data Validation
     |
     v
Duplicate Detection
     |
     v
Lead Scoring
     |
     v
Lifecycle Classification
     |
     v
Team Routing
     |
     v
Queue Management
     |
     v
Database Storage
     |
     v
SQL Analytics
     |
     v
Business Insights
```

Each stage is implemented separately to improve maintainability, testing, and reusability.

---

## 5. Project Structure

```text
Furnishka-CRM-Solution/
│
├── src/
│   ├── extract.py
│   ├── inspect_data.py
│   ├── cleaning.py
│   ├── validation.py
│   ├── deduplication.py
│   ├── scoring.py
│   ├── pipeline.py
│   ├── routing.py
│   ├── queues.py
│   ├── database.py
│   ├── main.py
│   └── run_analytics.py
│
├── sql/
│   └── analytics.sql
│
├── tests/
│   └── Automated test modules
│
├── docs/
│   ├── lifecycle_design.md
│   └── decisions.md
│
├── output/
│   └── analytics/
│
├── requirements.txt
└── README.md
```

---

## 6. ETL Pipeline

### 6.1 Extraction

The extraction module reads the raw CRM datasets.

The pipeline processes the following entities:

| Dataset | Raw Records |
|---|---:|
| Leads | 259 |
| Activities | 963 |
| Opportunities | 99 |
| Orders | 68 |
| Tickets | 82 |

### 6.2 Data Inspection

The system inspects the extracted datasets to understand:

- Dataset structure.
- Column information.
- Missing values.
- Duplicate records.
- Data types.
- Data quality issues.

### 6.3 Data Cleaning

The cleaning module prepares the datasets for further processing.

It handles data normalization and cleaning operations to improve consistency.

### 6.4 Data Validation

The validation module checks records against the expected data requirements.

Invalid records are separated from valid records and handled through quarantine processing.

### 6.5 Deduplication

The deduplication module identifies duplicate customer leads and creates canonical lead records.

**Results:**

- Raw leads: 259
- Canonical leads: 249
- Duplicate records identified: 10

### 6.6 Lead Scoring

The scoring module evaluates leads using defined business logic.

Lead scoring supports prioritization and helps identify leads requiring attention from the appropriate teams.

### 6.7 Lifecycle Classification

The pipeline processes lead information and assigns lifecycle classifications according to the implemented business rules.

### 6.8 Team Routing

The routing module distributes valid leads to appropriate business teams.

**Results:**

- Canonical leads routed: 249
- Teams involved: 9

### 6.9 Queue Management

The queue management module organizes routed leads for downstream business processing.

---

## 7. Data Processing Results

The following results were obtained from the completed pipeline execution.

| Metric | Result |
|---|---:|
| Raw Leads | 259 |
| Canonical Leads | 249 |
| Duplicate Leads Identified | 10 |
| Quarantined Records | 47 |
| Leads Routed | 249 |
| Teams | 9 |

### Database Records

After processing, the database contained:

| Entity | Stored Records |
|---|---:|
| Leads | 249 |
| Activities | 919 |
| Opportunities | 99 |
| Orders | 66 |
| Tickets | 81 |

---

## 8. Database Integration

The project uses SQLite to store processed CRM information.

The database layer handles structured data persistence and supports downstream analytical operations.

The pipeline stores processed entities including:

- Leads
- Activities
- Opportunities
- Orders
- Tickets

---

## 9. SQL Analytics

The project includes SQL-based analytics to generate business insights from the processed CRM datasets.

The analytics module executes five SQL queries.

The analysis focuses on:

- Lead conversion performance.
- Marketing channel effectiveness.
- Business lifecycle performance.
- Operational data analysis.
- Sales-related insights.

### Sample Analytical Finding

Paid Search achieved the highest SQL-or-better conversion rate of **50%** in the generated analytics.

The SQL analytics results are exported as CSV files under:

```text
output/analytics/
```

---

## 10. Installation and Setup

### Prerequisites

- Python 3.10 or later
- pip
- Git
- VS Code (recommended)

### Step 1: Clone the Repository

```bash
git clone https://github.com/Nareshk-97/Furnishka-CRM-Lifecycle-ETL.git
cd Furnishka-CRM-Solution
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Execute the ETL Pipeline

```bash
python -m src.main
```

### Step 6: Execute SQL Analytics

```bash
python -m src.run_analytics
```

---

## 11. Running Automated Tests

The project includes automated tests to verify the implemented pipeline functionality.

Execute the test suite using:

```bash
python -m pytest -v
```

### Latest Test Results

```text
16 passed
```

All 16 automated tests passed in the latest recorded test run.

---

## 12. Design Decisions

The project follows a modular architecture to separate extraction, transformation, validation, routing, storage, and analytics responsibilities.

Important design considerations include:

1. Separate modules for individual pipeline operations.
2. Data validation before downstream processing.
3. Duplicate detection to maintain canonical lead records.
4. Quarantine handling for invalid records.
5. Rule-based lead scoring and routing.
6. Structured database persistence.
7. SQL-based analytics for business insights.
8. Automated tests for pipeline reliability.

Additional implementation decisions are documented in:

```text
docs/decisions.md
docs/lifecycle_design.md
```

---

## 13. Business Value

The CRM Lifecycle ETL Pipeline helps improve business operations through:

- Better CRM data quality.
- Reduced duplicate customer records.
- Improved lead prioritization.
- Structured lifecycle management.
- Automated team-level lead distribution.
- Consistent data storage.
- Data-driven business insights.
- Reduced manual data processing.

---

## 14. Future Enhancements

Potential future improvements include:

- Real-time CRM data integration.
- Automated ETL scheduling.
- Advanced lead scoring using machine learning.
- Interactive business intelligence dashboards.
- Cloud-based database integration.
- Pipeline monitoring and logging.
- Automated data quality reporting.

---

## 15. Conclusion

The Furnishka CRM Lifecycle ETL Pipeline demonstrates a structured approach to CRM data engineering.

By combining Python-based ETL processing, data validation, deduplication, lead scoring, lifecycle classification, team routing, database integration, and SQL analytics, the solution transforms raw CRM datasets into structured and actionable business information.

The modular implementation supports maintainability, testing, and future scalability.

---

**Project:** Furnishka CRM Lifecycle ETL Pipeline  
**Programming Language:** Python  
**Database:** SQLite  
**Analytics:** SQL  
**Testing Framework:** Pytest