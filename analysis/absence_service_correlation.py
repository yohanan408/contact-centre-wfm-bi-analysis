"""Test whether absenteeism, adherence or staffing coverage relate to service level.

Builds one row per date x site x queue (360 cells) and reports Pearson and Spearman
correlations, a check on the cells that have at least one absence, a comparison of
cells with and without absence (Mann-Whitney), and a scatter plot.

Usage (from the repository root):
    python analysis/absence_service_correlation.py
    python analysis/absence_service_correlation.py --data path/to/workbook.xlsx --no-show
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
import matplotlib.pyplot as plt

DEFAULT_DATA = "Call_Centre_WFM_BI_Assessment_Dataset.xlsx"
KEY = ["Date", "Site", "Queue"]


def build_cells(path):
    sheets = pd.read_excel(path, sheet_name=None)
    calls, agents, intervals = sheets["Call_Detail"], sheets["Agent_Daily"], sheets["Interval_Staffing"]

    # Service metrics (Call_Detail). Threshold is 20 s for every queue-channel in Queue_Targets.
    calls["in_sl"] = ((calls.Answered_Flag == 1) & (calls.Wait_Seconds <= 20)).astype(int)
    svc = (calls.rename(columns={"Interaction_Date": "Date"}).groupby(KEY)
           .agg(calls=("in_sl", "size"), sl=("in_sl", "mean"),
                abandon=("Abandoned_Flag", "mean"), asa=("Wait_Seconds", "mean")).reset_index())

    # Absenteeism and adherence (Agent_Daily). Adherence uses worked days only:
    # blanks (unscheduled) and zeros (absent) are excluded.
    agents["scheduled_day"] = (agents.Scheduled_Hours > 0).astype(int)
    agents["worked_day"] = ((agents.scheduled_day == 1) & (agents.Absent_Flag == 0)).astype(int)
    agents["adh_worked"] = agents.Adherence_Pct.where(agents.worked_day == 1)
    ag = (agents.groupby(KEY).agg(sched_days=("scheduled_day", "sum"), absent=("Absent_Flag", "sum"),
                                  adherence=("adh_worked", "mean")).reset_index())
    ag["absenteeism"] = ag.absent / ag.sched_days

    # Staffing coverage (Interval_Staffing)
    cov = intervals.groupby(KEY)[["Required_Staff", "Actual_Staff"]].sum().reset_index()
    cov["coverage"] = cov.Actual_Staff / cov.Required_Staff
    return svc.merge(ag, on=KEY).merge(cov, on=KEY)


def corr_line(df, x, y):
    r, p = stats.pearsonr(df[x], df[y])
    rho, _ = stats.spearmanr(df[x], df[y])
    z, se = np.arctanh(r), 1 / np.sqrt(len(df) - 3)
    lo, hi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
    return (f"{x:12s} vs {y:8s} n={len(df):3d}  r={r:+.3f}  p={p:.2f}  "
            f"spearman={rho:+.3f}  95% CI [{lo:+.2f}, {hi:+.2f}]")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=DEFAULT_DATA)
    ap.add_argument("--out", default="analysis/output", help="folder for the saved chart")
    ap.add_argument("--no-show", action="store_true", help="save the chart without opening a window")
    args = ap.parse_args()
    if args.no_show:
        matplotlib.use("Agg")

    cells = build_cells(args.data)
    print(f"Cells: {len(cells)} | average calls per cell: {cells.calls.mean():.0f}")

    print("\nALL CELLS")
    for x in ["absenteeism", "adherence", "coverage"]:
        for y in ["sl", "abandon", "asa"]:
            print(corr_line(cells, x, y))

    some = cells[cells.absent > 0]
    print("\nCELLS WITH AT LEAST ONE ABSENCE")
    for y in ["sl", "abandon"]:
        print(corr_line(some, "absenteeism", y))

    has = cells.absent > 0
    print(f"\nCells with no absence: {(~has).sum()} ({(~has).mean():.0%}) | with absence: {has.sum()}")
    print(f"Mean service level, no absence: {cells[~has].sl.mean():.2%} | with absence: {cells[has].sl.mean():.2%}")
    print(f"Mann-Whitney p = {stats.mannwhitneyu(cells[has].sl, cells[~has].sl).pvalue:.2f}")

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(cells.absenteeism * 100, cells.sl * 100, alpha=0.5)
    ax.set_xlabel("Absenteeism % (per date, site, queue)")
    ax.set_ylabel("Service level %")
    ax.set_title("Absenteeism vs service level, 360 cells")
    fig.tight_layout()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "absence_vs_sl.png", dpi=150)
    if not args.no_show:
        plt.show()


if __name__ == "__main__":
    main()