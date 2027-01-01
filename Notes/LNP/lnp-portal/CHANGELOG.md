# Changelog

## 2026-12-24 — Wave 3 first pass: market, patents, business

**What:** Wrote the Market, Patents and Business pages from public sources (22 new register rows). Six patent records were read at the source; settlement terms and most deals are reported only. Business maps market signals to science items with proposed moves. The check now scans source links for denied names, and wide tables scroll inside the page.

**Why:** The owner ranked market, BD and patents above further science depth.

**Rejected:** Naming roster companies where public (the rule keeps client names out, so lists are partial); calling any patent "covering" a marketed lipid (the records read do not say); a firm build-or-partner call (no customer demand data in a T1 public-only view); quoting market forecasts as one number (scopes differ).

## 2026-12-24 — Component design labels confirmed

**What:** The science lead confirmed 1.2 to 1.8 as proposed. Each carries a `confirmed:` line.

**Why:** Area 1 is the first area walked through in the label confirmation.

**Rejected:** Changing 1.3 to new, offered and not taken.

## 2026-12-24 — Three labels confirmed

**What:** The science lead confirmed 3.1 and 7.2 as deployed and 1.1 as extension. Each now carries a `confirmed:` line.

**Why:** Those answers were the open questions blocking wave 2 priorities.

**Rejected:** Opening the 2.4 and 6.2 sources now; the owner chose to leave them as they are, unchecked.

## 2026-12-24 — State of the field tightened

**What:** Shortened the longest State lines (1.1, 1.3, 1.4, 4.1, 4.3) to findings and numbers; dropped a generic deck-challenges line and an unsourced ester-linker remark.

**Why:** Same instruction as the "What it is" trim.

**Rejected:** Touching the other State lines, already one-line citations.

## 2026-12-24 — Entries trimmed to expert level

**What:** Rewrote every entry's "What it is" as one line of scope, with no definitions.

**Why:** The science lead asked for depth an LNP expert needs and nothing they already know.

**Rejected:** Trimming only the obvious cases; one rule across all 37 keeps them consistent.

## 2026-12-24 — Wave 2 started: four papers read at source

**What:** Read four public papers and rewrote the matching lines in entries 1.1, 1.4, 4.1 and 4.3 with
what the papers report. Their register rows are now `primary` with the read date; two more papers
(abstract only) got dates but stay `reported`. The Sources page shows the read date.

**Why:** Wave 1 described these papers from our notes. A reader should see what a paper reports, and
which papers nobody has opened.

**Rejected:** Marking abstract-only papers `primary` (too strong); quoting TransLNP's error figures
(its text gives two different values); filling the eleven unreadable papers from memory.

## 2026-12-24 — Wave 1 built, after code review

**What:** Built the portal: 37 science line items in 8 areas, each with a proposed status; a source
register of 113 sources; derived Business view; Market and Patents pages that say what wave 3 covers;
a checker and a builder that write one self-contained HTML file; 20 tests. A code review found and we
fixed: the client-name scan skipped titles and area text, a missing page or a non-numeric id crashed
the build instead of being listed as a problem, one claim on 6.1 overstated what source S2 says, and
Typer was pinned to 0.29.3 because 0.29.4 and later were under a week old.

**Why:** The vision asks for one place where the four teams read the science, market and business
picture, with every fact sourced. Wave 1 is the whole structure with a label on every item, so the
science lead can start correcting it.

**Rejected:**
- Field-first science pages (one per problem): hides what we have not done, which the owner wanted visible.
- Reusing a sibling portal's builder: the vision makes this portal independent.
- Hosted-only delivery: the owner asked for a file and a hosted copy from one build.
- Syncing Drive and GitHub at build time: raw notes and issues need judgment before they are shown.
- A committed client-name list: the names come from the confidential roster. The list is a local file.
- Patents in wave 1: the owner kept them in wave 3.

## 2026-12-24 — Vision and design agreed

**What:** Vision, then design, approved by the owner. See `docs/vision.md` and `docs/design.md`.

**Why:** The cycle puts both before any building.

**Rejected:** Treating the portal as a view over `propositions/lnp/`: the owner chose to keep it separate.

