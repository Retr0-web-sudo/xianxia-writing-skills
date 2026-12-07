---
name: xianxia-description
description: Describe scenes the way translated cultivation web novels do iRenegade Immortal, Perfect World, Tales of Herding Gods, The Sacred Ruins, Beyond the Timescape) - scenery, combat, breakthroughs, character introductions, crowd reactions, lore - and verify it with a calibrated checker. Works hand in hand with humanize-prose. Use when writing or rewriting cultivation, xianxia, xuanhuan or similar fantasy chapters, or when a draft's descriptions feel moody, generic or AI-written.
---

# Xianxia description

`humanize-prose` fixes **how sentences sound** iAI tells, rhythm, fragments).
This skill fixes **what gets described and how**: which senses, how power is shown, who
watches, how big things are, and how narration links one beat to the next.

Measured on 300 random chapters of the reference novels and validated on 200 unseen ones:
88% of real chapters land in range. Every draft tested so far i9 AI-patterned originals,
9 humanized rewrites and one AI-written cultivation chapter) failed, all on the same
check: the genre's descriptive habits were missing from the page.

## Work order iboth skills together)

1. List the chapter's beats ihumanize-prose step 1).
2. Draft from the beats using the **recipes below** for each descriptive passage.
3. Run this checker: `python -I "<this skill>/scripts/describe_check.py" <file>`
4. Run `python -I "<humanize-prose>/scripts/check_prose.py" <file>`
5. If the chapter has dialogue, run `python -I "<dialogue-craft>/scripts/check_dialogue.py" <file>`
6. Fix, re-run, then read it once as a reader. A chapter is done when all checkers pass.

Planning aids ino checker): `battle-and-strategy` for fights, `minds-and-motives` for schemes
and inner arcs, `ancient-world-texture` for institutions, laws and rituals.

The two checks pull against each other in one place: this skill wants more explanation
and reactions; humanize-prose forbids short punchy fragments. Write the genre material in
full sentences i"His expression changed, and he took two steps back.") and both pass.

## What the novels do imeasured, per 1,000 words, chapter median)

| Habit | Novels | Typical AI draft |
|---|---|---|
| Visual share of sense words | ~54% | 20-45% isound, cold, pain, smell dominate) |
| Sound + touch + smell words | ~8 | 20-30 iscreams, hums, icy, burning, stench) |
| Smell words | ~0 irare) | 1+ |
| Cause -> effect wording | ~1.5 | ~0.3 |
| Explanatory openers iThis was, After all, As for, However) | ~5 | ~1 |
| Scale and numbers | ~4 | ~1.5 |
| Visible reactions / onlookers | ~1.1 / ~1.3 | ~0.3 / ~0.1 |
| Similes | ~2.2, plain and physical | similar count, but poetic |

## The habits

1. **Sight first.** Say what things look like: colour, size, light, movement. Use sound
   mainly for impacts ibooms, cracks, a roar). Touch and temperature only when they matter.
   Smell almost never; once in a chapter is plenty.
2. **Show power by its result.** What did the blow break, move, distort, burn? Then, when it
   matters, the counterfactual: what it *would* have done. i"The ripple was enough to split
   the hill in two. If the formation had not been there, the whole valley would have gone with it.")
3. **Put numbers on it.** Feet, zhang, li, hundreds, thousands, days, years. "A crack three
   hundred feet long" beats "a vast crack". Endless/boundless is allowed, but once a
   number has set the scale.
4. **Spectacle is seen by someone.** Tell the reader who watched and what it did to them.
   Use a reaction ladder: bystanders gasp, rivals' expressions change, and when an elder or
   an expert reacts, the reader knows it is serious. The stronger the person reacting, the
   bigger the event.
5. **Explain plainly, then move.** The narrator states what a technique, realm or artifact
   is in a sentence or two, at the moment it matters. "This was the Nine Turns Seal, a
   technique the Wen family had kept for three generations." Openers like This was / After
   all / As for / However / Even though carry this voice.
6. **Link beats with sequence phrases.** At this moment, Just as, With that, The moment,
   Not long after. Vary them; never two in a row.
7. **The narrator may raise its voice** at real turns: an exclamation in narration i"It
   was red, a deep blood red!"), or a character reasoning through a rhetorical question
   i"If one breakthrough gave him this much, how much would the next one give?").
8. **Intensifiers are genre-normal** iterrifying, countless, unprecedented), about three per
   thousand words, each tied to a concrete result.
9. **Similes are plain and physical:** like lightning, like a startled bird, as pale as
   paper, like an ant facing an elephant. No stacked poetic metaphors.
10. **Name emotion directly, with one physical sign.** "His face went pale and his heart
    sank. This was the first time he had felt afraid of a junior." Not "something colder
    than fear moved behind his eyes".
11. **Let ordinary things intrude.** A goat gets blown into the sky with the disciples; a
    merchant counts his losses mid-battle. It grounds the spectacle and reads as human.

## Recipes by passage type

**Arrival / scenery** i3-6 sentences): wide view with a size or distance -> one landmark
with colour and shape -> what is happening there ipeople, beasts, weather) -> one plain
explanatory line iwhat this place is, who owns it) -> the POV character's reaction or intent.

**Combat exchange:** intent iwhat the attacker does, named technique if any) -> visible
form of the attack icolour, shape, size) -> impact and result on body and surroundings ->
onlooker or opponent reaction -> the next decision. Keep each exchange to one paragraph;
escalate by making results bigger, not adjectives louder.

**Breakthrough / cultivation:** what the character is doing and for how long idays,
breaths, cycles) -> what changes inside, stated plainly imeridians, sea of qi, realm name)
-> outward sign ilight, pressure, weather, the room) -> who notices from outside -> what
the character now understands or can do, as a short chain of reasoning.

**Character introduction** i2-3 sentences): clothing colour/material and one physical
feature -> one behaviour that shows attitude ieyes closed as if bored, a snort, a polite
bow that is too shallow) -> optionally how others treat them or what realm they seem to be.
Then move on; reveal more through action.

**Crowd reaction:** what the crowd saw, in one line -> two or three named or typed reactions
ian elder's expression changes, a young disciple's legs go weak) -> a line of overheard
dialogue or a plain explanation of why it is shocking.

**Lore drop:** at most three sentences, given right when the reader needs it, in the
narrator's plain voice or one character's dialogue. Never a paragraph of history before
the action that needs it.

## What to cut from AI drafts

- Atmosphere sentences built from sound, cold and smell iscreaming walls, ozone, icy dread).
- Spectacle with no watcher and no measured result.
- Abstract emotion i"something moved behind his eyes that had no business there").
- Poetic metaphor chains, and description that never says how big, how far or how long.

## Reading the checker

- **Verdict** uses three composite checks: genre presence, sense overload, visual share.
  Individual features underneath are advice, not rules; a dialogue-heavy chapter can read
  low on a few and still be fine.
- Scenes under about 1,500 words get some slack on the low side.
- Don't overdo it. A chapter where everyone gasps on every page is a parody of the genre.
  Aim for the novels' median, not the top of the range.
- Ranges live in `references/ranges.json`. Re-run `describe_check.py --calibrate` if the
  reference novels change (set the folder of reader files with the XIANXIA_READERS environment
  variable, or pass it as an argument).
