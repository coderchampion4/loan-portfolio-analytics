-- ============================================================
--  Loan Portfolio Analytics – KPI Queries
-- ============================================================

-- ──────────────────────────────────────────────────────────────
-- KPI 1 · Total Loan Applications
-- ──────────────────────────────────────────────────────────────
SELECT COUNT(*) AS TotalLoanApplications
FROM LoanData;

-- ──────────────────────────────────────────────────────────────
-- KPI 2 · Total Funded Amount
-- ──────────────────────────────────────────────────────────────
SELECT
    SUM(FundedAmount)   AS TotalFundedAmount,
    SUM(AmountReceived) AS TotalAmountReceived,
    SUM(FundedAmount) - SUM(AmountReceived) AS OutstandingBalance
FROM LoanData;

-- ──────────────────────────────────────────────────────────────
-- KPI 3 · Average Interest Rate
-- ──────────────────────────────────────────────────────────────
SELECT
    ROUND(AVG(InterestRate), 2)           AS AvgInterestRate,
    ROUND(MIN(InterestRate), 2)           AS MinInterestRate,
    ROUND(MAX(InterestRate), 2)           AS MaxInterestRate
FROM LoanData;

-- ──────────────────────────────────────────────────────────────
-- KPI 4 · Average Debt-to-Income Ratio
-- ──────────────────────────────────────────────────────────────
SELECT
    ROUND(AVG(DebtToIncomeRatio), 2)      AS AvgDTI,
    ROUND(MIN(DebtToIncomeRatio), 2)      AS MinDTI,
    ROUND(MAX(DebtToIncomeRatio), 2)      AS MaxDTI
FROM LoanData;

-- ──────────────────────────────────────────────────────────────
-- KPI 5 · Good vs Bad Loan Split
-- ──────────────────────────────────────────────────────────────
SELECT
    LoanStatus,
    COUNT(*)                           AS Applications,
    ROUND(SUM(FundedAmount), 2)        AS FundedAmount,
    ROUND(SUM(AmountReceived), 2)      AS AmountReceived,
    ROUND(AVG(InterestRate), 2)        AS AvgInterestRate,
    ROUND(AVG(DebtToIncomeRatio), 2)   AS AvgDTI,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    )                                  AS PctOfTotal
FROM LoanData
GROUP BY LoanStatus
ORDER BY Applications DESC;

-- ──────────────────────────────────────────────────────────────
-- KPI 6 · Month-to-Date (MTD) Metrics (latest month in data)
-- ──────────────────────────────────────────────────────────────
WITH LatestMonth AS (
    SELECT
        EXTRACT(YEAR  FROM MAX(IssueDate)) AS yr,
        EXTRACT(MONTH FROM MAX(IssueDate)) AS mo
    FROM LoanData
)
SELECT
    COUNT(*)                       AS MTD_LoanApplications,
    ROUND(SUM(FundedAmount), 2)    AS MTD_FundedAmount,
    ROUND(SUM(AmountReceived), 2)  AS MTD_AmountReceived,
    ROUND(AVG(InterestRate), 2)    AS MTD_AvgInterestRate
FROM LoanData, LatestMonth
WHERE EXTRACT(YEAR  FROM IssueDate) = yr
  AND EXTRACT(MONTH FROM IssueDate) = mo;

-- ──────────────────────────────────────────────────────────────
-- KPI 7 · Month-over-Month (MoM) Change in Funded Amount
-- ──────────────────────────────────────────────────────────────
WITH Monthly AS (
    SELECT
        EXTRACT(YEAR  FROM IssueDate)  AS yr,
        EXTRACT(MONTH FROM IssueDate)  AS mo,
        SUM(FundedAmount)              AS FundedAmount,
        SUM(AmountReceived)            AS AmountReceived,
        COUNT(*)                       AS Applications
    FROM LoanData
    GROUP BY yr, mo
),
WithLag AS (
    SELECT *,
        LAG(FundedAmount)  OVER (ORDER BY yr, mo) AS PrevFunded,
        LAG(AmountReceived) OVER (ORDER BY yr, mo) AS PrevReceived,
        LAG(Applications)  OVER (ORDER BY yr, mo) AS PrevApplications
    FROM Monthly
)
SELECT
    yr                         AS Year,
    mo                         AS Month,
    Applications,
    ROUND(FundedAmount, 2)     AS FundedAmount,
    ROUND(AmountReceived, 2)   AS AmountReceived,
    ROUND(
        (FundedAmount - PrevFunded) / NULLIF(PrevFunded, 0) * 100, 2
    )                          AS MoM_FundedPct,
    ROUND(
        (Applications - PrevApplications) / NULLIF(PrevApplications, 0) * 100, 2
    )                          AS MoM_ApplicationsPct
FROM WithLag
ORDER BY yr, mo;

