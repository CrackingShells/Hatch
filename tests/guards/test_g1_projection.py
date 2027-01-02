"""G1: the projection law, for every host.

Consumer: everyone who moves a server between hosts. Hatch reads a host's entry
as what it means, writes it back unchanged, and when a host cannot hold part of
a server it says which part: nothing is lost in silence, no loss is made up.

Fixture rows are real-shaped files with the specs they mean, written by hand from
R05 (`tests/test_data/codecs/`), and together they show every key of the codec's
`FIELDS`, so a native key that is wrong both ways fails.
Generated rows check the law itself: what `encode` states as lost is exactly where
the spec and its read-back differ. They start from specs, and from entries as the
host may have them in its file, which an encoded spec never looks like: two keys
for one setting, keys Hatch does not know. Written back in its layout, such an
entry loses nothing but what `_may_lose` lists.

A host without a codec module has its rows expected to fail. Adding the module,
and its fixtures, makes them real: no codec leaf edits this file.
"""

import importlib
import importlib.util
from collections.abc import Mapping, Sequence
from itertools import takewhile
from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from hatch.codecs.common import FieldMap, Fields
from hatch.codecs.registry import get_codec, module_name
from hatch.files.formats import read_file
from hatch.ir.codec import Codec
from hatch.ir.move import (
    UNSET,
    blocked,
    concepts_of,
    losses,
    spec_from,
    transport_path,
    universe_of,
)
from hatch.ir.types import (
    Address,
    Encoded,
    Failed,
    HostId,
    Inexpressible,
    Layout,
    Lit,
    OAuth,
    Refusal,
    ServerSpec,
    Undecodable,
    equal_as_json,
)
from tests.strategies import holdable_server_specs, native_entries, server_specs
from tests.test_data.codecs.registry import PROJECT, fixture_rows, rewritten_keys

TRANSPORT = "transport.kind"
BAG = "extensions."
# By hand: taken from `hatch`, a concept missing there would be missing here
REQUIRED = {TRANSPORT, "transport.command", "transport.args", "transport.url"}
# What a host may ask for beside another OAuth setting (R05)
OAUTH_COMPANY = {
    "oauth.client_id": (Lit(text="id"),),
    "oauth.enterprise_managed": True,
}


def _row(host: HostId) -> Any:
    module = module_name(host)
    missing = importlib.util.find_spec(f"hatch.codecs.{module}") is None
    reason = f"no codec for {host} yet"
    marks = [pytest.mark.xfail(strict=True, reason=reason)] if missing else []
    return pytest.param(host, id=module, marks=marks)


every_host = pytest.mark.parametrize("host", [_row(host) for host in HostId])


@every_host
def test_g1_fixtures(host, home):
    codec = _codec(host)
    rows = fixture_rows(host)
    assert rows, f"{host} has a codec and no fixture row"
    shown: list[Any] = []  # the native entries that `FIELDS` tells of
    for row in rows:
        location = codec.locate(row.address)
        assert not isinstance(location, Refusal), location
        here = location.model_copy(update={"path": row.file})
        view = read_file(here, codec.is_entry)
        assert not isinstance(view, Failed), view
        covered = [other.layout for other in rows if other.file == row.file]
        assert all(layout in covered for _, layout, _ in view.entries), row.file
        read = {
            name: codec.decode(name, native, layout)
            for name, layout, native in view.entries
            if layout == row.layout
        }
        assert read.keys() == row.entries.keys(), row.file
        if row.layout == location.default_layout:
            shown += (
                native
                for name, layout, native in view.entries
                if layout == row.layout and row.entries[name] is not Undecodable
            )
            shown += (case.native for case in row.encodings)
        for name, expected in row.entries.items():
            if expected is Undecodable:
                assert isinstance(read[name], Undecodable), name
                continue
            assert equal_as_json(read[name], expected), (name, read[name])
            encoded = codec.encode(name, expected, row.layout)
            losses = _check_law(codec, name, expected, encoded, row.layout)
            assert losses == row.losses.get(name, frozenset()), name
            if not losses:  # whole, so as not to rely on `concepts_of`
                back = codec.decode(name, encoded.native, row.layout)
                assert equal_as_json(back, expected), (name, back)
        for case in row.encodings:
            encoded = codec.encode("server", case.spec, row.layout)
            losses = _check_law(codec, "server", case.spec, encoded, row.layout)
            assert losses == case.losses
            native = encoded.native if isinstance(encoded, Encoded) else None
            assert equal_as_json(native, case.native), native
    natives = {field_map.native for own in _fields(host).values() for field_map in own}
    keys = {rewritten_keys(host).get(native, native) for native in natives}
    unseen = {k for k in keys if all(_native_at(it, k) is UNSET for it in shown)}
    assert not unseen, f"no fixture row shows {unseen}"


