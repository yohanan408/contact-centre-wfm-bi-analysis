"""Recompute the headline KPIs from the three operational tables.

Usage (from the repository root):
    python analysis/kpi_checks.py
    python analysis/kpi_checks.py --data path/to/Call_Centre_WFM_BI_Assessment_Dataset.xlsx

Each KPI uses one named source table (see the "Source" column), because the
three tables do not reconcile with one another.
"""
import argparse
import numpy as np
import pandas as pd

DEFAULT_DATA = "Call_Centre_WFM_BI_Assessment_Dataset.xlsx"


def load(path):
    sheets = pd.read_excel(path, sheet_name=None)
    return (sheets["Call_Detail"], sheets["Agent_Daily"],
            sheets["Interval_Staffing"], sheets["Queue_Targets"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=DEFAULT_DATA, help="path to the Excel workbook")
    calls, agents, intervals, targets = load(ap.parse_args().data)
    rows = []

    def add(kpi, value, source, note=""):
        rows.append((kpi, value, source, note))

    # ---- Calls (Call_Detail) --------------------------------------------------
    answered = calls[calls.Answered_Flag == 1]
    calls = calls.merge(targets[["Queue", "Channel", "Answer_Threshold_Seconds"]],
                        on=["Queue", "Channel"], how="left")
    in_sl = (calls.Answered_Flag == 1) & (calls.Wait_Seconds <= calls.Answer_Threshold_Seconds)
    add("Offered contacts", f"{len(calls):,}", "Call_Detail", "a sample of contacts")
    add("Service level", f"{in_sl.mean():.2%}", "Call_Detail", "answered within threshold / all offered")
    add("ASA (s)", f"{answered.Wait_Seconds.mean():.1f}", "Call_Detail", "mean wait of answered contacts")
    add("Abandonment", f"{calls.Abandoned_Flag.mean():.2%}", "Call_Detail")
    add("AHT (s)", f"{answered.Handle_Seconds.mean():.1f}", "Call_Detail", "talk + hold + wrap, answered")
    add("CSAT", f"{answered.CSAT_Score.mean():.2f}", "Call_Detail", "mean of 1-5 scores")
    add("Repeat contact (7d)", f"{answered.Repeat_Contact_7d_Flag.mean():.2%}", "Call_Detail")
    add("Transfer rate", f"{answered.Transfer_Flag.mean():.2%}", "Call_Detail", "transfers / answered")

    # ---- Intervals (Interval_Staffing) -----------------------------------------
    off, fc = intervals.Offered_Contacts, intervals.Forecast_Contacts
    req, sch, act = (intervals.Required_Staff.sum(), intervals.Scheduled_Staff.sum(),
                     intervals.Actual_Staff.sum())
    add("Offered contacts (intervals)", f"{off.sum():,}", "Interval_Staffing")
    add("Abandonment (intervals)", f"{intervals.Abandoned_Contacts.sum() / off.sum():.2%}", "Interval_Staffing")
    add("AHT (s), contact-weighted",
        f"{(intervals.AHT_Seconds * intervals.Answered_Contacts).sum() / intervals.Answered_Contacts.sum():.1f}",
        "Interval_Staffing")
    add("Forecast accuracy (interval)", f"{1 - (off - fc).abs().sum() / off.sum():.2%}",
        "Interval_Staffing", "1 - sum|offered - forecast| / sum offered")
    daily = intervals.groupby(["Date", "Site", "Queue", "Channel"])[["Offered_Contacts", "Forecast_Contacts"]].sum()
    add("Forecast accuracy (daily)",
        f"{1 - (daily.Offered_Contacts - daily.Forecast_Contacts).abs().sum() / daily.Offered_Contacts.sum():.2%}",
        "Interval_Staffing")
    add("Forecast bias", f"{fc.sum() / off.sum() - 1:+.2%}", "Interval_Staffing", "negative = under-forecast")
    add("Required staff-hours", f"{req:,.0f}", "Interval_Staffing", "each row = one hour")
    add("Scheduled staff-hours", f"{sch:,.0f}", "Interval_Staffing", f"{sch / req:.1%} of required")
    add("Actual staff-hours", f"{act:,.0f}", "Interval_Staffing", f"{act / req:.1%} of required")
    add("Staffing variance (actual - required)", f"{act - req:,.0f}", "Interval_Staffing")
    gap = intervals.Required_Staff - intervals.Actual_Staff
    add("Gross shortfall hours", f"{gap.clip(lower=0).sum():,.0f}", "Interval_Staffing", "short intervals only")
    add("Gross surplus hours", f"{(-gap).clip(lower=0).sum():,.0f}", "Interval_Staffing")
    zero = intervals[intervals.Actual_Staff == 0]
    add("Intervals with zero actual staff", f"{len(zero):,} ({len(zero) / len(intervals):.0%})",
        "Interval_Staffing", f"{zero.Answered_Contacts.sum():,} answered contacts in them")
    add("Intervals with nobody scheduled", f"{(intervals.Scheduled_Staff == 0).sum():,} "
        f"({(intervals.Scheduled_Staff == 0).mean():.0%})", "Interval_Staffing")

    # ---- Agent_Daily -----------------------------------------------------------
    sched_day = agents.Scheduled_Hours > 0
    worked = sched_day & (agents.Absent_Flag == 0)
    handled = agents.Handled_Contacts.sum()
    add("Scheduled hours (agents)", f"{agents.Scheduled_Hours.sum():,.0f}", "Agent_Daily")
    add("Login hours", f"{agents.Login_Hours.sum():,.0f}", "Agent_Daily")
    add("Absenteeism", f"{agents.Absent_Flag.sum() / sched_day.sum():.2%}", "Agent_Daily", "absent days / scheduled days")
    add("Schedule adherence", f"{agents.loc[worked, 'Adherence_Pct'].mean():.2f}%", "Agent_Daily", "worked days only")
    add("Contacts handled", f"{handled:,}", "Agent_Daily")
    add("Contacts / productive hour", f"{handled / agents.Productive_Hours.sum():.2f}", "Agent_Daily")
    add("Contacts / worked agent-day", f"{handled / worked.sum():.1f}", "Agent_Daily")
    add("Contacts / scheduled hour", f"{handled / agents.Scheduled_Hours.sum():.2f}", "Agent_Daily")
    add("AHT (s), agent daily", f"{agents.Handle_Time_Seconds.sum() / handled:.1f}", "Agent_Daily")
    add("Occupancy proxy", f"{agents.Handle_Time_Seconds.sum() / (agents.Productive_Hours.sum() * 3600):.2%}",
        "Agent_Daily", "handle time / productive hours (equal to login hours)")
    prod = agents[agents.Productive_Hours > 0]
    over = (prod.Handle_Time_Seconds > prod.Productive_Hours * 3600).sum()
    add("Agent-days with occupancy > 100%", f"{over:,}", "Agent_Daily")
    ot = ((agents.Overtime_Hours > 0) & (agents.Login_Hours == 0)).sum()
    add("Overtime with zero login hours", f"{ot:,}", "Agent_Daily", "agent-days")

    out = pd.DataFrame(rows, columns=["KPI", "Value", "Source", "Note"])
    with pd.option_context("display.max_colwidth", None, "display.width", 200):
        print(out.to_string(index=False))


if __name__ == "__main__":
    main()