"""Compare HOW a draft describes things against the descriptive habits of five translated
cultivation novels (Renegade Immortal, Tales of Herding Gods, The Sacred Ruins, Perfect
World, Beyond the Timescape).

The first skill (humanize-prose / check_prose.py) checks sentence-level AI tells.
This one checks description: what senses are used, how power and spectacle are shown,
whether reactions, scale and cause-and-effect are on the page, and how narration links
events together.

Usage:
  python describe_check.py FILE [FILE ...]        (.txt / .md / .docx)
  python describe_check.py --calibrate            (rebuild ranges.json from the novels)

Ranges come from references/ranges.json: 5th / 50th / 95th percentile per chapter over
300 randomly sampled chapters. Exit code 0 = description sits inside the genre's range.
"""
import re, sys, os, json, math, zipfile, html

HERE = os.path.dirname(os.path.abspath(__file__))
RANGES = os.path.join(HERE, "..", "references", "ranges.json")

# name: (regex, flags, plain-English label, advice when LOW, advice when HIGH)
FEATURES = {
    "transitions": (r"\b(?:At this moment|At this time|Just as|Just like this|With that|In that instant|In the next instant|The moment|Right at this moment|Soon after|Not long after|After a while|Immediately)\b", 0,
                    "time/sequence links (At this moment, Just as, With that...)",
                    "Link events with plain sequence phrases so the reader always knows what happened next.",
                    "Too many 'At this moment' links in a row; vary them or just start with the action."),
    "cause_effect": (r"\b(?:caus(?:ed|ing)|so that|as a result|enough to|was able to|could not help|If not for|would have|turned into|was sent flying|began to (?:tremble|distort|crack|collapse|shake))\b", re.I,
                    "cause -> effect wording (caused, enough to, If not for...would have)",
                    "Show power through its result: what it broke, moved, distorted or could have destroyed.",
                    "Cause-and-effect wording is stacked heavily; let some actions land without commentary."),
    "explain_openers": (r"(?:^|[.!?]\s+)(?:This was|It was|That was|This is|After all|As for|However|Even though|Even if)\b", re.M,
                    "explanatory sentence openers (This was, After all, As for, However...)",
                    "Narration in these novels explains plainly: what a thing is, why it matters, what it means.",
                    "Heavy on explanation; cut lines that tell the reader what they already saw."),
    "reaction": (r"\b(?:expression (?:changed|darkened|sank|turned|froze)|(?:was|were) (?:shocked|stunned|dumbfounded|astonished|startled)|gasped|heart (?:trembled|shook|jumped|sank|skipped)|eyes (?:shone|flashed|narrowed|lit up|widened)|couldn't help but|sneered|frowned|took a deep breath|face (?:paled|turned pale|fell)|scalp (?:went numb|tingled)|snorted)\b", re.I,
                    "visible character reactions (expression changed, frowned, heart sank...)",
                    "Give characters a visible reaction when something big happens; it tells the reader how big it was.",
                    "Every line has someone gasping or frowning; keep reactions for moments that earn them."),
    "onlookers": (r"\b(?:everyone|the crowd|the surrounding \w+|all of the \w+|onlookers|the people (?:around|nearby)|the others|the disciples|the spectators)\b", re.I,
                    "onlooker / crowd presence (everyone, the crowd, the others...)",
                    "Spectacle in these novels is usually seen through watchers; say who saw it and what it did to them.",
                    "The crowd is doing a lot of the work; let the main character's view carry more."),
    "scale": (r"\b(?:\d[\d,]*|hundreds?|thousands?|ten thousand|millions?|zhang|li|feet|meters|kilomet\w+|miles?|years?|days?|times)\b", re.I,
                    "concrete scale and numbers (hundreds of feet, three days, ten thousand...)",
                    "Pin sizes, distances, durations and counts to numbers instead of 'vast' or 'endless' alone.",
                    "Number-heavy; fine for battles and lore, but check it doesn't read like a spreadsheet."),
    "intensifiers": (r"\b(?:extremely|incomparably|unprecedented|endless|boundless|countless|immeasurabl\w+|astonishing|shocking|terrifying|earth-shattering|heaven-shaking|monstrous|unimaginabl\w+)\b", re.I,
                    "genre intensifiers (endless, countless, terrifying, extremely...)",
                    "The genre states intensity outright; one or two 'endless'/'terrifying' per scene is normal here.",
                    "Intensifiers are piling up; tie them to a concrete result instead."),
    "simile": (r"\b(?:like an? |as if|as though|as \w+ as )", re.I,
                    "similes (like a, as if, as pale as...)",
                    "Use a few plain, physical similes: like lightning, as pale as paper, like a startled bird.",
                    "Similes are dense; these novels use about two per thousand words and keep them plain."),
    "sight": (r"\b(?:saw|see|seen|look\w*|gaz\w+|glanc\w+|light|glow\w*|shin\w+|flash\w*|appear\w*|watch\w*|stare\w*)\b", re.I,
                    "sight words", "Description here is mainly visual: what is seen, how it looks, what it lights up.",
                    "Very sight-heavy; that's normal for the genre, just keep variety."),
    "sound": (r"\b(?:sound\w*|voice\w*|roar\w*|echo\w*|rumbl\w+|explo\w+|thunder\w*|whisper\w*|shout\w*|loud\w*|silen\w+|scream\w*|shriek\w*|hum\w*|hiss\w*|crack\w*|boom\w*)\b", re.I,
                    "sound words", "", "Sound-heavy: screams, hums and roars everywhere. The novels lead with sight and keep sound for impacts."),
    "touch": (r"\b(?:cold\w*|hot|warm\w*|icy|freez\w+|pain\w*|numb|trembl\w+|weight|heavy|sting\w*|burn\w*|ach\w+)\b", re.I,
                    "touch / temperature words", "", "Lots of cold, burning and aching; the novels mention body sensation far less often."),
    "smell": (r"\b(?:smell\w*|scent\w*|stench|stink\w*|odou?r|fragran\w+|aroma|reek\w*)\b", re.I,
                    "smell words", "", "Smell is rare in these novels (about once per 5,000 words); keep only the important one."),
    "narr_exclaim": (None, 0, "exclamations in narration (outside dialogue)",
                    "These novels raise their voice in narration at big beats: 'It was red, blood red!'", "Too many narrative exclamation marks; save them for real turns."),
    "narr_question": (None, 0, "rhetorical questions in narration",
                    "Characters reason in narration with questions: 'If one shackle gave this much, how much would the next give?'",
                    "Lots of rhetorical questions; answer some of them with action."),
}
# Verdict uses three composite scores (single features vary too much chapter to chapter):
#  1. genre_presence: how much of the genre's descriptive machinery is on the page
#  2. sense_overload: sound + touch + smell words per 1,000 (screams, cold, burning, stench)
#  3. sight_share:    share of sense words that are visual
PRESENCE = ["transitions", "cause_effect", "explain_openers", "reaction", "onlookers", "scale", "intensifiers"]
CORE = []   # individual features are advisory only


