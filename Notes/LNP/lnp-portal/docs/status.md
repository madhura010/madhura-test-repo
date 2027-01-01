# Status — lnp-portal

As of 2026-12-24. Vision agreed and design approved the same day. **Wave 1 is built.**

## Wave 1: what exists

- **37 line items** in 8 areas, each with a proposed label: 2 deployed, 13 extension, 13 new,
  9 no precedent. Written from three internal sources (the use-case sheet and decks in Drive, the
  LNP Drive folder, the `aganitha/LNP` issues) and public papers found through them.
- **113 sources** in `content/sources.csv`: 7 of our documents, 36 public papers (all `reported`, none
  read at the source yet) and 70 issues.
- **Business** shows the counts and the list of what we lack, derived from the labels.
- **Market** and **Patents** are pages that say what wave 3 will cover.
- `make check`, `make lint` and `make test` pass (20 tests). A code review was run and its fixes applied.

## Wave 2 so far (2026-12-24)

Four public papers were read at source and their entries corrected (1.1, 1.4, 4.1, 4.3): TransLNP, the
MC3 buffer-oxidation study, the payload-heterogeneity study and the pKa QSAR study. Two more (LUMI-lab,
the synthesisable-lipid generator) were read as abstracts only. Eleven of the sixteen planned papers
could not be read: the Nature, ScienceDirect, ACS and PNAS pages refused automated access (503 or 403)
and the PMC review sat behind a bot check. They remain `reported`. Next: retry later, or the science
lead pastes the text or PDFs. One unresolved point: TransLNP's introduction and results table give
different MSE figures, so no error figure is quoted for it.

## Wave 3 first pass (2026-12-24)

Market, Patents and Business are written from public sources only, 22 new rows in the register (P37 to P59).

- **Market:** size figures with why they disagree, who supplies what, trends, and what the sources do not say.
- **Patents:** six records read at the source (two Arbutus US patents, four WO applications from Alnylam, Moderna and Acuitas) with holder, dates, status and Google's estimated expiry; the disputes as publicly reported. Claims were not read. No FTO opinion.
- **Business:** public market signals mapped to the science items and their labels, with a proposed build, partner or leave for each. These are proposals, not decisions.
- **Named companies:** the Market, Patents and Business pages still keep roster names out and the check scans source links. The Market map (below) and the patent landscape are the two exceptions: they name public players, whoever they are, from public sources only.
- **Market map (2026-12-27, three rounds):** 79 companies and 67 relationships (acquisitions, licences, collaborations, supply links, disputes), each with a link to an announcement, filing or news report. Still a first pass: Thermo Fisher, Strand, Nutcracker, Daiichi and Japanese or Indian LNP deals not found; helper-lipid specialists not found; several dates n/d; Orna, Orbital and the Lonza-Merck KGaA closings pending or unconfirmed.
- **Not read at the source:** the settlement terms and the Pfizer case (the pages refused access), most deal items, and the 2024 siRNA-LNP patent map. They are `reported`.
- **Patent landscape (2026-12-27):** 77 families in four categories (ionizable and cationic lipid design 26, PEG-lipid and other lipid components 5, composition, formulation and stability 29, targeted and organ-selective LNPs 17), with the columns of the science lead's targeted-LNP table. 16 families come from that note (S8: 10 lead patents read in full, 6 with claims and formulation text read). The other 61 are listings only (assignee, number, priority date, title from Google Patents search, P60): their target cell, ligand, cargo, disease, lipid and formulation cells say "not read". Google Patents then blocked automated access, so no record page was opened. The name exemption was extended to this landscape on 2026-12-27. The search returned few families from the large holders (three listings), so that side is thin.
- **Not covered yet:** reading the 61 listed families; helper-lipid specialists and process patents; national family status; Intellia, Verve, Sail, Generation Bio, Beam and other editors' filings (the search returned none); Chinese and Japanese filers; supplier coverage beyond those named; pricing.

## Confirmed by the science lead (2026-12-24)

- 3.1 self-assembly and 7.2 ethanol, buffer and deprotonation: **deployed**.
- 1.1 ionizable lipid design and screening: **extension**; no customer has used the screener.
- All of component design (1.2 to 1.8) as proposed: 1.2, 1.3, 1.5, 1.7, 1.8 extension; 1.4 new; 1.6 no precedent.

## Still waiting on the science lead

- The other 27 labels (areas 2 to 8) are proposals.
- 2.4 (antisense): the Drive subfolder was never opened; the label stays "no precedent", unchecked.
- 6.2 (immunogenicity): the recommendations sheet was never opened; the label stays "new", unchecked.

## Next

Code review of the market-map, tab and patent code: done 2027-01-01, findings fixed, not yet pushed.

0. Madhura is reviewing the Market, Patents and Business pages (decided 2026-12-25). A patent attorney should still look before anyone relies on Patents.
1. **Wave 2: science depth**, starting with component design and stability and quality attributes. Read
   the public papers at the source and move them from `reported` to `primary`.
2. **Wave 3: market, business and patents** from public sources.
3. Decide the host and owner for the signed-in copy.

## Decisions made while building

- Typer is pinned to 0.29.3: 0.29.4 and later were under a week old on 2026-12-24. Revisit.
- The source register is a CSV and entries have a small front-matter block, both read with the
  standard library; only `markdown` and `typer` are dependencies.
- The client-name denylist is a local, untracked file, because the names come from the confidential
  roster and must not be committed to a T1 folder.
- Citations of the form `[S1, G2]` are checked: an entry must list every source it cites.
