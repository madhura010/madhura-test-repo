# Design — LNP SOI portal

**Tier: T1 ([internal](../../../docs/confidentiality.md)).** Status: approved 2026-12-24 by Madhura; waves 1 to 3 built as a first pass; updated 2026-12-27 for the tabbed layout, the market map and the patent landscape (see [status](status.md)).
Judged against the [vision](vision.md).

## Purpose

How the portal is organised, where its content comes from and how the four teams open it.

## Shape

Markdown entries are the content. One builder checks them and renders them as a portal. It follows
the sibling portals' format with its own code: five tabs across the top (Science, Market, Business,
Patents & FTO, Sources), a left rail that shows the open tab's pages and its sub-headings, and search.

- **Science** — one section per capability area, one page per line item.
  - exposes: a page per item with the state of the field, methods, data, open questions and where
    we stand.
  - hands off: each item's id and status, which market and business entries link to.
- **Market** — segments, suppliers, trends and the sources' disagreements, plus a market map: an
  interactive network of LNP companies (nodes) and the acquisitions, licences, collaborations,
  supply links and disputes between them (edges), each with a public link. LNP delivery only.
  - hands off: company and relationship rows, linked to public announcements and filings.
- **Business** — where our capabilities meet market needs, what we lack, and whether each lack is
  one to build, partner for or leave.
  - hands off: nothing further; it is read by people.
- **Patents & FTO** — records read at the source and a landscape of design, formulation and
  targeted-LNP families grouped by what each patent is mainly for, with target cell, ligand, cargo,
  disease, ionizable lipid and formulation columns.
  - exposes: per family, how much was read (full text, claims, or listing only); a cell that was
    not read says so.
- **Source register** — one row per source: id, link, date, date read, public or internal.
  - exposes: the ids that every entry cites.
- **Builder** — checks the entries and writes one self-contained HTML file.
  - exposes: a build command and a check command. The check fails on a fact without a source, an
    unknown id, a missing required page, a client name on any page other than the market map and
    the patent landscape, an internal source cited as a market fact, a map row without a public link,
    or a patent row with an unknown category or read level.

### Science line items

The five areas in the vision are the start. Items with no internal precedent stay visible.

| Area | Line items |
|---|---|
| Component design | Ionizable lipid (IL) design and screening; IL synthesis; synthesisability and degradability; apparent pKa; PEG-lipid; helper lipid and cholesterol; lipid libraries and data sets |
| Cargo | mRNA, siRNA, self-amplifying RNA, ASO, DNA and gene editors; RNA–lipid interaction |
| Assembly and characterisation | Self-assembly; morphology and blebs; encapsulation efficiency; lipid phase behaviour; characterisation methods |
| Stability and quality attributes | Size and polydispersity; surface charge; lipid oxidation and RNA–lipid adducts; storage, freeze-drying and cold chain |
| Targeting and delivery | Surface conjugation; tissue and cell tropism; protein corona; cell membrane composition; endosomal escape; biodistribution |
| Biology and safety | Transfection efficiency; immunogenicity and tolerability; pharmacokinetics |
| Formulation and process | Composition optimisation; microfluidic mixing and solvent removal; scale-up and process modelling |
| Patents and freedom to operate | Ionizable lipid structures; PEG-lipids and other components; composition ratios; manufacturing processes; targeting and conjugation; key holders, licences and disputes |
| Regulation | Quality and regulatory expectations |

Each item carries one status: **deployed**, **extension**, **new**, or **no precedent** (nothing
found internally). A status stays marked unverified until Madhura confirms it.

### Patents

Patent entries come from public patent databases (Espacenet, WIPO, USPTO, Google Patents) and from
public reports of licences and disputes. Each names the holder, the patent or application number,
what it covers, its status and the date checked. They link to the science items they affect and to
the companies in Market. They show where to look; they are not a freedom-to-operate opinion, which
needs a patent attorney.

## State

The markdown entries, the source register, the market-map and patent tables (csv) and the built
HTML, all in git under `lnp-portal/`. Deals and patent status are not refreshed automatically;
each row carries the date it was checked.
Nothing else is remembered between builds. Drive and GitHub are read while content is written, not
when the portal is built or opened, so the portal is as current as each entry's date.

## Scenarios

**A BD lead prepares for a call with an mRNA developer.** They open the company in Market, follow
its link to "tissue and cell tropism", read what the field does and our status there, then follow
Business to see whether the lack is one we would partner for.

**A scientist checks a claim.** They open "encapsulation efficiency", see the status and the
sources behind it, and tell the owner it is wrong. The owner edits the entry, records who checked
it and when, rebuilds and republishes.

**Someone adds a line item.** They copy the template into an area folder, fill it in and add its
sources to the register. The next build picks it up; the check names anything missing. No code
changes.

## Decisions

### Organise the science by capability, including what we have not done

- **Options:** A, field-first by problem: deepest reading, but our position is secondary. B, only
  capabilities we have (as the siblings do): least work, hides what we lack. C, every capability
  the field needs, each with our status.
- **Chose:** C (Madhura, 2026-12-24).
- **Consequences:** gaps are visible. There are about 40 items to research, so depth arrives in
  waves.

