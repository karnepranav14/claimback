"""Web page: letter in, AI picks the rule, the policy clause is shown.
Run: python -m streamlit run app.py"""
import io
import cataract
import thirtyday
import late
import others
import appeal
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

st.set_page_config(page_title="ClaimBack", page_icon="🛡️")
st.markdown("""<style>
.stApp{background:linear-gradient(135deg,#fff1f2 0%,#fef3c7 35%,#e0f2fe 70%,#ede9fe 100%)}
header[data-testid="stHeader"]{background:transparent}
.hero{background:linear-gradient(120deg,#7c3aed,#db2777,#f97316);background-size:200% 200%;animation:flow 8s ease infinite;color:#fff;padding:30px;border-radius:22px;margin-bottom:18px;box-shadow:0 10px 30px #7c3aed55}
@keyframes flow{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
.hero h1{color:#fff;margin:0;padding:0;font-size:2.8rem} .hero p{margin:8px 0 0;font-size:1.1rem}
.card{padding:14px;border-radius:16px;color:#fff;font-weight:700;text-align:center;transition:.2s}
.card:hover{transform:translateY(-6px);box-shadow:0 8px 18px #0003}
.stButton button,.stDownloadButton button{border-radius:30px;font-weight:700;border:2px solid #7c3aed;transition:.2s}
.stButton button:hover,.stDownloadButton button:hover{transform:scale(1.05)}
button[kind="primary"]{background:linear-gradient(90deg,#7c3aed,#db2777);border:0;color:#fff}
[data-testid="stFileUploaderDropzone"]{background:#fff;border:2px dashed #db2777;border-radius:16px}
/* black text on the light background, even if the browser uses dark mode */
.stApp, .stApp p, .stApp label, .stApp li, .stApp h2, .stApp h3, .stApp small, .stApp span, .stApp summary, [data-testid="stText"]{color:#111 !important}
.hero h1, .hero p, div.card, button[kind="primary"] p, button[kind="primary"] span{color:#fff !important}
.stApp textarea, .stApp input, .stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"], .stApp [data-baseweb="textarea"], .stApp summary{background:#fff !important;color:#111 !important}
.stButton button:not([kind="primary"]), .stDownloadButton button, [data-testid="stFileUploaderDropzone"] button{background:#fff !important}
</style>
<div class="hero"><h1>🛡️ ClaimBack</h1>
<p>Claim rejected? See the rule behind it and what you can do next.</p></div>""", unsafe_allow_html=True)

cards = [("#7c3aed", "📘 1. Add policy"), ("#db2777", "✉️ 2. Add letter"), ("#ea580c", "✅ 3. Get your answer")]
for column, (colour, step) in zip(st.columns(3), cards):
    column.markdown(f'<div class="card" style="background:{colour}">{step}</div>', unsafe_allow_html=True)
progress = st.empty()

pdf = st.file_uploader("📘 Add your policy", type="pdf")

EXAMPLES = {
    "👁️ Cataract": "The lens in your eye was replaced before you had held the cover long enough.",
    "🤒 30 days": "You were admitted for a fever just three weeks after your cover began.",
    "⏰ Late notice": "We were told about your emergency admission three days after it happened.",
    "🩺 Old illness": "You had this health problem before you bought the cover.",
    "🔬 Tests only": "You stayed in hospital only to find out what was wrong.",
}

def use_example(text):
    st.session_state["letter"] = "FICTIONAL SAMPLE\nYour claim is rejected. " + text
    st.session_state.pop("code", None)

st.write("**Try an example**")
for column, (name, text) in zip(st.columns(5), EXAMPLES.items()):
    column.button(name, on_click=use_example, args=(text,), use_container_width=True)

letter = st.text_area("Paste a rejection letter", height=150, key="letter")
photo = st.file_uploader("Or upload a photo of the letter", type=["png", "jpg", "jpeg"])
if photo:
    st.image(photo, width=300)

clicked = st.button("🔍 Check my letter", type="primary", use_container_width=True)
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

def show(code, result, reasons):
    banner = {cataract.CHALLENGE: st.success, cataract.CONSISTENT: st.error}.get(result, st.warning)
    banner(f"### {result}")
    for reason in reasons:
        st.write("- " + reason)
    if result == cataract.CHALLENGE:
        if st.session_state.get("cheered") != code:
            st.balloons()
            st.session_state["cheered"] = code
        st.subheader("Appeal letter draft")
        text = st.text_area("Check and edit before using", appeal.draft(code, reasons), height=450)
        st.subheader("🗂️ Collect your documents")
        documents = appeal.draft(code, reasons).split("Enclosed:\n")[1].split("\n\n")[0].splitlines()
        ready = sum([st.checkbox(d.split(". ", 1)[1], key="doc " + d.split(". ", 1)[1]) for d in documents])
        st.progress(ready / len(documents), text=f"{ready} of {len(documents)} ready")
        st.download_button("⬇️ Download letter", text, file_name="appeal.txt")

# Shown outside the button so answers are kept while you fill in the questions
code = st.session_state.get("code")
if code and code not in RULES:
    st.warning("Not sure. Please check this letter by hand.")
elif code and pdf:
    st.success(f"Matched rule for the last letter checked: {code}")
    with st.expander("📄 See the policy wording"):
        st.text(clause(load_policy(pdf.getvalue()), RULES[code][1], RULES[code][2]) or "Clause not found in the PDF.")
    if code == "Excl03":
        st.subheader("A few questions")
        start = st.date_input("First policy start date", value=None, format="DD/MM/YYYY", key="s3")
        treatment = st.date_input("Date treatment or admission began", value=None, format="DD/MM/YYYY")
        accident = st.radio("Was it caused by an accident?", ["Not sure", "No", "Yes"], horizontal=True, key="a3")
        earlier = st.number_input("Months of earlier unbroken cover from another insurer", 0, 600, 0, key="e3")
        if start and treatment:
            result, reasons = thirtyday.check(start, treatment, accident, earlier)
            show(code, result, reasons)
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
            show(code, result, reasons)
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
            show(code, *outcome)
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
            show(code, result, reasons)
            st.caption("A first check only. If your sum insured was increased, the wait starts again for the increase.")

done = sum([bool(pdf), bool(letter.strip() or photo), bool(st.session_state.get("code"))])
progress.progress(done / 3, text=f"Your progress: {done} of 3 steps")
st.divider()
st.caption("Work in progress. Use fictional letters only and check every result yourself. Not legal advice.")
