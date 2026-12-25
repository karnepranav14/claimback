"""Cataract waiting period (Excl02), checked with plain Python, no AI."""
CHALLENGE = "May be worth challenging"
CONSISTENT = "Rejection looks consistent with the clause"
UNSURE = "Not enough information"

def months_between(start, end):
    return (end.year - start.year) * 12 + end.month - start.month - (end.day < start.day)

def check(start, surgery, accident, earlier_months, had_before, ped_months):
    """accident and had_before are "Yes", "No" or "Not sure"."""
    if surgery < start:
        return UNSURE, ["The surgery date is before the policy start date. Check both."]
    total = months_between(start, surgery) + earlier_months
    why = [f"Continuous cover counted at surgery: {total} months."]
    if accident == "Yes":
        if had_before == "Yes":
            return UNSURE, why + ["An accident and an earlier cataract need a person to check."]
        return CHALLENGE, why + ["The 24-month wait does not apply to accident claims. Attach proof."]
    if total >= ped_months or (total >= 24 and had_before == "No"):
        return CHALLENGE, why + ["The waiting period that applies appears to be complete."]
    if accident == "Not sure":
        return UNSURE, why + ["Ask your doctor whether an accident caused the cataract."]
    if total < 24:
        return CONSISTENT, why + ["This is less than 24 months and no accident was reported."]
    if had_before == "Yes":
        return CONSISTENT, why + [f"A pre-existing cataract takes the longer wait of {ped_months} months."]
    return UNSURE, why + ["It matters whether you had the cataract before buying the policy."]
