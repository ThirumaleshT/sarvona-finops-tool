"""A sample Cloud Cost Review in the same format as SARVONA's real review report.

Everything here is TEST data for the public demo: no customer, no real account. Totals are
calculated from the findings below, never typed in, and savings that depend on current offer
prices stay "to be confirmed", exactly as in the real report.
"""

REVIEW_URL = "https://sarvona.si/services/cloud-cost-review/"

SAMPLE = {
    "label": "TEST: Sample Company – AWS account",
    "provider": "AWS",
    "period": "2026-08-01 to 2026-10-31 (92 days, 3 full months)",
    "currency": "USD",
    "sample_usd_inr": 84.0,  # a sample rate for showing INR; the real report uses the rate on the review date
    "period_total": 404.00,
    "top_services": [
        ("Amazon Elastic Compute Cloud - Compute", 211.60),
        ("EC2 - Other (EBS volumes and snapshots)", 138.00),
        ("Tax", 36.00),
        ("Amazon Simple Storage Service", 18.40),
    ],
    "findings": [
        {"title": "2 volumes on the older gp2 disk type", "check": "Storage",
         "evidence": "200 GB and 2000 GB gp2 volumes; gp3 lists at a lower price per GB in the same region",
         "low": 4.00, "high": 44.00, "effort": "Low", "risk": "Low",
         "action": "Change the volumes to gp3 (no downtime). The 2000 GB volume may need extra gp3 IOPS, so the low estimate leaves it out."},
        {"title": "1 unattached disk still billed", "check": "Idle",
         "evidence": "200 GB gp3 volume not attached to any machine", "low": 16.00, "high": 16.00,
         "effort": "Low", "risk": "Medium",
         "action": "Confirm with the owner that it is not needed, take a snapshot as a backup, then delete it."},
        {"title": "1 snapshot older than 90 days", "check": "Idle",
         "evidence": "Snapshot of a 500 GB disk, 200 days old; capped by the bill's own snapshot charges",
         "low": 0.00, "high": 15.20, "effort": "Medium", "risk": "Medium",
         "action": "Keep what the retention policy needs; confirm with the owner, then delete the rest."},
        {"title": "Compute commitment coverage is 0% (target 70%)", "check": "Commitment",
         "evidence": "All instance hours are on demand; the lowest daily on-demand spend gives a steady base of about 69.92 a month",
         "low": None, "high": None, "effort": "Medium", "risk": "Medium",
         "action": "Consider a 1-year savings plan for up to 69.92 a month of steady usage; confirm current offer prices first."},
        {"title": "1 machine with low CPU use over 30 days", "check": "Rightsizing",
         "evidence": "m5.large: average CPU 3.0%, peak 20.0% over 30 days",
         "low": None, "high": None, "effort": "Medium", "risk": "Medium",
         "action": "Check memory use with the owner first, then move one size down in a maintenance window with a rollback plan."},
        {"title": "1 public IP address not attached to anything", "check": "Idle",
         "evidence": "Elastic IP with no association", "low": None, "high": None, "effort": "Low", "risk": "Low",
         "action": "Confirm no DNS record points to it, then release it."},
    ],
    "needs_data": [
        "Rightsizing: memory use is not measured without an agent on each machine; confirm it before resizing.",
        "Dev and test schedules: the account has no environment tags yet.",
        "AWS Compute Optimizer is not switched on, so AWS's own rightsizing advice is not included.",
    ],
    "assumptions": [
        "Savings are monthly estimates in the bill's currency, shown as ranges, never promises.",
        "Disk and snapshot prices are the provider's published list prices for the region, before discounts and tax.",
        "Commitment and licence savings depend on current offer prices and are marked to be confirmed.",
    ],
}


def totals(sample=SAMPLE):
    """Saving range and the number of findings to be confirmed, calculated from the findings."""
    found = sample["findings"]
    low = round(sum(f["low"] or 0 for f in found), 2)
    high = round(sum(f["high"] or 0 for f in found), 2)
    to_confirm = sum(1 for f in found if f["high"] is None)
    return low, high, to_confirm


def saving_text(f):
    if f["high"] is None:
        return "to be confirmed"
    if f["low"] == f["high"]:
        return f"${f['high']:,.2f} a month"
    return f"${f['low']:,.2f} to ${f['high']:,.2f} a month"


def markdown(sample=SAMPLE):
    low, high, to_confirm = totals(sample)
    rate = sample["sample_usd_inr"]
    lines = [
        f"# Cloud Cost Review (sample): {sample['label']}",
        "",
        "**Sample report with TEST data. Not an analysis of any real account.**",
        "",
        f"- Provider: {sample['provider']}",
        f"- Period: {sample['period']}",
        f"- Spend in period: ${sample['period_total']:,.2f} (about ₹{sample['period_total'] * rate:,.2f} at a sample rate of {rate:.2f})",
        f"- Estimated saving: ${low:,.2f} to ${high:,.2f} a month, plus {to_confirm} finding(s) to be confirmed",
        "",
        "## Findings",
        "",
        "| # | Finding | Saving per month | Effort | Risk |",
        "| --- | --- | --- | --- | --- |",
    ]
    for i, f in enumerate(sample["findings"], 1):
        lines.append(f"| F{i} | {f['title']} | {saving_text(f)} | {f['effort']} | {f['risk']} |")
    lines.append("")
    for i, f in enumerate(sample["findings"], 1):
        lines += [f"### F{i}. {f['title']}", "", f"- Evidence: {f['evidence']}", f"- Action: {f['action']}", ""]
    lines += ["## Needs more data", ""] + [f"- {n}" for n in sample["needs_data"]]
    lines += ["", "## Assumptions", ""] + [f"- {a}" for a in sample["assumptions"]]
    lines += ["", f"Want this for your real AWS or Azure account? Book a Cloud Cost Review: {REVIEW_URL}", ""]
    return "\n".join(lines)
