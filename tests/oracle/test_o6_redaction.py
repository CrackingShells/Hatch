"""O6: what a save refuses, redacts or keeps agrees with `Redaction.model`.

Everyone whose profile goes to git relies on it: a disagreement writes a secret,
loses one, or overwrites a reference the user chose.
"""

from typing import Any

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from tests.oracle.client import Oracle
from tests.oracle.universes import carry_tables, secrets, specs, universes
from tests.oracle.wire import carriage_from_wire, universe_from_wire


@st.composite
def _saves(draw: st.DrawFn) -> dict[str, Any]:
    """A host entry saved over a profile entry, or over none.

    When it can, half of them hold a literal secret of the profile that the host
    shows as another one, which free draws seldom give.
    """
    universe = draw(universes())
    values, scope = universe["values"], universe["scope"]
    facts = draw(secrets(universe))
    host = draw(carry_tables(universe))
    profile = draw(st.just({}) | specs(universe))
    entry = draw(specs(universe, near=profile or None, host=host))
    transport = entry[universe["tr"]]
    places = [c for c in facts["secret"] if transport in scope.get(c, values)]
    if places and len(facts["lit"]) > 1 and draw(st.booleans()):
        place = draw(st.sampled_from(places))
        ours, shown = draw(st.permutations(facts["lit"]))[:2]
        rows = [row for row in host["carry"] if row[1] != place]
        host = {**host, "carry": [*rows, [transport, place, ours, shown]]}
        profile = draw(specs(universe, under=[transport])) | {place: ours}
        entry = entry | {place: shown}
    return {
        "universe": universe,
        "secrets": facts,
        "host": host,
        "profile": profile,
        "entry": entry,
    }


def _save(case: dict[str, Any], mode: str, replace: bool) -> dict[str, Any]:
    """The answer of `hatch.profiles.redaction` to a case, as the oracle's JSON."""
    from hatch.profiles.redaction import (
        SaveMode,
        SaveRefused,
        Secrets,
        save_concepts,
    )

    facts = case["secrets"]
    derived = {(c, v): w for c, v, w in facts["derive"]}
    outcome = save_concepts(
        universe_from_wire(case["universe"]),
        Secrets(
            secret=lambda concept: concept in facts["secret"],
            literal=lambda value: value in facts["lit"],
            derive=lambda c, v: derived.get((c, v), facts["deriveDefault"]),
        ),
        mode=SaveMode(mode),
        replace=replace,
        source_carriage=carriage_from_wire(case["host"]),
        profile_entry=case["profile"],
        host_entry=case["entry"],
    )
    if isinstance(outcome, SaveRefused):
        return {"refused": list(outcome.concepts)}
    return {"saved": outcome.concepts, "notes": list(outcome.notes)}


@pytest.mark.oracle
@settings(max_examples=500)
@given(
    case=_saves(),
    mode=st.sampled_from(["plain", "redact", "keep"]),
    replace=st.booleans(),
)
def test_o6_save_outcomes(
    oracle: Oracle, case: dict[str, Any], mode: str, replace: bool
) -> None:
    """Every mode, merged and replaced, refuses and saves what the model does."""
    expected = oracle("Redaction", mode=mode, replace=replace, **case)
    assert _save(case, mode, replace) == expected