def read(path):
    if path.lower().endswith(".docx"):
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        return html.unescape(re.sub(r"<[^>]+>", "", xml.replace("</w:p>", "\n")))
    return open(path, encoding="utf-8-sig").read()


def narration(text):
    """Text with quoted dialogue removed."""
    return re.sub(r"[\"“][^\"”]*[\"”]", " ", text)


def features(text):
    words = len(text.split()) or 1
    k = 1000 / words
    narr = narration(text)
    out = {}
    for name, (rx, flags, *_rest) in FEATURES.items():
        if rx:
            out[name] = len(re.findall(rx, text, flags)) * k
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", narr) if len(s.split()) > 2]
    out["narr_exclaim"] = sum(s.endswith("!") for s in sents) * k
    out["narr_question"] = sum(s.endswith("?") for s in sents) * k
    out["sight_share"] = 100 * out["sight"] / max(out["sight"] + out["sound"] + out["touch"] + out["smell"], 0.01)
    paras = [p for p in text.splitlines() if p.strip()]
    out["dialogue_paras_%"] = 100 * sum(p.lstrip().startswith(('"', "“")) for p in paras) / max(len(paras), 1)
    out["sense_overload"] = out["sound"] + out["touch"] + out["smell"]
    return out, words


def presence(f, R):
    """Average of each genre feature relative to the novels' median, capped at 2x."""
    return sum(min(f[n] / max(R[n]["p50"], 0.01), 2.0) for n in PRESENCE) / len(PRESENCE)


