# lnp-portal

The system-of-intelligence portal for lipid nanoparticles (LNP): science, market and business
in one searchable page. It is for Aganitha's business development, science, marketing and
leadership teams.

**Tier: T1 ([internal](../../docs/confidentiality.md)).** No deal data, and no client or prospect names.

## Start here

- [Vision](docs/vision.md): purpose, audiences and scope (agreed 2026-12-24)
- [Design](docs/design.md): structure, sources and delivery (approved 2026-12-24)
- [Changelog](CHANGELOG.md): what changed, why, and what was rejected
- [Status](docs/status.md): what the waves hold, what comes next, and what is waiting on the science lead

## Use

Needs [uv](https://docs.astral.sh/uv/) and Python 3.11 or later.

```bash
make install   # once: uv sync
make check     # every entry cites a source, every id resolves, no client names
make build     # writes dist/lnp-portal.html, one self-contained file
make serve     # build, then open http://localhost:8765/lnp-portal.html
make test
```

`dist/` is not committed. The hosted copy is that same file served behind sign-in; copying it
there is a step a person runs, after the science lead has looked at it.

## Edit

- One file per line item in `content/science/<area>/`. Copy any entry as the template. The
  front matter sets the id, area and status (`deployed`, `extension`, `new` or `no-precedent`).
- Add every source an entry cites to `content/sources.csv`. Ids: `S` our own documents, `G` an
  issue in `aganitha/LNP`, `P` a public paper. A paper is `reported` until someone has read it
  at the source.
- Add a line item's `confirmed:` field (who, when) once the science lead has confirmed its status.
- `content/denylist.txt` (not committed) lists client names the check refuses. Copy
  `content/denylist.example.txt` and fill it from the confidential roster.

The portal is independent of `propositions/` and of the other `bd-soi` projects: it shares no
content or code with them.
