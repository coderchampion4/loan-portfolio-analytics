-- ============================================================
--  Loan Portfolio Analytics – Data Cleaning
-- ============================================================

-- ── STEP 1: Inspect for NULLs ──────────────────────────────────────────────────
SELECT
    COUNT(*)                                        AS TotalRows,
    SUM(CASE WHEN LoanID           IS NULL THEN 1 ELSE 0 END) AS Null_LoanID,
    SUM(CASE WHEN BorrowerID       IS NULL THEN 1 ELSE 0 END) AS Null_BorrowerID,
    SUM(CASE WHEN IssueDate        IS NULL THEN 1 ELSE 0 END) AS Null_IssueDate,
    SUM(CASE WHEN FundedAmount     IS NULL THEN 1 ELSE 0 END) AS Null_FundedAmount,
    SUM(CASE WHEN InterestRate     IS NULL THEN 1 ELSE 0 END) AS Null_InterestRate,
    SUM(CASE WHEN DebtToIncomeRatio IS NULL THEN 1 ELSE 0 END) AS Null_DTI,
    SUM(CASE WHEN LoanStatus       IS NULL THEN 1 ELSE 0 END) AS Null_LoanStatus,
    SUM(CASE WHEN LoanPurpose      IS NULL THEN 1 ELSE 0 END) AS Null_LoanPurpose,
    SUM(CASE WHEN State            IS NULL THEN 1 ELSE 0 END) AS Null_State
FROM LoanData;

-- ── STEP 2: Replace NULLs with sensible defaults ───────────────────────────────
UPDATE LoanData
SET
    FundedAmount      = COALESCE(FundedAmount, LoanAmount),
    AmountReceived    = COALESCE(AmountReceived, 0),
    LoanPurpose       = COALESCE(LoanPurpose, 'other'),
    VerificationStatus = COALESCE(VerificationStatus, 'Not Verified');

UPDATE BorrowerDetails
SET
    EmploymentLength = COALESCE(EmploymentLength, '< 1 year'),
    HomeOwnership    = COALESCE(HomeOwnership, 'OTHER'),
    OpenAccounts     = COALESCE(OpenAccounts, 0),
    TotalAccounts    = COALESCE(TotalAccounts, 0);

-- ── STEP 3: Remove exact duplicates ───────────────────────────────────────────
DELETE FROM LoanData
WHERE LoanID IN (
    SELECT LoanID
    FROM (
        SELECT LoanID,
               ROW_NUMBER() OVER (
                   PARTITION BY BorrowerID, IssueDate, FundedAmount
                   ORDER BY LoanID
               ) AS rn
        FROM LoanData
    ) t
    WHERE rn > 1
);

-- ── STEP 4: Standardize text columns ──────────────────────────────────────────
UPDATE LoanData
SET
    LoanStatus  = UPPER(TRIM(LoanStatus)),
    LoanPurpose = LOWER(TRIM(LoanPurpose)),
    State       = UPPER(TRIM(State));

UPDATE BorrowerDetails
SET HomeOwnership = UPPER(TRIM(HomeOwnership));

-- ── STEP 5: Remove outliers ────────────────────────────────────────────────────
-- Interest rates outside realistic bounds (0–50%)
DELETE FROM LoanData
WHERE InterestRate <= 0 OR InterestRate > 50;

-- DTI outliers (< 0 or > 100)
DELETE FROM LoanData
WHERE DebtToIncomeRatio < 0 OR DebtToIncomeRatio > 100;

-- Funded amounts <= 0
DELETE FROM LoanData
WHERE FundedAmount <= 0 OR LoanAmount <= 0;

-- ── STEP 6: Validate LoanStatus values ────────────────────────────────────────
UPDATE LoanData
SET LoanStatus = 'Good'
WHERE LoanStatus NOT IN ('GOOD','BAD','DEFAULTED');

-- ── STEP 7: Normalize VerificationStatus ──────────────────────────────────────
UPDATE LoanData
SET VerificationStatus = CASE
    WHEN LOWER(VerificationStatus) LIKE '%source%' THEN 'Source Verified'
    WHEN LOWER(VerificationStatus) = 'verified'    THEN 'Verified'
    ELSE 'Not Verified'
END;

-- ── STEP 8: Validate CreditScore range ────────────────────────────────────────
UPDATE BorrowerDetails
SET CreditScore = CASE
    WHEN CreditScore < 300 THEN 300
    WHEN CreditScore > 850 THEN 850
    ELSE CreditScore
END;

-- ── STEP 9: Verify counts after cleaning ──────────────────────────────────────
SELECT
    'After cleaning' AS Stage,
    COUNT(*)         AS TotalLoans,
    SUM(FundedAmount)     AS TotalFunded,
    AVG(InterestRate)     AS AvgRate,
    AVG(DebtToIncomeRatio) AS AvgDTI
FROM LoanData;
