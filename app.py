"""Web page: letter in, AI picks the rule, the policy clause is shown.
Run: python -m streamlit run app.py"""
import io
import cataract
import thirtyday
import late
import others
from datetime import datetime
import streamlit as st
from google import genai
from google.genai import types
from claimback import RULES, policy_text, clause

PROMPT = """Which ONE rule does this claim rejection letter rely on?
Excl01: illness existed before the policy (pre-existing disease)
Excl02: waiting period for listed procedures, including cataract (eye lens) surgery
Excl03: other illness within the first 30 days of the policy
Excl04: admission mainly for tests or evaluation
E.2.7: insurer was not informed of the claim in time
NOTSURE: none clearly fits
Reply with the code only.

Letter:
"""

@st.cache_data
def load_policy(data):
    return policy_text(io.BytesIO(data))

st.title("ClaimBack")
st.caption("Work in progress. Use fictional letters only and check every result yourself.")
pdf = st.file_uploader("Upload the Activ One policy wording PDF", type="pdf")
letter = st.text_area("Paste a rejection letter", height=150)
photo = st.file_uploader("Or upload a photo of the letter", type=["png", "jpg", "jpeg"])
if photo:
    st.image(photo, width=300)

clicked = st.button("Check my letter")
if clicked and not pdf:
    st.warning("Upload the policy PDF first.")
elif clicked and not (letter.strip() or photo):
    st.warning("Paste a letter or upload a photo of it.")
elif clicked:
    st.session_state.pop("code", None)
    try:
        with st.spinner("1. AI is reading the letter..."):
            client = genai.Client(http_options={"api_version": "v1beta"})
            contents = [PROMPT + letter]
            if photo:
                contents.append(types.Part.from_bytes(data=photo.getvalue(), mime_type=photo.type))
            reply = client.models.generate_content(model="gemini-3.5-flash-lite",
                                                   contents=contents)
        st.session_state["code"] = (reply.text or "").strip()
    except Exception as error:
        st.error(f"Something went wrong: {error}")

# Shown outside the button so answers are kept while you fill in the questions
code = st.session_state.get("code")
if code and code not in RULES:
    st.warning("Not sure. Please check this letter by hand.")
elif code and pdf:
    st.success(f"Matched rule for the last letter checked: {code}")
    st.subheader("Policy wording")
    st.text(clause(load_policy(pdf.getvalue()), RULES[code][1], RULES[code][2]) or "Clause not found in the PDF.")
    if code == "Excl03":
        st.subheader("A few questions")
        start = st.date_input("First policy start date", value=None, format="DD/MM/YYYY", key="s3")
        treatment = st.date_input("Date treatment or admission began", value=None, format="DD/MM/YYYY")
        accident = st.radio("Was it caused by an accident?", ["Not sure", "No", "Yes"], horizontal=True, key="a3")
        earlier = st.number_input("Months of earlier unbroken cover from another insurer", 0, 600, 0, key="e3")
        if start and treatment:
            result, reasons = thirtyday.check(start, treatment, accident, earlier)
            st.subheader(result)
            for reason in reasons:
                st.write("- " + reason)
            st.caption("A first check only. A recent increase in sum insured has its own wait.")
    elif code == "E.2.7":
        st.subheader("A few questions")
        kind = st.radio("Type of admission", ["Emergency", "Planned"], horizontal=True)
        times = []
        for label in ["Admitted", "Discharged", "Insurer informed"]:
            left, right = st.columns(2)
            day = left.date_input(f"{label}: date", value=None, format="DD/MM/YYYY")
            clock = right.time_input(f"{label}: time", value=None)
            times.append(datetime.combine(day, clock) if day and clock else None)
        excuse = st.radio("Was the delay beyond your control?", ["Not sure", "No", "Yes"], horizontal=True)
        if all(times):
            result, reasons = late.check(kind == "Emergency", *times, excuse)
            st.subheader(result)
            for reason in reasons:
                st.write("- " + reason)
            st.caption("A first check only.")
    elif code in ("Excl01", "Excl04"):
        st.subheader("A few questions")
        options = ["Not sure", "No", "Yes"]
        outcome = None
        if code == "Excl04":
            treated = st.radio("Did you get actual treatment, not only tests?", options, horizontal=True)
            outcome = others.tests_only(treated)
        else:
            start = st.date_input("First policy start date", value=None, format="DD/MM/YYYY", key="s1")
            treatment = st.date_input("Treatment date", value=None, format="DD/MM/YYYY", key="t1")
            had = st.radio("Did you have this illness before buying?", options, horizontal=True, key="h1")
            linked = st.radio("Is this treatment linked to that illness?", options, horizontal=True)
            declared = st.radio("Did you declare it when buying?", options, horizontal=True)
            earlier = st.number_input("Months of earlier unbroken cover", 0, 600, 0, key="e1")
            wait = st.number_input("Pre-existing disease wait in your schedule (months)", 0, 60, 36, key="w1")
            if start and treatment:
                outcome = others.pre_existing(start, treatment, had, linked, declared, earlier, wait)
        if outcome:
            st.subheader(outcome[0])
            for reason in outcome[1]:
                st.write("- " + reason)
            st.caption("A first check only.")
    elif code != "Excl02":
        st.info(RULES[code][3])
    elif st.checkbox("This is a cataract (eye lens) surgery"):
        st.subheader("A few questions")
        options = ["Not sure", "No", "Yes"]
        start = st.date_input("First policy start date with this insurer", value=None, format="DD/MM/YYYY")
        surgery = st.date_input("Surgery date", value=None, format="DD/MM/YYYY")
        accident = st.radio("Was it caused by an accident?", options, horizontal=True)
        had_before = st.radio("Did you have the cataract before buying the policy?", options, horizontal=True)
        earlier = st.number_input("Months of earlier unbroken cover ported from another insurer", 0, 600, 0)
        ped = st.number_input("Pre-existing disease wait in your schedule (months)", 0, 60, 36)
        if start and surgery:
            result, reasons = cataract.check(start, surgery, accident, earlier, had_before, ped)
            st.subheader(result)
            for reason in reasons:
                st.write("- " + reason)
            st.caption("A first check only. If your sum insured was increased, the wait starts again for the increase.")
