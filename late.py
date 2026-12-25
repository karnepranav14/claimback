"""Late claim notification (E.2.7), checked with plain Python, no AI."""
from datetime import timedelta
from cataract import CHALLENGE, CONSISTENT, UNSURE

def check(emergency, admitted, discharged, informed, beyond_control):
    """beyond_control is "Yes", "No" or "Not sure"."""
    if discharged < admitted:
        return UNSURE, ["Discharge is before admission. Check the dates."]
    if emergency:
        deadline = min(admitted + timedelta(hours=24), discharged)
    else:
        deadline = admitted - timedelta(hours=48)
    why = [f"The deadline to inform the insurer was {deadline:%d/%m/%Y %H:%M}."]
    if informed <= deadline:
        return CHALLENGE, why + ["You informed them in time. Attach proof, such as a call log or email."]
    hours = (informed - deadline).total_seconds() / 3600
    why.append(f"You informed them about {hours:.0f} hours after the deadline.")
    if beyond_control == "Yes":
        return CHALLENGE, why + ["Ask for the delay to be excused, with proof that it was beyond your control."]
    if beyond_control == "No":
        return CONSISTENT, why + ["No reason beyond your control was given."]
    return UNSURE, why + ["Write down why it was late before deciding."]
