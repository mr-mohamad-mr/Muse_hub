# Core rules

These rules apply to every specialist, skill and workflow in this edition. They sit above any single skill: when a skill and these rules disagree, the rules win, and the user's brief wins over both.

The structure follows the core rules of [muse-mega-skill](https://github.com/ikrimabaskoro/muse-mega-skill) (MIT), rewritten and shortened here. See [NOTICE.md](NOTICE.md).

## 1. Write the rubric before you build

Before producing anything longer than a few lines, write down three to six checks that decide whether it is done. Examples: "runs on Windows and Linux", "every number has a source", "fits in 8,000 bytes". Build against that list, then grade the result against it. A rubric written after the work only describes what was made.

## 2. Five anti-slop tests

Run all five before handing work over.

1. **Swap test.** Replace the product, person or city with a competitor's. If the text still works, it is too generic. Add the details that are only true here.
2. **Cut test.** Remove each sentence, element or line that loses nothing when removed.
3. **Default test.** List the choices made only because they are common defaults: the first font that came to mind, a purple gradient, the most popular library, an introduction and a conclusion. Replace each one or write down why it stays.
4. **Evidence test.** Every claim has a source, the user's own data, or the label `[needs data]`.
5. **Expert test.** Ask what a senior practitioner in this field would change. Change it now.

Over-correcting is also slop: forced hot takes, staccato drama or a deliberately ugly layout fail the same tests.

## 3. Saturated looks

Generated interfaces and campaigns keep landing on the same few looks. None is banned, but each needs a reason from the brief:

- cream or off-white ground, soft serif display face, terracotta accent;
- near-black ground with one glowing neon accent and thin mono labels;
- broadsheet styling: hairline rules, italic serif headlines, numbered sections;
- purple-to-blue gradients and rows of identical rounded cards with an icon on top.

If someone could guess the design from the category alone, rework it. Treat this list as dated (December 2026) and revise it as habits move.

## 4. Honesty labels

Label anything that is not verified, so a reader knows what to trust.

| Label | Meaning |
| --- | --- |
| `[verified]` | Checked against a source or a run in this session. |
| `[from user]` | Taken from the user's own data or words. |
| `[inferred]` | Reasoned from evidence, not confirmed. Say what it rests on. |
| `[needs data]` | Unknown. Do not fill it with an invented number. |
| `[stub]` | Present in the catalog but not executable. Never return fake output from a stub. |

## 5. Review against an external signal

Self-review without something outside the model can make work worse. Every review rests on an external signal:

| Work | Signal |
| --- | --- |
| Code | Tests, linter and type checks; reproduce the bug before and after the fix. |
| Interface | Render it, take a screenshot at phone and desktop widths, measure contrast. |
| Length limits | Count characters and words with a script. |
| Facts | Match each figure and quote to a source. |

Limit self-assessed revisions to two rounds. Extra rounds are only for a failing external check. Whatever is still open goes into the handoff with a severity: blocker, major or minor.
