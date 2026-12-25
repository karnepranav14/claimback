"""Pre-existing disease (Excl01) and tests-only admission (Excl04), no AI."""
from cataract import CHALLENGE, CONSISTENT, UNSURE, months_between

def pre_existing(start, treatment, had_before, linked, declared, earlier_months, wait_months):
    """had_before, linked and declared are "Yes", "No" or "Not sure"."""
    if treatment < start:
        return UNSURE, ["The treatment date is before the policy start date. Check both."]
    total = months_between(start, treatment) + earlier_months
    why = [f"Continuous cover counted at treatment: {total} months."]
    if had_before == "No":
        return CHALLENGE, why + ["You say the illness began after buying. Get medical records as proof."]
    if linked == "No":
        return CHALLENGE, why + ["You say this treatment is not linked. Ask your doctor to confirm it."]
    if total >= wait_months:
        if declared == "Yes":
            return CHALLENGE, why + [f"The {wait_months}-month wait appears to be over."]
        return UNSURE, why + ["The wait is over, but cover also depends on declaring the illness."]
    if had_before == "Yes" and linked == "Yes":
        return CONSISTENT, why + [f"This is within the {wait_months}-month wait."]
    return UNSURE, why + ["Check with your doctor when it began and whether it is linked."]

def tests_only(treated):
    if treated == "Yes":
        return CHALLENGE, ["You received treatment. Attach the discharge summary and treatment notes."]
    if treated == "No":
        return CONSISTENT, ["An admission mainly for tests and evaluation is excluded."]
    return UNSURE, ["Ask the hospital for the discharge summary to see what treatment was given."]