-- ──────────────────────────────────────────────────────────────
-- KPI 8 · Year-to-Date (YTD) Metrics
-- ──────────────────────────────────────────────────────────────
SELECT
    EXTRACT(YEAR FROM IssueDate)    AS Year,
    COUNT(*)                        AS YTD_Applications,
    ROUND(SUM(FundedAmount), 2)     AS YTD_FundedAmount,
    ROUND(SUM(AmountReceived), 2)   AS YTD_AmountReceived,
    ROUND(AVG(InterestRate), 2)     AS YTD_AvgInterestRate,
    ROUND(AVG(DebtToIncomeRatio), 2) AS YTD_AvgDTI
FROM LoanData
GROUP BY Year
ORDER BY Year;

-- ──────────────────────────────────────────────────────────────
-- KPI 9 · Top 10 States by Funded Amount
-- ──────────────────────────────────────────────────────────────
SELECT
    State,
    COUNT(*)                       AS Applications,
    ROUND(SUM(FundedAmount), 2)    AS FundedAmount,
    ROUND(AVG(InterestRate), 2)    AS AvgInterestRate,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    )                              AS PctApplications
FROM LoanData
GROUP BY State
ORDER BY FundedAmount DESC
LIMIT 10;

-- ──────────────────────────────────────────────────────────────
-- KPI 10 · Loan Purpose Breakdown
-- ──────────────────────────────────────────────────────────────
SELECT
    LoanPurpose,
    COUNT(*)                        AS Applications,
    ROUND(SUM(FundedAmount), 2)     AS FundedAmount,
    ROUND(AVG(InterestRate), 2)     AS AvgInterestRate,
    ROUND(AVG(DebtToIncomeRatio), 2) AS AvgDTI
FROM LoanData
GROUP BY LoanPurpose
ORDER BY FundedAmount DESC;

-- ──────────────────────────────────────────────────────────────
-- KPI 11 · Loan Term Distribution
-- ──────────────────────────────────────────────────────────────
SELECT
    LoanTerm,
    COUNT(*)                       AS Applications,
    ROUND(SUM(FundedAmount), 2)    AS FundedAmount,
    ROUND(AVG(InterestRate), 2)    AS AvgInterestRate,
    ROUND(
        COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2
    )                              AS PctApplications
FROM LoanData
GROUP BY LoanTerm
ORDER BY Applications DESC;

-- ──────────────────────────────────────────────────────────────
-- KPI 12 · Employment Length vs Loan Performance (JOIN)
-- ──────────────────────────────────────────────────────────────
SELECT
    b.EmploymentLength,
    COUNT(l.LoanID)                 AS TotalLoans,
    ROUND(SUM(l.FundedAmount), 2)   AS FundedAmount,
    ROUND(AVG(l.InterestRate), 2)   AS AvgInterestRate,
    ROUND(AVG(l.DebtToIncomeRatio), 2) AS AvgDTI,
    SUM(CASE WHEN l.LoanStatus = 'GOOD' THEN 1 ELSE 0 END) AS GoodLoans,
    SUM(CASE WHEN l.LoanStatus = 'BAD'  THEN 1 ELSE 0 END) AS BadLoans,
    SUM(CASE WHEN l.LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END) AS DefaultedLoans
FROM LoanData l
INNER JOIN BorrowerDetails b ON l.BorrowerID = b.BorrowerID
GROUP BY b.EmploymentLength
ORDER BY TotalLoans DESC;

-- ──────────────────────────────────────────────────────────────
-- KPI 13 · Home Ownership vs Loan Metrics (JOIN)
-- ──────────────────────────────────────────────────────────────
SELECT
    b.HomeOwnership,
    COUNT(l.LoanID)                  AS TotalLoans,
    ROUND(SUM(l.FundedAmount), 2)    AS FundedAmount,
    ROUND(AVG(l.InterestRate), 2)    AS AvgInterestRate,
    ROUND(AVG(b.AnnualIncome), 2)    AS AvgIncome
FROM LoanData l
INNER JOIN BorrowerDetails b ON l.BorrowerID = b.BorrowerID
GROUP BY b.HomeOwnership
ORDER BY FundedAmount DESC;

-- ──────────────────────────────────────────────────────────────
-- KPI 14 · Loan Grade Performance
-- ──────────────────────────────────────────────────────────────
SELECT
    Grade,
    COUNT(*)                          AS Applications,
    ROUND(AVG(InterestRate), 2)       AS AvgInterestRate,
    ROUND(AVG(DebtToIncomeRatio), 2)  AS AvgDTI,
    ROUND(SUM(FundedAmount), 2)       AS FundedAmount,
    SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END) AS Defaults,
    ROUND(
        SUM(CASE WHEN LoanStatus = 'DEFAULTED' THEN 1 ELSE 0 END) * 100.0
        / NULLIF(COUNT(*), 0), 2
    )                                 AS DefaultRate
FROM LoanData
GROUP BY Grade
ORDER BY Grade;
