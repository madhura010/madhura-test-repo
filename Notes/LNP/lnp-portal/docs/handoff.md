# Handoff

Updated: 2026-12-27

## Objective
An independent LNP system-of-intelligence portal for BD, science and leadership, covering science, market, business and patents. Success is in [vision](vision.md). It must not read or reuse `propositions/lnp/`.

## Current state
- Built and passing (`make lint`, `make test` 28 passed, `make check` 37 entries and 137 sources, `make build` writes `dist/lnp-portal.html`).
- **Uncommitted.** The whole `bd-soi/lnp-portal/` folder is untracked, and `../README.md` has one edited row. Nothing is committed, hosted or published.
- Five top tabs (Science, Market, Business, Patents & FTO, Sources); the left rail shows the open tab's pages and sub-headings.
- Science: 37 line items with a status label. 10 labels are confirmed by the science lead; 27 are still proposals (areas 2 to 8).
- Market: written page plus a market map (79 companies, 67 relationships, each with a public link; LNP delivery only).
- Patents: six records read at source, plus a landscape of 77 families in four categories. 16 families come from the science lead's table (source S8); 61 are listings only, with unread cells marked "not read".
- Docs: [design](design.md) and the one-line vision edit were updated 2026-12-27 and not yet reviewed by Madhura. [status](status.md) and `CHANGELOG.md` are current.

## Decisions and constraints
- Client, prospect and partner names stay out of every page except the market map and the patent landscape (owner decisions 2026-12-27). The local, git-ignored `content/denylist.txt` must never be committed.
- Scientific depth is written for LNP experts; skip basics.
- Publish or host nothing without Madhura's explicit yes. Commit only when asked; commit messages end with the Co-Authored-By line from the session.
- Madhura reviews Market, Patents and Business. A patent attorney should look at Patents before anyone relies on it.

## Evidence
- Gates above were run on 2026-12-27. Layout checked in the browser at desktop and phone width.
- Code review of the market-map, tab-layout and patent code was run 2027-01-01 and its findings fixed; 31 tests pass. Preflight was run after the fixes (see the conversation); the fixes are not yet pushed.

## Next action
Madhura reviews the built file `dist/lnp-portal.html` and the design and vision edits. Then commit and push the review fixes (`bd-soi/lnp-portal/`), only on her yes.

## Blockers and risks
- Google Patents blocked automated access on 2026-12-27 (bot detection). Do not work around it. Retry later and slowly, or use a patent database or an attorney's export, to read the 61 listed families and add the large holders' LNP filings (the first search found only three).
- 12 papers remain unread; retry only when asked.
- Hosting for the signed-in copy is undecided.
- Map gaps: Thermo Fisher, Nutcracker, Daiichi, Japanese and Indian LNP players, helper-lipid specialists, several n/d dates, and the Orna, Orbital and Lonza–Merck KGaA closings.
