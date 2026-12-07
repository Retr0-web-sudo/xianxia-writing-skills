---
name: plot-depth
description: Give a cultivation serial the layered, deep plot of Tales of Herding Gods, Renegade Immortal, Jade Dynasty, Reverend Insanity and Shrouding the Heavens - long-running mysteries, people with hidden pasts, schemes older than the hero, foreshadowing, reveals, characters reasoning things out, and a central idea each arc argues with. Includes an arc-level analyser calibrated on the openings of the reference novels. Use when outlining arcs or volumes, when a draft feels linear or shallow, when planning reveals, or when a co-author asks for "deeper plot".
---

# Plot depth

"Depth" in these novels is not more events. It is more **layers under each event**: the reader
always holds a few open questions, half-understood people, and a sense that someone older and
smarter set this up.

**Calibration:** the first 60 chapters of ten reference novels (`references/depth_ranges.json`):
Tales of Herding Gods, Renegade Immortal, Jade Dynasty, Reverend Insanity, Shrouding the
Heavens, Tales of Demons and Gods, Soul Land 1, Soul Land 3 (Legend of the Dragon King),
The Sacred Ruins and Perfect World.

**What it found in a 50-chapter AI-assisted draft:** enough plot threads, new characters,
callbacks and schemes.
- **Below all ten** on three things:
  - characters puzzling things out in narration (0.05 per 1,000 words; the references range 0.33-2.55)
  - reveals
  - foreshadowing
- **At the very bottom of the range** on two more: mystery and narrator reflection. Only
  Soul Land 3, the lightest of the ten, is lower.

The plot moved; the narration rarely stopped to wonder, hint, reveal or reflect.

**Two rebirth models:** Reverend Insanity and Tales of Demons and Gods both have a hero reborn
with knowledge of the future. Their plots are driven by that hindsight: the hero plans for what
he knows is coming, and the reader enjoys watching the plan meet a changing world.

## Analyser

```
python -I "<skill dir>/scripts/plot_depth.py" arc <chapter files in order>
python -I "<skill dir>/scripts/plot_depth.py" --compare      # the six openings side by side
```
Works on an arc (10+ consecutive chapters), not a single chapter. LOW = below every reference
opening; aim for at most one LOW. The counts are heuristics (keyword and name based): use them
to find thin stretches, then judge by reading.

## The devices (what each reference teaches)

1. **The inner question (Tales of Herding Gods).** The hero keeps asking, in narration, about
   things he can't explain: who carved the statues, why his spirit embryo keeps awakening, why
   a lesson was needed. Each question is a hook. Target: a few per chapter, and answer some of
   them many chapters later.
2. **Everyone has a past (Tales of Herding Gods).** The ordinary people around the hero (a
   cook, a blind man, a granny) were once legends, and each reveal recolours earlier scenes.
   Give every recurring support character one hidden fact, and plan when it surfaces.
3. **The gift with a hook (Jade Dynasty).** An object or teaching given in kindness turns out
   to carry a curse or a crime: the monk who teaches the boy is the man behind the massacre.
   The narration can warn in advance ("he could never have imagined...").
4. **The reasoning protagonist (Reverend Insanity, Renegade Immortal).** The hero thinks in
   plans: he spots the loophole in a legend, weighs who benefits, and sets traps. Show the
   calculation on the page, then show it working (or nearly failing).
5. **The older game (Renegade Immortal, Shrouding the Heavens, Reverend Insanity).** Someone
   set this board up long before the hero: a sealed expert in an object, an ancient coffin
   pulled through space, a clan secret buried in history. Reveal the board one square at a
   time; the hero should realise late that he is a piece, then refuse to stay one.
6. **Foreshadowing lines.** Short forward-looking sentences: "Years later, he would remember
   this night", "No one present knew that..." The references use about 0.1-0.3 per 1,000
   words. Use them sparingly but regularly.
7. **Reveals that reframe.** "So it was...", "Only then did he understand...". A reveal should
   change the meaning of something the reader already saw, not add a new fact from nowhere.
8. **Narrator reflection.** One-sentence statements about how the world works ("Humans are the
   greatest of creatures; Gu are the essence of heaven and earth", "Cultivation was not only
   hard, it consumed time"). They state the book's ideas and give the plot weight.
9. **An idea each arc argues with.** Each arc tests a question (what is owed, what strength is
   for, whether the ends justify the means). Characters take sides; the climax answers it, or
   refuses to.

## Mystery ledger (keep it next to the continuity notes)

For every open question, track: **question** | **first raised (ch)** | **clues planted (ch)** |
**false lead** | **payoff (planned ch)**. Rules: at least 3 open questions at any time; at
least one clue or reveal per chapter; every payoff has 2+ clues planted at least 5 chapters
earlier; never introduce and solve a mystery in the same chapter.

## Process for an arc

1. List the arc's events (what happens).
2. Add the layers: the question the arc argues, 2-3 mysteries (new or continuing), one hidden
   past to reveal, one older game to hint at.
3. Fill the mystery ledger and assign clues to chapters.
4. Draft with humanize-prose, xianxia-description and dialogue-craft; give each chapter at
   least one inner question, one clue or reveal, and one beat of reflection.
5. Run the analyser on the arc; fix LOW metrics by revising, not by sprinkling keywords.
6. Story decisions (new secrets, twists, who did what) are the authors' calls. Propose them as
   options and get approval before writing them in.
