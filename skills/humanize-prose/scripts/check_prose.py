"""Measure a fiction draft against the style of five published, human-written web novels
(Renegade Immortal, Tales of Herding Gods, The Sacred Ruins, Perfect World, Beyond the
Timescape: ~17.5M words of English translation).

Thresholds were calibrated on 300 randomly sampled chapters from those novels: each FAIL
line sits around the 95th-99th percentile of what real chapters do, so a human chapter
passes almost always and the AI-patterned drafts fail clearly.

Usage:  python check_prose.py FILE [FILE ...]      (.txt, .md or .docx)
Exit code 0 = passed, 1 = needs another pass.
"""
import re, sys, zipfile, html, collections, math

# key, label, regex, novels p50/p95 per 1k words, FAIL cap per 1k words, minimum count always allowed
CHECKS = [
    ("not_frag", '"Not X." / "Not X, but Y" constructions', r"(?:^|[.!?…\"”]\s+|—)Not\b", "0 / 0.95", 1.0, 1),
    ("wasnt_was", '"wasn\'t X. It was Y." reversals', r"(?:wasn’t|wasn't|didn’t|didn't|weren’t|weren't)[^.]{0,40}[.—]\s*(?:It|He|They|She)\s+(?:was|were)\b", "0 / 0.49", 0.6, 1),
    ("em_dash", "em dashes", r"—", "0 / 1.9", 2.5, 2),
    ("ellipsis", "ellipses", r"…|\.\.\.", "1.2 / 5.5", 6.0, 3),
    ("ai_vocab", "AI-tell words (tapestry, testament, delve...)", r"\b(?:tapestry|testament to|delve\w*|palpable|visceral|symphony of|kaleidoscope|ethereal|intricate|unspoken|thrumm\w*)\b", "0 / 0.4", 0.5, 0),
]
SENT_AVG_MIN, SENT_AVG_MAX = 10.0, 22.0   # novels: p5 10.6, p50 13.1, p99 17.9 words/sentence
SHORT_PCT_MAX = 15.0                      # novels: p50 5.6%, p95 12.7%, p99 16.1% of sentences are <=3 words
ALLOWED_FAILS = 1                         # real chapters often trip one check; two or more is the AI signature
FRAG_RUN_CAP = 1.0                        # runs of 3+ consecutive <=4-word sentences per 1k words (p95 0.9)
CLICHE_CAP = 0.5                          # per 1k words (novels: p99 0.5)

# Words the source chapters leaned on. Over-use is a warning, not a fail.
WATCHLIST = ["scream", "psychic", "ozone", "milky", "hum", "pulse", "pulsing", "shimmer", "whisper",
             "void", "ghost", "abyss", "shatter", "crimson", "jagged", "primal", "thrum", "throb"]
WATCH_CAP = 4.0                           # per word, per 1k words
CLICHES = [r"like tears", r"physical blow", r"dying star", r"endless,? hungry", r"blood ran cold",
           r"heavy\. (?:thick|accusing)", r"silence\. heavy", r"a breath (?:he|she) didn[’']t know",
           r"eyes that had seen", r"(?:raw|primal),? animal", r"echoed (?:in|through) (?:his|her) (?:skull|soul)",
           r"time seemed to (?:slow|stutter|stop)", r"a sound like the universe"]
MARKDOWN = r"(^\s*>\s)|(\*\*)|(^#{1,6}\s)"


def read(path):
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        xml = xml.replace("</w:p>", "\n").replace("<w:tab/>", "\t")
        return html.unescape(re.sub(r"<[^>]+>", "", xml))
    return open(path, encoding="utf-8-sig").read()


def sentences(text):
    out = []
    for para in text.splitlines():
        para = para.strip()
        if not para or re.fullmatch(r"[A-Z0-9 :|’'\-—,.!?]+", para):   # skip headings / ALL-CAPS lines
            continue
        if len(para.split()) <= 5 and not re.search(r"[.!?…\"”]$", para):  # short scene titles
            continue
        out += [s.strip() for s in re.split(r"(?<=[.!?…])[\"”’]?\s+", para) if s.strip()]
    return out


