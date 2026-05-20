-- ============================================================
--  Loan Portfolio Analytics – Advanced Analysis Queries
--  Techniques: CTEs · Window Functions · Rankings · Pivots
-- ============================================================

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 1 · Quarterly Trend with Running Totals (CTE)
-- ──────────────────────────────────────────────────────────────
WITH QuarterlyMetrics AS (
    SELECT
        EXTRACT(YEAR    FROM IssueDate)    AS Year,
        EXTRACT(QUARTER FROM IssueDate)    AS Quarter,
        COUNT(*)                           AS Applications,
        SUM(FundedAmount)                  AS FundedAmount,
        SUM(AmountReceived)                AS AmountReceived,
        AVG(InterestRate)                  AS AvgRate
    FROM LoanData
    GROUP BY Year, Quarter
)
SELECT
    Year,
    Quarter,
    Applications,
    ROUND(FundedAmount, 2)         AS FundedAmount,
    ROUND(AmountReceived, 2)       AS AmountReceived,
    ROUND(AvgRate, 2)              AS AvgInterestRate,
    SUM(Applications)  OVER (PARTITION BY Year ORDER BY Quarter) AS YTD_Applications,
    SUM(FundedAmount)  OVER (PARTITION BY Year ORDER BY Quarter) AS YTD_Funded
FROM QuarterlyMetrics
ORDER BY Year, Quarter;

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 2 · State Rankings by Performance (Window + CTE)
-- ──────────────────────────────────────────────────────────────
WITH StateMetrics AS (
    SELECT
        State,
        COUNT(*)                          AS Applications,
        SUM(FundedAmount)                 AS FundedAmount,
        SUM(AmountReceived)               AS AmountReceived,
        AVG(InterestRate)                 AS AvgRate,
        AVG(DebtToIncomeRatio)            AS AvgDTI,
        SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END) AS Defaults
    FROM LoanData
    GROUP BY State
)
SELECT
    State,
    Applications,
    ROUND(FundedAmount, 2)          AS FundedAmount,
    ROUND(AvgRate, 2)               AS AvgInterestRate,
    ROUND(
        Defaults * 100.0 / NULLIF(Applications, 0), 2
    )                               AS DefaultRate,
    RANK() OVER (ORDER BY FundedAmount   DESC) AS FundedRank,
    RANK() OVER (ORDER BY Applications   DESC) AS ApplicationRank,
    RANK() OVER (ORDER BY Defaults ASC)        AS SafestStateRank
FROM StateMetrics
ORDER BY FundedRank;

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 3 · Cohort Analysis – Issue Month Repayment (CTE)
-- ──────────────────────────────────────────────────────────────
WITH Cohorts AS (
    SELECT
        DATE_TRUNC('month', IssueDate)::DATE    AS CohortMonth,
        COUNT(*)                                 AS CohortSize,
        SUM(FundedAmount)                        AS TotalFunded,
        SUM(AmountReceived)                      AS TotalReceived,
        SUM(CASE WHEN LoanStatus = 'GOOD'      THEN 1 ELSE 0 END) AS GoodLoans,
        SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END) AS Defaulted
    FROM LoanData
    GROUP BY CohortMonth
)
SELECT
    CohortMonth,
    CohortSize,
    ROUND(TotalFunded, 2)                    AS TotalFunded,
    ROUND(TotalReceived, 2)                  AS TotalReceived,
    ROUND(TotalReceived / NULLIF(TotalFunded, 0) * 100, 2)  AS RepaymentRate,
    ROUND(Defaulted * 100.0 / NULLIF(CohortSize, 0), 2)     AS DefaultRate,
    ROUND(GoodLoans * 100.0 / NULLIF(CohortSize, 0), 2)     AS GoodLoanRate
