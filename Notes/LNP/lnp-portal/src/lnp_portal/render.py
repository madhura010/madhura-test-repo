"""Renders a checked Portal as one self-contained, searchable HTML file."""

from __future__ import annotations

import html
import json
import re
from pathlib import Path
from typing import TYPE_CHECKING

import markdown

from lnp_portal.model import PATENT_CATEGORIES, PATENT_READ, STATUSES, split_links

if TYPE_CHECKING:
    from lnp_portal.model import Item, PatentFamily, Portal, Source

STATIC = Path(__file__).parent / "static"
CITE = re.compile(r"\[((?:[GSP]\d+)(?:,\s*[GSP]\d+)*)\]")
E = html.escape


def md(text: str) -> str:
    return markdown.markdown(text, extensions=["tables"])


def cite_links(fragment: str) -> str:
    def link(match: re.Match[str]) -> str:
        ids = [x.strip() for x in match.group(1).split(",")]
        links = ", ".join(f'<a href="#src-{i}">{i}</a>' for i in ids)
        return f'<sup class="cite">[{links}]</sup>'

    return CITE.sub(link, fragment)


def badge(status: str) -> str:
    label = STATUSES[status][0]
    return f'<span class="badge st-{status}" title="{E(STATUSES[status][1])}">{E(label)}</span>'


TABS = (
    ("science", "Science"),
    ("market", "Market"),
    ("business", "Business"),
    ("patents", "Patents & FTO"),
    ("sources", "Sources"),
)


def tab_of(pid: str) -> str:
    """The top-level tab a page belongs to; the overview belongs to none."""
    if pid == "science" or pid.startswith(("a-", "s-")):
        return "science"
    if pid in {"market", "market-map"}:
        return "market"
    return pid if pid in {"business", "patents", "sources"} else "home"


def section(pid: str, title: str, body: str, kicker: str = "") -> str:
    head = f'<p class="kicker">{kicker}</p>' if kicker else ""
    return (
        f'<section class="page" id="{pid}" data-title="{E(title)}" data-tab="{tab_of(pid)}">'
        f"{head}<h1>{E(title)}</h1>{body}</section>"
    )


def item_page(portal: Portal, item: Item, nxt: Item | None, prev: Item | None) -> str:
    area = next(a for a in portal.areas if a.id == item.area)
    confirmed = (
        f"Confirmed: {E(item.confirmed)}"
        if item.confirmed
        else "Not yet confirmed by the science lead"
    )
    rows = "".join(
        f'<li><a href="#src-{s}">{s}</a> {E(portal.sources[s].title)}</li>' for s in item.sources
    )
    nav = ""
    if prev:
        nav += f'<a href="#s-{prev.id}">← {prev.id} {E(prev.title)}</a>'
    if nxt:
        nav += f'<a class="next" href="#s-{nxt.id}">{nxt.id} {E(nxt.title)} →</a>'
    body = (
        f'<p class="meta">{badge(item.status)} <span>{confirmed}</span> · '
        f'<a href="#a-{item.area}">{E(area.title)}</a></p>'
        f'<div class="md">{cite_links(md(item.body))}</div>'
        f'<details class="srcs"><summary>Sources for this entry ({len(item.sources)})</summary>'
        f"<ul>{rows}</ul></details>"
        f'<nav class="pager">{nav}</nav>'
    )
    return section(f"s-{item.id}", f"{item.id} {item.title}", body, "Science")


def counts_table(portal: Portal) -> str:
    head = "".join(f"<th>{E(v[0])}</th>" for v in STATUSES.values())
    rows = ""
    for a in portal.areas:
        its = [i for i in portal.items if i.area == a.id]
        cells = "".join(f"<td>{sum(i.status == s for i in its) or ''}</td>" for s in STATUSES)
        rows += f'<tr><th scope="row"><a href="#a-{a.id}">{E(a.title)}</a></th>{cells}</tr>'
    total = "".join(f"<td>{sum(i.status == s for i in portal.items)}</td>" for s in STATUSES)
    rows += f'<tr class="total"><th scope="row">All items</th>{total}</tr>'
    return f'<table class="matrix"><thead><tr><th>Area</th>{head}</tr></thead><tbody>{rows}</tbody></table>'


def legend() -> str:
    rows = "".join(f"<li>{badge(k)} {E(v[1])}</li>" for k, v in STATUSES.items())
    return f'<ul class="legend">{rows}</ul>'


