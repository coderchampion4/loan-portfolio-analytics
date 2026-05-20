# Power BI Dashboard Setup Guide
## Loan Portfolio Analytics

---

## Prerequisites
- Power BI Desktop (free from Microsoft Store)
- SQL Server / PostgreSQL with the loan database loaded, **OR**
- Direct CSV import from the `/data/` folder

---

## Option A – Connect to SQL Database

1. **Open Power BI Desktop** → Get Data → SQL Server
2. Enter your server name and database name
3. Select these tables:
   - `LoanData`
   - `BorrowerDetails`
   - `RegionalData`
   - `TimeDimension`
   - `LoanStatusDetails`
4. Click **Load**

## Option B – Import from CSV Files

1. **Get Data** → Text/CSV
2. Import each file from the `/data/` folder:
   - `loan_data.csv`
   - `borrower_details.csv`
   - `regional_data.csv`
   - `time_dimension.csv`
   - `loan_status_details.csv`

---

## Data Model Relationships

In **Model View**, create these relationships:

| From Table      | Column     | To Table        | Column     | Type        |
|-----------------|------------|-----------------|------------|-------------|
| LoanData        | BorrowerID | BorrowerDetails | BorrowerID | Many-to-One |
| LoanData        | State      | RegionalData    | State      | Many-to-One |
| LoanData        | IssueDate  | TimeDimension   | Date       | Many-to-One |
| LoanData        | LoanStatus | LoanStatusDet.  | LoanStatus | Many-to-One |

---

## DAX Measures

Paste all measures from `dax_measures.txt` into Power BI.
Create a dedicated **Measures Table**:
1. Home → Enter Data → name it "Measures" → Load
2. Right-click the table → New Measure → paste each measure

---

## Dashboard Pages

### Page 1 – Executive Summary
| Visual          | Fields                                  | Notes                     |
|-----------------|-----------------------------------------|---------------------------|
| 6 × Card        | KPI measures (Applications, Funded…)   | Top row                   |
| Line Chart      | X: MonthName, Y: Applications + Funded  | Monthly trends            |
| Donut Chart     | Legend: LoanStatus, Values: Count       | Status distribution       |
| Donut Chart     | Legend: LoanTerm, Values: Count         | Term split                |
| KPI Visuals     | MTD vs PMTD for all main metrics        | Right panel               |

### Page 2 – Regional Analysis
| Visual          | Fields                                  | Notes                     |
|-----------------|-----------------------------------------|---------------------------|
| Filled Map      | Location: State, Size: FundedAmount     | Requires Bing Maps        |
| Bar Chart       | X: FundedAmount, Y: State (top 15)     | Sorted descending         |
| Table           | State, Applications, Funded, AvgRate   | Detailed state table      |

### Page 3 – Borrower Insights
| Visual          | Fields                                  | Notes                     |
|-----------------|-----------------------------------------|---------------------------|
| Bar Chart       | X: EmploymentLength, Y: Applications   | Employment breakdown      |
| Bar Chart       | X: LoanPurpose, Y: FundedAmount        | Purpose analysis          |
| Tree Map        | Group: HomeOwnership, Values: Funded   | Home ownership            |
| Scatter Plot    | X: DTI, Y: InterestRate, Color: Grade  | Risk matrix               |

### Page 4 – Risk & Performance
| Visual          | Fields                                  | Notes                     |
|-----------------|-----------------------------------------|---------------------------|
| Clustered Bar   | X: Grade, Y: Applications by Status   | Grade performance         |
| Line & Bar      | X: Month, Y: MoM change               | Trend analysis            |
| Table           | Grade, DefaultRate, AvgRate, AvgDTI   | Risk table                |

---

## Slicers (Add to All Pages)
- **Date Range** → IssueDate (between)
- **Loan Status** → LoanStatus (multi-select)
- **State** → State (dropdown)
- **Loan Purpose** → LoanPurpose (multi-select)
- **Grade** → Grade (buttons)

---

## Navigation Setup
1. Insert → Buttons → Blank
2. Add text label (Summary / Regional / Borrower / Risk)
3. Format → Action → Page Navigation → select target page
4. Group all nav buttons and paste onto every page

---

## Publishing
1. File → Publish → Publish to Power BI
2. Select your workspace
3. Power BI Service → Share → configure permissions
4. Schedule refresh if connected to live database
