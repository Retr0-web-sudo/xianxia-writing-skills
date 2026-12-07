"""
Plot-depth analysis: measures how a run of chapters layers its plot.

  python plot_depth.py arc <chapter files or a folder>     score an arc (sequential chapters)
  python plot_depth.py --calibrate [READER_DIR]           rebuild references/depth_ranges.json
  python plot_depth.py --compare   [READER_DIR]           print per-novel table

Per-chapter metrics (averaged over the arc), all heuristic:
  active_threads      distinct named people/places mentioned 3+ times in the chapter
  new_names           names appearing for the first time in the arc
  long_callbacks      names that return after an absence of 8+ chapters (setups paying off)
  foreshadow_per_1k   "did not know that / would later / years later / little did..."
  mystery_per_1k      secret, mysterious, strange, hidden, unknown, conceal...
  reveal_per_1k       turned out, so it was, only then, the truth, realised...
  inner_q_per_1k      questions in narration (a character puzzling something out)
  reflection_per_1k   general statements about people, the world, cultivation, the Dao
  scheme_per_1k       plan, scheme, calculate, trap, bait, pawn, chess, use him...
Calibration: the first 60 chapters (openings) of each reference novel.
"""
import re, os, sys, json, glob, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
RANGES = os.path.join(HERE, "..", "references", "depth_ranges.json")
DEFAULT_READERS = os.environ.get("XIANXIA_READERS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "readers"))
BOOKS = ["Tales_of_Herding_Gods", "Renegade_Immortal", "Jade_Dynasty", "Reverend_Insanity", "Shrouding_the_Heavens",
         "Tales_of_Demons_and_Gods", "Soul_Land_1_Douluo_Dalu", "Soul_Land_3_Legend_of_the_Dragon_King", "The_Sacred_Ruins", "Perfect_World"]
OPENING = 60

STOP = set("""The A An And But Or If When While Then He She It They We You I His Her Its Their Our Your My This That These Those
There Here What Who Why How Where Which After Before As At By For From In Into Of On To With Without Even Only Just Now Once
Still Yet So Not No Yes All Each Every Some Any One Two Three Four Five Six Seven Eight Nine Ten Hundred Thousand First Second
Third Last Next Then However Although Though Because Since Until Unless Also Again Perhaps Maybe Indeed Therefore Thus Instead
Chapter Elder Brother Sister Master Senior Junior Young Old Little Great Lord Lady Sir Madam Mr Mrs Miss Father Mother Uncle Aunt
Heaven Heavens Dao Qi God Gods Sect Hall Peak Mountain Village City Realm Gu Immortal Demon Devil Buddha Grandpa Grandma Teacher
Fellow Daoist Patriarch Clan King Emperor Prince Princess Sir Ah Oh Ha Hmm Eh Well Okay Ok Don Doesn Didn Isn Wasn Weren Won Can Couldn
Shouldn Wouldn Let Come Go Look See Wait Stop Please Thank Thanks Sorry Good Bad Very Too More Most Many Much Few Never Always
Everyone Everything Nothing Someone Something Anyone Anything Nobody Somebody""".split())
NAME = re.compile(r"(?<![.!?\"“]\s)(?<!^)\b([A-Z][a-z]{1,14})\b")
PATS = {
    "foreshadow_per_1k": r"\b(did not know that|didn't know that|had no idea that|would later|would one day|years later|in the future|little did|unknown to (him|her|them)|at that time,? (he|she|they|no one)|never imagined|never expected|was destined)\b",
    "mystery_per_1k": r"\b(secrets?|mysterious|myster(y|ies)|strange|strangely|hidden|unknown|conceal(ed|ing)?|riddle|enigma|origins?|why (did|was|would|had)|who (was|could|had))\b",
    "reveal_per_1k": r"\b(turned out|so it was|so that was|it was actually|in truth|the truth|only then|only now|realis(e|ed)|realiz(e|ed)|finally understood|now (he|she) understood)\b",
    "scheme_per_1k": r"\b(plans?|plott(ed|ing)|schem(e|es|ed|ing)|calculat(e|ed|ing|ion|ions)|traps?|bait|pawns?|chess|chessboard|use (him|her|them)|manipulat\w*|conspir\w*|ploy)\b",
    "reflection_per_1k": r"(?:^|[.!?]\s+)(?:People|Humans?|Men|Mortals|Cultivators|Cultivation|The world|This world|Life|Death|Fate|Heaven|The Dao|Power|Strength|The strong|The weak|Those who|Anyone who|Everyone|A man|A person|Nobody|No one)\b[^.!?]{3,160}\b(?:is|are|was|were|cannot|can't|must|will|always|never|only)\b",
}

def names(text):
    narr = text
    out = {}
    for m in NAME.finditer(narr):
        w = m.group(1)
        if w in STOP: continue
        out[w] = out.get(w, 0) + 1
    return out

def chapter_metrics(text):
    w = len(text.split()) or 1; k = 1000 / w
    narr = re.sub(r"[\"“][^\"”]*[\"”]", " ", text)
    f = {p: len(re.findall(rx, text, re.I | re.M)) * k for p, rx in PATS.items()}
    f["inner_q_per_1k"] = len([s for s in re.split(r"(?<=[.!?])\s+", narr) if s.strip().endswith("?")]) * k
    return f, names(text), w

def arc_metrics(chapters):
    """chapters: list of texts in order. Returns averaged metrics."""
    rows, last_seen, seen = [], {}, set()
    for i, t in enumerate(chapters):
        f, nm, w = chapter_metrics(t)
        major = {n for n, c in nm.items() if c >= 3}
        present = {n for n, c in nm.items() if c >= 2}
        f["active_threads"] = len(major)
        f["new_names"] = len([n for n in present if n not in seen])
        f["long_callbacks"] = len([n for n in present if n in last_seen and i - last_seen[n] >= 8])
        for n in present: last_seen[n] = i
        seen |= present
        if i >= 3: rows.append(f)   # skip the first 3 chapters (everything is new there)
    return {k: round(st.mean(r[k] for r in rows), 3) for k in rows[0]}

def load_opening(src, book, n=OPENING):
    raw = open(os.path.join(src, book + "_Reader.html"), encoding="utf-8").read()
    data = json.loads(re.search(r'<script id="chapters" type="application/json">(.*?)</script>', raw, re.S).group(1))
    keys = sorted(data, key=lambda k: int(re.sub(r"\D", "", k) or 0))
    return ["\n".join(data[k]["b"]) for k in keys[:n]]

def compare(src):
    table = {}
    for b in BOOKS:
        p = os.path.join(src, b + "_Reader.html")
        if os.path.exists(p): table[b] = arc_metrics(load_opening(src, b))
    return table

def calibrate(src):
    table = compare(src)
    keys = list(next(iter(table.values())))
    ranges = {k: {"min": round(min(v[k] for v in table.values()), 3), "median": round(st.median(v[k] for v in table.values()), 3),
                  "max": round(max(v[k] for v in table.values()), 3)} for k in keys}
    os.makedirs(os.path.dirname(RANGES), exist_ok=True)
    json.dump({"source": f"first {OPENING} chapters of: " + ", ".join(table), "per_novel": table, "ranges": ranges}, open(RANGES, "w"), indent=1)
    print("wrote", os.path.normpath(RANGES)); show(table)

def show(table):
    keys = list(next(iter(table.values())))
    print(f"{'metric':<20}" + "".join(f"{b[:14]:>16}" for b in table))
    for k in keys: print(f"{k:<20}" + "".join(f"{table[b][k]:>16.2f}" for b in table))

def arc(paths):
    files = []
    for p in paths:
        files += sorted(glob.glob(os.path.join(p, "*.txt"))) if os.path.isdir(p) else [p]
    def num(f):
        m = re.search(r"Ch(\d+)|Chapter (One|Two)", os.path.basename(f))
        if not m: return 0
        return int(m.group(1)) if m.group(1) else {"One": 1, "Two": 2}[m.group(2)]
    files = sorted(files, key=num)
    texts = [open(f, encoding="utf-8-sig").read() for f in files]
    mine = arc_metrics(texts)
    R = json.load(open(RANGES))["ranges"]
    print(f"\n=== arc of {len(files)} chapters")
    print(f"{'metric':<20}{'yours':>9}   {'references min/median/max':<28}result")
    low = 0
    for k, v in mine.items():
        r = R[k]; res = "LOW" if v < r["min"] else "HIGH" if v > r["max"] else "ok"
        low += res == "LOW"
        print(f"{k:<20}{v:>9.2f}   {str(r['min'])+' / '+str(r['median'])+' / '+str(r['max']):<28}{res}")
    print(f"\n{low} metric(s) below every reference novel's opening.")
    return 0 if low <= 1 else 1

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    if sys.argv[1] == "--calibrate": calibrate(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_READERS)
    elif sys.argv[1] == "--compare": show(compare(sys.argv[2] if len(sys.argv) > 2 else DEFAULT_READERS))
    elif sys.argv[1] == "arc": sys.exit(arc(sys.argv[2:]))
