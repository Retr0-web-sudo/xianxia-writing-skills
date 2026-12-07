---
name: dialogue-craft
description: Write and revise character dialogue so it talks the way the reference cultivation novels do (fuller, reasoned speeches) while borrowing film technique for tension scenes (subtext, short exchanges, scene objectives). Includes a checker calibrated on 300 novel chapters. Use when drafting or revising scenes with conversation, negotiations, confrontations or banter, or when dialogue feels choppy, clipped or ping-pong. Works with humanize-prose and xianxia-description.
---

# Dialogue craft

Built from three measured sources (see `references/novels_vs_films.json`): chapters of the
reference novels, 270 top-rated screenplays from the Movie Script Database, and two film
transcripts (King of Boys, How to Train Your Dragon 2), compared against a 50-chapter
AI-assisted draft.

## What the measurements say

| | Novels (p50) | Screenplays (p50) | 50-chapter AI-assisted draft (p50) |
|---|---|---|---|
| Median words per quoted piece | 13 | 6 | 6 |
| Pieces of 1-3 words | 14% | 25% | 32% |
| Quoted pieces per 1,000 words | 10 | - | 17 |
| Speeches that are questions | 15% | 15% | 10% |
| Speeches over 60 words | 0% (p90 12%) | 0% (p95 1%) | 0% |
| Tags other than said/asked | 29% | - | 0% |

The novels talk **longer and less often** than films. A novel character answers with a reason,
a condition or a bit of history; a film character answers with five words and a look.
AI-assisted drafts tend to sit on the film side: 23 of the draft's 50 chapters were above the
novels' 95th percentile for choppiness. Fixing that is the main job of this skill.

## Checker

```
python -I "<skill dir>/scripts/check_dialogue.py" <chapter.txt|.md|.docx>
```
FAIL = outside the novels' p5-p95; WARN = outside p10-p90; 2 FAILs allowed.

**Calibration:** 750 chapters (75 each) from ten novels: Renegade Immortal, Tales of Herding
Gods, The Sacred Ruins, Perfect World, Jade Dynasty, Reverend Insanity, Shrouding the Heavens,
Tales of Demons and Gods, Soul Land 1 and Soul Land 3. Held-out false-fail rate: 1 in 500 (0.2%). Chapters with fewer than 6 quoted pieces only report the
dialogue share. Run it alongside `check_prose.py` (humanize-prose) and `describe_check.py`
(xianxia-description). Rebuild with `--calibrate`, re-test with `--validate`.

## Novel-mode dialogue (default for this genre)

1. **Answer with the reason attached.** "No." becomes "No. The Discipline Hall checks the
   ledgers every tenth day, and a missing pill would be found by the twentieth." The novels let
   speakers explain, bargain and lecture; elders give the full rule, not a hint.
2. **Fold rapid exchanges into narration.** Five lines of Q&A ("Where?" "North." "When?"
   "Dawn.") become one narrated sentence plus the one line that matters.
3. **Let one person hold the floor.** A paragraph-long speech is normal when someone is
   explaining a technique, a law or a debt (novels' p90 is 12% of speeches over 60 words).
   Break it with one action beat, not with interruptions every line.
4. **Tags.** Mostly "said/asked", but the novels do use "laughed", "sneered", "shouted" about
   a third of the time. Put the speaker before the quote when it reads naturally
   ("The elder said calmly, ..."). Avoid "said quietly"-type adverb tags (novels: ~0 per 1,000).
5. **Onlookers react to speech too.** After a shocking line, a sentence on how the crowd or
   listener took it ("Everyone in the hall fell silent") is genre-typical.

## Film-mode dialogue (use on purpose, in short bursts)

Use for confrontations, interrogations, ambushes and grief, where tension should spike:
- **Scene objective:** each speaker wants something specific in this scene; every line pushes
  or blocks it. If a line does neither, cut it.
- **Subtext:** people dodge, change the subject, answer a different question, or say the
  opposite of what they mean. Let the narration show the gap once, not every time.
- **Enter late, leave early:** screenplays average about 190 words and 6-7 speeches per scene.
  Start a tense exchange after the greetings and end it on the line that turns things.
- Keep film-mode runs short: no more than 3 bare one-line paragraphs in a row
  (`bare_dialogue_run`) and no more than 2 short question-answer swaps (`qa_pingpong`).

## Voice by speaker

- **Elders and Mind cultivators:** long, conditional sentences; numbers, precedents, prices;
  rarely ask a question they don't know the answer to (see minds-and-motives).
- **Servants and the poor:** short, practical, money and food; jokes at their own expense.
- **Arrogant young masters:** declarations and threats, but with a reason ("my father is...").
  Even insults should carry a calculation; arrogant characters are not stupid.
- **West African voices.** From King of Boys: blessings as
  punctuation ("by God's grace"), proverbs used as arguments, rhetorical checks ("Do you
  understand me?"), repetition for weight ("There are no buts. No buts in your life."), and
  market-style persuasion where a gift or a discount creates a debt. Write the patterns, never
  copy lines. Keep Pidgin or Twi phrases short, and make their meaning clear from context.

## Process

1. Mark each scene novel-mode or film-mode before drafting.
2. Draft, then run the checker. Fix FAILs first: usually merge choppy exchanges and give
   key speakers fuller answers.
3. Read every exchange aloud once: who wants what, and did anyone change their mind?
4. Report the checker table and anything changed for voice or continuity.
