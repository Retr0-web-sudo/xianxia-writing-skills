"""
Dialogue checker, calibrated on the reference cultivation novels.

  python check_dialogue.py <chapter.txt|.md|.docx>   check one chapter (exit 0 = PASS)
  python check_dialogue.py --calibrate [READER_DIR]  rebuild references/dialogue_ranges.json
  python check_dialogue.py --validate  [READER_DIR]  false-fail rate on held-out novel chapters

Calibration: 300 random chapters (75 each from Renegade Immortal, Tales of Herding Gods,
The Sacred Ruins, Perfect World). FAIL = outside the novels' p5..p95, WARN = outside p10..p90.
Chapters with very little dialogue (< 6 speeches) only get the share check.
"""
import re, os, sys, json, zipfile, html, random, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
RANGES = os.path.join(HERE, "..", "references", "dialogue_ranges.json")
DEFAULT_READERS = os.environ.get("XIANXIA_READERS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "readers"))
BOOKS = ["Renegade_Immortal", "Tales_of_Herding_Gods", "The_Sacred_Ruins", "Perfect_World",
         "Jade_Dynasty", "Reverend_Insanity", "Shrouding_the_Heavens", "Tales_of_Demons_and_Gods", "Soul_Land_1_Douluo_Dalu", "Soul_Land_3_Legend_of_the_Dragon_King"]

QUOTE = re.compile(r"[\"“]([^\"”]{1,3000})[\"”]")
VERBS = (r"said|asked|replied|answered|shouted|cried|whispered|muttered|murmured|called|added|continued|"
         r"explained|spoke|laughed|sneered|snapped|growled|hissed|roared|yelled|exclaimed|demanded|declared|"
         r"sighed|smiled|coughed|chuckled|snorted|scoffed|grunted|rasped|breathed|purred|barked|stammered")
TAG_AFTER = re.compile(r"[\"”]\s*,?\s*(?:[A-Z]?\w+\s+){0,3}?(" + VERBS + r")\b", re.I)
TAG_BEFORE = re.compile(r"\b(" + VERBS + r")\b[^\"“]{0,25}[:,]\s*[\"“]", re.I)
FANCY = {"shouted", "cried", "whispered", "muttered", "murmured", "laughed", "sneered", "snapped", "growled", "hissed",
         "roared", "yelled", "exclaimed", "sighed", "smiled", "coughed", "chuckled", "snorted", "scoffed", "grunted",
         "rasped", "breathed", "purred", "barked", "stammered"}
ALLOWED = 2   # held-out novel chapters failing: 3-4% at 2 allowed (8% at 1)
ADVERB_TAG = re.compile(r"\b(said|asked|replied)\s+\w+ly\b", re.I)

# metric: (label, side) side = "both" | "high" (only too-high fails) | "low"
METRICS = {
    "dialogue_share_%":      ("share of words spoken in quotes (info only: chapters vary)", "info"),
    "speeches_per_1k":       ("separate quoted pieces per 1,000 words (choppiness)", "high"),
    "median_speech_words":   ("median words per quoted piece", "low"),
    "tiny_speech_%":         ("quoted pieces of 1-3 words", "high"),
    "long_speech_%":         ("speeches over 60 words (monologues)", "high"),
    "question_speech_%":     ("speeches that are questions", "high"),
    "fancy_tag_share_%":     ("tags other than said/asked (growled, hissed...)", "high"),
    "adverb_tags_per_1k":    ("'said quietly'-style adverb tags per 1,000 words", "high"),
    "bare_dialogue_run":     ("longest run of paragraphs that are only a quote", "high"),
    "qa_pingpong":           ("longest run of short question-answer exchanges", "high"),
}

def read(path):
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        return html.unescape(re.sub(r"<[^>]+>", "", xml.replace("</w:p>", "\n")))
    return open(path, encoding="utf-8-sig").read()

def features(text):
    words = len(text.split()) or 1
    k = 1000 / words
    speeches = QUOTE.findall(text)
    sw = [len(q.split()) for q in speeches]
    tags = [m.group(1).lower() for m in TAG_AFTER.finditer(text)] + [m.group(1).lower() for m in TAG_BEFORE.finditer(text)]
    paras = [p.strip() for p in text.splitlines() if p.strip()]
    run = best = 0
    pp = best_pp = 0
    prev_q = False
    for p in paras:
        qs = QUOTE.findall(p)
        bare = QUOTE.sub("", p).strip(" ,.;:-")
        if qs and len(bare.split()) <= 2: run += 1; best = max(best, run)
        else: run = 0
        short = qs and sum(len(q.split()) for q in qs) <= 8 and len(bare.split()) <= 6
        is_q = short and qs[-1].rstrip().endswith("?")
        if short and (is_q or prev_q): pp += 1; best_pp = max(best_pp, pp)
        else: pp = 0
        prev_q = bool(is_q)
    f = {
        "dialogue_share_%": 100 * sum(sw) / words,
        "speeches_per_1k": len(sw) * k,
        "median_speech_words": st.median(sw) if sw else 0,
        "tiny_speech_%": 100 * sum(w <= 3 for w in sw) / max(len(sw), 1),
        "long_speech_%": 100 * sum(w > 60 for w in sw) / max(len(sw), 1),
        "question_speech_%": 100 * sum(q.rstrip().endswith("?") for q in speeches) / max(len(sw), 1),
        "fancy_tag_share_%": 100 * sum(t in FANCY for t in tags) / max(len(tags), 1),
        "adverb_tags_per_1k": len(ADVERB_TAG.findall(text)) * k,
        "bare_dialogue_run": best,
        "qa_pingpong": best_pp,
    }
    return f, words, len(sw)

def load_novels(src, n_per=75, seed=42, exclude=None):
    random.seed(seed)
    rows = []
    for b in BOOKS:
        raw = open(os.path.join(src, b + "_Reader.html"), encoding="utf-8").read()
        data = json.loads(re.search(r'<script id="chapters" type="application/json">(.*?)</script>', raw, re.S).group(1))
        keys = [k for k in data if not exclude or (b, k) not in exclude]
        for key in random.sample(keys, n_per):
            rows.append(((b, key), "\n".join(data[key]["b"])))
    return rows

def calibrate(src):
    rows = [features(t) for _, t in load_novels(src)]
    rows = [r for r in rows if r[2] >= 6] + [r for r in rows if r[2] < 6]
    ranges = {}
    for m in METRICS:
        vals = sorted(r[0][m] for r in rows if (r[2] >= 6 or m == "dialogue_share_%"))
        q = lambda p: round(vals[min(len(vals) - 1, int(p * len(vals)))], 2)
        ranges[m] = {p: q(x) for p, x in [("p5", .05), ("p10", .1), ("p25", .25), ("p50", .5), ("p75", .75), ("p90", .9), ("p95", .95)]}
    os.makedirs(os.path.dirname(RANGES), exist_ok=True)
    json.dump({"source": "300 random chapters, 75 each from 4 novels", "ranges": ranges}, open(RANGES, "w"), indent=1)
    print("wrote", os.path.normpath(RANGES))
    for m, r in ranges.items(): print(f"  {m:<22} p5={r['p5']:<7} p10={r['p10']:<7} p50={r['p50']:<7} p90={r['p90']:<7} p95={r['p95']}")

def judge(f, n_speech, R):
    out = []
    for m, (label, side) in METRICS.items():
        if n_speech < 6 and m != "dialogue_share_%": continue
        r, v = R[m], f[m]
        hi_fail, lo_fail = v > r["p95"], v < r["p5"]
        hi_warn, lo_warn = v > r["p90"], v < r["p10"]
        if side == "high": lo_fail = lo_warn = False
        if side == "low": hi_fail = hi_warn = False
        if side == "info": hi_fail = lo_fail = False
        res = "FAIL" if (hi_fail or lo_fail) else "WARN" if (hi_warn or lo_warn) else "PASS"
        out.append((m, label, v, r, res))
    return out

def main(path):
    R = json.load(open(RANGES))["ranges"]
    text = read(path)
    f, words, n = features(text)
    rows = judge(f, n, R)
    print(f"\n=== {os.path.basename(path)}  ({words:,} words, {n} quoted pieces)")
    print(f"{'check':<24}{'yours':>8}   {'novels p10/p50/p90':<22}result")
    for m, label, v, r, res in rows:
        print(f"{m:<24}{v:>8.2f}   {str(r['p10'])+'/'+str(r['p50'])+'/'+str(r['p90']):<22}{res}   ({label})")
    fails = [x for x in rows if x[4] == "FAIL"]
    if f["qa_pingpong"] >= 3 or f["bare_dialogue_run"] >= 4:
        print("\n  Hint: long runs of bare or Q&A lines. Fold some exchanges into narration, or give a")
        print("  speaker a fuller answer with reasoning, the way the novels do.")
    if f["fancy_tag_share_%"] > R["fancy_tag_share_%"]["p90"]:
        print("  Hint: swap fancy tags for 'said' or an action beat.")
    verdict = "PASS" if len(fails) <= ALLOWED else "FAIL"
    print(f"\nRESULT: {verdict}  ({len(fails)} check(s) outside the novels' p5-p95; {ALLOWED} allowed - aim for 0)")
    return 0 if verdict == "PASS" else 1

def validate(src):
    R = json.load(open(RANGES))["ranges"]
    seen = {k for k, _ in load_novels(src)}
    held = load_novels(src, n_per=50, seed=99, exclude=seen)
    bad = 0
    for _, t in held:
        f, w, n = features(t)
        if sum(x[4] == "FAIL" for x in judge(f, n, R)) > ALLOWED: bad += 1
    print(f"held-out novel chapters: {len(held)}, failing: {bad} ({100*bad/len(held):.1f}%)")

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    if sys.argv[1] == "--calibrate": calibrate(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_READERS)
    elif sys.argv[1] == "--validate": validate(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_READERS)
    else: sys.exit(max(main(p) for p in sys.argv[1:]))
