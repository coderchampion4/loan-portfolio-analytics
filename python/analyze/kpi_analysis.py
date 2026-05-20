"""
Loan Portfolio Analytics – KPI Analysis (Python / Pandas)
Mirrors the SQL KPI queries using the generated CSV files.
"""

import pandas as pd
import numpy as np
import os, warnings
warnings.filterwarnings("ignore")

DATA_DIR = os.path.join(os.path.dirname(__file__), "../../data")


def load_data():
    loans     = pd.read_csv(f"{DATA_DIR}/loan_data.csv", parse_dates=["IssueDate"])
    borrowers = pd.read_csv(f"{DATA_DIR}/borrower_details.csv")
    regional  = pd.read_csv(f"{DATA_DIR}/regional_data.csv")
    return loans, borrowers, regional


def print_section(title: str):
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)


def kpi_overview(loans: pd.DataFrame):
    print_section("KPI OVERVIEW")
    total = len(loans)
    funded = loans["FundedAmount"].sum()
    received = loans["AmountReceived"].sum()
    avg_rate = loans["InterestRate"].mean()
    avg_dti  = loans["DebtToIncomeRatio"].mean()

    print(f"  Total Loan Applications : {total:>10,}")
    print(f"  Total Funded Amount     : ${funded:>14,.2f}")
    print(f"  Total Amount Received   : ${received:>14,.2f}")
    print(f"  Outstanding Balance     : ${funded - received:>14,.2f}")
    print(f"  Avg Interest Rate       : {avg_rate:>10.2f}%")
    print(f"  Avg Debt-to-Income Ratio: {avg_dti:>10.2f}%")


def kpi_loan_status(loans: pd.DataFrame):
    print_section("KPI: LOAN STATUS BREAKDOWN")
    status = (
        loans.groupby("LoanStatus")
        .agg(
            Applications=("LoanID", "count"),
            FundedAmount=("FundedAmount", "sum"),
            AmountReceived=("AmountReceived", "sum"),
            AvgInterestRate=("InterestRate", "mean"),
            AvgDTI=("DebtToIncomeRatio", "mean"),
        )
        .round(2)
    )
    status["Pct"] = (status["Applications"] / status["Applications"].sum() * 100).round(1)
    print(status.to_string())


def kpi_monthly_trend(loans: pd.DataFrame):
    print_section("KPI: MONTHLY TREND (Last 6 Months)")
    loans["YearMonth"] = loans["IssueDate"].dt.to_period("M")
    monthly = (
        loans.groupby("YearMonth")
        .agg(
            Applications=("LoanID", "count"),
            FundedAmount=("FundedAmount", "sum"),
            AmountReceived=("AmountReceived", "sum"),
        )
        .tail(6)
        .round(2)
    )
    monthly["MoM_Funded_Pct"] = monthly["FundedAmount"].pct_change().mul(100).round(1)
    print(monthly.to_string())


def kpi_top_states(loans: pd.DataFrame):
    print_section("KPI: TOP 10 STATES BY FUNDED AMOUNT")
    states = (
        loans.groupby("State")
        .agg(
            Applications=("LoanID", "count"),
            FundedAmount=("FundedAmount", "sum"),
            AvgInterestRate=("InterestRate", "mean"),
        )
        .sort_values("FundedAmount", ascending=False)
        .head(10)
        .round(2)
    )
    print(states.to_string())


def kpi_loan_purpose(loans: pd.DataFrame):
    print_section("KPI: LOAN PURPOSE BREAKDOWN")
    purpose = (
        loans.groupby("LoanPurpose")
        .agg(
            Applications=("LoanID", "count"),
            FundedAmount=("FundedAmount", "sum"),
            AvgRate=("InterestRate", "mean"),
        )
        .sort_values("FundedAmount", ascending=False)
        .round(2)
    )
    purpose["Pct"] = (purpose["Applications"] / purpose["Applications"].sum() * 100).round(1)
    print(purpose.to_string())


def kpi_loan_term(loans: pd.DataFrame):
    print_section("KPI: LOAN TERM DISTRIBUTION")
    term = (
        loans.groupby("LoanTerm")
        .agg(
            Applications=("LoanID", "count"),
            FundedAmount=("FundedAmount", "sum"),
            AvgRate=("InterestRate", "mean"),
        )
        .round(2)
    )
    term["Pct"] = (term["Applications"] / term["Applications"].sum() * 100).round(1)
    print(term.to_string())


def kpi_grade_risk(loans: pd.DataFrame):
    print_section("KPI: GRADE RISK ANALYSIS")
    grade = (
        loans.groupby("Grade")
        .agg(
            Applications=("LoanID", "count"),
            AvgRate=("InterestRate", "mean"),
            AvgDTI=("DebtToIncomeRatio", "mean"),
            FundedAmount=("FundedAmount", "sum"),
            Defaults=("LoanStatus", lambda x: (x == "Defaulted").sum()),
        )
        .round(2)
    )
    grade["DefaultRate"] = (grade["Defaults"] / grade["Applications"] * 100).round(2)
    print(grade.to_string())


def kpi_borrower_join(loans: pd.DataFrame, borrowers: pd.DataFrame):
    print_section("KPI: EMPLOYMENT LENGTH vs LOAN PERFORMANCE (JOIN)")
    merged = loans.merge(borrowers, on="BorrowerID", how="inner")
    emp = (
        merged.groupby("EmploymentLength")
        .agg(
            TotalLoans=("LoanID", "count"),
            FundedAmount=("FundedAmount", "sum"),
            AvgRate=("InterestRate", "mean"),
            AvgIncome=("AnnualIncome", "mean"),
        )
        .sort_values("TotalLoans", ascending=False)
        .round(2)
    )
    print(emp.to_string())


def kpi_dti_bands(loans: pd.DataFrame):
    print_section("KPI: DTI RISK BANDS")
    bins   = [0, 10, 20, 35, 100]
    labels = ["Low (0–10)", "Medium (10–20)", "High (20–35)", "Very High (35+)"]
    loans["DTI_Band"] = pd.cut(loans["DebtToIncomeRatio"], bins=bins, labels=labels)
    dti = (
        loans.groupby("DTI_Band", observed=True)
        .agg(
            Applications=("LoanID", "count"),
            AvgFunded=("FundedAmount", "mean"),
            AvgRate=("InterestRate", "mean"),
            Defaults=("LoanStatus", lambda x: (x == "Defaulted").sum()),
        )
        .round(2)
    )
    dti["DefaultRate"] = (dti["Defaults"] / dti["Applications"] * 100).round(2)
    print(dti.to_string())


def main():
    print("\n🏦  Loan Portfolio Analytics – KPI Report")
    loans, borrowers, regional = load_data()
    kpi_overview(loans)
    kpi_loan_status(loans)
    kpi_monthly_trend(loans)
    kpi_top_states(loans)
    kpi_loan_purpose(loans)
    kpi_loan_term(loans)
    kpi_grade_risk(loans)
    kpi_borrower_join(loans, borrowers)
    kpi_dti_bands(loans)
    print("\n✅  Report complete.\n")


if __name__ == "__main__":
    main()