def calibrate():
    import random
    src = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("XIANXIA_READERS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "readers"))
    random.seed(42)
    rows = []
    for b in ["Renegade_Immortal", "Tales_of_Herding_Gods", "The_Sacred_Ruins", "Perfect_World",
              "Jade_Dynasty", "Reverend_Insanity", "Shrouding_the_Heavens", "Tales_of_Demons_and_Gods", "Soul_Land_1_Douluo_Dalu", "Soul_Land_3_Legend_of_the_Dragon_King"]:
        raw = open(os.path.join(src, b + "_Reader.html"), encoding="utf-8").read()
        data = json.loads(re.search(r'<script id="chapters" type="application/json">(.*?)</script>', raw, re.S).group(1))
        for key in random.sample(list(data), 75):
            rows.append(features("\n".join(data[key]["b"]))[0])
    ranges = {}
    def put(name, vals):
        v = sorted(vals)
        q = lambda p: round(v[min(len(v) - 1, int(p * len(v)))], 2)
        ranges[name] = {"p5": q(.05), "p50": q(.5), "p95": q(.95)}
    for f in rows[0]:
        put(f, [r[f] for r in rows])
    put("genre_presence", [presence(r, ranges) for r in rows])
    os.makedirs(os.path.dirname(RANGES), exist_ok=True)
    json.dump({"source": "300 random chapters, 75 each from 4 novels", "per": "1000 words", "ranges": ranges},
              open(RANGES, "w"), indent=1)
    print("wrote", RANGES)
    for f, r in ranges.items():
        print(f"  {f:<18} p5={r['p5']:<7} p50={r['p50']:<7} p95={r['p95']}")


def main(path):
    R = json.load(open(RANGES))["ranges"]
    f, words = features(read(path))
    print(f"\n=== {path}  ({words:,} words)")
    print(f"{'feature (per 1,000 words)':<58}{'yours':>7}{'novels p5-p50-p95':>22}  status")
    off_core, advice = 0, []
    order = CORE + [x for x in f if x not in CORE]
    for name in order:
        if name not in R:
            continue
        r, v = R[name], f[name]
        label = FEATURES[name][2] if name in FEATURES else {
            "sight_share": "share of sense words that are sight (%)",
            "dialogue_paras_%": "paragraphs that are dialogue (%)"}.get(name, name)
        # short texts get a little slack on the low side: a 1,000-word scene can miss a feature by chance
        lo = r["p5"] if words >= 1500 else 0
        status = "ok"
        if v < lo:
            status = "LOW"
        elif v > r["p95"] * (1.0 if words >= 1500 else 1.25):
            status = "HIGH"
        if status != "ok":
            if name in CORE:
                off_core += 1
            if name in FEATURES:
                tip = FEATURES[name][3] if status == "LOW" else FEATURES[name][4]
                if tip:
                    advice.append(f"  [{status}] {label}: {tip}")
            elif name == "sight_share" and status == "LOW":
                advice.append("  [LOW] sight share: rebalance toward what things look like; the novels' senses are mostly visual.")
        if name in ("genre_presence", "sense_overload"):
            continue
        print(f" {label:<57}{v:>7.1f}{r['p5']:>9.1f} {r['p50']:>5.1f} {r['p95']:>6.1f}  {status}")
    gp = presence(f, R)
    checks = [
        ("genre presence (transitions, cause->effect, reactions, scale...)", gp, R["genre_presence"], gp >= R["genre_presence"]["p5"]),
        ("sense overload (sound + touch + smell per 1,000)", f["sense_overload"], R["sense_overload"], f["sense_overload"] <= R["sense_overload"]["p95"]),
        ("visual share of sense words (%)", f["sight_share"], R["sight_share"], f["sight_share"] >= R["sight_share"]["p5"]),
    ]
    print(f"\n{'VERDICT CHECKS':<58}{'yours':>7}{'novels p5-p50-p95':>22}  result")
    fails = 0
    for label, v, r, ok in checks:
        fails += not ok
        print(f"{label:<58}{v:>7.2f}{r['p5']:>9.2f} {r['p50']:>5.2f} {r['p95']:>6.2f}  {'PASS' if ok else 'FAIL'}")
    if advice:
        print("\nWhat to change (advisory, from the individual features):\n" + "\n".join(advice))
    verdict = "IN RANGE" if fails == 0 else "DRIFTING"
    print(f"\nRESULT: {verdict}  ({fails} of 3 verdict checks failed)")
    return 0 if verdict == "IN RANGE" else 1


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--calibrate":
        calibrate()
        sys.exit(0)
    sys.exit(1 if sum(main(p) for p in sys.argv[1:]) else 0)
