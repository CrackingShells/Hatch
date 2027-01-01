"""Finds the codec of a host by naming convention, importing no other.

A codec is a module of this package named after its host (`claude-code` is
`claude_code`) with two names:

- `build(platform)` gives the codec, where `platform` is a `sys.platform`.
  `get_codec` calls it, and it is all that this module reads.
- `FIELDS: Fields` maps each transport, as the host shows it, to its `FieldMap`s,
  the key that the host prefers first. A host with two layouts gives the table of
  its default one. The codec reads, writes and plans by it (`hatch/codecs/common.py`),
  and guard G1 draws its entries and bag keys from it.

A kind other than `mcp-server` will have a subpackage of its own.
"""

import importlib
import importlib.util
import sys
from collections.abc import Mapping
from typing import Any, NamedTuple

from hatch.ir.codec import Codec
from hatch.ir.types import HostId, Kind, Refusal


class Detected(NamedTuple):
    """The installed hosts, and why each host that could not be checked was not."""

    installed: tuple[HostId, ...]
    notes: Mapping[HostId, str]


def module_name(host: HostId) -> str:
    """The name of a host's module, here and among the test fixtures."""
    return host.value.replace("-", "_")


def get_codec(host: HostId, kind: Kind = "mcp-server") -> Codec[Any] | Refusal:
    """The host's codec for the running platform."""
    if kind != "mcp-server":
        return Refusal(reason=f"Hatch has no codec for the kind '{kind}'")
    module = f"{__package__}.{module_name(host)}"
    if importlib.util.find_spec(module) is None:
        return Refusal(reason=f"Hatch has no codec for the host '{host}'")
    return importlib.import_module(module).build(sys.platform)


def detect_installed() -> Detected:
    """Ask every host's codec whether the host is installed.

    One that fails counts as not installed and never stops the others.
    """
    installed: list[HostId] = []
    notes: dict[HostId, str] = {}
    for host in HostId:
        try:
            codec = get_codec(host)
            found = codec if isinstance(codec, Refusal) else codec.is_available()
        except Exception as error:
            found = Refusal(reason=f"its check failed: {type(error).__name__}: {error}")
        if isinstance(found, Refusal):
            notes[host] = found.reason
        elif found:
            installed.append(host)
    return Detected(tuple(installed), notes)
