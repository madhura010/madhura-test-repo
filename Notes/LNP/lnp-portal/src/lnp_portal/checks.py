"""Checks that stop a build: facts without sources, unknown ids, client names."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lnp_portal.model import (
    LANDSCAPE_MARKER,
    PATENT_CATEGORIES,
    PATENT_NUMBER,
    PATENT_READ,
    REQUIRED_PAGES,
    STATUSES,
    citations,
    split_links,
)

if TYPE_CHECKING:
    from lnp_portal.model import Portal

MARKET_KINDS = {"market"}
DEAL_TYPES = {"acquisition", "licence", "collaboration", "supply", "dispute"}


@dataclass(frozen=True)
class Problem:
    where: str
    message: str

    def __str__(self) -> str:
        return f"{self.where}: {self.message}"


def check(portal: Portal, denylist: tuple[str, ...] = ()) -> list[Problem]:
    """Return every problem found; an empty list means the portal may be built."""
    problems: list[Problem] = []
    area_ids = {a.id for a in portal.areas}
    seen: set[str] = set()

    for pid in REQUIRED_PAGES:
        if pid not in portal.pages:
            problems.append(Problem(pid, f"required page '{pid}' is missing from content/pages"))

    for src in portal.sources.values():
        if not src.url:
            problems.append(Problem(src.id, "source has no link"))
        if src.kind not in {"internal", "primary", "reported"}:
            problems.append(Problem(src.id, f"unknown kind '{src.kind}'"))

    for item in portal.items:
        where = f"{item.id} {item.title}"
        if item.id in seen:
            problems.append(Problem(where, "duplicate id"))
        seen.add(item.id)
        if item.status not in STATUSES:
            problems.append(Problem(where, f"unknown status '{item.status}'"))
        if item.area not in area_ids:
            problems.append(Problem(where, f"unknown area '{item.area}'"))
        if not item.sources:
            problems.append(Problem(where, "lists no sources"))
        cited = set(citations(item.body))
        for sid in (*item.sources, *cited):
            if sid not in portal.sources:
                problems.append(Problem(where, f"cites unknown source {sid}"))
        for sid in cited - set(item.sources):
            problems.append(Problem(where, f"cites {sid} but does not list it in sources"))
        if not cited:
            problems.append(Problem(where, "body cites no source"))
        position = item.body.partition("## Our position")[2].partition("\n## ")[0]
        if not citations(position):
            problems.append(Problem(where, "'Our position' cites no source"))

    for page in portal.pages.values():
        for sid in citations(page.body):
            src = portal.sources.get(sid)
            if src is None:
                problems.append(Problem(page.id, f"cites unknown source {sid}"))
            elif page.kind in MARKET_KINDS and src.internal:
                problems.append(Problem(page.id, f"market page cites internal source {sid}"))

    problems += check_market_map(portal)
    problems += check_patents(portal)

    texts = [(f"{i.id} {i.title}", f"{i.title} {i.body}") for i in portal.items]
    texts += [(p.id, f"{p.title} {p.body}") for p in portal.pages.values()]
    texts += [(a.id, f"{a.title} {a.summary}") for a in portal.areas]
    texts += [(s.id, f"{s.title} {s.publisher} {s.url}") for s in portal.sources.values()]
    for term in denylist:
        low = term.lower()
        problems += [
            Problem(where, f"contains denied term '{term}'")
            for where, t in texts
            if low in t.lower()
        ]
    return problems


def check_market_map(portal: Portal) -> list[Problem]:
    """The market map names public players, so it is exempt from the denylist.

    In return every company and relationship must carry a public link.
    """
    problems: list[Problem] = []
    ids = [c.id for c in portal.companies]
    for dup in {i for i in ids if ids.count(i) > 1}:
        problems.append(Problem(f"company {dup}", "duplicate id"))
    known = set(ids)
    for company in portal.companies:
        links = split_links(company.links)
        if not links or not all(url.startswith("http") for _, url in links):
            problems.append(Problem(f"company {company.id}", "needs a public http link"))
    for deal in portal.deals:
        where = f"deal {deal.source}->{deal.target} ({deal.type})"
        for end in (deal.source, deal.target):
            if end not in known:
                problems.append(Problem(where, f"unknown company '{end}'"))
        if deal.type not in DEAL_TYPES:
            problems.append(Problem(where, f"unknown type '{deal.type}'"))
        links = split_links(deal.links)
        if not links or not all(url.startswith("http") for _, url in links):
            problems.append(Problem(where, "needs a public http link"))
    return problems


def check_patents(portal: Portal) -> list[Problem]:
    """Patent holders are public record, so like the market map the rows skip the denylist.

    Each family needs a known category and read level and a number to look it up by."""
    problems: list[Problem] = []
    page = portal.pages.get("patents")
    if portal.patents and page is not None and LANDSCAPE_MARKER not in page.body:
        problems.append(
            Problem("patents", f"page must contain {LANDSCAPE_MARKER} to place the landscape")
        )
    ids = [f.id for f in portal.patents]
    for dup in {i for i in ids if ids.count(i) > 1}:
        problems.append(Problem(f"patent {dup}", "duplicate id"))
    numbers = [f.number for f in portal.patents]
    for dup in {n for n in numbers if numbers.count(n) > 1}:
        problems.append(Problem(f"patent {dup}", "listed twice"))
    for fam in portal.patents:
        where = f"patent {fam.id} {fam.number}"
        if fam.category not in PATENT_CATEGORIES:
            problems.append(Problem(where, f"unknown category '{fam.category}'"))
        if fam.read not in PATENT_READ:
            problems.append(Problem(where, f"unknown read level '{fam.read}'"))
        if not PATENT_NUMBER.fullmatch(fam.number):
            problems.append(Problem(where, "number must look like US10920246B2 or WO2024119279A1"))
        if not fam.assignee:
            problems.append(Problem(where, "needs an assignee"))
        if fam.read != "title" and not fam.claim:
            problems.append(Problem(where, "marked as read but records no claim"))
    return problems
