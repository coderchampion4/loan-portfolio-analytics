"""
Loan Portfolio Analytics – Dashboard Visualizations
Generates all charts matching the Power BI dashboard design.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.gridspec import GridSpec
import os, warnings
warnings.filterwarnings("ignore")

DATA_DIR   = os.path.join(os.path.dirname(__file__), "../../data")
ASSETS_DIR = os.path.join(os.path.dirname(__file__), "../../assets")
os.makedirs(ASSETS_DIR, exist_ok=True)

# ─── PALETTE ───────────────────────────────────────────────────────────────────
C_GOOD    = "#2ECC71"
C_BAD     = "#E74C3C"
C_DEFAULT = "#E67E22"
C_BLUE    = "#2980B9"
C_DARK    = "#2C3E50"
C_LIGHT   = "#ECF0F1"
PALETTE   = ["#2980B9","#27AE60","#E74C3C","#F39C12","#8E44AD",
             "#16A085","#D35400","#2C3E50","#C0392B","#1ABC9C"]

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor":   "#F8F9FA",
    "axes.grid":        True,
    "grid.alpha":       0.3,
    "axes.spines.top":  False,
    "axes.spines.right":False,
    "font.family":      "DejaVu Sans",
    "font.size":        10,
})


def load():
    loans     = pd.read_csv(f"{DATA_DIR}/loan_data.csv", parse_dates=["IssueDate"])
    borrowers = pd.read_csv(f"{DATA_DIR}/borrower_details.csv")
    regional  = pd.read_csv(f"{DATA_DIR}/regional_data.csv")
    return loans, borrowers, regional


def fmt_m(v):
    """Format as $XM or $XK."""
    if v >= 1e6: return f"${v/1e6:.1f}M"
    return f"${v/1e3:.0f}K"


# ─── CHART 1 · KPI SUMMARY CARDS ──────────────────────────────────────────────
def chart_kpi_cards(loans, ax_list):
    total   = len(loans)
    funded  = loans["FundedAmount"].sum()
    recv    = loans["AmountReceived"].sum()
    avg_r   = loans["InterestRate"].mean()
    avg_dti = loans["DebtToIncomeRatio"].mean()
    good_r  = (loans["LoanStatus"] == "Good").mean() * 100

    kpis = [
        ("Total Applications", f"{total:,}", C_BLUE),
        ("Total Funded",        fmt_m(funded), C_BLUE),
        ("Amount Received",     fmt_m(recv), C_GOOD),
        ("Avg Interest Rate",   f"{avg_r:.2f}%", C_DEFAULT),
        ("Avg DTI Ratio",       f"{avg_dti:.2f}%", "#8E44AD"),
        ("Good Loan Rate",      f"{good_r:.1f}%", C_GOOD),
    ]
    for ax, (label, value, color) in zip(ax_list, kpis):
        ax.set_facecolor(color)
        ax.text(0.5, 0.62, value, ha="center", va="center",
                fontsize=20, fontweight="bold", color="white",
                transform=ax.transAxes)
        ax.text(0.5, 0.22, label, ha="center", va="center",
                fontsize=9, color="white", alpha=0.9,
                transform=ax.transAxes)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values(): sp.set_visible(False)
        ax.set_facecolor(color)


# ─── CHART 2 · MONTHLY TREND LINE CHART ───────────────────────────────────────
def chart_monthly_trend(loans, ax):
    loans["YM"] = loans["IssueDate"].dt.to_period("M")
    monthly = (
        loans.groupby("YM")
        .agg(Applications=("LoanID","count"), Funded=("FundedAmount","sum"))
        .reset_index()
    )
    monthly["YM_str"] = monthly["YM"].astype(str)

    ax2 = ax.twinx()
    ax.plot(monthly["YM_str"], monthly["Applications"],
            color=C_BLUE, linewidth=2, marker="o", markersize=3, label="Applications")
    ax.fill_between(monthly["YM_str"], monthly["Applications"],
                    alpha=0.15, color=C_BLUE)
    ax2.plot(monthly["YM_str"], monthly["Funded"] / 1e6,
             color=C_GOOD, linewidth=2, linestyle="--", marker="s",
             markersize=3, label="Funded ($M)")

    # Show every 6th label
    ticks = monthly.index[::6]
    ax.set_xticks(ticks)
    ax.set_xticklabels(monthly["YM_str"].iloc[::6], rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Applications", color=C_BLUE)
    ax2.set_ylabel("Funded Amount ($M)", color=C_GOOD)
    ax.set_title("Monthly Loan Trends", fontweight="bold", pad=10)

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, loc="upper left", fontsize=8)


# ─── CHART 3 · LOAN STATUS DONUT ──────────────────────────────────────────────
def chart_status_donut(loans, ax):
    counts = loans["LoanStatus"].value_counts()
    colors = [C_GOOD if s == "Good" else C_BAD if s == "Bad" else C_DEFAULT
              for s in counts.index]
    wedges, texts, auts = ax.pie(
        counts, labels=counts.index, colors=colors,
        autopct="%1.1f%%", pctdistance=0.75,
        wedgeprops=dict(width=0.5, edgecolor="white", linewidth=2),
        startangle=90,
    )
    for t in texts: t.set_fontsize(10)
    for a in auts: a.set_fontsize(9); a.set_color("white"); a.set_fontweight("bold")
    ax.set_title("Loan Status Distribution", fontweight="bold", pad=10)


# ─── CHART 4 · LOAN TERM DONUT ────────────────────────────────────────────────
def chart_term_donut(loans, ax):
    counts = loans["LoanTerm"].value_counts()
    ax.pie(counts, labels=counts.index, colors=[C_BLUE, "#5DADE2"],
           autopct="%1.1f%%", pctdistance=0.75,
           wedgeprops=dict(width=0.5, edgecolor="white", linewidth=2),
           startangle=90)
    ax.set_title("Loan Term Distribution", fontweight="bold", pad=10)


# ─── CHART 5 · TOP STATES BAR ─────────────────────────────────────────────────
def chart_top_states(loans, ax):
    top = (
        loans.groupby("State")["FundedAmount"]
        .sum()
        .sort_values(ascending=True)
        .tail(15)
    )
    bars = ax.barh(top.index, top.values / 1e6, color=C_BLUE, edgecolor="white", height=0.6)
    for bar, v in zip(bars, top.values / 1e6):
        ax.text(v + 0.05, bar.get_y() + bar.get_height()/2,
                f"${v:.1f}M", va="center", fontsize=7.5, color=C_DARK)
    ax.set_xlabel("Funded Amount ($M)")
    ax.set_title("Top 15 States by Funded Amount", fontweight="bold", pad=10)
    ax.set_facecolor("#F8F9FA")


# ─── CHART 6 · LOAN PURPOSE BAR ───────────────────────────────────────────────
def chart_loan_purpose(loans, ax):
    purpose = (
        loans.groupby("LoanPurpose")["FundedAmount"]
        .sum()
        .sort_values(ascending=True)
    )
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(purpose))]
    bars = ax.barh(purpose.index, purpose.values / 1e6, color=colors, edgecolor="white", height=0.6)
    for bar, v in zip(bars, purpose.values / 1e6):
        ax.text(v + 0.1, bar.get_y() + bar.get_height()/2,
                f"${v:.1f}M", va="center", fontsize=8)
    ax.set_xlabel("Funded Amount ($M)")
    ax.set_title("Funded Amount by Loan Purpose", fontweight="bold", pad=10)


# ─── CHART 7 · EMPLOYMENT LENGTH BAR ─────────────────────────────────────────
def chart_employment(loans, borrowers, ax):
    merged = loans.merge(borrowers[["BorrowerID","EmploymentLength"]], on="BorrowerID")
    order  = ["< 1 year","1 year","2 years","3 years","4 years","5 years",
              "6 years","7 years","8 years","9 years","10+ years"]
    emp = (
        merged.groupby("EmploymentLength")["LoanID"]
        .count()
        .reindex(order, fill_value=0)
    )
    ax.bar(emp.index, emp.values, color=C_BLUE, edgecolor="white", alpha=0.9)
    ax.set_xticklabels(emp.index, rotation=45, ha="right", fontsize=8)
    ax.set_ylabel("Number of Loans")
    ax.set_title("Loan Applications by Employment Length", fontweight="bold", pad=10)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{int(x):,}"))


# ─── CHART 8 · GRADE DEFAULT RATE ─────────────────────────────────────────────
def chart_grade_default(loans, ax):
    grade = loans.groupby("Grade").agg(
        Total=("LoanID","count"),
        Defaults=("LoanStatus", lambda x: (x=="Defaulted").sum())
    ).reset_index()
    grade["DefaultRate"] = grade["Defaults"] / grade["Total"] * 100
    colors = [plt.cm.RdYlGn(1 - r/100) for r in grade["DefaultRate"]]
    bars = ax.bar(grade["Grade"], grade["DefaultRate"], color=colors, edgecolor="white")
    for bar, v in zip(bars, grade["DefaultRate"]):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                f"{v:.1f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")
    ax.set_ylabel("Default Rate (%)")
    ax.set_title("Default Rate by Loan Grade", fontweight="bold", pad=10)
    ax.set_ylim(0, grade["DefaultRate"].max() * 1.25)


# ─── CHART 9 · HOME OWNERSHIP TREEMAP ─────────────────────────────────────────
def chart_home_ownership(loans, borrowers, ax):
    merged = loans.merge(borrowers[["BorrowerID","HomeOwnership"]], on="BorrowerID")
    own = merged.groupby("HomeOwnership")["FundedAmount"].sum().sort_values(ascending=False)
    colors_map = {"RENT":"#E74C3C","MORTGAGE":"#2980B9","OWN":"#27AE60","OTHER":"#95A5A6"}
    sizes = own.values
    labels = [f"{k}\n{fmt_m(v)}" for k, v in zip(own.index, own.values)]
    colors = [colors_map.get(k, "#95A5A6") for k in own.index]

    # Simple treemap via nested rects
    total = sizes.sum()
    x, rects = 0, []
    for s, l, c in zip(sizes, labels, colors):
        w = s / total
        rect = plt.Rectangle((x, 0), w, 1, color=c, ec="white", lw=2)
        ax.add_patch(rect)
        ax.text(x + w/2, 0.5, l, ha="center", va="center",
                fontsize=9, fontweight="bold", color="white")
        x += w

    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title("Funded Amount by Home Ownership", fontweight="bold", pad=10)
    for sp in ax.spines.values(): sp.set_visible(False)


# ─── MAIN DASHBOARD ───────────────────────────────────────────────────────────
def build_dashboard(loans, borrowers, regional):
    fig = plt.figure(figsize=(22, 28), facecolor="white")
    fig.suptitle("🏦  Loan Portfolio Analytics Dashboard",
                 fontsize=22, fontweight="bold", color=C_DARK, y=0.98)

    gs = GridSpec(6, 6, figure=fig, hspace=0.55, wspace=0.4)

    # Row 0 – KPI cards
    kpi_axes = [fig.add_subplot(gs[0, i]) for i in range(6)]
    chart_kpi_cards(loans, kpi_axes)

    # Row 1-2 – Monthly trend (wide)
    ax_trend = fig.add_subplot(gs[1:3, :4])
    chart_monthly_trend(loans, ax_trend)

    # Row 1 – Status donut
    ax_status = fig.add_subplot(gs[1, 4:])
    chart_status_donut(loans, ax_status)

    # Row 2 – Term donut
    ax_term = fig.add_subplot(gs[2, 4:])
    chart_term_donut(loans, ax_term)

    # Row 3 – Top states
    ax_states = fig.add_subplot(gs[3:5, :3])
    chart_top_states(loans, ax_states)

    # Row 3 – Loan purpose
    ax_purpose = fig.add_subplot(gs[3:5, 3:])
    chart_loan_purpose(loans, ax_purpose)

    # Row 5 – Employment length
    ax_emp = fig.add_subplot(gs[5, :3])
    chart_employment(loans, borrowers, ax_emp)

    # Row 5 – Grade default rate
    ax_grade = fig.add_subplot(gs[5, 3:])
    chart_grade_default(loans, ax_grade)

    out = os.path.join(ASSETS_DIR, "dashboard.png")
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    print(f"✓  Dashboard saved → {out}")
    plt.close(fig)


def build_individual_charts(loans, borrowers, regional):
    """Save each chart individually for README embedding."""

    # 1. Monthly trend
    fig, ax = plt.subplots(figsize=(12, 4))
    chart_monthly_trend(loans, ax)
    fig.tight_layout()
    fig.savefig(f"{ASSETS_DIR}/chart_monthly_trend.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_monthly_trend.png")

    # 2. Loan status donut
    fig, ax = plt.subplots(figsize=(5, 5))
    chart_status_donut(loans, ax)
    fig.savefig(f"{ASSETS_DIR}/chart_status_donut.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_status_donut.png")

    # 3. Top states
    fig, ax = plt.subplots(figsize=(8, 6))
    chart_top_states(loans, ax)
    fig.tight_layout()
    fig.savefig(f"{ASSETS_DIR}/chart_top_states.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_top_states.png")

    # 4. Purpose
    fig, ax = plt.subplots(figsize=(8, 5))
    chart_loan_purpose(loans, ax)
    fig.tight_layout()
    fig.savefig(f"{ASSETS_DIR}/chart_loan_purpose.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_loan_purpose.png")

    # 5. Grade default
    fig, ax = plt.subplots(figsize=(7, 4))
    chart_grade_default(loans, ax)
    fig.tight_layout()
    fig.savefig(f"{ASSETS_DIR}/chart_grade_default.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_grade_default.png")

    # 6. Employment
    fig, ax = plt.subplots(figsize=(8, 4))
    chart_employment(loans, borrowers, ax)
    fig.tight_layout()
    fig.savefig(f"{ASSETS_DIR}/chart_employment.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_employment.png")

    # 7. Home ownership treemap
    fig, ax = plt.subplots(figsize=(8, 3))
    chart_home_ownership(loans, borrowers, ax)
    fig.savefig(f"{ASSETS_DIR}/chart_home_ownership.png", dpi=120, bbox_inches="tight")
    plt.close(fig); print("✓  chart_home_ownership.png")


if __name__ == "__main__":
    print("📊  Building visualizations …\n")
    loans, borrowers, regional = load()
    build_dashboard(loans, borrowers, regional)
    build_individual_charts(loans, borrowers, regional)
    print("\n✅  All charts saved to /assets/")