@every_host
def test_g1_generated(host, home):
    codec = _codec(host)
    scope = codec.scopes()[0].name
    location = codec.locate(Address(host=host, scope=scope, project_dir=PROJECT))
    assert not isinstance(location, Refusal), location

    bags = {host, HostId.KIRO, HostId.CODEX}  # its own bag often, and foreign ones
    # Most hosts hold few of `server_specs`: a required concept often has a reference
    fields = _fields(host)
    keys = {field_map.native for own in fields.values() for field_map in own}
    tables = tuple(key.rpartition(".")[0] + "." for key in keys if "." in key)
    specs = holdable_server_specs(sorted(bags), {host: keys}) | server_specs(
        sorted(bags)
    )

    @given(spec=specs, layout=st.sampled_from(location.layouts))
    def law(spec: ServerSpec, layout: Layout) -> None:
        encoded = codec.encode("server", spec, layout)
        stated = _check_law(codec, "server", spec, encoded, layout)
        known = layout == location.default_layout  # a plan knows no other (A5)
        if known:
            assert _planned_losses(codec, spec) <= stated, "the plan invents a loss"
        if isinstance(encoded, Encoded):
            if known:
                _check_plan_sees(codec, spec, stated, layout)
            # Such a key reads back, and is another setting once it is nested
            flattened = [key for key in encoded.native if key.startswith(tables)]
            assert not flattened, "a path into a table is written as one key"

    law()

    natives = st.one_of(
        *(
            st.tuples(st.just(layout), native_entries(fields, transport, bare))
            for layout in location.layouts
            for transport in fields
            for bare in _bare_entries(codec, transport, layout)
        )
    )

    oauth_tables = _oauth_tables(codec, fields, location.default_layout)

    # Entries vary in more ways than specs: 100 miss some shadowed names and tables
    @settings(max_examples=300)
    @given(drawn=natives)
    def native_law(drawn: tuple[Layout, dict[str, Any]]) -> None:
        layout, native = drawn
        spec = codec.decode("server", native, layout)
        if isinstance(spec, Undecodable):
            return
        encoded = codec.encode("server", spec, layout)
        assert isinstance(encoded, Encoded), encoded
        own_bag = f"{BAG}{host}."
        lost = _check_law(codec, "server", spec, encoded, layout)
        for path in lost:
            assert path.startswith(own_bag), f"{path} is read, and not written back"
            key = path.removeprefix(own_bag)
            # `FIELDS` tells nothing of the keys of another layout (A14)
            if layout == location.default_layout:
                may = _may_lose(codec, fields, spec, native, key, oauth_tables)
                assert may, f"{key} is lost"
        if layout == location.default_layout:
            own = fields[concepts_of(spec)[TRANSPORT]]
            silent = {own_bag + key for key in _dropped(own, native, encoded.native)}
            assert silent <= lost, "a setting is dropped in silence"

    native_law()


def _codec(host: HostId) -> Codec[ServerSpec]:
    codec = get_codec(host)
    assert not isinstance(codec, Refusal), codec.reason
    return codec


