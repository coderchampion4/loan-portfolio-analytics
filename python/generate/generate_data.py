"""
Loan Portfolio Analytics - Sample Data Generator
Generates realistic synthetic loan data matching the project schema.
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import os

random.seed(42)
np.random.seed(42)

# ─── CONFIG ────────────────────────────────────────────────────────────────────
N_LOANS = 10000
START_DATE = datetime(2021, 1, 1)
END_DATE   = datetime(2023, 12, 31)
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "../../data")

# ─── LOOKUP DATA ───────────────────────────────────────────────────────────────
STATES = [
    "CA","TX","FL","NY","PA","IL","OH","GA","NC","MI",
    "NJ","VA","WA","AZ","MA","TN","IN","MO","MD","WI",
    "CO","MN","SC","AL","LA","KY","OR","OK","CT","IA",
    "UT","MS","AR","NV","KS","NM","NE","WV","ID","HI",
    "NH","ME","RI","MT","DE","SD","ND","AK","VT","WY",
]

LOAN_PURPOSES = [
    "debt_consolidation","credit_card","home_improvement","other",
    "major_purchase","medical","small_business","car","vacation","education",
]
PURPOSE_WEIGHTS = [0.35,0.20,0.12,0.10,0.07,0.05,0.04,0.03,0.02,0.02]

HOME_OWNERSHIP = ["RENT","OWN","MORTGAGE","OTHER"]
HOME_WEIGHTS   = [0.45,0.15,0.38,0.02]

EMP_LENGTHS = [
    "< 1 year","1 year","2 years","3 years","4 years",
    "5 years","6 years","7 years","8 years","9 years","10+ years",
]
EMP_WEIGHTS = [0.09,0.07,0.08,0.08,0.06,0.08,0.06,0.06,0.06,0.05,0.31]

LOAN_GRADES = ["A","B","C","D","E","F","G"]
GRADE_WEIGHTS = [0.15,0.25,0.27,0.18,0.09,0.04,0.02]

LOAN_TERMS = ["36 months","60 months"]
TERM_WEIGHTS = [0.60,0.40]

VERIFICATION = ["Verified","Source Verified","Not Verified"]
VERIF_WEIGHTS = [0.35,0.30,0.35]


def random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + timedelta(days=random.randint(0, delta.days))


def grade_to_rate(grade: str) -> float:
    base = {"A":5.5,"B":8.5,"C":12.0,"D":16.0,"E":20.5,"F":24.0,"G":28.0}
    return round(base[grade] + np.random.normal(0, 0.8), 2)


def determine_status(grade: str, dti: float, emp_length: str) -> str:
    default_prob = {"A":0.05,"B":0.08,"C":0.14,"D":0.20,"E":0.28,"F":0.36,"G":0.45}
    p_default = default_prob[grade]
    if dti > 30: p_default *= 1.3
    if emp_length == "< 1 year": p_default *= 1.2
    p_default = min(p_default, 0.60)
    p_bad = p_default * 0.6
    p_def = p_default * 0.4
    r = random.random()
    if r < p_def:    return "Defaulted"
    elif r < p_def + p_bad: return "Bad"
    else:            return "Good"


# ─── GENERATE LOANS ────────────────────────────────────────────────────────────
print("Generating loan data …")
loans = []
for i in range(1, N_LOANS + 1):
    loan_id     = f"L{i:06d}"
    borrower_id = f"B{i:06d}"
    grade       = random.choices(LOAN_GRADES, GRADE_WEIGHTS)[0]
    term        = random.choices(LOAN_TERMS, TERM_WEIGHTS)[0]
    interest    = grade_to_rate(grade)
    annual_inc  = round(np.random.lognormal(10.9, 0.5))          # ~55k median
    loan_amt    = round(random.uniform(1000, 40000), -2)
    funded      = loan_amt * random.uniform(0.95, 1.0)
    funded      = round(funded, -2)
    dti         = round(np.random.beta(2, 5) * 60, 2)            # 0–60
    emp_len     = random.choices(EMP_LENGTHS, EMP_WEIGHTS)[0]
    home_own    = random.choices(HOME_OWNERSHIP, HOME_WEIGHTS)[0]
    purpose     = random.choices(LOAN_PURPOSES, PURPOSE_WEIGHTS)[0]
    state       = random.choices(STATES)[0]
    issue_date  = random_date(START_DATE, END_DATE)
    status      = determine_status(grade, dti, emp_len)
    verif       = random.choices(VERIFICATION, VERIF_WEIGHTS)[0]

    # Amount received depends on loan status
    if status == "Good":
        pct_received = random.uniform(0.85, 1.00)
    elif status == "Bad":
        pct_received = random.uniform(0.40, 0.85)
    else:
        pct_received = random.uniform(0.10, 0.50)

    amount_received = round(funded * pct_received, 2)

    loans.append({
        "LoanID": loan_id,
        "BorrowerID": borrower_id,
        "IssueDate": issue_date.date(),
        "LoanAmount": loan_amt,
        "FundedAmount": funded,
        "AmountReceived": amount_received,
        "InterestRate": interest,
        "DebtToIncomeRatio": dti,
        "LoanStatus": status,
        "LoanPurpose": purpose,
        "LoanTerm": term,
        "Grade": grade,
        "State": state,
        "VerificationStatus": verif,
    })

loan_df = pd.DataFrame(loans)

# ─── BORROWER DETAILS ──────────────────────────────────────────────────────────
print("Generating borrower details …")
borrowers = []
for i, row in loan_df.iterrows():
    borrowers.append({
        "BorrowerID": row["BorrowerID"],
        "AnnualIncome": round(np.random.lognormal(10.9, 0.5)),
        "EmploymentLength": random.choices(EMP_LENGTHS, EMP_WEIGHTS)[0],
        "HomeOwnership": random.choices(HOME_OWNERSHIP, HOME_WEIGHTS)[0],
        "CreditScore": random.randint(550, 850),
        "OpenAccounts": random.randint(1, 30),
        "TotalAccounts": random.randint(5, 60),
    })
borrower_df = pd.DataFrame(borrowers)

# ─── REGIONAL DATA ─────────────────────────────────────────────────────────────
print("Generating regional data …")
regional_df = (
    loan_df.groupby("State")
    .agg(
        LoanApplications=("LoanID", "count"),
        FundedAmount=("FundedAmount", "sum"),
        AmountReceived=("AmountReceived", "sum"),
    )
    .reset_index()
    .round(2)
)

# ─── TIME DIMENSION ────────────────────────────────────────────────────────────
print("Generating time dimension …")
date_range = pd.date_range(START_DATE, END_DATE, freq="D")
time_df = pd.DataFrame({
    "Date": date_range,
    "Day": date_range.day,
    "Month": date_range.month,
    "MonthName": date_range.strftime("%B"),
    "Quarter": date_range.quarter,
    "Year": date_range.year,
    "WeekOfYear": date_range.isocalendar().week.values,
    "DayOfWeek": date_range.day_name(),
})

# ─── LOAN STATUS DETAILS ───────────────────────────────────────────────────────
print("Generating loan status details …")
status_df = (
    loan_df.groupby("LoanStatus")
    .agg(
        TotalApplications=("LoanID", "count"),
        FundedAmount=("FundedAmount", "sum"),
        AmountReceived=("AmountReceived", "sum"),
        AvgInterestRate=("InterestRate", "mean"),
        AvgDTI=("DebtToIncomeRatio", "mean"),
    )
    .reset_index()
    .round(2)
)

# ─── SAVE TO CSV ───────────────────────────────────────────────────────────────
os.makedirs(OUTPUT_DIR, exist_ok=True)
datasets = {
    "loan_data.csv":         loan_df,
    "borrower_details.csv":  borrower_df,
    "regional_data.csv":     regional_df,
    "time_dimension.csv":    time_df,
    "loan_status_details.csv": status_df,
}
for fname, df in datasets.items():
    path = os.path.join(OUTPUT_DIR, fname)
    df.to_csv(path, index=False)
    print(f"  ✓  {fname}  ({len(df):,} rows)")

print(f"\nAll datasets saved to: {os.path.abspath(OUTPUT_DIR)}")