FROM Cohorts
ORDER BY CohortMonth;

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 4 · Top Borrowers by Funded Amount (Window ROW_NUMBER)
-- ──────────────────────────────────────────────────────────────
WITH RankedLoans AS (
    SELECT
        l.LoanID,
        l.BorrowerID,
        l.FundedAmount,
        l.InterestRate,
        l.LoanStatus,
        l.LoanPurpose,
        b.AnnualIncome,
        b.CreditScore,
        b.HomeOwnership,
        ROW_NUMBER() OVER (ORDER BY l.FundedAmount DESC) AS FundedRank,
        NTILE(4)     OVER (ORDER BY l.FundedAmount DESC) AS FundedQuartile
    FROM LoanData l
    JOIN BorrowerDetails b ON l.BorrowerID = b.BorrowerID
)
SELECT *
FROM RankedLoans
WHERE FundedRank <= 20
ORDER BY FundedRank;

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 5 · Month-over-Month Change (LAG window function)
-- ──────────────────────────────────────────────────────────────
WITH Monthly AS (
    SELECT
        TO_CHAR(IssueDate, 'YYYY-MM') AS YearMonth,
        COUNT(*)                       AS Applications,
        SUM(FundedAmount)              AS Funded,
        SUM(AmountReceived)            AS Received,
        AVG(InterestRate)              AS AvgRate
    FROM LoanData
    GROUP BY YearMonth
),
Changes AS (
    SELECT *,
        LAG(Applications) OVER (ORDER BY YearMonth) AS PrevApplications,
        LAG(Funded)       OVER (ORDER BY YearMonth) AS PrevFunded,
        LAG(AvgRate)      OVER (ORDER BY YearMonth) AS PrevRate
    FROM Monthly
)
SELECT
    YearMonth,
    Applications,
    ROUND(Funded, 2)                                AS Funded,
    ROUND(
        (Applications - PrevApplications) * 100.0
        / NULLIF(PrevApplications, 0), 1
    )                                               AS MoM_Applications_Pct,
    ROUND(
        (Funded - PrevFunded) * 100.0
        / NULLIF(PrevFunded, 0), 1
    )                                               AS MoM_Funded_Pct,
    ROUND(AvgRate - PrevRate, 2)                    AS Rate_Change_bps
FROM Changes
ORDER BY YearMonth;

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 6 · Risk Segmentation (Grade × Status cross-tab)
-- ──────────────────────────────────────────────────────────────
SELECT
    Grade,
    SUM(CASE WHEN LoanStatus = 'GOOD'      THEN 1 ELSE 0 END) AS Good,
    SUM(CASE WHEN LoanStatus = 'BAD'       THEN 1 ELSE 0 END) AS Bad,
    SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END) AS Defaulted,
    COUNT(*)                                                   AS Total,
    ROUND(
        SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                                          AS DefaultRate
FROM LoanData
GROUP BY Grade
ORDER BY Grade;

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 7 · DTI Buckets – Loan Performance by Risk Band
-- ──────────────────────────────────────────────────────────────
SELECT
    CASE
        WHEN DebtToIncomeRatio < 10  THEN 'Low (0–10)'
        WHEN DebtToIncomeRatio < 20  THEN 'Medium (10–20)'
        WHEN DebtToIncomeRatio < 35  THEN 'High (20–35)'
        ELSE                              'Very High (35+)'
    END                                  AS DTI_Band,
    COUNT(*)                             AS Applications,
    ROUND(AVG(FundedAmount), 2)          AS AvgFunded,
    ROUND(AVG(InterestRate), 2)          AS AvgInterestRate,
    ROUND(
        SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(*), 2
    )                                    AS DefaultRate
FROM LoanData
GROUP BY DTI_Band
ORDER BY MIN(DebtToIncomeRatio);

-- ──────────────────────────────────────────────────────────────
-- ANALYSIS 8 · Full Borrower Profile Join (3-table)
-- ──────────────────────────────────────────────────────────────
SELECT
    l.LoanID,
    l.IssueDate,
    l.FundedAmount,
    l.AmountReceived,
    l.InterestRate,
    l.LoanStatus,
    l.LoanPurpose,
    l.Grade,
    b.AnnualIncome,
    b.EmploymentLength,
    b.HomeOwnership,
    b.CreditScore,
    r.LoanApplications AS StateAppCount,
    r.FundedAmount     AS StateFundedTotal
FROM LoanData l
INNER JOIN BorrowerDetails b ON l.BorrowerID = b.BorrowerID
LEFT JOIN  RegionalData    r ON l.State       = r.State
LIMIT 500;
