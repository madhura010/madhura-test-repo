"""Command line: check the content, build the portal."""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Annotated

import typer

from lnp_portal import model
from lnp_portal.checks import check as run_checks
from lnp_portal.render import render

app = typer.Typer(help="Check and build the LNP SOI portal.", no_args_is_help=True)

ContentOpt = Annotated[Path, typer.Option(help="Folder holding the entries and register")]


def read_denylist(content: Path) -> tuple[str, ...]:
    path = content / "denylist.txt"
    if not path.exists():
        return ()
    lines = (ln.strip() for ln in path.read_text(encoding="utf-8").splitlines())
    return tuple(ln for ln in lines if ln and not ln.startswith("#"))


def load_checked(content: Path) -> model.Portal:
    try:
        portal = model.load(content)
    except (model.ContentError, OSError, TypeError) as err:
        typer.echo(f"Cannot read {content}: {err}", err=True)
        raise typer.Exit(2) from err
    problems = run_checks(portal, read_denylist(content))
    for problem in problems:
        typer.echo(f"  {problem}", err=True)
    if problems:
        typer.echo(f"{len(problems)} problem(s). Fix them, then run again.", err=True)
        raise typer.Exit(1)
    return portal


@app.command()
def check(content: ContentOpt = Path("content")) -> None:
    """Check every entry and source. Exits 1 and lists the problems if any are found.

    Example: lnp-portal check
    """
    portal = load_checked(content)
    typer.echo(f"OK: {len(portal.items)} entries, {len(portal.sources)} sources.")


@app.command()
def build(
    content: ContentOpt = Path("content"),
    out: Annotated[Path, typer.Option(help="Where to write the HTML file")] = Path(
        "dist/lnp-portal.html"
    ),
) -> None:
    """Check, then write the portal as one self-contained HTML file.

    Example: lnp-portal build --out dist/lnp-portal.html
    """
    portal = load_checked(content)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(portal, datetime.date.today().isoformat()), encoding="utf-8")
    typer.echo(f"Wrote {out} ({out.stat().st_size // 1024} KB).")
