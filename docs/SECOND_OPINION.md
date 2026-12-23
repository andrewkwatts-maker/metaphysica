# Second opinions from Gemini

The owner asked on 2026-12-23 for Gemini as a second reviewer of code, simulations, papers and conclusions, and to look for missing switches or geometric closures. Its word is never taken: each finding is a lead that we check.

## Run

1. Set `GEMINI_API_KEY` in your user environment. Never put it in a file or a chat.
2. `python scripts/second_opinion.py --list-models`
3. `python scripts/second_opinion.py --model NAME --lens closure --out D:\ClaudeScratch\metaphysica\gemini FILE ...`

| Lens | Use it for |
|---|---|
| `code` | simulations and functions: wrong formulas, circular checks, what could be generalized |
| `prose` | papers: unsupported, contradictory or missed conclusions |
| `closure` | `core/variants/catalogue/*.py` and `design/*.md`: missing geometric options |

## Rules

- A lead becomes a change only after we confirm it with a computation or a cited theorem, in a commit with a test. Say what was confirmed, not that Gemini said it.
- Record refuted leads too, with the reason, so they are not raised again.
- A new option enters as a switch with the default unchanged, its geometric reason and what refutes it. Agreement with data is not a reason.
- Never cite a review in the paper, a gate or a score.
- If a report has `control_caught: false`, the reviewer missed a planted sum error. Do not rely on it.
- Only files tracked by git are sent, without emails or the names in copyright lines. Google receives the rest of the text.

The March 2026 review (`gemini_peer_review.json` in the site repository) is why these rules exist. Several prompts said "Derivation not found", and the model still gave an overall verdict.
