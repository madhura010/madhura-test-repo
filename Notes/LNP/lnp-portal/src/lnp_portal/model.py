"""Content model: what the portal holds, and how it is read from disk."""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

CITATION = re.compile(r"\b([GSP]\d+)\b")
ITEM_ID = re.compile(r"\d+\.\d+")
REQUIRED_PAGES = ("home", "market", "business", "patents")

STATUSES: dict[str, tuple[str, str]] = {
    "deployed": ("Deployed", "Working at a customer."),
    "extension": (
        "Extension",
        "Grown from something deployed, or a published method we re-ran.",
    ),
    "new": ("New", "No deployed basis. Some work or literature survey exists."),
    "no-precedent": ("No precedent", "Nothing found in the internal sources read."),
}


PATENT_CATEGORIES = (
    "Ionizable and cationic lipid design",
    "PEG-lipid and other lipid-component design",
    "Composition, formulation and stability",
    "Targeted and organ-selective LNPs",
)
PATENT_READ = ("source", "claims", "title")
LANDSCAPE_MARKER = "<!-- patent-landscape -->"
PATENT_NUMBER = re.compile(r"[A-Z]{2}\d+[A-Z]\d?")


class ContentError(Exception):
    """Content on disk cannot be read as an entry, page, area or source."""


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    url: str
    publisher: str
    published: str
    read: str
    kind: str
    tier: str
    seen_via: str

    @property
    def internal(self) -> bool:
        return self.kind == "internal"


@dataclass(frozen=True)
class Area:
    id: str
    title: str
    summary: str


@dataclass(frozen=True)
class Item:
    id: str
    title: str
    area: str
    status: str
    sources: tuple[str, ...]
    body: str
    path: Path
    confirmed: str = ""


@dataclass(frozen=True)
class Page:
    id: str
    title: str
    kind: str
    body: str
    path: Path


@dataclass(frozen=True)
class Company:
    id: str
    name: str
    category: str
    stage: str
    hq: str
    note: str
    links: str


@dataclass(frozen=True)
class Deal:
    source: str
    target: str
    type: str
    date: str
    asset: str
    value: str
    note: str
    links: str


@dataclass(frozen=True)
class PatentFamily:
    id: str
    category: str
    assignee: str
    number: str
    priority: str
    status: str
    read: str
    purpose: str
    cells: str
    ligand: str
    cargo: str
    disease: str
    lipid: str
    formulation: str
    claim: str
    formulations: str
    members: str
    note: str


@dataclass(frozen=True)
class Portal:
    sources: dict[str, Source]
    areas: tuple[Area, ...]
    items: tuple[Item, ...]
    pages: dict[str, Page]
    companies: tuple[Company, ...] = ()
    deals: tuple[Deal, ...] = ()
    patents: tuple[PatentFamily, ...] = ()


def split_front_matter(text: str, path: Path) -> tuple[dict[str, str], str]:
    parts = text.split("---\n", 2)
    if len(parts) < 3 or parts[0].strip():
        raise ContentError(f"{path}: missing front matter between --- lines")
    meta: dict[str, str] = {}
    for line in parts[1].splitlines():
        if not line.strip():
            continue
        key, sep, value = line.partition(":")
        if not sep:
            raise ContentError(f"{path}: front matter line without a colon: {line!r}")
        meta[key.strip()] = value.strip()
    return meta, parts[2].strip()


def read_sources(path: Path) -> dict[str, Source]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = [Source(**row) for row in csv.DictReader(f)]
    return {s.id: s for s in rows}


def read_areas(path: Path) -> tuple[Area, ...]:
    with path.open(newline="", encoding="utf-8") as f:
        return tuple(Area(**row) for row in csv.DictReader(f))


def read_rows(path: Path, cls: type) -> tuple:
    """Rows of a csv as `cls` records; an absent file means no rows."""
    if not path.exists():
        return ()
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = []
        for row in reader:
            if None in row or None in row.values():
                raise ContentError(
                    f"{path} line {reader.line_num}: columns do not match the header"
                )
            rows.append(cls(**row))
        return tuple(rows)


def split_links(links: str) -> list[tuple[str, str]]:
    """'Label|url;Label|url' as (label, url) pairs."""
    pairs = []
    for part in filter(None, (p.strip() for p in links.split(";"))):
        label, _, url = part.partition("|")
        pairs.append((label.strip(), url.strip()))
    return pairs


def read_item(path: Path) -> Item:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    for key in ("id", "title", "area", "status", "sources"):
        if key not in meta:
            raise ContentError(f"{path}: front matter lacks '{key}'")
    if not ITEM_ID.fullmatch(meta["id"]):
        raise ContentError(f"{path}: id '{meta['id']}' must look like 3.2")
    sources = tuple(s.strip() for s in meta["sources"].split(",") if s.strip())
    return Item(
        id=meta["id"],
        title=meta["title"],
        area=meta["area"],
        status=meta["status"],
        sources=sources,
        body=body,
        path=path,
        confirmed=meta.get("confirmed", ""),
    )


def read_page(path: Path) -> Page:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    return Page(meta["id"], meta["title"], meta.get("kind", meta["id"]), body, path)


def load(content: Path) -> Portal:
    """Read every entry under `content`. Raises ContentError on unreadable files."""
    items = [read_item(p) for p in sorted((content / "science").rglob("*.md"))]
    items.sort(key=lambda i: tuple(int(n) for n in i.id.split(".")))
    pages = {p.id: p for p in (read_page(f) for f in sorted((content / "pages").glob("*.md")))}
    return Portal(
        sources=read_sources(content / "sources.csv"),
        areas=read_areas(content / "areas.csv"),
        items=tuple(items),
        pages=pages,
        companies=read_rows(content / "market-map" / "companies.csv", Company),
        deals=read_rows(content / "market-map" / "deals.csv", Deal),
        patents=read_rows(content / "patents" / "families.csv", PatentFamily),
    )


def citations(text: str) -> list[str]:
    """Source ids cited in `text`, in order, without repeats."""
    return list(dict.fromkeys(CITATION.findall(text)))