def area_page(portal: Portal, area_id: str) -> str:
    area = next(a for a in portal.areas if a.id == area_id)
    rows = "".join(
        f'<tr><td>{i.id}</td><td><a href="#s-{i.id}">{E(i.title)}</a></td><td>{badge(i.status)}</td></tr>'
        for i in portal.items
        if i.area == area_id
    )
    body = (
        f"<p>{E(area.summary)}</p>"
        f"<table><thead><tr><th>#</th><th>Line item</th><th>Where we stand</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
    )
    return section(f"a-{area_id}", area.title, body, "Science")


def business_page(portal: Portal) -> str:
    page = portal.pages["business"]
    groups = ""
    for status, heading in (
        ("no-precedent", "No precedent: nothing found internally"),
        ("new", "New: some work or reading, no deployed basis"),
    ):
        lis = "".join(
            f'<li><a href="#s-{i.id}">{i.id} {E(i.title)}</a></li>'
            for i in portal.items
            if i.status == status
        )
        groups += f"<h3>{heading}</h3><ul>{lis}</ul>"
    body = (
        f'<div class="md">{cite_links(md(page.body))}</div>'
        f"<h2>Where we stand, by area</h2>{counts_table(portal)}"
        f"<h2>Where we lack</h2>{groups}"
    )
    return section("business", page.title, body, "Business")


def link_list(links: str) -> str:
    return " ".join(
        f'<a href="{E(url)}" target="_blank" rel="noopener">{E(label)}</a>'
        for label, url in split_links(links)
    )


def market_map_page(portal: Portal) -> str:
    """Interactive network of companies; public sources only, so no register ids."""
    names = {c.id: c.name for c in portal.companies}
    data = {
        "companies": [vars(c) for c in portal.companies],
        "deals": [vars(d) for d in portal.deals],
    }
    blob = json.dumps(data).replace("</", "<\\/")
    counts = {
        t: sum(d.type == t for d in portal.deals)
        for t in ("acquisition", "licence", "collaboration", "supply", "dispute")
    }
    deals = "".join(
        f"<tr><td>{E(d.date or 'n/d')}</td><td>{E(names[d.source])} → {E(names[d.target])}</td>"
        f"<td>{E(d.type)}</td><td>{E(d.asset)}</td><td>{E(d.value)}</td><td>{link_list(d.links)}</td></tr>"
        for d in sorted(portal.deals, key=lambda d: d.date, reverse=True)
    )
    firms = "".join(
        f"<tr><td>{E(c.name)}</td><td>{E(c.category)}</td><td>{E(c.stage)}</td><td>{E(c.hq)}</td>"
        f"<td>{E(c.note)}</td><td>{link_list(c.links)}</td></tr>"
        for c in sorted(portal.companies, key=lambda c: (c.category, c.name))
    )
    intro = (
        f"<p>{len(portal.companies)} companies and {len(portal.deals)} relationships "
        f"({counts['acquisition']} acquisitions, {counts['licence']} licences or asset-rights deals, "
        f"{counts['collaboration']} collaborations, {counts['supply']} supply or manufacturing links, "
        f"{counts['dispute']} disputes). "
        "Every company and every line links to the announcement, filing or news report it rests on. "
        "Arrows run from buyer, licensee or claimant to seller, licensor or defendant. "
        "<strong>Drag</strong> a company to move it; <strong>click</strong> a company or a line for detail. "
        "Dashed outlines are companies that have since been acquired.</p>"
        '<p class="small">Public sources only; it says nothing about whom we work with. '
        "First pass: a deal missing here is not evidence it did not happen. Deal values are as reported, "
        "and several are headline maxima that include milestones. "
        "Left out because the delivery is not LNP: lentiviral in vivo CAR-T deals (e.g. EsoBiotec, "
        "Interius, Kelonia, Umoja), siRNA deals that use GalNAc conjugates rather than LNPs, Aera "
        "(protein nanoparticles per the source) and Nitto Avecia (oligonucleotide manufacturing).</p>"
    )
    ui = (
        '<div class="mm-bar" id="mm-filters"></div>'
        '<div class="mm-bar"><input id="mm-find" type="search" placeholder="Find a company" '
        'aria-label="Find a company"></div><div id="mm-legend"></div>'
        '<div id="mm-canvas"></div><div id="mm-panel"><p>Select a company or a line.</p></div>'
        f'<script type="application/json" id="mm-data">{blob}</script>'
    )
    tables = (
        "<h2>Relationships</h2><table><thead><tr><th>Date</th><th>Who</th><th>Type</th><th>What</th>"
        f"<th>Value</th><th>Links</th></tr></thead><tbody>{deals}</tbody></table>"
        "<h2>Companies</h2><table><thead><tr><th>Company</th><th>Category</th><th>Stage</th><th>HQ</th>"
        f"<th>Note</th><th>Links</th></tr></thead><tbody>{firms}</tbody></table>"
    )
    return section("market-map", "Market map", intro + ui + tables, "Market")


