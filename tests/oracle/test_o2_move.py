"""O2: projection, its losses, and the moves `put` and `transfer` agree with `Projection`."""

from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from tests.oracle.client import Oracle
from tests.oracle.universes import carry_tables, moves, specs, universes

pytestmark = pytest.mark.oracle


@st.composite
def _projections(draw: st.DrawFn) -> dict[str, Any]:
    """Any server, held by the host or not."""
    universe = draw(universes())
    return {
        "universe": universe,
        "host": draw(carry_tables(universe)),
        "spec": draw(specs(universe)),
    }


def _universe(case: dict[str, Any]) -> Any:
    from hatch.ir.move import Universe

    wire = case["universe"]
    return Universe(
        concepts=tuple(wire["concepts"]),
        required=frozenset(wire["required"]),
        transport=wire["tr"],
        scope={concept: frozenset(under) for concept, under in wire["scope"].items()},
    )


def _carriage(host: dict[str, Any] | str) -> Any:
    from hatch.ir.move import IDENTITY, UNSET, Carriage

    if host == "id":
        return IDENTITY

    # `null` on the wire: no transport, or a value the host drops
    def unset(value: Any) -> Any:
        return UNSET if value is None else value

    labels = {value: unset(kept) for value, kept in host["ctr"]}
    values = {(unset(t), c, v): unset(kept) for t, c, v, kept in host["carry"]}
    return Carriage(
        transport=lambda value: labels.get(value, value),
        concept=lambda transport, concept, value: values.get(
            (transport, concept, value), value
        ),
    )


@given(case=_projections())
def test_o2_projection(oracle: Oracle, case: dict[str, Any]) -> None:
    from hatch.ir.move import blocked, losses, project

    on_host = _universe(case), _carriage(case["host"]), case["spec"]

    assert {"spec": project(*on_host)} == oracle("Projection", op="proj", **case)
    assert {"losses": list(losses(*on_host))} == oracle(
        "Projection", op="losses", **case
    )
    assert {"blocked": blocked(*on_host)} == oracle("Projection", op="blocked", **case)


@given(case=moves())
def test_o2_lens(oracle: Oracle, case: dict[str, Any]) -> None:
    from hatch.ir.move import put, transfer

    universe, a, b = _universe(case), _carriage(case["a"]), _carriage(case["b"])
    target, source = case["r"], case["l"]
    onto_profile = {key: case[key] for key in ("universe", "a", "r", "l")}

    for host, moved, expected in [
        (
            case["b"],
            transfer(
                universe,
                source_carriage=a,
                target_carriage=b,
                target_entry=target,
                source_entry=source,
            ),
            oracle("Projection", op="transfer", **case),
        ),
        (
            "id",
            put(
                universe,
                source_carriage=a,
                profile_entry=target,
                host_entry=source,
            ),
            oracle("Projection", op="put", **onto_profile),
        ),
    ]:
        assert moved.concepts == expected["spec"]
        assert {"losses": list(moved.losses)} == oracle(
            "Projection",
            op="losses",
            universe=case["universe"],
            host=host,
            spec=source,
        )
        # The model's `targetDrops`, which the driver has no op for
        assert list(moved.drops) == [
            concept
            for concept in universe.concepts
            if concept in target and concept not in expected["spec"]
        ]