## 2026-12-27
**What:** Added the market map: a network graph of 45 LNP companies and 40 relationships (acquisitions, licences, collaborations, disputes), each with links to announcements or news, plus tables of both. Data lives in `content/market-map/companies.csv` and `deals.csv`; `checks.py` requires every row to carry a public link and known company ids.
**Why:** The owner wants to see which large and small players dominate LNPs and how they have traded assets. Naming a player from public sources does not reveal our clients, so the market map is exempt from the denylist (the other pages are not).
**Rejected:** Emptying the denylist (it would stop guarding the science, patents and business pages); a charting library (the portal must stay one self-contained file); listing lentiviral in vivo CAR-T deals (not LNP).

## 2026-12-27 (later)
**What:** Widened the market map from 45 companies and 40 relationships to 66 and 58: lipid and CDMO suppliers (CordenPharma, Certest, pHLIP, BIOVECTRA, ReciBioPharm, Polymun, ABITEC, Curapath, METiS), more Acuitas licensees, Pfizer-Starna, Novartis-Abogen, Lilly-Engage Bio, Taiho-Nuntius, T-CURX-Pantherna, Alexion, Vertex. Corrected statuses: the Generation Bio acquisition closed on 9 February 2026; the Arbutus/Genevant suit against Pfizer and BioNTech now includes three international suits filed 16 July 2026. Added a "supply" relationship type.
**Why:** The owner asked for a wider map after the first pass.
**Rejected:** Adding Merck KGaA-Silence and Gilead-Interius (not LNP delivery); adding Daiichi-Nosis and Gennova-HDT Bio (the delivery systems are not LNPs as far as the sources say).

## 2026-12-27 (third round)
**What:** Map widened to 79 companies and 67 relationships. Added NOF and Phosphorex, Lonza (Merck KGaA site purchase, Ethris spray-drying), CREATE Medicines and Monash, Tessera, ReCode and AskBio, GC Green Cross, Repair and Tome (Genevant licensees), Tidal (Sanofi). Editas licence value corrected to up to $238M.
**Why:** The owner asked for a third round on the named gaps.
**Rejected:** Umoja (lentiviral-derived delivery), Aera (protein nanoparticles per its source), Nitto Avecia (oligonucleotide manufacturing, no LNP deal found), Strand (one unverified funding item).

## 2026-12-27 — Patent landscape by main purpose

**What:** The Patents page now opens with 74 families in four categories (ionizable lipid design, PEG and other lipid components, composition and formulation, targeted LNPs), with columns for target cells, ligand, cargo, disease, ionizable lipid and formulation. Sixteen families come from the science lead's targeted-LNP table (S8); 58 are listings from Google Patents search (P60) whose unread cells say "not read". The check rejects an unknown category or read level, a duplicate number, and a "read" row with no claim, and scans these rows for denied names.

**Why:** The owner asked for design, formulation and targeted-LNP patents across the companies, sorted by what each is mainly for.

**Rejected:** Filling the unread cells from titles or from memory (it would present guesses as record contents); working around Google's block with another route (the block is bot detection, and the fix is slower access, not evasion); including the large holders in the first pass (the name exemption had been granted for the market map only; the owner decides whether patents get it too); counting process and manufacturing patents (the request was design, formulation and targeting).

## 2026-12-27 (later) — Patent landscape exempt from the denylist

**What:** The owner extended the denylist exemption from the market map to the patent landscape. Patent rows are no longer scanned for denied names; other pages still are. Three listings from large holders were added, taking the landscape to 77 families. AGENTS.md records the second exception.

**Why:** Patent holders are public record and the owner wants to see who holds design and formulation IP, large players included.

**Rejected:** Exempting every table (only the market map and patents are public-record landscapes); adding rows for large holders without a record (the search returned none).

## 2027-01-01 — Code review fixes for the market map, tabs and patent landscape

**What:** The patent landscape's intro and its citations `[S8, P60]` moved into `patents.md`, so the check covers them; an explicit `<!-- patent-landscape -->` marker places the tables, and the check fails if it is missing. Patent numbers are validated and URL-quoted. The tab list is the single source for the tab bar and rail, and an unmapped page raises instead of landing under home. A CSV row that does not match its header now names the file and line. Search no longer indexes the map's JSON. The market-map script selects by kind (company or relationship) instead of guessing from fields. README documents the two CSVs; the design doc's script size is corrected.

**Why:** The review found a citation outside the checks, a fragile string split, a tab defined in three places and an unchecked number going into a link.

**Rejected:** Splitting `marketmap.js` into layout and drawing files (105 lines does not justify it); keeping the read-level wording in the model (display text belongs in the renderer); a general front-matter-style markers system (one marker is enough).