def patent_row(fam: PatentFamily) -> str:
    link = f"https://patents.google.com/patent/{fam.number}/en"
    unread = '<span class="nr">not read</span>'

    def cell(text: str) -> str:
        return E(text) if text else unread

    badge = {"source": "read", "claims": "read", "title": "title only"}[fam.read]
    lipid = f"<strong>{E(fam.lipid)}</strong>" if fam.lipid else unread
    detail = ""
    if fam.claim:
        forms = "".join(f"<li>{E(f)}</li>" for f in fam.formulations.split(" || ") if f)
        members = "".join(f"<li>{E(m)}</li>" for m in fam.members.split("; ") if m)
        detail = (
            f"<details><summary>Claim 1, formulations, family</summary><p><strong>Claim 1.</strong> "
            f"{E(fam.claim)}</p><p><strong>Formulations (lipid, composition in mol%, cargo).</strong></p>"
            f"<ul>{forms}</ul><p><strong>Priority.</strong> {E(fam.priority)}</p>"
            f"<p><strong>Other family members.</strong></p><ul>{members}</ul></details>"
        )
    return (
        f"<tr><td><strong>{E(fam.assignee)}</strong><br>"
        f'<a href="{link}" target="_blank" rel="noopener">{E(fam.number)}</a>'
        f"<br><small>priority {E(fam.priority)}</small><br><small>{E(fam.status)}</small>"
        f'<br><span class="rd rd-{fam.read}">{badge}</span></td>'
        f"<td>{E(fam.purpose)}{detail}</td><td>{cell(fam.cells)}</td><td>{cell(fam.ligand)}</td>"
        f"<td>{cell(fam.cargo)}</td><td>{cell(fam.disease)}</td><td>{lipid}</td>"
        f"<td>{cell(fam.formulation)}</td></tr>"
    )


def patent_landscape(portal: Portal) -> str:
    """Families grouped by what the patent is mainly for."""
    if not portal.patents:
        return ""
    head = (
        "<thead><tr><th>Assignee and patent</th><th>Mainly for</th><th>Target cells</th>"
        "<th>Ligand</th><th>Cargo</th><th>Disease</th><th>Ionizable lipid</th>"
        "<th>Formulation</th></tr></thead>"
    )
    read_note = "".join(f"<li><strong>{k}</strong>: {E(v)}.</li>" for k, v in PATENT_READ.items())
    counts = {c: [f for f in portal.patents if f.category == c] for c in PATENT_CATEGORIES}
    intro = (
        "<p>Design, formulation and targeted-LNP patents across the companies, grouped by what each "
        "patent is mainly for. Each family is one row, shown by its lead document; other family "
        "members are listed only where they were read. The list is a sample, not a complete "
        "census. Whether a patent is enforceable, and whether it blocks a product, is a question "
        "for a patent attorney.</p>"
        f"<ul>{read_note}</ul>"
        '<p>Where a cell says <span class="nr">not read</span>, the record\'s claims were not '
        "opened, so that column is unknown, not empty. [S8, P60]</p>"
    )
    body = ""
    for category, fams in counts.items():
        if not fams:
            continue
        rows = "".join(patent_row(f) for f in fams)
        body += f'<h2>{E(category)} ({len(fams)})</h2><table class="pat">{head}<tbody>{rows}</tbody></table>'
    return f'<div class="md patents-landscape">{cite_links(intro)}</div>{body}'


def source_note(source: Source) -> str:
    if source.internal:
        return "internal"
    if source.kind == "primary" and source.read:
        return f"read at source {source.read}"
    if source.kind == "reported":
        return f"reported, not yet read at source; found via {source.seen_via}"
    return source.kind


