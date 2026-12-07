---
name: humanize-prose
description: Rewrite AI-sounding fiction so it reads like human-written prose in the style of translated web novels (Renegade Immortal, Perfect World, Tales of Herding Gods, The Sacred Ruins, Beyond the Timescape), then verify it with a calibrated checker script. Use when the user asks to humanize, de-AI, clean up, or rewrite story chapters, or asks whether prose "sounds like AI".
---

# Humanize prose

Goal: the rewritten chapter should read like the five reference novels: plain, steady,
action-carrying sentences, not punchy AI drama. Plot, characters and dialogue intent stay
the user's; only the prose changes (plus continuity fixes the user approves).

The checker `scripts/check_prose.py` was calibrated on 300 real chapters from those novels:
97% of unseen human chapters pass it, and every AI-patterned source chapter failed 5-9 checks.
**A chapter is not done until it passes.** Aim for zero failed checks.

**Companion skill:** for cultivation / xianxia / fantasy chapters, also use
`xianxia-description`. This skill fixes how sentences sound; that one fixes what gets
described and how (senses, power shown by results, onlookers, scale). Run both checkers.

**Writing suite:** for scenes with conversation also use `dialogue-craft` (it has its own
checker); for fights and wars `battle-and-strategy`; for schemers and character arcs
`minds-and-motives`; for kingdoms, sects, laws and rituals `ancient-world-texture`; for layered
plots `plot-depth`; for arcs, masterminds, reveals and hooks `story-architecture`.

## Process (per chapter)

1. **Read the original and list its beats** in a few plain lines: who does what, what is
   revealed, how the scene ends. Note names, objects and facts later chapters rely on.
2. **Rewrite from the beats, not line by line.** Line-editing keeps the AI rhythm. Write each
   scene fresh, keeping the user's best lines of dialogue where they work.
3. **Run the checker:** `python -I "<skill dir>/scripts/check_prose.py" <file>`
   (accepts .txt, .md, .docx). It prints each failing construction with context.
4. **Fix every FAIL and look at the WARN lines**, then re-run until it passes.
5. **Read it once as a reader.** Passing numbers is required but not sufficient: check that it
   is clear who is where, that each scene has a concrete detail, and that it is not flat.
6. Keep a running continuity list across chapters (ages, timelines, who holds which object,
   ship names) and tell the user about anything you changed for consistency.

## Style rules (what the novels do)

**Sentence rhythm**
- Average 12-16 words a sentence. Most sentences carry an action plus its result or a detail:
  "He pushed the grille out, caught it before it fell, and dropped after it."
- Short sentences are allowed for real impact, at most one or two per scene. Never stack three
  fragments in a row ("Cold. Silent. Alive.").
- Combine description into full sentences with verbs instead of noun fragments.

**Banned or rationed constructions** (the strongest AI tells found in the source drafts)
- "Not X. Y." / "Not X, but Y." / "It wasn't X. It was Y." / "didn't X—it Y'd". Max about one
  per 1,000 words. Say what the thing *is* and move on.
- Em dashes: max about 2 per 1,000 words. Use commas, periods or "and".
- Ellipses only in hesitant dialogue, not in narration.
- No "tapestry, testament to, delve, palpable, visceral, symphony of, kaleidoscope, ethereal,
  intricate, unspoken, thrumming".
- Ration mood words: scream, psychic, ozone, milky, hum, pulse, shimmer, whisper, void, ghost,
  shatter, crimson, jagged. Use each a few times per chapter at most; prefer specific nouns
  and verbs over atmosphere words.
- No stock similes: "like tears", "hit like a physical blow", "like a dying star",
  "endless, hungry dark", "blood ran cold", "Silence. Heavy.", "time seemed to slow".
- No markdown or chat residue: no `>` blockquotes, `**`, `#` headings, "Final Line:" outlines.
  In-world screen text goes on its own plain lines.

**What to add instead**
- Concrete, slightly mundane detail: what something smells like, what it costs, who owns it,
  a habit. Ground the setting in specifics: real local places, foods and habits from the
  author's own world are usually the strongest, most human lines in a draft, so keep and
  extend that vein where it fits.
- Characters react in ordinary ways: they shrug, joke, get tired, think about money.
- Explanation is allowed. Translated web novels often state plainly what a character
  thinks or feels; that reads as human here, not as a flaw.
- Let the intensity vary. Not every room screams and not every object is impossible.
- Dialogue tags: mostly "said"/"asked"; avoid "growled/hissed/snarled/rasped" in every line.

## Output

- Save each rewrite as a new file next to the work (never overwrite the user's originals);
  `.docx` if the user works in Word, otherwise `.txt`/`.md` without markdown formatting.
- Report: the checker table before and after, the continuity changes made, and anything
  you were unsure about.
- Be honest about limits: passing the checker means the prose matches the measured
  habits of the reference novels. It is not a guarantee against any particular AI detector.
