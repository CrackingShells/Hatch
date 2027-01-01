"""G1: the projection law, for every host.

Consumer: everyone who moves a server between hosts. Hatch reads a host's entry
as what it means, writes it back unchanged, and when a host cannot hold part of
a server it says which part: nothing is lost in silence, no loss is made up.

Fixture rows are real-shaped files with the specs they mean, written by hand from
R05 (`tests/test_data/codecs/`), so a native key that is wrong both ways fails.
Generated rows check the law itself: what `encode` states as lost is exactly where
the spec and its read-back differ.

A host without a codec module has its rows expected to fail. Adding the module,
and its fixtures, makes them real: no codec leaf edits this file.
"""

import importlib
import importlib.util
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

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
    Refusal,
    ServerSpec,
    Undecodable,
    equal_as_json,
)
from tests.strategies import holdable_server_specs, server_specs
from tests.test_data.codecs.registry import PROJECT, fixture_rows

TRANSPORT = "transport.kind"
REQUIRED = universe_of().required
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
        for name, expected in row.entries.items():
            if expected is Undecodable:
                assert isinstance(read[name], Undecodable), name
                continue
            assert equal_as_json(read[name], expected), (name, read[name])
            encoded = codec.encode(name, expected, row.layout)
            losses = _check_law(codec, name, expected, encoded, row.layout)
            assert losses == row.losses.get(name, frozenset()), name
        for case in row.encodings:
            encoded = codec.encode("server", case.spec, row.layout)
            losses = _check_law(codec, "server", case.spec, encoded, row.layout)
            assert losses == case.losses
            native = encoded.native if isinstance(encoded, Encoded) else None
            assert equal_as_json(native, case.native), native


@every_host
def test_g1_generated(host, home):
    codec = _codec(host)
    scope = codec.scopes()[0].name
    location = codec.locate(Address(host=host, scope=scope, project_dir=PROJECT))
    assert not isinstance(location, Refusal), location

    bags = {host, HostId.KIRO, HostId.CODEX}  # its own bag often, and foreign ones
    # Most hosts hold few of `server_specs`: a required concept often has a reference
    keys = _native_keys(host)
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


def _codec(host: HostId) -> Codec[ServerSpec]:
    codec = get_codec(host)
    assert not isinstance(codec, Refusal), codec.reason
    return codec


def _native_keys(host: HostId) -> set[str]:
    """The keys of the host's settings, under any transport."""
    fields = importlib.import_module(f"hatch.codecs.{module_name(host)}").FIELDS
    return {field_map.native for own in fields.values() for field_map in own}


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
