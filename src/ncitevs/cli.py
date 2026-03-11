"""CLI for the NCI EVS REST API."""

from __future__ import annotations

import json
import sys
import textwrap

import click

from ncitevs.client import DEFAULT_BASE_URL, DEFAULT_TERMINOLOGY, EVSClient

INCLUDE_HELP = (
    "What to include. Special values: minimal, summary, full. "
    "Individual parts: associations, children, definitions, descendants, "
    "disjointWith, history, inverseAssociations, inverseRoles, maps, "
    "parents, paths, properties, roles, synonyms. "
    "Combine with commas: summary,roles"
)


def _dump(obj: object) -> None:
    click.echo(json.dumps(obj, indent=2))


@click.group()
@click.option("--base-url", default=DEFAULT_BASE_URL, envvar="EVS_API_URL", show_default=True)
@click.option("-t", "--terminology", default=DEFAULT_TERMINOLOGY, show_default=True)
@click.option("--timeout", default=30.0, type=float, show_default=True)
@click.pass_context
def cli(ctx: click.Context, base_url: str, terminology: str, timeout: float) -> None:
    """NCI EVS REST API client."""
    ctx.ensure_object(dict)
    ctx.obj["client"] = EVSClient(base_url=base_url, terminology=terminology, timeout=timeout)
    ctx.call_on_close(ctx.obj["client"].close)


# -- concepts ---------------------------------------------------------------


