"""Hypothesis strategies for the oracle's parametric models, as the JSON a case holds.

A universe is a few concepts and values, with every value usable as a transport. Hosts and
secrets are built to meet the models' obligations, so no draw is thrown away. They lean
toward the cases that tell a model from the implementations it excludes.

A profile is the host `"id"`.
"""

from typing import Any

from hypothesis import strategies as st

from tests.strategies import CHARACTERS

TRANSPORT = "transport"

#: Few, so that a file and a batch share names; and out of order for a comparison by
#: UTF-16 unit or without case.
entry_names = st.one_of(
    st.sampled_from(["a", "B", "b", "\ue000", "\U0001f600"]),
    st.text(CHARACTERS, max_size=3),
)

#: An entry or a file's rest, opaque to the model. To it `false` is not `0`, and to Python's
#: `==` it is: the pairs equal but for that type meet at the top level, and inside a table
#: and a list. Few values, so that they meet often. A batch meets an entry of its file in
#: most runs, and in every run if it draws its names from the file.
opaque_values = st.sampled_from([0, False, {"k": [0]}, {"k": [False]}])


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


def _exists(universe: dict[str, Any], concept: str, transport: Any) -> bool:
    return transport in universe["scope"].get(concept, universe["values"])


def _kinds(universe: dict[str, Any]) -> list[list[Any]]:
    """The transports, grouped by the concepts that exist under them."""
    kinds: dict[tuple[bool, ...], list[Any]] = {}
    for v in universe["values"]:
        exist = tuple(_exists(universe, c, v) for c in _others(universe))
        kinds.setdefault(exist, []).append(v)
    return list(kinds.values())


@st.composite
def specs(
    draw: st.DrawFn,
    universe: dict[str, Any],
    near: dict[str, Any] | None = None,
    host: dict[str, Any] | str = "id",
    under: list[Any] | None = None,
) -> dict[str, Any]:
    """A server that `host` holds: a transport (one of `under`, if given), and some of the
    concepts that exist under it, each with a value that no row of the host's changes.

    With `near`, about half of it is as in that server: two unrelated entries seldom
    agree, and what a merge keeps shows only where they do."""
    tables = {"ctr": [], "carry": []} if host == "id" else host
    changed = {v for v, _ in tables["ctr"]}
    transports = [v for v in under or universe["values"] if v not in changed]
    transport = draw(st.sampled_from(transports))
    if near is not None and near[universe["tr"]] in transports and draw(st.booleans()):
        transport = near[universe["tr"]]
    spec = {universe["tr"]: transport}
    for concept in _others(universe):
        if _exists(universe, concept, transport):
            changed = {
                v for t, c, v, _ in tables["carry"] if (t, c) == (transport, concept)
            }
            held = [None, *(v for v in universe["values"] if v not in changed)]
            value = draw(st.sampled_from(held))
            if near is not None and near.get(concept) in held and draw(st.booleans()):
                value = near.get(concept)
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
    """A host, listing only what it does not keep. It holds at least one transport.

    It may show several transports of a kind as one (the model's `Hbare`), and drop or
    change a concept under every transport or under a single one (`Hlabel`).
    """
    values = universe["values"]
    ctr = []
    shows = draw(st.sampled_from(["all", "one", "some"]))
    for kind in _kinds(universe):
        if shows == "one":
            label = draw(st.sampled_from(kind))
            ctr += [(v, label) for v in kind if v != label]
        elif shows == "some":
            ctr += draw(_changes(kind))

    changed = {v for v, _ in ctr}
    if len(changed) == len(values):
        ctr, changed = [], set()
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


def _with_rows(
    host: dict[str, Any], kind: list[Any], concept: str, ctr: list, carry: list
) -> dict[str, Any]:
    """`host`, with these rows as the only ones on the transports of `kind`, and on
    `concept`."""
    return {
        "ctr": [row for row in host["ctr"] if row[0] not in kind] + ctr,
        "carry": [row for row in host["carry"] if row[1] != concept] + carry,
    }


@st.composite
def moves(draw: st.DrawFn) -> dict[str, Any]:
    """An entry `l` held by host `a`, moved onto the entry `r` held by host `b`: a case of
    `Projection`'s `transfer`, and of its `put`, which reads no `b`.

    A third are free draws. The others take a shape that free draws seldom give:

    - costly: `a` shows the transports of a kind as one, and `r` has another of them,
      under which `b` does not hold a concept of `l`. `a` shows `r`'s value of that
      concept as `l`'s, and `b` does not hold `r`'s value under `l`'s transport;
    - crossing: `l` and `r` have transports of different kinds, and `r` has a concept that
      exists under its own kind only, and that `a` does not hold.
    """
    universe = draw(universes())
    values, others, kinds = universe["values"], _others(universe), _kinds(universe)
    value = st.sampled_from(values)
    a, b = draw(carry_tables(universe)), draw(carry_tables(universe))
    costly = [
        (kind, c)
        for kind in kinds
        for c in others
        if len(kind) > 1 and _exists(universe, c, kind[0])
    ]
    crossing = [
        (kind, other, c)
        for kind in kinds
        for other in kinds
        for c in others
        if _exists(universe, c, kind[0]) and not _exists(universe, c, other[0])
    ]
    shape = draw(st.sampled_from(["free", "costly", "crossing"]))
    if shape == "costly" and costly:
        kind, concept = draw(st.sampled_from(costly))
        shown, kept = draw(st.permutations(kind))[:2]
        relabelled = [[v, shown] for v in kind if v != shown]
        ours, theirs = draw(st.permutations(values))[:2]
        a = _with_rows(a, kind, concept, relabelled, [[shown, concept, ours, theirs]])
        b_rows = [[kept, concept, theirs, None], [shown, concept, ours, None]]
        b = _with_rows(b, kind, concept, [], b_rows)
        target = draw(specs(universe, host=b, under=[kept])) | {concept: ours}
        source = draw(specs(universe, near=target, host=a, under=[shown])) | {
            concept: theirs
        }
    elif shape == "crossing" and crossing:
        kind, other, concept = draw(st.sampled_from(crossing))
        dropped = [[t, concept, v, None] for t in other for v in values]
        a = _with_rows(a, other, concept, [], dropped)
        b = draw(st.sampled_from(["id", _with_rows(b, kind, concept, [], [])]))
        target = draw(specs(universe, host=b, under=kind)) | {concept: draw(value)}
        source = draw(specs(universe, near=target, host=a, under=other))
    else:
        a, b = draw(st.sampled_from([(a, b), ("id", b), (a, "id")]))
        target = draw(specs(universe, host=b))
        source = draw(specs(universe, near=target, host=a))
    return {"universe": universe, "a": a, "b": b, "r": target, "l": source}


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

    A name can come twice, which the model refuses.
    """
    names = draw(
        st.lists(entry_names, max_size=5, unique=True)
        | st.lists(entry_names, max_size=5)
    )
    layouts = st.sampled_from(
        draw(st.sampled_from([["flat"], ["native"], ["flat", "native"]]))
    )
    return {
        "entries": [[name, draw(layouts), draw(opaque_values)] for name in names],
        "rest": draw(
            st.dictionaries(st.sampled_from(["$schema", "theme"]), opaque_values)
        ),
    }
