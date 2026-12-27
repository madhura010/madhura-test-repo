# lnp-portal

Internal LNP system-of-intelligence portal. Read [README](README.md), then [vision](docs/vision.md)
and [design](docs/design.md).

## Rules

- **Independent.** Do not read or edit `propositions/`, and do not import content or code from
  other `bd-soi` projects. This was an explicit instruction from the owner.
- **No client, prospect or partner names** in any entry, source title or page. A need heard in a
  meeting is recorded as an unnamed need. `make check` enforces a local denylist. Two exceptions, decided by the owner on 2026-12-27: the market map (`content/market-map/`) and the patent landscape (`content/patents/`) name public LNP players and patent holders, including ones on the denylist, from public sources only. It never says who our clients are.
- **Every fact cites a source** from `content/sources.csv`. A public paper is `reported` until read
  at the source. Our judgments are marked as judgments.
- **Every status is a proposal** until the science lead confirms it and `confirmed:` is filled in.
  Do not call anything "better" or "unique", and do not call a gap a gap, without evidence.
- Market and competitor facts come from public sources only. Do not cite internal sources on a
  market page; the check fails if you do.
- Content is written by hand from the sources, not synced. Record the date read.

## Commands

`make help` lists them. Run `make check`, `make lint` and `make test` before a commit.

## Layout

`content/` entries and register · `src/lnp_portal/` model, check, render, cli · `tests/`.
