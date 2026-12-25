"""Appeal letter draft from the rule result. A fixed template, no AI."""
SECTION = {"Excl01": "D.1.1", "Excl02": "D.1.2", "Excl03": "D.1.3", "Excl04": "D.1.4", "E.2.7": "E.2.7"}

# words in a rule's reason -> (sentence for the letter, proof to attach)
GROUNDS = {
    "accident claims": ("The treatment was needed because of an accident, to which this waiting period does not apply.", "Accident proof and the doctor's certificate"),
    "waiting period that applies appears": ("The applicable waiting period was complete on the date of treatment.", "Policy schedules showing continuous cover"),
    "more than 12 months": ("I had more than 12 months of continuous cover when treatment began.", "Earlier policies and renewal receipts"),
    "30 days appear": ("Treatment began after the 30-day waiting period had ended.", "Admission record showing the date"),
    "informed them in time": ("I informed you of the claim within the required time.", "Call log, email or claim intimation number"),
    "delay to be excused": ("The claim was notified late for reasons beyond my control: [explain what happened]. I request that the delay be excused.", "Proof of the reason for the delay"),
    "began after buying": ("The illness began after my policy started.", "Medical records showing when it was first diagnosed"),
    "not linked": ("This treatment is not linked to any pre-existing disease.", "Doctor's certificate on the cause"),
    "wait appears to be over": ("The pre-existing disease waiting period was complete, and I had declared the illness.", "Proposal form and continuous policy records"),
    "received treatment": ("I received active treatment, so the admission was not mainly for tests.", "Discharge summary and treatment notes"),
}
ALWAYS = ["Rejection letter", "Policy schedule", "Hospital bills and discharge summary"]

def draft(code, reasons):
    hits = [v for key, v in GROUNDS.items() if any(key in r for r in reasons)]
    grounds = "\n".join("- " + sentence for sentence, _ in hits)
    documents = ALWAYS + [proof for _, proof in hits]
    enclosed = "\n".join(f"{i}. {d}" for i, d in enumerate(documents, 1))
    return f"""Date: [date]

To: The Grievance Redressal Officer, Aditya Birla Health Insurance Co. Ltd.

Subject: Request to review rejected claim [claim number], policy [policy number]

Dear Sir or Madam,

My claim was rejected under clause {SECTION[code]} ({code}) of the policy. I request a review for the following reasons:
{grounds}

Please reconsider the claim. If you maintain the rejection, please explain in writing the facts and policy wording you relied on.

Enclosed:
{enclosed}

Yours faithfully,
[your name]
[phone and email]
"""
