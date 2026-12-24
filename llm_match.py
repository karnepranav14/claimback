"""AI step: letter in, clause code out. Usage: python llm_match.py letters/*.txt
Needs GEMINI_API_KEY. Send only fictional letters."""
import os, re, sys, time
from google import genai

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
EXPECTED = EXPECTED = ["Excl02", "Excl01", "Excl03", "Excl04", "E.2.7",
            "Excl01", "Excl02", "Excl03", "Excl04", "E.2.7",
            "Excl02", "Excl03"]
CODES = set(EXPECTED) | {"NOTSURE"}

client = genai.Client(http_options={"api_version": "v1beta"})
score = {"correct": 0, "wrong": 0, "not sure": 0}
files = sorted(sys.argv[1:], key=lambda f: int(re.match(r"\d+", os.path.basename(f)).group()))
for f in files:
    number = int(re.match(r"\d+", os.path.basename(f)).group())
    with open(f, encoding="utf-8") as fh:
        letter = fh.read()
        reply = client.models.generate_content(model="gemini-3.5-flash-lite", contents=PROMPT + letter)
    answer = (reply.text or "").strip()
    if answer not in CODES:
        answer = "NOTSURE"
    result = ("not sure" if answer == "NOTSURE"
              else "correct" if answer == EXPECTED[number - 1] else "wrong")
    score[result] += 1
    print(f"{os.path.basename(f)}: {answer} ({result})")
    time.sleep(15)  # stay under the free per-minute limit
print(score)