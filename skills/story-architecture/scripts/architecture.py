"""
Story-architecture analyser for a run of chapters (an arc or volume).

  python architecture.py arc <chapter files in order>   score an arc
  python architecture.py --calibrate [READER_DIR]        rebuild references/architecture_ranges.json

Metrics (patterns measured in 566 top-rated screenplays and 6 TV series, then calibrated on
the first 60 chapters of the reference novels):
  cutaway_%            chapters where the lead is barely present (films cut away from the lead in ~43% of scenes)
  talked_before_seen   named characters mentioned in earlier chapters well before they are on the page
                       (86% of films have one; median gap 25% of the running time)
  setup_gap_%          median delay between first mention and first on-page chapter, as % of the arc
  plants               distinctive words used in the first quarter and again in the last quarter, absent from
                       the middle half (set-ups that pay off)
  hook_endings_%       chapters whose last paragraph leaves something open (question, ellipsis,
                       foreshadowing or an unfinished threat)
  recurring_rivals     non-lead characters on the page in 4+ chapters spread across 40%+ of the arc
                       (Deep Space Nine's Dukat: 34 of 173 episodes, ep 1 to 170)
"""
import re, os, sys, json, collections, statistics as st
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from xml.etree import ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
RANGES = os.path.join(HERE, "..", "references", "architecture_ranges.json")
DEFAULT = os.environ.get("XIANXIA_READERS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "readers"))
BOOKS = ["Tales_of_Herding_Gods", "Renegade_Immortal", "Jade_Dynasty", "Reverend_Insanity", "Shrouding_the_Heavens",
         "Tales_of_Demons_and_Gods", "Soul_Land_1_Douluo_Dalu", "Soul_Land_3_Legend_of_the_Dragon_King", "The_Sacred_Ruins", "Perfect_World"]
N = 60
STOP = set("""The A An And But Or If When While Then He She It They We You I His Her Its Their Our Your My This That These Those There Here
What Who Why How Where Which After Before As At By For From In Into Of On To With Even Only Just Now Once Still Yet So Not No Yes All
Each Every Some Any One Two Three However Although Because Since Until Also Again Perhaps Maybe Indeed Chapter Elder Brother Sister
Master Senior Junior Young Old Little Great Lord Lady Sir Father Mother Uncle Aunt Heaven Heavens Dao Qi God Gods Sect Hall Peak
Mountain Village City Realm Immortal Demon Grandpa Grandma Teacher Clan King Emperor Prince Princess Ah Oh Ha Hmm Well Okay""".split())
NAME = re.compile(r"\b([A-Z][a-z]{2,14})\b")
HOOK = re.compile(r"\?|\.\.\.|…|\b(did not know|didn't know|would later|would never|no one knew|years later|little did|"
                  r"just then|at this moment|suddenly|but then|until|unless|tomorrow|tonight|waiting|was coming|would come)\b", re.I)
WORD = re.compile(r"[a-z]{5,}")
COMMON = None

def names(t):
    c = collections.Counter(w for w in NAME.findall(t) if w not in STOP)
    return c

def metrics(chs):
    n = len(chs); nm = [names(t) for t in chs]
    total = collections.Counter()
    for c in nm: total.update(c)
    if not n:
        raise ValueError("At least one chapter is required")
    lead = total.most_common(1)[0][0] if total else None
    cut = 100 * sum(1 for c in nm if c[lead] < 2) / n if lead else 0.0
    # talked about before seen
    first_mention, first_onpage = {}, {}
    for i, c in enumerate(nm):
        for w, k in c.items():
            first_mention.setdefault(w, i)
            if k >= 5: first_onpage.setdefault(w, i)
    gaps = [(first_onpage[w] - first_mention[w]) / n for w in first_onpage
            if w != lead and total[w] >= 15 and first_onpage[w] - first_mention[w] >= max(2, n // 12)]
    # plants
    q1, q3 = n // 4, 3 * n // 4
    def bag(part):
        b = collections.Counter()
        for t in part: b.update(WORD.findall(t.lower()))
        return b
    a, m, z = bag(chs[:q1]), bag(chs[q1:q3]), bag(chs[q3:])
    plants = [w for w in a if a[w] >= 2 and z[w] >= 2 and m[w] == 0]
    # hooks
    hooks = 0
    for t in chs:
        paras = [p for p in t.splitlines() if p.strip() and not p.strip().upper().startswith("END OF")]
        tail = " ".join(paras[-2:]) if paras else ""
        if HOOK.search(tail): hooks += 1
    # recurring rivals
    rivals = 0
    for w in total:
        if w == lead or total[w] < 20: continue
        idx = [i for i, c in enumerate(nm) if c[w] >= 3]
        if len(idx) >= 4 and (idx[-1] - idx[0]) >= 0.4 * n: rivals += 1
    return {"cutaway_%": round(cut, 1), "talked_before_seen": len(gaps), "setup_gap_%": round(100 * st.median(gaps), 1) if gaps else 0.0,
            "plants": len(plants), "hook_endings_%": round(100 * hooks / n, 1), "recurring_rivals": rivals, "_lead": lead}

def load(src, b):
    raw = open(os.path.join(src, b + "_Reader.html"), encoding="utf-8").read()
    d = json.loads(re.search(r'<script id="chapters" type="application/json">(.*?)</script>', raw, re.S).group(1))
    keys = sorted(d, key=lambda k: int(re.sub(r"\D", "", k) or 0))[:N]
    return ["\n".join(d[k]["b"]) for k in keys]

def calibrate(src):
    table = {b: metrics(load(src, b)) for b in BOOKS if os.path.exists(os.path.join(src, b + "_Reader.html"))}
    keys = [k for k in next(iter(table.values())) if not k.startswith("_")]
    ranges = {k: {"min": min(v[k] for v in table.values()), "median": st.median(v[k] for v in table.values()), "max": max(v[k] for v in table.values())} for k in keys}
    os.makedirs(os.path.dirname(RANGES), exist_ok=True)
    json.dump({"source": f"first {N} chapters of " + ", ".join(table), "per_novel": table, "ranges": ranges}, open(RANGES, "w"), indent=1)
    print(f"{'metric':<20}" + "".join(f"{b[:12]:>14}" for b in table))
    for k in keys + ["_lead"]: print(f"{k:<20}" + "".join(f"{str(table[b][k]):>14}" for b in table))

def read_chapters(paths):
    """Read ordered files and expand folders in natural, numeric filename order."""
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    extensions = {".txt", ".md", ".docx"}
    files = []
    for value in paths:
        path = Path(value)
        if path.is_dir():
            candidates = sorted((p for p in path.iterdir() if p.is_file() and
                                 p.suffix.lower() in extensions and not p.name.startswith("~$")),
                                key=lambda p: tuple((0, int(x)) if x.isdigit() else (1, x.casefold())
                                                    for x in re.split(r"(\d+)", p.name)))
            if not candidates:
                raise ValueError(f"No chapters in {path}")
            files.extend(candidates)
        else:
            files.append(path)
    if not files:
        raise ValueError("Supply one or more chapters")
    if len(set(p.resolve() for p in files)) != len(files):
        raise ValueError("Duplicate chapter input")
    texts = []
    for p in files:
        if p.suffix.lower() not in extensions or not p.is_file():
            raise ValueError(f"Unsupported or missing chapter: {p}")
        if p.suffix.lower() == ".docx":
            with ZipFile(p) as archive:
                info = archive.getinfo("word/document.xml")
                if info.file_size > 20_000_000:
                    raise ValueError(f"Uncompressed DOCX text exceeds 20 MB: {p}")
                document = ET.fromstring(archive.read(info))
            text = "\n".join("".join(e.text or "" if e.tag == ns + "t" else
                                       "\t" if e.tag == ns + "tab" else "\n"
                                       for e in para.iter() if e.tag in
                                       (ns + "t", ns + "tab", ns + "br", ns + "cr"))
                             for para in document.iter(ns + "p"))
        else:
            text = p.read_text(encoding="utf-8-sig")
        if not text.strip():
            raise ValueError(f"Empty chapter: {p}")
        texts.append(text)
    return texts


def arc(paths):
    try:
        texts = read_chapters(paths)
    except (OSError, ValueError, BadZipFile, KeyError, ET.ParseError) as error:
        print(f"Input error: {error}", file=sys.stderr)
        return 2
    if len(texts) < 60:
        print("Advisory only: fewer than the 60-chapter reference openings.")
    mine = metrics(texts); R = json.load(open(RANGES))["ranges"]
    print(f"\n=== arc of {len(texts)} chapters (lead detected: {mine['_lead']})")
    print(f"{'metric':<20}{'yours':>8}   {'references min/median/max':<26}result")
    low = 0
    for k, r in R.items():
        v = mine[k]; res = "LOW" if v < r["min"] else "HIGH" if v > r["max"] else "ok"; low += res == "LOW"
        print(f"{k:<20}{v:>8}   {str(r['min'])+' / '+str(r['median'])+' / '+str(r['max']):<26}{res}")
    return 0 if low <= 1 else 1

if __name__ == "__main__":
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    if sys.argv[1] == "--calibrate": calibrate(sys.argv[2] if len(sys.argv) > 2 else DEFAULT)
    elif sys.argv[1] == "arc": sys.exit(arc(sys.argv[2:]))
    else: print(__doc__); sys.exit(2)
