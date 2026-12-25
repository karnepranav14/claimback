"""30-day waiting period (Excl03), checked with plain Python, no AI."""
from cataract import CHALLENGE, CONSISTENT, UNSURE, months_between

def check(start, treatment, accident, earlier_months):
    """accident is "Yes", "No" or "Not sure"."""
    if treatment < start:
        return UNSURE, ["The treatment date is before the policy start date. Check both."]
    days = (treatment - start).days
    why = [f"Treatment began {days} days after the policy started."]
    if accident == "Yes":
        return CHALLENGE, why + ["The 30-day wait does not apply to accident claims. Attach proof."]
    if months_between(start, treatment) + earlier_months > 12:
        return CHALLENGE, why + ["You had more than 12 months of continuous cover."]
    if days > 30:
        return CHALLENGE, why + ["The 30 days appear to be over."]
    if days == 30:
        return UNSURE, why + ["This is on the boundary. Check how the insurer counted the days."]
    if accident == "Not sure":
        return UNSURE, why + ["Ask your doctor whether an accident caused it."]
    if earlier_months > 0:
        return UNSURE, why + ["Ask the insurer what credit your earlier cover gets."]
    return CONSISTENT, why + ["This is within 30 days, with no accident or earlier cover."]
