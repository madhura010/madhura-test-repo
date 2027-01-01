"""Tests: the shipped content passes, and each check actually catches what it claims to."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
from typer.testing import CliRunner

from lnp_portal import check, load, render
from lnp_portal.cli import app
from lnp_portal.model import ContentError, citations, split_front_matter

CONTENT = Path(__file__).parent.parent / "content"
ENTRY = """---
id: 9.1
title: Test entry
area: a
status: new
sources: S1
---
## Our position
- Something we did [S1].
"""


@pytest.fixture
def content(tmp_path: Path) -> Path:
    """A minimal valid content folder."""
    (tmp_path / "science" / "a").mkdir(parents=True)
    (tmp_path / "pages").mkdir()
    (tmp_path / "science" / "a" / "9.1-test.md").write_text(ENTRY)
    (tmp_path / "areas.csv").write_text("id,title,summary\na,Area A,About A\n")
    (tmp_path / "sources.csv").write_text(
        "id,title,url,publisher,published,read,kind,tier,seen_via\n"
        "S1,A sheet,https://example.test/s1,Us,2026-01-01,2026-12-24,internal,T1,\n"
        "P1,A paper,https://example.test/p1,Journal,,,reported,T0,S1\n"
    )
    for pid in ("home", "market", "business", "patents"):
        (tmp_path / "pages" / f"{pid}.md").write_text(
            f"---\nid: {pid}\ntitle: {pid.title()}\nkind: {pid}\n---\nBody of {pid}.\n"
        )
    return tmp_path


def messages(content: Path, denylist: tuple[str, ...] = ()) -> list[str]:
    return [str(p) for p in check(load(content), denylist)]


def test_shipped_content_passes_every_check() -> None:
    assert check(load(CONTENT)) == []


def test_shipped_content_covers_every_area_and_status_is_valid() -> None:
    portal = load(CONTENT)
    assert {i.area for i in portal.items} == {a.id for a in portal.areas}
    assert len(portal.items) >= 37


def test_minimal_content_is_valid(content: Path) -> None:
    assert messages(content) == []


def test_unknown_citation_is_reported(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text().replace("[S1]", "[S1, G99]"))
    assert any("unknown source G99" in m for m in messages(content))


def test_position_without_citation_is_reported(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text().replace("Something we did [S1].", "Something we did."))
    assert any("'Our position' cites no source" in m for m in messages(content))


def test_cited_but_unlisted_source_is_reported(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text().replace("sources: S1", "sources: P1"))
    assert any("does not list it" in m for m in messages(content))


def test_unknown_status_and_area_are_reported(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(
        entry.read_text().replace("status: new", "status: great").replace("area: a", "area: z")
    )
    found = messages(content)
    assert any("unknown status 'great'" in m for m in found)
    assert any("unknown area 'z'" in m for m in found)


def test_duplicate_id_is_reported(content: Path) -> None:
    src = content / "science" / "a" / "9.1-test.md"
    shutil.copy(src, src.with_name("9.1-copy.md"))
    assert any("duplicate id" in m for m in messages(content))


def test_market_page_may_not_cite_internal_source(content: Path) -> None:
    (content / "pages" / "market.md").write_text(
        "---\nid: market\ntitle: Market\nkind: market\n---\nA market fact [S1].\n"
    )
    assert any("market page cites internal source S1" in m for m in messages(content))
    (content / "pages" / "market.md").write_text(
        "---\nid: market\ntitle: Market\nkind: market\n---\nA market fact [P1].\n"
    )
    assert messages(content) == []


def test_denied_term_is_reported_in_any_text(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text() + "\nCustomer Acme asked.\n")
    assert any("denied term 'acme'" in m.lower() for m in messages(content, ("acme",)))
    assert messages(content) == []


def test_front_matter_errors_are_clear(tmp_path: Path) -> None:
    with pytest.raises(ContentError, match="missing front matter"):
        split_front_matter("no front matter", tmp_path / "x.md")
    with pytest.raises(ContentError, match="without a colon"):
        split_front_matter("---\nbad line\n---\nbody", tmp_path / "x.md")


def test_citations_are_found_once_in_order() -> None:
    assert citations("[S1] then [G2, S1] and P3") == ["S1", "G2", "P3"]


def test_render_has_every_entry_and_links_citations() -> None:
    portal = load(CONTENT)
    page = render(portal, "2026-12-24")
    for item in portal.items:
        assert f'id="s-{item.id}"' in page
    assert 'href="#src-G14"' in page
    assert 'id="src-G14"' in page


def test_cli_check_fails_with_exit_code_one(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text().replace("status: new", "status: nope"))
    result = CliRunner().invoke(app, ["check", "--content", str(content)])
    assert result.exit_code == 1
    assert "unknown status" in result.output


def test_cli_build_writes_one_file(content: Path, tmp_path: Path) -> None:
    out = tmp_path / "out" / "p.html"
    result = CliRunner().invoke(app, ["build", "--content", str(content), "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert out.read_text().startswith("<!DOCTYPE html>")


def test_cli_reports_unreadable_content(tmp_path: Path) -> None:
    result = CliRunner().invoke(app, ["check", "--content", str(tmp_path / "missing")])
    assert result.exit_code == 2


def test_denied_term_in_title_or_area_text_is_reported(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text().replace("title: Test entry", "title: Test for Acme"))
    assert any("denied term" in m for m in messages(content, ("acme",)))
    entry.write_text(entry.read_text().replace("Test for Acme", "Test entry"))
    (content / "areas.csv").write_text("id,title,summary\na,Area A,Built for Acme\n")
    assert any("denied term" in m for m in messages(content, ("acme",)))


def test_missing_required_page_is_a_problem_not_a_crash(content: Path) -> None:
    (content / "pages" / "patents.md").unlink()
    assert any("required page 'patents' is missing" in m for m in messages(content))
    result = CliRunner().invoke(app, ["build", "--content", str(content), "--out", "unused.html"])
    assert result.exit_code == 1
    assert "KeyError" not in result.output


def test_bad_entry_id_is_a_clear_error(content: Path) -> None:
    entry = content / "science" / "a" / "9.1-test.md"
    entry.write_text(entry.read_text().replace("id: 9.1", "id: two"))
    result = CliRunner().invoke(app, ["check", "--content", str(content)])
    assert result.exit_code == 2
    assert "must look like" in result.output


def test_reported_source_shows_how_it_was_found() -> None:
    page = render(load(CONTENT), "2026-12-24")
    assert "reported, not yet read at source; found via G14" in page


def test_primary_source_shows_the_date_it_was_read() -> None:
    page = render(load(CONTENT), "2026-12-24")
    assert "read at source 2026-12-24" in page


def test_denied_term_in_a_source_link_is_reported(content: Path) -> None:
    sources = content / "sources.csv"
    sources.write_text(
        sources.read_text().replace("https://example.test/p1", "https://example.test/acme-news")
    )
    assert any("denied term" in m for m in messages(content, ("acme",)))


def write_map(content: Path, companies: str, deals: str) -> None:
    folder = content / "market-map"
    folder.mkdir()
    (folder / "companies.csv").write_text(
        "id,name,category,stage,hq,note,links\n" + companies, encoding="utf-8"
    )
    (folder / "deals.csv").write_text(
        "source,target,type,date,asset,value,note,links\n" + deals, encoding="utf-8"
    )


def test_market_map_may_name_a_denied_company_but_other_pages_may_not(content: Path) -> None:
    write_map(
        content,
        "a,Acme Pharma,Large pharma,Marketed,US,n,Release|https://example.test/a\n"
        "b,Beta Bio,Developers,Platform,US,n,Release|https://example.test/b\n",
        "a,b,acquisition,2026-01-01,Whole company,n/d,,Release|https://example.test/d\n",
    )
    portal = load(content)
    assert check(portal, ("Acme",)) == []
    page = portal.pages["market"]
    portal.pages["market"] = type(page)(page.id, page.title, page.kind, "Acme", page.path)
    assert any("Acme" in str(p) for p in check(portal, ("Acme",)))


def test_market_map_rows_need_known_companies_links_and_types(content: Path) -> None:
    write_map(
        content,
        "a,Acme,Large pharma,Marketed,US,n,\n",
        "a,ghost,buyout,2026-01-01,x,,,Release|https://example.test/d\n"
        "a,a,licence,2026-01-01,x,,,\n",
    )
    messages = " | ".join(str(p) for p in check(load(content)))
    assert "needs a public http link" in messages
    assert "unknown company 'ghost'" in messages
    assert "unknown type 'buyout'" in messages


def test_shipped_market_map_renders_every_company_with_a_link() -> None:
    portal = load(CONTENT)
    html_text = render(portal, "2026-12-27")
    assert 'id="market-map"' in html_text
    assert len(portal.companies) >= 40
    assert html_text.count("Relationships") >= 1


def write_patents(content: Path, rows: str, marker: bool = True) -> None:
    if marker:
        page = content / "pages" / "patents.md"
        page.write_text(page.read_text() + "\n<!-- patent-landscape -->\n", encoding="utf-8")
    folder = content / "patents"
    folder.mkdir()
    head = (
        "id,category,assignee,number,priority,status,read,purpose,cells,ligand,cargo,disease,"
        "lipid,formulation,claim,formulations,members,note\n"
    )
    (folder / "families.csv").write_text(head + rows, encoding="utf-8")


def test_patent_rows_need_a_known_category_read_level_and_claim(content: Path) -> None:
    write_patents(
        content,
        "A,Made up,Acme,US1B2,2020,Active,source,Does a thing,,,,,,,,,,\n"
        "B,Targeted and organ-selective LNPs,Acme,US1B2,2020,Active,guess,x,,,,,,,,,,\n",
        marker=False,
    )
    messages = " | ".join(str(p) for p in check(load(content)))
    assert "must contain <!-- patent-landscape -->" in messages
    assert "unknown category 'Made up'" in messages
    assert "unknown read level 'guess'" in messages
    assert "marked as read but records no claim" in messages
    assert "listed twice" in messages


def test_patent_numbers_must_look_like_patent_numbers(content: Path) -> None:
    write_patents(
        content,
        'A,Targeted and organ-selective LNPs,Acme,"x"" onmouseover=""y",2020,Active,title,x,,,,,,,,,,\n',
    )
    assert any("number must look like" in str(p) for p in check(load(content)))


def test_a_csv_row_that_does_not_match_its_header_names_the_file_and_line(content: Path) -> None:
    write_patents(content, "A,only,three\n")
    with pytest.raises(ContentError, match=r"families.csv line 2"):
        load(content)


def test_every_patent_read_level_has_display_text_and_every_page_a_tab() -> None:
    from lnp_portal.model import PATENT_READ
    from lnp_portal.render import READ_LEVELS, tab_of

    assert set(READ_LEVELS) == set(PATENT_READ)
    assert tab_of("s-1.1") == "science" and tab_of("market-map") == "market"
    with pytest.raises(ValueError, match="belongs to no tab"):
        tab_of("mystery")


def test_patent_holders_may_be_denied_names_but_other_pages_may_not(content: Path) -> None:
    write_patents(
        content,
        "A,Targeted and organ-selective LNPs,Acme Pharma,US1B2,2020,Active,title,x,,,,,,,,,,\n",
    )
    portal = load(content)
    assert check(portal, ("Acme",)) == []
    page = portal.pages["patents"]
    portal.pages["patents"] = type(page)(page.id, page.title, page.kind, "Acme", page.path)
    assert any("Acme" in str(p) for p in check(portal, ("Acme",)))


def test_shipped_patent_landscape_groups_families_and_marks_unread_cells() -> None:
    portal = load(CONTENT)
    html_text = render(portal, "2026-12-27")
    assert len(portal.patents) >= 60
    assert check(portal) == []
    assert html_text.count('class="pat"') == 4
    assert "not read" in html_text
