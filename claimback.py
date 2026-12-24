"""Letter in, policy clause out. Usage: python claimback.py policy.pdf letters/*.txt"""
import re, sys
import pdfplumber

def policy_text(path):
    pages, split = [], None
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            hits = page.search("Simpler version|Word Explanations")
            if hits:
                split = hits[0]["x0"] - 8
            lines = {}
            for w in page.extract_words():
                lines.setdefault(round(w["top"] / 3), []).append(w)
            out = []
            for _, ws in sorted(lines.items()):
                ws.sort(key=lambda w: w["x0"])
                if split:  # drop side-column words, but only if there is a real gap
                    left = [w for w in ws if w["x0"] < split]
                    right = ws[len(left):]
                    if right and (not left or right[0]["x0"] - left[-1]["x1"] > 8):
                        ws = left
                out.append(" ".join(w["text"] for w in ws))
            pages.append("\n".join(out))
    return "\n".join(pages)

# name: (words in the letter, clause start, clause end, what to check)
RULES = {
    "Excl01": (r"excl01|pre-?existing", r"D\.1\.1\s+Pre", r"D\.1\.2\s+Spec",
               "Is the illness linked to the old disease? Check the period in your schedule."),
    "Excl02": (r"excl02|cataract|specified (disease|procedure)", r"D\.1\.2\s+Spec", r"D\.1\.3\s+30",
               "Was it an accident? Was earlier cover ported without a break?"),
    "Excl03": (r"excl03|30[- ]day", r"D\.1\.3\s+30", r"D\.1\.4\s+Inv",
               "Was it an accident, or did you have over 12 months of continuous cover?"),
    "Excl04": (r"excl04|diagnostic|evaluation", r"D\.1\.4\s+Inv", r"D\.1\.5\s+Rest",
               "Do hospital records show actual treatment?"),
    "E.2.7": (r"informed late|late intimation|delay", r"E\.2\.7\s+Claims", r"b\)\s*List of doc|E\.2\.7\.1",
              "Was the delay beyond your control? If so, explain it in writing."),
}

def clause(text, start, end):
    # try every match of the heading and skip short ones (cross-references)
    for m in re.finditer(start, text):
        stop = re.compile(end).search(text, m.end())
        if stop and 150 < stop.start() - m.start() < 6000:
            return text[m.start():stop.start()].strip()
    return None

def match(letter):
    return [k for k, r in RULES.items() if re.search(r[0], letter, re.I)]

if __name__ == "__main__":
    text = policy_text(sys.argv[1])
    for f in sys.argv[2:]:
        found = match(open(f).read())
        print(f"\n=== {f}: {found or 'NOT SURE, check by hand'}")
        for k in found:
            c = clause(text, RULES[k][1], RULES[k][2])
            print(c[:700] if c else "Clause not found in PDF")
            print("CHECK:", RULES[k][3])
