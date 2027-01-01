# Xianxia Writing Skills

Eight [Claude Code](https://docs.claude.com/en/docs/claude-code) skills for writing cultivation
fiction (xianxia, xuanhuan, wuxia-adjacent web serials) that reads like the translated web
novels readers love, and not like AI.

Five of the skills include **checker scripts**, measured against chapters of real novels
rather than vague style advice. Each reports how a chapter or arc compares with the range of
the reference novels.

| Skill | What it does | Checker |
|---|---|---|
| [humanize-prose](skills/humanize-prose) | Removes AI tells (stacked fragments, "Not X. Y.", em-dash habits, stock similes) and restores the steady sentence rhythm of translated web novels. | `check_prose.py`: passes 96% of real novel chapters |
| [xianxia-description](skills/xianxia-description) | How the genre describes scenes: power shown by results, onlookers reacting, scale, cause and effect, mostly visual senses. | `describe_check.py`: 87% of real chapters in range |
| [dialogue-craft](skills/dialogue-craft) | Novel-style dialogue (fuller, reasoned speeches) plus film technique for tense scenes (subtext, objectives). | `check_dialogue.py`: 0.2% false-fail rate on held-out chapters |
| [plot-depth](skills/plot-depth) | Layered plots: inner questions, hidden pasts, gifts with hooks, older games, foreshadowing, reveals, a mystery ledger. | `plot_depth.py` (scores a whole arc) |
| [story-architecture](skills/story-architecture) | Arc and volume structure from 566 screenplays and six TV series: masterminds talked about before they appear, plants and payoffs, recurring rivals, hooks, council debates. | `architecture.py` (scores a whole arc) |
| [battle-and-strategy](skills/battle-and-strategy) | Fights that turn on ground, information, supply and nerve, drawn from Sun Tzu, Napoleon's maxims and historical battles. | planning guide |
| [minds-and-motives](skills/minds-and-motives) | Schemers whose plans work on the page (persuasion levers, statecraft, spies) and believable inner obstacles for characters. | planning guide |
| [ancient-world-texture](skills/ancient-world-texture) | Institutions, law codes, ritual and daily life to ground kingdoms and sects. | planning guide |

The skills are designed to work together. A typical chapter goes through humanize-prose,
xianxia-description and dialogue-craft. Arcs and volumes are planned with plot-depth,
story-architecture and the three planning guides.

## Install

Copy the folders in `skills/` into your Claude Code skills directory:

```
# macOS / Linux
cp -r skills/* ~/.claude/skills/

# Windows (PowerShell)
Copy-Item skills\* "$env:USERPROFILE\.claude\skills\" -Recurse
```

Claude Code picks them up automatically and uses them when a task matches their descriptions.
You can also run the checkers by hand. They need Python 3.9+ and have no other dependencies:

```
python skills/humanize-prose/scripts/check_prose.py chapter.txt
python skills/xianxia-description/scripts/describe_check.py chapter.txt
python skills/dialogue-craft/scripts/check_dialogue.py chapter.txt
python skills/plot-depth/scripts/plot_depth.py arc ch01.txt ch02.txt ...
python skills/story-architecture/scripts/architecture.py arc ch01.txt ch02.txt ...
```

Chapters can be `.txt`, `.md` or `.docx`.

### Audit an entire manuscript

The repository also includes a single local runner that uses all five existing checkers:

```sh
python check_manuscript.py ch01.txt ch02.docx ch03.md
python check_manuscript.py chapters/ --arc
python check_manuscript.py chapters/ --arc --json > manuscript-report.json
```

Explicit file arguments retain their order. A directory expands its immediate `.txt`,
`.md`, and `.docx` files in natural filename order (chapter 2 before chapter 10);
use explicit file arguments if your chapter order is different. The runner validates
and normalizes the input, preserves DOCX paragraph and line breaks, and reports each
checker separately. It neither alters your drafts nor recalibrates the source ranges.

Exit status: `0` no scored checker flagged a deviation, `1` at least one scored
checker flagged a deviation, `2` invalid input or checker execution failure. Scenes
under 500 words and arc runs shorter than the 60-chapter calibration set are reported
as advisory (not counted toward status 1); arc checks require at least four chapters.
The 500-word cutoff is a practical guard, not a statistically calibrated threshold.
A successful exit on only advisory material is not a quality pass. Reports may quote
parts of the manuscript, so keep them private unless you intend to share them.

Run the regression suite (Python 3.9+, standard library only):

```sh
python -m unittest discover -s tests -v
```

## How the numbers were made

The checkers compare your text with **ranges measured from real chapters**. The ranges are in
each skill's `references/*.json`. The reference set:

- *Renegade Immortal*, *Tales of Herding Gods*, *Perfect World*, *The Sacred Ruins*,
  *Jade Dynasty*, *Reverend Insanity*, *Shrouding the Heavens*, *Tales of Demons and Gods*,
  *Soul Land 1* and *Soul Land 3*.
- 75 random chapters each for style; the first 60 chapters each for arcs.
- Held-out chapters for validation.
- The story-architecture patterns also come from 566 top-rated screenplays and about 1,000 TV
  episodes. The planning guides draw on public-domain works such as Sun Tzu (Giles), Napoleon's
  *Maxims of War*, Hammurabi's code and Maine's *Ancient Law*, plus paraphrased ideas from
  other books.

**No novel text is included**, only the measured numbers. To recalibrate against your own
reference novels, put them in a folder as `<Name>_Reader.html` files. Each file holds a
`<script id="chapters" type="application/json">` block mapping chapter keys to
`{"b": [paragraphs]}`. Then point `XIANXIA_READERS` at that folder and run the script with
`--calibrate`. Edit the `BOOKS` list in each script to match your files.

## Limits

Passing a checker means a text matches measured habits of the reference novels. It does not
guarantee anything about AI detectors, and it is not a substitute for reading the chapter
as a reader. Story decisions stay with the author; the skills are written to propose, not to
decide.

## License

MIT. See [LICENSE](LICENSE).
