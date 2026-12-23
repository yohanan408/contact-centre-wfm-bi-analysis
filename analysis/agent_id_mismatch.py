"""Show that agent IDs on calls do not match the roster.

Splits Call_Detail into calls without an Agent_ID (abandoned) and calls with one
(answered), then compares each answered call's site and queue with the agent's
roster site and primary queue. Compares the result with random assignment.

Usage (from the repository root):
    python analysis/agent_id_mismatch.py
    python analysis/agent_id_mismatch.py --data path/to/workbook.xlsx --no-show
"""
import argparse
from pathlib import Path
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt

DEFAULT_DATA = "Call_Centre_WFM_BI_Assessment_Dataset.xlsx"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--data", default=DEFAULT_DATA)
    ap.add_argument("--out", default="analysis/output", help="folder for the saved chart")
    ap.add_argument("--no-show", action="store_true", help="save the chart without opening a window")
    args = ap.parse_args()
    if args.no_show:
        matplotlib.use("Agg")

    calls = pd.read_excel(args.data, sheet_name="Call_Detail")
    roster = pd.read_excel(args.data, sheet_name="Agent_Roster")

    no_agent = calls[calls.Agent_ID.isna()]
    with_agent = calls[calls.Agent_ID.notna()]
    print(f"Calls: {len(calls):,}")
    print(f"No Agent_ID: {len(no_agent):,} | all abandoned: {(no_agent.Abandoned_Flag == 1).all()}")
    print(f"With Agent_ID: {len(with_agent):,} | all answered: {(with_agent.Answered_Flag == 1).all()}")

    m = with_agent.merge(roster[["Agent_ID", "Site", "Primary_Queue"]],
                         on="Agent_ID", suffixes=("_call", "_roster"))
    site_diff = m.Site_call != m.Site_roster
    queue_diff = m.Queue != m.Primary_Queue
    print(f"Site differs:  {site_diff.sum():,} of {len(m):,} = {site_diff.mean():.1%}")
    print(f"Queue differs: {queue_diff.sum():,} of {len(m):,} = {queue_diff.mean():.1%}")

    # Expected mismatch if agents were assigned at random (equal-sized sites and queues)
    n_sites, n_queues = roster.Site.nunique(), roster.Primary_Queue.nunique()
    chance = [(1 - 1 / n_sites) * 100, (1 - 1 / n_queues) * 100]
    actual = [site_diff.mean() * 100, queue_diff.mean() * 100]

    fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    x = range(2)
    ax[0].bar([i - 0.2 for i in x], actual, width=0.4, label="Observed", color="#BF3A33")
    ax[0].bar([i + 0.2 for i in x], chance, width=0.4, label="Expected if random", color="#9AA7B0")
    for i, v in enumerate(actual):
        ax[0].text(i - 0.2, v + 1, f"{v:.1f}%", ha="center")
    ax[0].set_xticks(list(x)); ax[0].set_xticklabels(["Site", "Queue"])
    ax[0].set_ylabel("% of answered calls that differ from roster"); ax[0].set_ylim(0, 100)
    ax[0].set_title(f"Call site and queue vs agent roster\n(n = {len(m):,} answered calls)")
    ax[0].legend()

    ct = pd.crosstab(m.Site_call, m.Site_roster, normalize="index") * 100
    im = ax[1].imshow(ct.values, cmap="Blues", vmin=0, vmax=100)
    ax[1].set_xticks(range(len(ct.columns))); ax[1].set_xticklabels(ct.columns)
    ax[1].set_yticks(range(len(ct.index))); ax[1].set_yticklabels(ct.index)
    ax[1].set_xlabel("Agent's roster site"); ax[1].set_ylabel("Site recorded on the call")
    ax[1].set_title("Roster site of the agents who took each site's calls (row %)")
    for i in range(ct.shape[0]):
        for j in range(ct.shape[1]):
            ax[1].text(j, i, f"{ct.values[i, j]:.0f}%", ha="center", va="center")
    fig.colorbar(im, ax=ax[1], label="%")
    fig.tight_layout()
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "agent_id_mismatch.png", dpi=150)
    if not args.no_show:
        plt.show()


if __name__ == "__main__":
    main()