def _fields(host: HostId) -> Fields:
    return importlib.import_module(f"hatch.codecs.{module_name(host)}").FIELDS


def _bare_entries(
    codec: Codec[ServerSpec], transport: str, layout: Layout
) -> list[dict[str, Any]]:
    """Entries with little but what the host needs to take one, as it spells it."""
    text = (Lit(text="https://x.test/mcp"),)
    command = {"transport.command": text, "transport.args": (text,)}
    plain = {TRANSPORT: transport}
    plain |= command if transport == "stdio" else {"transport.url": text}
    entries = []
    for concepts in (plain, plain | OAUTH_COMPANY):
        encoded = codec.encode("server", spec_from(ServerSpec, concepts), layout)
        assert isinstance(encoded, Encoded), encoded
        back = codec.decode("server", encoded.native, layout)
        assert isinstance(back, ServerSpec), back
        entries.append(encoded.native)
    return entries


def _may_lose(
    codec: Codec[ServerSpec],
    fields: Fields,
    spec: ServerSpec,
    native: Mapping[str, Any],
    key: str,
    oauth_tables: set[str],
) -> bool:
    """Whether a host's own entry may lose this bag key when it is written back.

    Only in four cases, and the loss is stated:
    - the host keeps no key that it does not know, so Hatch writes none;
    - the key is a setting under another transport only, or the table Hatch writes
      there for an OAuth block with nothing set, or its path leads into a setting,
      though in the entry it is one key with a dot;
    - a key the host prefers gives the concept its default. The IR has that as
      unset, so the preferred key is not written, and this one alone would be read;
    - the key the host prefers is one that Hatch reads and never writes, as a legacy
      spelling is. Its value takes the place of this key's.
    """
    concepts = concepts_of(spec)
    transport = concepts[TRANSPORT]
    unknown = f"{BAG}{codec.host}.unknown"
    if codec.carriage.concept(transport, unknown, True) is UNSET:
        return True

    own = fields[transport]
    settings = {f.native for f in own}
    others = {f.native for each in fields.values() for f in each} - settings
    tables = {path.rpartition(".")[0] for path in others} - {""}
    tables -= {path.rpartition(".")[0] for path in settings}
    inside = tuple(f"{path}." for path in settings | others | tables)
    if key in others | (tables & oauth_tables) or key.startswith(inside):
        return True

    # A map has no default: an empty one sets none of its names
    concept = next((f.concept for f in own if f.native == key and not f.keyed), None)
    return any(
        concept in (given := _given(f, native))
        and _says(spec, concept, given[concept])
        and (concept not in concepts or f.carry("", concepts[concept]).value is UNSET)
        for f in takewhile(lambda f: f.native != key, own)
    )


def _says(spec: ServerSpec, concept: str, value: Any) -> bool:
    """Whether the spec has this value, unset being the same as the default."""
    concepts = concepts_of(spec)
    same = concepts_of(spec_from(ServerSpec, concepts | {concept: value}))
    return equal_as_json(same.get(concept, UNSET), concepts.get(concept, UNSET))


def _oauth_tables(codec: Codec[ServerSpec], fields: Fields, layout: Layout) -> set[str]:
    """The tables Hatch writes for an OAuth block with nothing set."""
    url = (Lit(text="https://x.test/mcp"),)
    tables = set()
    for transport in fields.keys() - {"stdio"}:
        concepts = {TRANSPORT: transport, "transport.url": url, "oauth": OAuth()}
        encoded = codec.encode("server", spec_from(ServerSpec, concepts), layout)
        assert isinstance(encoded, Encoded), encoded
        tables |= {key for key, value in encoded.native.items() if value == {}}
    return tables


