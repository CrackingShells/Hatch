"""Hypothesis strategies for the oracle's parametric models, as the JSON a case holds.

A universe is a few concepts and values, with every value usable as a transport. Hosts and
secrets are built to meet the models' obligations, so no draw is thrown away. They lean
toward the cases that tell a model from the implementations it excludes.

A profile is the host `"id"`.
"""

from typing import Any

from hypothesis import strategies as st

TRANSPORT = "transport"

#: Few, so that a file and a batch share names; and out of order for a comparison by
#: UTF-16 unit or without case. No lone surrogate: Lean cannot hold one.
entry_names = st.one_of(
    st.sampled_from(["a", "B", "b", "\ue000", "\U0001f600"]),
    st.text(st.characters(exclude_categories=["Cs"]), max_size=3),
)


@st.composite
def universes(draw: st.DrawFn) -> dict[str, Any]:
    """2 to 8 concepts over 2 to 8 values, some concepts under one kind of transport only."""
    others = [f"c{i}" for i in range(1, draw(st.integers(1, 7)) + 1)]
    values = list(range(draw(st.integers(2, 8))))
    split = draw(st.integers(1, len(values) - 1))
    kinds = st.sampled_from([None, values[:split], values[split:]])
    scope = {c: kind for c in others if (kind := draw(kinds)) is not None}
    required = draw(st.lists(st.sampled_from(others), unique=True))
    return {
        "concepts": [TRANSPORT, *others],
        "values": values,
        "required": [TRANSPORT, *required],
        "tr": TRANSPORT,
        "scope": scope,
    }


def _others(universe: dict[str, Any]) -> list[str]:
    return [c for c in universe["concepts"] if c != universe["tr"]]


@st.composite
def specs(
    draw: st.DrawFn, universe: dict[str, Any], near: dict[str, Any] | None = None
) -> dict[str, Any]:
    """A server: a transport, and some of the concepts that exist under it.

    With `near`, about half of it is as in that server: two unrelated entries seldom
    agree, and what a merge keeps shows only where they do."""
    values = st.sampled_from(universe["values"])
    if near is not None and draw(st.booleans()):
        transport = near[universe["tr"]]
    else:
        transport = draw(values)
    spec = {universe["tr"]: transport}
    for concept in _others(universe):
        if transport in universe["scope"].get(concept, universe["values"]):
            if near is not None and draw(st.booleans()):
                value = near.get(concept)
            else:
                value = draw(st.sampled_from([None, *universe["values"]]))
            if value is not None:
                spec[concept] = value
    return spec


@st.composite
def _changes(draw: st.DrawFn, values: list[Any]) -> list[tuple[Any, Any]]:
    """What a host does not keep as it is: `(value, kept)`, stable because each value is
    dropped or shown as one that stays."""
    stays = draw(st.sets(st.sampled_from(values)))
    shown = st.sampled_from([None, *sorted(stays)])
    return [(v, draw(shown)) for v in values if v not in stays]


@st.composite
def carry_tables(draw: st.DrawFn, universe: dict[str, Any]) -> dict[str, Any]:
    """A host, listing only what it does not keep.

    It may show several transports of a kind as one (the model's `Hbare`), and drop or
    change a concept under every transport or under a single one (`Hlabel`).
    """
    values = universe["values"]
    scopes = universe["scope"].values()
    kinds: dict[tuple[bool, ...], list[Any]] = {}
    for v in values:
        kinds.setdefault(tuple(v in scope for scope in scopes), []).append(v)
    ctr = []
    shows = draw(st.sampled_from(["all", "one", "some"]))
    for kind in kinds.values():
        if shows == "one":
            label = draw(st.sampled_from(kind))
            ctr += [(v, label) for v in kind if v != label]
        elif shows == "some":
            ctr += draw(_changes(kind))

    changed = {v for v, _ in ctr}
    labels = [None, *(v for v in values if v not in changed)]
    carry = []
    for concept in _others(universe):
        keeps = draw(st.sampled_from(["all", "none", "some"]))
        if keeps == "all":
            continue
        rows = (
            [(v, None) for v in values] if keeps == "none" else draw(_changes(values))
        )
        under = draw(st.just(labels) | st.sampled_from(labels).map(lambda t: [t]))
        carry += [[t, concept, v, w] for t in under for v, w in rows]
    return {"ctr": [list(row) for row in ctr], "carry": carry}


@st.composite
def secrets(draw: st.DrawFn, universe: dict[str, Any]) -> dict[str, Any]:
    """Which concepts hold secrets, which values are literal ones, and what `--redact`
    writes in place of each: never a literal."""
    values, others = universe["values"], _others(universe)
    # Drawn by what is harmless: short lists are likelier, and a case without a literal
    # secret says little.
    open_places = draw(
        st.lists(st.sampled_from(others), max_size=len(others) - 1, unique=True)
    )
    harmless = draw(
        st.lists(
            st.sampled_from(values), min_size=1, max_size=len(values) - 1, unique=True
        )
    )
    secret = [c for c in others if c not in open_places]
    lit = [v for v in values if v not in harmless]
    clean = st.sampled_from(harmless)
    default = draw(clean)
    derive = [[c, v, w] for c in secret for v in lit if (w := draw(clean)) != default]
    return {"secret": secret, "lit": lit, "derive": derive, "deriveDefault": default}


@st.composite
def files(draw: st.DrawFn) -> dict[str, Any]:
    """A parsed file: entries in one or two layouts, and the rest of the file.

    A name can come twice, which the model refuses."""
    names = draw(
        st.lists(entry_names, max_size=5, unique=True)
        | st.lists(entry_names, max_size=5)
    )
    layouts = st.sampled_from(
        draw(st.sampled_from([["flat"], ["native"], ["flat", "native"]]))
    )
    entry = st.integers(0, 3)
    return {
        "entries": [[name, draw(layouts), draw(entry)] for name in names],
        "rest": draw(st.dictionaries(st.sampled_from(["$schema", "theme"]), entry)),
    }