@cli.command()
@click.argument("codes", nargs=-1, required=True)
@click.option("--include", "-i", default="summary", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def concept(ctx: click.Context, codes: tuple[str, ...], include: str) -> None:
    """Get concept(s) by code."""
    client: EVSClient = ctx.obj["client"]
    if len(codes) == 1:
        _dump(client.get_concept(codes[0], include=include))
    else:
        _dump(client.get_concepts(list(codes), include=include))


@cli.command()
@click.argument("code")
@click.pass_context
def parents(ctx: click.Context, code: str) -> None:
    """Get parents of a concept."""
    _dump(ctx.obj["client"].get_parents(code))


@cli.command()
@click.argument("code")
@click.pass_context
def children(ctx: click.Context, code: str) -> None:
    """Get children of a concept."""
    _dump(ctx.obj["client"].get_children(code))


@cli.command()
@click.argument("code")
@click.option("--from-record", default=0, type=int, show_default=True)
@click.option("--page-size", default=100, type=int, show_default=True)
@click.option("--max-level", default=None, type=int)
@click.pass_context
def descendants(ctx: click.Context, code: str, from_record: int, page_size: int, max_level: int | None) -> None:
    """Get descendants of a concept."""
    _dump(ctx.obj["client"].get_descendants(code, from_record=from_record, page_size=page_size, max_level=max_level))


@cli.command()
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def roots(ctx: click.Context, include: str) -> None:
    """Get root concepts."""
    _dump(ctx.obj["client"].get_roots(include=include))


@cli.command("paths-to-root")
@click.argument("code")
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def paths_to_root(ctx: click.Context, code: str, include: str) -> None:
    """Get paths from a concept to the root."""
    _dump(ctx.obj["client"].get_paths_to_root(code, include=include))


@cli.command("paths-from-root")
@click.argument("code")
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def paths_from_root(ctx: click.Context, code: str, include: str) -> None:
    """Get paths from root to a concept."""
    _dump(ctx.obj["client"].get_paths_from_root(code, include=include))


@cli.command("paths-to-ancestor")
@click.argument("code")
@click.argument("ancestor_code")
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def paths_to_ancestor(ctx: click.Context, code: str, ancestor_code: str, include: str) -> None:
    """Get paths from a concept to an ancestor."""
    _dump(ctx.obj["client"].get_paths_to_ancestor(code, ancestor_code, include=include))


@cli.command()
@click.argument("code")
@click.option("--limit", default=100, type=int, show_default=True)
@click.pass_context
def subtree(ctx: click.Context, code: str, limit: int) -> None:
    """Get subtree for a concept."""
    _dump(ctx.obj["client"].get_subtree(code, limit=limit))


@cli.command()
@click.argument("code")
@click.pass_context
def associations(ctx: click.Context, code: str) -> None:
    """Get associations for a concept."""
    _dump(ctx.obj["client"].get_associations(code))


@cli.command()
@click.argument("code")
@click.pass_context
def roles(ctx: click.Context, code: str) -> None:
    """Get roles for a concept."""
    _dump(ctx.obj["client"].get_roles(code))


@cli.command()
@click.argument("code")
@click.pass_context
def maps(ctx: click.Context, code: str) -> None:
    """Get maps for a concept."""
    _dump(ctx.obj["client"].get_maps(code))


@cli.command()
@click.argument("code")
@click.pass_context
def history(ctx: click.Context, code: str) -> None:
    """Get history for a concept."""
    _dump(ctx.obj["client"].get_history(code))


# -- search -----------------------------------------------------------------


@cli.command()
@click.argument("term")
@click.option("--type", "search_type", type=click.Choice(["contains", "match", "startsWith", "phrase", "fuzzy", "AND", "OR"]))
@click.option("--include", "-i", default="full", show_default=True, help=INCLUDE_HELP)
@click.option("--from-record", default=0, type=int, show_default=True)
@click.option("--page-size", default=25, type=int, show_default=True)
@click.option("--concept-status", default=None)
@click.option("--property", "prop", default=None)
@click.option("--value", default=None)
@click.option("--definition-source", default=None)
@click.option("--synonym-source", default=None)
@click.option("--synonym-type", default=None)
@click.option("--subset", default=None)
@click.pass_context
def search(
    ctx: click.Context,
    term: str,
    search_type: str | None,
    include: str,
    from_record: int,
    page_size: int,
    concept_status: str | None,
    prop: str | None,
    value: str | None,
    definition_source: str | None,
    synonym_source: str | None,
    synonym_type: str | None,
    subset: str | None,
) -> None:
    """Search for concepts by term."""
    result = ctx.obj["client"].search(
        term,
        type=search_type,
        include=include,
        from_record=from_record,
        page_size=page_size,
        concept_status=concept_status,
        property=prop,
        value=value,
        definition_source=definition_source,
        synonym_source=synonym_source,
        synonym_type=synonym_type,
        subset=subset,
    )
    _dump(result)


# -- terminologies ----------------------------------------------------------


@cli.command()
@click.pass_context
def terminologies(ctx: click.Context) -> None:
    """List available terminologies."""
    _dump(ctx.obj["client"].get_terminologies())


# -- subsets ----------------------------------------------------------------


@cli.command()
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def subsets(ctx: click.Context, include: str) -> None:
    """List all subsets."""
    _dump(ctx.obj["client"].get_subsets(include=include))


@cli.command()
@click.argument("code")
@click.option("--include", "-i", default="summary", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def subset(ctx: click.Context, code: str, include: str) -> None:
    """Get a subset by code."""
    _dump(ctx.obj["client"].get_subset(code, include=include))


@cli.command("subset-members")
@click.argument("code")
@click.option("--from-record", default=0, type=int, show_default=True)
@click.option("--page-size", default=25, type=int, show_default=True)
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def subset_members(ctx: click.Context, code: str, from_record: int, page_size: int, include: str) -> None:
    """Get members of a subset."""
    _dump(ctx.obj["client"].get_subset_members(code, from_record=from_record, page_size=page_size, include=include))


# -- mapsets ----------------------------------------------------------------


@cli.command()
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def mapsets(ctx: click.Context, include: str) -> None:
    """List all mapsets."""
    _dump(ctx.obj["client"].get_mapsets(include=include))


@cli.command()
@click.argument("code")
@click.option("--include", "-i", default="summary", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def mapset(ctx: click.Context, code: str, include: str) -> None:
    """Get a mapset by code."""
    _dump(ctx.obj["client"].get_mapset(code, include=include))


@cli.command("mapset-mappings")
@click.argument("code")
@click.option("--from-record", default=0, type=int, show_default=True)
@click.option("--page-size", default=25, type=int, show_default=True)
@click.pass_context
def mapset_mappings(ctx: click.Context, code: str, from_record: int, page_size: int) -> None:
    """Get mappings for a mapset."""
    _dump(ctx.obj["client"].get_mapset_mappings(code, from_record=from_record, page_size=page_size))


# -- metadata ---------------------------------------------------------------


@cli.command()
@click.option("--include", "-i", default="minimal", show_default=True, help=INCLUDE_HELP)
@click.pass_context
def properties(ctx: click.Context, include: str) -> None:
    """List all properties."""
    _dump(ctx.obj["client"].get_properties(include=include))


@cli.command("term-types")
@click.pass_context
def term_types(ctx: click.Context) -> None:
    """List all term types."""
    _dump(ctx.obj["client"].get_term_types())


@cli.command("synonym-sources")
@click.pass_context
def synonym_sources(ctx: click.Context) -> None:
    """List all synonym sources."""
    _dump(ctx.obj["client"].get_synonym_sources())


@cli.command("definition-sources")
@click.pass_context
def definition_sources(ctx: click.Context) -> None:
    """List all definition sources."""
    _dump(ctx.obj["client"].get_definition_sources())


# -- convenience: define ----------------------------------------------------


@cli.command()
@click.argument("term")
@click.option("--page-size", default=10, type=int, show_default=True)
@click.option("--type", "search_type", type=click.Choice(["contains", "match", "startsWith", "phrase", "fuzzy", "AND", "OR"]))
@click.option("--json", "as_json", is_flag=True, help="Output raw JSON instead of formatted text.")
@click.pass_context
def define(ctx: click.Context, term: str, page_size: int, search_type: str | None, as_json: bool) -> None:
    """Search for concepts and show their definitions."""
    client: EVSClient = ctx.obj["client"]
    result = client.search(term, type=search_type, include="summary", page_size=page_size)
    concepts = result.get("concepts", [])

    if as_json:
        _dump(result)
        return

    if not concepts:
        click.echo("No results found.")
        return

    click.echo(f"{result['total']} total results (showing {len(concepts)})\n")

    for c in concepts:
        code = c.get("code", "")
        name = c.get("name", "")
        status = c.get("conceptStatus", "")
        defs = c.get("definitions", [])
        synonyms = c.get("synonyms", [])

        status_str = f"  [{status}]" if status and status != "DEFAULT" else ""
        click.secho(f"{code}  {name}{status_str}", bold=True)

        if defs:
            for d in defs:
                src = d.get("source", "")
                defn = d.get("definition", "")
                prefix = f"  [{src}] " if src else "  "
                wrapped = textwrap.fill(defn, width=80, initial_indent=prefix, subsequent_indent="    ")
                click.echo(wrapped)
        else:
            click.echo("  (no definition)")

        # Show a few key synonyms
        syn_names = sorted({s["name"] for s in synonyms if s.get("name") != name})
        if syn_names:
            shown = syn_names[:5]
            extra = f" (+{len(syn_names) - 5} more)" if len(syn_names) > 5 else ""
            click.echo(f"  aka: {', '.join(shown)}{extra}")

        click.echo()
