-- ============================================================
--  Loan Portfolio Analytics – Database Schema
--  Compatible with: PostgreSQL 14+ | SQL Server 2019+ | MySQL 8+
-- ============================================================

-- ── 1. MAIN TABLE ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS LoanData (
    LoanID              VARCHAR(10)    PRIMARY KEY,
    BorrowerID          VARCHAR(10)    NOT NULL,
    IssueDate           DATE           NOT NULL,
    LoanAmount          DECIMAL(12,2)  NOT NULL,
    FundedAmount        DECIMAL(12,2)  NOT NULL,
    AmountReceived      DECIMAL(12,2)  DEFAULT 0,
    InterestRate        DECIMAL(5,2)   NOT NULL,
    DebtToIncomeRatio   DECIMAL(5,2)   NOT NULL,
    LoanStatus          VARCHAR(20)    NOT NULL
                            CHECK (LoanStatus IN ('Good','Bad','Defaulted')),
    LoanPurpose         VARCHAR(50)    NOT NULL,
    LoanTerm            VARCHAR(15)    NOT NULL
                            CHECK (LoanTerm IN ('36 months','60 months')),
    Grade               CHAR(1)        NOT NULL
                            CHECK (Grade IN ('A','B','C','D','E','F','G')),
    State               CHAR(2)        NOT NULL,
    VerificationStatus  VARCHAR(20)    NOT NULL,
    CreatedAt           TIMESTAMP      DEFAULT CURRENT_TIMESTAMP
);

-- ── 2. BORROWER DETAILS ────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS BorrowerDetails (
    BorrowerID        VARCHAR(10)   PRIMARY KEY,
    AnnualIncome      DECIMAL(14,2) NOT NULL,
    EmploymentLength  VARCHAR(15)   NOT NULL,
    HomeOwnership     VARCHAR(10)   NOT NULL
                          CHECK (HomeOwnership IN ('OWN','RENT','MORTGAGE','OTHER')),
    CreditScore       SMALLINT      NOT NULL
                          CHECK (CreditScore BETWEEN 300 AND 850),
    OpenAccounts      SMALLINT      NOT NULL DEFAULT 0,
    TotalAccounts     SMALLINT      NOT NULL DEFAULT 0,
    FOREIGN KEY (BorrowerID) REFERENCES LoanData(BorrowerID)
        ON DELETE CASCADE
);

-- ── 3. REGIONAL DATA ───────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS RegionalData (
    State             CHAR(2)        PRIMARY KEY,
    LoanApplications  INT            NOT NULL DEFAULT 0,
    FundedAmount      DECIMAL(16,2)  NOT NULL DEFAULT 0,
    AmountReceived    DECIMAL(16,2)  NOT NULL DEFAULT 0
);

-- ── 4. TIME DIMENSION ──────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS TimeDimension (
    Date        DATE        PRIMARY KEY,
    Day         SMALLINT    NOT NULL,
    Month       SMALLINT    NOT NULL,
    MonthName   VARCHAR(12) NOT NULL,
    Quarter     SMALLINT    NOT NULL,
    Year        SMALLINT    NOT NULL,
    WeekOfYear  SMALLINT    NOT NULL,
    DayOfWeek   VARCHAR(12) NOT NULL
);

-- ── 5. LOAN STATUS DETAILS ─────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS LoanStatusDetails (
    LoanStatus        VARCHAR(20)   PRIMARY KEY,
    TotalApplications INT           NOT NULL DEFAULT 0,
    FundedAmount      DECIMAL(16,2) NOT NULL DEFAULT 0,
    AmountReceived    DECIMAL(16,2) NOT NULL DEFAULT 0,
    AvgInterestRate   DECIMAL(5,2)  NOT NULL DEFAULT 0,
    AvgDTI            DECIMAL(5,2)  NOT NULL DEFAULT 0
);

-- ── INDEXES ────────────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_loan_issue_date  ON LoanData (IssueDate);
CREATE INDEX IF NOT EXISTS idx_loan_status      ON LoanData (LoanStatus);
CREATE INDEX IF NOT EXISTS idx_loan_state       ON LoanData (State);
CREATE INDEX IF NOT EXISTS idx_loan_purpose     ON LoanData (LoanPurpose);
CREATE INDEX IF NOT EXISTS idx_loan_grade       ON LoanData (Grade);
CREATE INDEX IF NOT EXISTS idx_loan_borrower    ON LoanData (BorrowerID);