def _given(field_map: FieldMap, native: Mapping[str, Any]) -> dict[str, Any]:
    """The concepts a field reads in an entry, each name of a map being one."""
    value = _native_at(native, field_map.native)
    read = None if value is UNSET else field_map.read(value)
    if read is None or read.value is UNSET:
        return {}
    if not field_map.keyed:
        return {field_map.concept: read.value}
    return {f"{field_map.concept}.{name}": v for name, v in read.value.items()}


def _dropped(
    own: Sequence[FieldMap], native: Mapping[str, Any], written: Mapping[str, Any]
) -> set[str]:
    """The keys with a value the host does not use, and that is not written back.

    The host does not use it when a key that it prefers has the same concept.
    """
    dropped = set()
    taken: set[str] = set()
    for field_map in own:
        given, kept = _given(field_map, native), _given(field_map, written)
        if any(
            not equal_as_json(kept.get(path, UNSET), given[path])
            for path in given.keys() & taken
        ):
            dropped.add(field_map.native)
        taken |= given.keys()
    return dropped


def _native_at(native: Any, path: str) -> Any:
    """The value at a path of an entry, `UNSET` if there is none."""
    for key in path.split("."):
        if not isinstance(native, Mapping) or key not in native:
            return UNSET
        native = native[key]
    return native


def _check_law(
    codec: Codec[ServerSpec],
    name: str,
    spec: ServerSpec,
    encoded: Encoded | Inexpressible,
    layout: Layout,
) -> set[str]:
    """The stated losses, checked against what the written entry reads back as."""
    stated = [loss.concept for loss in encoded.losses]
    assert len(stated) == len(set(stated)), stated
    if isinstance(encoded, Inexpressible):
        assert REQUIRED & set(stated), f"no required concept is lost: {stated}"
        # There is no read-back to compare: ask what the plan goes by
        assert blocked(universe_of(spec), codec.carriage, concepts_of(spec))
        return set(stated)
    back = codec.decode(name, encoded.native, layout)
    assert isinstance(back, ServerSpec), back
    before, after = concepts_of(spec), concepts_of(back)
    lost = {
        path: after.get(path, UNSET)
        for path in before.keys() | after.keys()
        if not equal_as_json(before.get(path, UNSET), after.get(path, UNSET))
    }
    assert not [p for p in lost if p in REQUIRED and lost[p] is UNSET]
    if TRANSPORT in lost:
        path = transport_path(before[TRANSPORT], lost.pop(TRANSPORT))
        lost[path] = before[TRANSPORT]
    assert set(stated) == lost.keys()
    return set(stated)


def _planned_losses(codec: Codec[ServerSpec], spec: ServerSpec) -> set[str]:
    """The losses a plan shows, which come from the host's carriage alone."""
    before = concepts_of(spec)
    lost = set(losses(universe_of(spec), codec.carriage, before))
    if TRANSPORT in lost:
        shown = codec.carriage.shown(before[TRANSPORT])
        lost = lost - {TRANSPORT} | {transport_path(before[TRANSPORT], shown)}
    return lost


def _check_plan_sees(
    codec: Codec[ServerSpec], spec: ServerSpec, stated: set[str], layout: Layout
) -> None:
    """The plan misses a stated loss only if other concepts of the server cause it.

    One that stays by itself and beside what it may need depends on its value and
    the transport, so the carriage must have it (R03, A5). Bag keys are left out:
    an alias is kept only beside the key that shadows it.
    """
    before = concepts_of(spec)
    bare = {path: value for path, value in before.items() if path in REQUIRED}
    for path in stated - _planned_losses(codec, spec):
        if path.startswith("extensions."):
            continue
        assert path in before, f"the plan hides {path}"  # the remote protocol
        alone = bare | {path: before[path]}
        lost = [
            {loss.concept for loss in codec.encode("server", it, layout).losses}
            for it in (
                spec_from(ServerSpec, alone),
                spec_from(ServerSpec, OAUTH_COMPANY | alone),
            )
        ]
        assert not all(path in each for each in lost), f"the plan hides {path}"
