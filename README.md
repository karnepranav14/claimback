# ClaimBack (work in progress)

Matches a health insurance rejection letter to the policy clause behind it.
Covers one policy (Aditya Birla Activ One, UIN ADIHLIP27048V022627) and five rejection reasons.

## How to run (Windows PowerShell)
Download the policy wording PDF from the insurer and save it here as `policy.pdf`.

```
pip install -r requirements.txt
python claimback.py policy.pdf letters/1_cataract.txt
```

AI version (needs your own Gemini API key, prints the clause code):

```
$env:GEMINI_API_KEY="YOUR_KEY"
python llm_match.py (Get-ChildItem letters\*.txt).FullName
```

## Early test (fictional letters)
- Keywords, first 10 letters: 5 correct, 0 wrong, 5 not sure
- Gemini 3.5 Flash-Lite, same 10: 9 correct, 1 wrong
- After clarifying two rules in the prompt: 10/10, plus 2/2 new letters

The sample is small and written by the project team. Do not use this for real claims without human checking.