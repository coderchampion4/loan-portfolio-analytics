# 🏦 Loan Portfolio Analytics

> End-to-end data analytics project: SQL · Power BI · Python  
> Analyzing 10,000+ loan records to surface KPIs, risk insights, and borrower behavior.

---

## 📌 Project Overview

This project analyzes a large loan portfolio dataset through the full analytics stack:

1. **SQL** – Schema design, data cleaning, KPI queries, advanced analysis (CTEs, window functions, joins)
2. **Power BI** – Interactive multi-page dashboard with slicers, drill-through, and DAX measures
3. **Python** – Synthetic data generation, KPI computation, and chart generation (mirrors Power BI visuals)

---

## 🗂️ Repository Structure

```
loan-portfolio-analytics/
│
├── sql/
│   ├── schema/
│   │   └── 01_create_tables.sql          # Database schema & indexes
│   ├── cleaning/
│   │   └── 02_data_cleaning.sql          # NULL handling, dedup, standardization
│   ├── kpis/
│   │   └── 03_kpi_queries.sql            # All 14 KPI queries
│   └── analysis/
│       └── 04_advanced_analysis.sql      # CTEs, window functions, rankings
│
├── python/
│   ├── generate/
│   │   └── generate_data.py              # Synthetic dataset generator
│   ├── analyze/
│   │   └── kpi_analysis.py               # KPI computation (pandas)
│   └── visualize/
│       └── dashboard_charts.py           # Full dashboard chart builder
│
├── powerbi/
│   ├── dax_measures.txt                  # All DAX measures (copy-paste ready)
│   └── POWERBI_SETUP.md                  # Step-by-step Power BI guide
│
├── data/                                 # Generated CSV files 
├── assets/                               # Generated chart images
├── requirements.txt
└── README.md
```

---

## 📊 Dashboard Preview

![Full Dashboard](assets/dashboard.png)

### Monthly Loan Trends
![Monthly Trend](assets/chart_monthly_trend.png)

### Loan Status Distribution  |  Top States by Funded Amount
![Status](assets/chart_status_donut.png) ![States](assets/chart_top_states.png)

### Funded Amount by Loan Purpose
![Loan Purpose](assets/chart_loan_purpose.png)

### Default Rate by Grade
![Grade Default Rate](assets/chart_grade_default.png)

---

## 📐 Database Schema

```
LoanData (main)
 ├── LoanID · BorrowerID · IssueDate
 ├── LoanAmount · FundedAmount · AmountReceived
 ├── InterestRate · DebtToIncomeRatio
 ├── LoanStatus · LoanPurpose · LoanTerm · Grade
 └── State · VerificationStatus

BorrowerDetails ──< LoanData (via BorrowerID)
RegionalData    ──< LoanData (via State)
TimeDimension   ──< LoanData (via IssueDate)
LoanStatusDetails ─< LoanData (via LoanStatus)
```

---

## 🔑 Key Performance Indicators

| KPI | SQL Technique | Sample Value |
|-----|--------------|--------------|
| Total Loan Applications | `COUNT(*)` | 10,000 |
| Total Funded Amount | `SUM(FundedAmount)` | $201M |
| Total Amount Received | `SUM(AmountReceived)` | $172M |
| Avg Interest Rate | `AVG(InterestRate)` | 12.35% |
| Avg DTI Ratio | `AVG(DebtToIncomeRatio)` | 17.20% |
| Good Loan Rate | Conditional `COUNT` | 84.2% |
| MTD Funded Amount | `DATESMTD` (DAX) | dynamic |
| MoM Change | `LAG()` window function | dynamic |

---

## 🗄️ SQL Techniques Used

| Technique | Purpose |
|-----------|---------|
| `COUNT`, `SUM`, `AVG` | Core KPI aggregation |
| `INNER JOIN`, `LEFT JOIN` | Multi-table analysis |
| `WHERE`, `BETWEEN`, `IN` | Filtering & subsetting |
| `COALESCE` | NULL handling |
| `CASE WHEN` | Conditional logic & pivots |
| `CTEs (WITH …)` | Reusable sub-queries |
| `ROW_NUMBER()`, `RANK()`, `LAG()` | Window functions |
| `DATE_TRUNC`, `EXTRACT` | Time-based grouping |

---

## 📈 Power BI Features

- Line Chart · Filled Map · Donut Charts · Bar Charts · Tree Map
- Slicers (Date, State, Status, Purpose, Grade)
- Drill-through navigation · 4-page report
- DAX: MTD, YTD, MoM, repayment rate, default rate

---

## 🚀 Getting Started

```bash
# 1. Clone
git clone https://github.com/YOUR_USERNAME/loan-portfolio-analytics.git
cd loan-portfolio-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Generate data
python python/generate/generate_data.py

# 4. Run KPI analysis
python python/analyze/kpi_analysis.py

# 5. Build charts
python python/visualize/dashboard_charts.py

# 6. SQL – run scripts in order
#    01_create_tables.sql → import CSVs → 02_data_cleaning.sql → 03_kpi_queries.sql
```

For Power BI setup, see [`powerbi/POWERBI_SETUP.md`](powerbi/POWERBI_SETUP.md).

---

## 📋 Key Insights

- **84.2%** of loans are in Good standing; 9.6% Bad; 6.2% Defaulted
- **Debt consolidation** is the top purpose at 35.5% of all applications
- **Grade A** loans default at 1.6% vs **Grade G** at ~45%
- Higher DTI (>35) correlates with 1.3× greater default probability
- **36-month loans** are preferred (59.2% of portfolio)

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Database | PostgreSQL 14+ / SQL Server 2019+ |
| BI Tool | Microsoft Power BI Desktop |
| Language | Python 3.10+ |
| Libraries | pandas · numpy · matplotlib |

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
