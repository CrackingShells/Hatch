"""The contract between Hatch and one host."""

from typing import Any, Protocol

from hatch.ir.move import Carriage
from hatch.ir.types import (
    Address,
    Encoded,
    HostId,
    Inexpressible,
    Kind,
    Layout,
    Location,
    Refusal,
    ScopeDecl,
    Undecodable,
)


class Codec[S](Protocol):
    """Reads and writes one kind of entry for one host.

    `S` is the kind's spec type. A codec is built for the running platform, so
    no method takes one.
    """

    host: HostId
    kind: Kind
    # What the host keeps of a spec, as `encode` writes it. A loss that depends on
    # another concept than the transport is not in it: `encode` alone states that
    carriage: Carriage

    def is_available(self) -> bool | Refusal:
        """Whether the host is installed, or why that could not be told.

        A `Refusal` is truthy: test for `is True`.
        """
        ...

    def scopes(self) -> tuple[ScopeDecl, ...]:
        """The scopes this host has."""
        ...

    def locate(self, address: Address) -> Location | Refusal:
        """The one file the host's own CLI writes for this address."""
        ...

    def native_name(self, name: str) -> str | Refusal:
        """The name this host gives an entry called `name`."""
        ...

    def is_entry(self, name: str, native: Any, layout: Layout) -> bool:
        """Whether a key of the host's server table is a server, for `read_file`."""
        ...

    def decode(self, name: str, native: Any, layout: Layout) -> S | Undecodable:
        """Read a native entry; every key the host defines is kept."""
        ...

    def encode(self, name: str, spec: S, layout: Layout) -> Encoded | Inexpressible:
        """Write a spec as a native entry, stating every concept it loses."""
        ...
