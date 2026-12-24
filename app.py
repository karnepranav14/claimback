"""Web page: letter in, AI picks the rule, the policy clause is shown.
Run: python -m streamlit run app.py"""
import io
import streamlit as st
from google import genai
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

clicked = st.button("Check my letter")
if clicked and not pdf:
    st.warning("Upload the policy PDF first.")
elif pdf and letter.strip() and clicked:
    try:
        with st.spinner("1. AI is reading the letter..."):
            client = genai.Client(http_options={"api_version": "v1beta"})
            reply = client.models.generate_content(model="gemini-3.5-flash-lite",
                                                   contents=PROMPT + letter)
        code = (reply.text or "").strip()
        if code not in RULES:
            st.warning("Not sure. Please check this letter by hand.")
        else:
            st.success(f"Matched rule: {code}")
            with st.spinner("2. Finding the clause in the policy..."):
                found = clause(load_policy(pdf.getvalue()), RULES[code][1], RULES[code][2])
            st.subheader("Policy wording")
            st.text(found or "Clause not found in the PDF.")
            st.subheader("What to check")
            st.info(RULES[code][3])
    except Exception as error:
        st.error(f"Something went wrong: {error}")