def sources_page(portal: Portal) -> str:
    rows = ""
    for s in portal.sources.values():
        note = source_note(s)
        title = E(s.title)
        label = (
            f'<a href="{E(s.url)}" target="_blank" rel="noopener">{title}</a>'
            if s.url.startswith("http")
            else f"{title}<br><small>{E(s.url)}</small>"
        )
        rows += (
            f'<tr id="src-{s.id}"><td>{s.id}</td><td>{label}</td><td>{E(s.publisher)}</td>'
            f"<td>{E(note)}</td><td>{E(s.tier)}</td><td>{E(s.published or '')}</td></tr>"
        )
    intro = (
        "<p>Every claim on the other pages cites one of these. <strong>Internal</strong> sources are "
        "our own sheets, documents and issues (T1). <strong>Reported</strong> sources were found "
        "through our notes and have not yet been read at the source: confirm before quoting.</p>"
    )
    head = "<th>Id</th><th>Source</th><th>Publisher</th><th>Kind</th><th>Tier</th><th>Date</th>"
    return section(
        "sources",
        "Sources",
        f"{intro}<table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table>",
    )


def science_page(portal: Portal) -> str:
    areas = "".join(
        f'<li><a href="#a-{a.id}">{E(a.title)}</a>: {E(a.summary)}</li>' for a in portal.areas
    )
    body = (
        "<p>Science is organised by capability, from component design to regulatory expectations. "
        "Each line item carries a status that is a proposal until the science lead confirms it.</p>"
        f"<h2>Areas</h2><ul>{areas}</ul><h2>Where we stand, by area</h2>{counts_table(portal)}"
        f"<h2>What the labels mean</h2>{legend()}"
    )
    return section("science", "Science", body, "Science")


def tab_bar() -> str:
    return "".join(f'<a href="#{pid}" data-tab="{pid}">{E(label)}</a>' for pid, label in TABS)


def rail(portal: Portal) -> str:
    """Left rail: one group per tab; the script shows the group of the open tab."""

    def group(name: str, inner: str) -> str:
        return f'<div class="rail-group" data-tab="{name}" hidden>{inner}</div>'

    science = '<a href="#science">Science overview</a>'
    for a in portal.areas:
        science += f'<a class="area" href="#a-{a.id}">{E(a.title)}</a>'
        science += "".join(
            f'<a class="leaf" href="#s-{i.id}">{i.id} {E(i.title)} {badge_dot(i.status)}</a>'
            for i in portal.items
            if i.area == a.id
        )
    home = '<a href="#home">Overview</a><p class="grp">Tabs</p>' + "".join(
        f'<a href="#{pid}">{E(label)}</a>' for pid, label in TABS
    )
    return (
        group("home", home)
        + group("science", science)
        + group(
            "market",
            f'<a href="#market">{E(portal.pages["market"].title)}</a>'
            '<a href="#market-map">Market map: players and deals</a>',
        )
        + group("business", f'<a href="#business">{E(portal.pages["business"].title)}</a>')
        + group("patents", f'<a href="#patents">{E(portal.pages["patents"].title)}</a>')
        + group("sources", '<a href="#sources">Sources</a>')
    )


def badge_dot(status: str) -> str:
    return f'<i class="dot st-{status}" title="{E(STATUSES[status][0])}"></i>'


def render(portal: Portal, built_on: str) -> str:
    pages = []
    home = portal.pages["home"]
    pages.append(
        section(
            "home",
            home.title,
            f'<div class="md">{cite_links(md(home.body))}</div><h2>At a glance</h2>'
            f"{counts_table(portal)}<h2>What the labels mean</h2>{legend()}",
        )
    )
    pages.append(science_page(portal))
    pages += [area_page(portal, a.id) for a in portal.areas]
    for n, item in enumerate(portal.items):
        prev = portal.items[n - 1] if n else None
        nxt = portal.items[n + 1] if n + 1 < len(portal.items) else None
        pages.append(item_page(portal, item, nxt, prev))
    for pid in ("market", "patents"):
        page = portal.pages[pid]
        body = cite_links(md(page.body))
        if pid == "patents" and portal.patents:
            lead, sep, rest = body.partition("<h2")
            body = f"{lead}{patent_landscape(portal)}{sep}{rest}"
        pages.append(
            section(
                pid,
                page.title,
                f'<div class="md">{body}</div>',
                page.kind.title(),
            )
        )
    pages += [business_page(portal), market_map_page(portal), sources_page(portal)]
    template = (STATIC / "portal.html").read_text(encoding="utf-8")
    values = {
        "CSS": (STATIC / "portal.css").read_text(encoding="utf-8"),
        "MAPJS": (STATIC / "marketmap.js").read_text(encoding="utf-8"),
        "JS": (STATIC / "portal.js").read_text(encoding="utf-8"),
        "RAIL": rail(portal),
        "TABS": tab_bar(),
        "BODY": "".join(pages),
        "BUILT": built_on,
    }
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    return template
