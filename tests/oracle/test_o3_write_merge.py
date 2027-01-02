"""O3: merging a batch into a file's entries agrees with `WriteMerge.model`."""

import json
from pathlib import Path
from typing import Any

import pytest
from hypothesis import example, given, settings
from hypothesis import strategies as st

from hatch.ir.types import Failed, Refusal
from tests.oracle.client import Oracle
from tests.oracle.universes import entry_names, files, opaque_values


@st.composite
def _cases(draw: st.DrawFn) -> dict[str, Any]:
    """A context, a source and a batch, as `WriteMerge`'s case.

    The batch changes entries of the file, at times all those of one layout, and
    adds new ones. Few name an entry twice: a refusal hides every other rule.
    """
    # Listed often because most rules need a parsed file
    kind = draw(st.sampled_from(["parsed"] * 6 + ["missing", "unparseable"]))
    source, entries = kind, []
    if kind == "parsed":
        file = draw(files())
        source = {"parsed": file}
        entries = file["entries"]
    held = {name: layout for name, layout, _ in entries}
    put = st.fixed_dictionaries({"put": opaque_values})
    emptied = draw(st.sampled_from([None, None, "flat", "native"]))
    batch = []
    for name, layout in held.items():
        change = draw(st.none() | st.just("remove") | put)
        if layout == emptied:
            change = "remove"
        if change is not None:
            batch.append([name, change])
    fresh = entry_names.filter(lambda name: name not in held)
    at_least = draw(st.sampled_from([0, 2]))
    for name in draw(st.lists(fresh, min_size=at_least, max_size=4, unique=True)):
        batch.append([name, draw(put | st.just("remove"))])
    if batch and draw(st.sampled_from([True] + [False] * 7)):
        batch.append([draw(st.sampled_from(batch))[0], draw(put)])
    return {
        "ctx": {
            "default": draw(st.sampled_from(["flat", "native"])),
            "emptyRest": draw(opaque_values),
        },
        "source": source,
        "batch": draw(st.permutations(batch)),
    }


def _merge(case: dict[str, Any]) -> dict[str, Any]:
    """The answer of `hatch.ir.write_merge` to a case, as the oracle's JSON."""
    from hatch.ir.write_merge import FileEntries, MergeContext, Put, Remove, merge

    match case["source"]:
        case {"parsed": file}:
            source = FileEntries(entries=file["entries"], rest=file["rest"])
        case "unparseable":
            source = Failed(path=Path("mcp.json"), reason="does not parse")
        case missing:
            source = missing
    outcome = merge(
        MergeContext(
            default_layout=case["ctx"]["default"], empty_rest=case["ctx"]["emptyRest"]
        ),
        source,
        [
            (
                Remove(name=name)
                if change == "remove"
                else Put(name=name, value=change["put"])
            )
            for name, change in case["batch"]
        ],
    )
    match outcome:
        case FileEntries(entries=entries, rest=rest):
            return {"outcome": "write", "file": {"entries": entries, "rest": rest}}
        case Failed():
            return {"outcome": "failed"}
        case Refusal():
            return {"outcome": "refused"}
        case unchanged:
            return {"outcome": unchanged}


def _equal_to_python(old: Any, new: Any) -> dict[str, Any]:
    """`new` put over `old`, which only a comparison as JSON tells apart."""
    return {
        "ctx": {"default": "flat", "emptyRest": 0},
        "source": {"parsed": {"entries": [["a", "flat", old]], "rest": {}}},
        "batch": [["a", {"put": new}]],
    }


@pytest.mark.oracle
@settings(max_examples=400)
@example(case=_equal_to_python(0, False))
@example(case=_equal_to_python({"k": 0}, {"k": False}))
@given(case=_cases())
def test_o3_merge(oracle: Oracle, case: dict[str, Any]) -> None:
    """Every write of every verb is merged as the model merges it."""
    merged, expected = _merge(case), oracle("WriteMerge", **case)
    # As text: to Python's `==`, a `true` written as `1` is no difference
    assert json.dumps(merged, sort_keys=True) == json.dumps(expected, sort_keys=True)