### Three internal sources, plus public ones

- **Options:** A, public sources and our catalog only. B, the LNP sheet, the Drive LNP folder and
  the `aganitha/LNP` issues. C, B plus public sources for the field and the market.
- **Chose:** C (Madhura, 2026-12-24).
- **Consequences:** client and prospect names, contacts and meeting remarks stay out. A need heard
  in a meeting appears only as an unnamed need, marked internal. An open or closed issue shows that
  work was planned or done, not that a capability is deployed.

### Both a file and a hosted copy

- **Options:** A, one HTML file: nothing to run, copies go stale. B, hosted behind sign-in: one
  current copy, needs a host. C, both from one build.
- **Chose:** C (Madhura, 2026-12-24). The hosted copy is the same file, served behind sign-in.
- **Consequences:** one builder and no server code. Publishing is a step a person runs.

### A standard markdown library in our own builder

- **Options:** A, reuse a sibling's builder: ruled out by the vision. B, write a markdown parser:
  no dependency, more to maintain. C, a standard Python markdown library with a thin builder.
- **Chose:** C.
- **Consequences:** one dependency; a fix to a sibling's builder does not reach this one.

### Client names are blocked by a local list

- **Options:** A, rely on reviewers. B, a committed list of names the check refuses. C, the same list kept in a local file that git ignores.
- **Chose:** C, with the two exemptions below. The names come from the confidential customers-and-prospects roster, and a committed list would put them in a T1 folder.
- **Consequences:** the check only protects a checkout that has the file. `make check` warns when it is missing.

### Content is written by hand, not synced

- **Options:** A, write entries from the sources, recording the date read. B, pull Drive and GitHub
  automatically at build time.
- **Chose:** A. Raw notes and issues need judgment and filtering before they are shown.
- **Consequences:** refreshing is a task someone runs.

### Public players are named in two places only

- **Options:** A, keep every page free of denylisted names, so the map and patent table omit the
  large players. B, exempt the market map only. C, exempt the market map and the patent landscape.
- **Chose:** C (Madhura, 2026-12-27). Both are public-record landscapes and are useless without the
  large holders. All other pages are still scanned.
- **Consequences:** the exempt tables must carry public links and never say who our clients are.
  The map rows have links; patent rows link to the record.

### A hand-written network graph for the market map

- **Options:** A, a charting or graph library: less code, a dependency inside a single file. B, a
  table of deals only: no network. C, a small force-directed SVG graph written for this page.
- **Chose:** C. Nodes sized by number of relationships, edges coloured by type, click for detail.
- **Consequences:** about 100 lines of script to maintain. Only LNP delivery deals count; lentiviral,
  GalNAc-siRNA and oligonucleotide-manufacturing deals are excluded, with the exclusions stated.

### Top tabs with a contextual left rail

- **Options:** A, one long left menu (the first build). B, top tabs with the left rail showing only
  the open tab's pages and sub-headings, highlighted as the reader scrolls.
- **Chose:** B (Madhura, 2026-12-27). The menu had grown past 60 entries.
- **Consequences:** the Overview sits behind the title, outside the five tabs; every page keeps its
  address, so existing links work.

### Patents sorted by main purpose, with the read level shown

- **Options:** A, list only families read in full: accurate, narrow. B, list every family found,
  with unread cells blank. C, list every family found and mark each cell "not read" where claims
  were not opened.
- **Chose:** C. Filling unread cells from titles would present guesses as record contents.
- **Consequences:** most rows are listings until they are read; reading them is queued.

### Build in waves

- **Options:** A, all items at once. B, the whole structure first, then content in waves.
- **Chose:** B: (1) every page with its status, from our three sources; (2) science depth, starting
  with component design, and stability and quality attributes; (3) market, business and patents.
- **Consequences:** the portal can be opened and corrected after wave 1, with thin pages.

## Not doing

- **Modelling tools, calculators or data analysis in the portal** — it records; science teams run.
- **Copying papers, data sets or decks** — entries link to them.
- **A database, search service or application server** — one file with in-page search is enough.
- **Company-by-company pitch sheets** — the vision excludes quotes and proposals.
- **Automated news watching or deal refresh** — no team has asked for it; map rows are re-checked by hand.
- **A freedom-to-operate opinion** — Patents shows where to look; a patent attorney gives the opinion.
- **A guided tour** — the siblings have one; add it if readers get lost.

## Open questions

- **Which host** serves the signed-in copy, and who keeps it? Recommended: the host that already
  serves our other internal pages behind sign-in. Publishing waits for Madhura's yes.
- **Who checks** the market, patents and business pages? Madhura (decided 2026-12-25); a patent
  attorney should still look at Patents before anyone relies on it.
- **Patent reading:** 61 of 77 families are listings only, and Google Patents blocked automated
  access. How to read them (slower access, a patent database, or an attorney's export) is open.
- **Drive coverage:** the folder holds more than 100 files, including images and PDFs. Wave 1 reads
  our own documents and sheets; papers are read as each item needs them.
- **Cadence:** how often entries are rechecked. Suggested: every six months.

## Next

Madhura approves the design or changes the line-item table. Wave 1 follows.