def main(path):
    text = read(path)
    words = len(text.split()) or 1
    allowed = lambda cap, floor: max(floor, math.floor(cap * words / 1000))
    per1k = lambda n: n * 1000 / words
    fails, notes, out = 0, [], []
    row = lambda label, val, rng, lim, ok: out.append(f"{label:<48}{val:>8}{rng:>17}{lim:>9}  {ok}")

    for key, label, rx, rng, cap, floor in CHECKS:
        hits = list(re.finditer(rx, text, re.M | (re.I if key == "ai_vocab" else 0)))
        ok = len(hits) <= allowed(cap, floor)
        fails += not ok
        row(label, len(hits), rng, allowed(cap, floor), "PASS" if ok else "FAIL")
        if not ok and key in ("not_frag", "wasnt_was", "ai_vocab"):
            for h in hits[:10]:
                s = text.rfind("\n", 0, h.start()) + 1
                i = h.start() - s
                line = text[s:text.find("\n", h.end()) if "\n" in text[h.end():] else len(text)]
                notes.append(f"  …{line[max(0, i - 60):i + 70].strip()}…")

    sents = sentences(text)
    lens = [len(s.split()) for s in sents] or [0]
    avg = sum(lens) / len(lens)
    short = 100 * sum(l <= 3 for l in lens) / len(lens)
    ok = SENT_AVG_MIN <= avg <= SENT_AVG_MAX; fails += not ok
    row("average sentence length (words)", f"{avg:.1f}", "13.1 / p5 10.6", f">={SENT_AVG_MIN}", "PASS" if ok else "FAIL")
    ok = short <= SHORT_PCT_MAX; fails += not ok
    row("sentences of 3 words or fewer (%)", f"{short:.1f}", "5.6 / 12.7", f"<={SHORT_PCT_MAX:g}", "PASS" if ok else "FAIL")

    runs, cur = [], []
    for s, l in zip(sents + [""], lens + [99]):
        if l <= 4: cur.append(s)
        else:
            if len(cur) >= 3: runs.append(" ".join(cur))
            cur = []
    ok = len(runs) <= allowed(FRAG_RUN_CAP, 1); fails += not ok
    row("runs of 3+ tiny sentences", len(runs), "0 / 0.9", allowed(FRAG_RUN_CAP, 1), "PASS" if ok else "FAIL")

    low = text.lower()
    cl = [(c, len(re.findall(c, low))) for c in CLICHES]
    cl = [f"'{c}' x{n}" for c, n in cl if n]
    ok = sum(int(c.rsplit("x", 1)[1]) for c in cl) <= allowed(CLICHE_CAP, 0); fails += not ok
    row("stock cliches", len(cl), "0 / 0", allowed(CLICHE_CAP, 0), "PASS" if ok else "FAIL")

    md = [l.strip() for l in text.splitlines() if re.search(MARKDOWN, l)]
    fails += bool(md)
    row("chat/markdown residue lines", len(md), "0", 0, "PASS" if not md else "FAIL")

    over = []
    for w in WATCHLIST:
        n = len(re.findall(rf"\b{w}\w*", low))
        if n > allowed(WATCH_CAP, 2):
            over.append(f"{w}* x{n} (soft limit {allowed(WATCH_CAP, 2)})")
    toks = re.findall(r"[a-z’']+", low)
    grams = collections.Counter(" ".join(toks[i:i + 4]) for i in range(len(toks) - 3))
    stop = {"the", "a", "of", "to", "and", "in", "he", "his", "it", "was", "at", "on", "her", "she", "that", "with", "as"}
    reps = [f"'{g}' x{n}" for g, n in grams.most_common(300) if n >= 3 and sum(t not in stop for t in g.split()) >= 3][:8]

    print(f"\n=== {path}  ({words:,} words)")
    print(f"{'check':<48}{'yours':>8}{'novels*':>17}{'limit':>9}  result")
    print("\n".join(out))
    print("  * novels column = median / 95th percentile per 1,000 words (counts are scaled to your length)")
    for label, items in (("Cliches", cl), ("Markdown residue", md[:5]), ("Fragment runs", runs[:6]),
                         ("WARN - overused words", over), ("WARN - repeated phrases", reps)):
        if items: print(f"\n{label}:\n  " + "\n  ".join(items))
    if notes: print("\nConstructions to rework:\n" + "\n".join(notes))
    verdict = "PASS" if fails <= ALLOWED_FAILS else "FAIL"
    print(f"\nRESULT: {verdict}  ({fails} check(s) over limit; {ALLOWED_FAILS} allowed - aim for 0)")
    return 0 if verdict == "PASS" else fails


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(1 if sum(main(p) for p in sys.argv[1:]) else 0)
