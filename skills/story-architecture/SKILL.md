---
name: story-architecture
description: Design arcs, volumes and long series the way top films and serialized TV build them - masterminds who are talked about before they appear, plants that pay off, cons and reveals in stages, recurring rivals across a whole run, chapter-end hooks, council and debate scenes - measured from 566 top-rated screenplays and six TV series (Deep Space Nine, The Next Generation, Voyager, Doctor Who, The Office, Friends), with an arc analyser calibrated on ten reference cultivation novels. Use when planning volumes, villains and masterminds, twists and reveals, recurring characters, or when an arc feels flat. Works with plot-depth (layers) and minds-and-motives (schemes).
---

# Story architecture

plot-depth adds **layers** inside chapters (questions, clues, reveals). This skill shapes the
**structure** across chapters: who is set up when, what is planted and paid off, how a
mastermind is staged, and how chapters end.

## Analyser

```
python -I "<skill dir>/scripts/architecture.py" arc <chapter files in order>
```
It is calibrated on the first 60 chapters of ten reference novels
(`references/architecture_ranges.json`). Use it on 20 or more chapters.

## What the measurements say

From 566 films (`references/films_and_series.md` has the full numbers):
- **Masterminds are talked about before they appear.**
  - 86% of top films have at least one character whom others discuss well before that
    character speaks. The median gap is 25% of the running time; the longest 10% wait 65%.
  - In *Memento*, Jimmy is mentioned at 28% and speaks at 72%.
  - In *The Prestige*, Tesla is mentioned at 10% and appears at 35%.
  - In *The Usual Suspects*, Söze is never really seen.
- **Plants pay off.** Distinctive things are introduced early, disappear, and return at the end:
  - *Fight Club*'s bombs, buildings, masks and plane
  - *Memento*'s forearm
  - *The Prestige*'s canary
- **Films cut away from the lead often** (43% of scenes); **the reference novels hardly do**
  (median 4% of chapters, at most 22%). In this genre, keep the camera on the hero, and give
  side arcs whole chapters (for example, chapters from a rival's or a sibling's point of view).
- **Films almost never end on an open question** (1 of 566); **TV episodes often do**
  (DS9 40%, Doctor Who 67%). A serial chapter is closer to a TV episode, and the reference
  novels end about half their chapters on a hook (median 47.5%).
- **Series keep their rivals alive.** Deep Space Nine's Dukat speaks in 34 of 173 episodes,
  from episode 1 to episode 170, about one in five. The Master in Doctor Who is mentioned in
  episode 4, first appears in episode 12, and recurs across 30 episodes. The reference novels
  keep 7-46 recurring rivals over their first 60 chapters.

## Patterns from specific films (mechanics, paraphrased)

| Pattern | Film | How it works | Use |
|---|---|---|---|
| **The three-step trick** | The Prestige | Pledge (show something ordinary), turn (make it extraordinary), prestige (bring it back). Two brothers live as one man, and that is the secret. | Stage every big reveal in three beats. A model for twins and deception. |
| **The invisible mastermind** | The Usual Suspects | He acts only through intermediaries and debts; his victims "owe him" without knowing it; "one cannot be betrayed if one has no people". | Any mastermind who rules through ledgers, debts and proxies. |
| **The self-set puzzle** | Memento | The hero has deliberately deceived his future self, and the late reveal reframes everything. | The second realm of deception: when self-deception rewrites memory. |
| **The split self** | Fight Club | The ally is the hero's other half; plants were everywhere. | Twins, fusion, the danger of the second realm. |
| **The descent** | The Godfather I and II | A reluctant son becomes the thing he despised, one loyal step at a time; the father's history is told alongside. | A villain's path that the reader understands step by step; a parent's past told alongside. |
| **The past repeats** | Chinatown | The hero tries to stop the same tragedy twice and fails twice; corruption runs from the top. | A usurper's old bargain coming back to the hero's home. |
| **The long con** | The Sting | The audience is conned along with the mark. | A deception arc that fools the reader fairly. |
| **Moles on both sides** | The Departed | Each side has a mole hunting the other's mole. | Two secret factions spying on each other. |
| **The hidden floor** | Parasite | A house has a basement nobody knew about, and the second half lives there. | Forbidden zones; a sect's sealed top floor. |
| **Quid pro quo** | The Silence of the Lambs | The monster helps, for a price paid in secrets. | A sealed ancient being who trades information for truth. |

## From the rest of the library

- **The scapegoat** (*Prolegomena to the Study of Greek Religion*): in a crisis, the city picks
  its most unsightly person and expels them. Expulsion is the point; death is incidental, and the
  scapegoat must never return. Evil is treated as physical and contagious. Use for expulsions,
  blamed kings, and characters who are "a heavenly disaster".
- **The festival of the dead** (the Anthesteria, same book): once a year the dead return and
  must be appeased. Use for anniversaries that open forbidden zones.
- **First-fruits** (same book): the first of the harvest goes to the gods. Use for the Harvest
  and the Honour.
- **Council debates** (*Great Debates in American History*): each issue is argued in turn by
  named speakers for and against, ending in a vote. Several issues fit the story:
  - Whether a union can be dissolved: the Lower Realm against the Heaven Realm.
  - Reconstruction after a war.
  - Whether officials are appointed by patrons or chosen by exams: allocation against merit.
- **War, persuasion, law and history:** see battle-and-strategy, minds-and-motives and
  ancient-world-texture.

## Process for a volume

1. **List the masterminds and rivals.** For each, decide where they are first *mentioned*
   and where they first *appear*. Leave a gap (films: a quarter of the arc).
2. **Plant 8-15 things in the first quarter** (objects, phrases, habits). Let them vanish in
   the middle and return at the end.
3. **Stage each big reveal in three beats:** pledge, turn, prestige.
4. **Give one rival a long run:** on the page about one chapter in five, across the volume.
5. **End about half the chapters on a hook:** a question, a threat, a forward line. Mix them
   with quiet endings.
6. **Put at least one council or debate scene per volume** where policy is argued, and let
   the vote matter.
7. **Run the analyser** together with plot-depth's analyser. Story decisions stay with the
   authors.
