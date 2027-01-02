"""Finds a host's fixture rows by the naming convention of `hatch.codecs`.

A codec leaf adds `<module>.py` with `ROWS: tuple[FixtureRow, ...]` and its files
under `<module>/`. If its codec rewrites an entry before it reads it by `FIELDS`,
the module also has `REWRITTEN`, which gives, for each key of `FIELDS` that no file
can show, the native key it comes from (`{"command[0]": "command"}`). Nothing here
changes.
"""

import importlib
import importlib.util
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from hatch.codecs.registry import module_name
from hatch.ir.types import (
    Address,
    ConceptPath,
    HostId,
    Layout,
    ServerSpec,
    Undecodable,
)

DATA = Path(__file__).resolve().parent
# A project directory for an address; absolute on every platform, and never there
PROJECT = Path(DATA.anchor) / "project"


@dataclass(frozen=True)
class Encoding:
    """A spec no file of the host holds, and the native entry it is written as.

    `native` is `None` for a spec the host cannot hold (`Inexpressible`).
    """

    spec: ServerSpec
    native: Any
    losses: frozenset[ConceptPath]


@dataclass(frozen=True)
class FixtureRow:
    """A host file, and what it holds in one layout. Written by hand, never by Hatch.

    The file cites R05 (`__reports__/future_direction/03-ir_spec_v0_host_facts.md`).
    `entries` gives, for each entry name in `layout`, the spec it decodes to, or
    `Undecodable`; a file with entries in two layouts has a row for each. An entry
    written back loses nothing, except the concepts in `losses`, by name. The
    codec's `locate(address)` gives the format and the layouts, not the path.
    """

    file: Path
    address: Address
    layout: Layout
    entries: Mapping[str, ServerSpec | type[Undecodable]]
    losses: Mapping[str, frozenset[ConceptPath]] = field(default_factory=dict)
    encodings: tuple[Encoding, ...] = ()


def fixture_rows(host: HostId) -> tuple[FixtureRow, ...]:
    """The rows of a host; none while its codec leaf has not written them."""
    module = f"{__package__}.{module_name(host)}"
    if importlib.util.find_spec(module) is None:
        return ()
    return tuple(importlib.import_module(module).ROWS)


def rewritten_keys(host: HostId) -> Mapping[str, str]:
    """The native key behind each key of `FIELDS` that the codec makes up."""
    module = importlib.import_module(f"{__package__}.{module_name(host)}")
    return getattr(module, "REWRITTEN", {})
