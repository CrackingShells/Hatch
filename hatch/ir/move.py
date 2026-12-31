"""What a host keeps of an entry, and what moving an entry onto another gives.

The rules are those of the frozen `Projection` model. They work on concept →
value mappings, where an absent concept is unset, and know nothing of servers:
`concepts_of`, `spec_from` and `universe_of` join them to the IR, and no other
code gets or sets a spec's value by `ConceptPath`.

As concepts, a server differs from its spec in two places. Its transport kind
and remote protocol are one concept, `transport.kind`, whose value is `stdio` or
the protocol. Each variable and each header is a concept of its own,
`transport.env.<KEY>` or `transport.headers.<NAME>`, so a move overlays these maps.
"""

from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, get_args

from pydantic import BaseModel

from hatch.ir.types import (
    ConceptPath,
    Remote,
    ServerSpec,
    Stdio,
    concept_paths,
    equal_as_json,
)


class Unset(Enum):
    """No value. It is not `None`, which is a value a bag key can have."""

    UNSET = "unset"


UNSET = Unset.UNSET

Concepts = Mapping[ConceptPath, Any]


@dataclass(frozen=True)
class Universe:
    """The concepts of the entries at hand, in IR order.

    It must list every concept those entries have: one it lacks is dropped, and
    no loss says so. `transport` names the transport concept. `scope` gives the
    transports a concept exists under; one it does not list exists under all.
    """

    concepts: tuple[ConceptPath, ...]
    required: frozenset[ConceptPath]
    transport: ConceptPath
    scope: Mapping[ConceptPath, frozenset[Any]] = field(default_factory=dict)

    def exists(self, concept: ConceptPath, transport: Any) -> bool:
        """Whether a server with this transport can have the concept."""
        return concept not in self.scope or transport in self.scope[concept]


@dataclass(frozen=True)
class Carriage:
    """What a host keeps of a server; `UNSET` is a value it cannot hold.

    `transport(value)` is the transport as the host shows it. `concept(transport,
    concept, value)` is what the host keeps of a value under a transport it shows,
    or under `UNSET` when it holds none. It is asked for one variable or header
    at a time (`transport.env.<KEY>`), never for the map.

    What a host keeps, it keeps unchanged the next time, and a transport it
    shows as another has the same concepts (`auto` as `http`, never as `stdio`).
    """

    transport: Callable[[Any], Any]
    concept: Callable[[Any, ConceptPath, Any], Any]

    def shown(self, transport: Any) -> Any:
        """`transport`, for a transport that may be unset."""
        return UNSET if transport is UNSET else self.transport(transport)

    def kept(self, transport: Any, concept: ConceptPath, value: Any) -> Any:
        """`concept`, for a value that may be unset."""
        return UNSET if value is UNSET else self.concept(transport, concept, value)


# A profile keeps everything
IDENTITY = Carriage(
    transport=lambda transport: transport,
    concept=lambda transport, concept, value: value,
)


def project(
    universe: Universe, carriage: Carriage, concepts: Concepts
) -> dict[ConceptPath, Any]:
    """The part of a server that the host holds, as the host holds it."""
    transport = carriage.shown(concepts.get(universe.transport, UNSET))
    held = {
        concept: (
            transport
            if concept == universe.transport
            else carriage.kept(transport, concept, concepts[concept])
        )
        for concept in universe.concepts
        if concept in concepts
    }
    return {concept: value for concept, value in held.items() if value is not UNSET}


def losses(
    universe: Universe, carriage: Carriage, concepts: Concepts
) -> tuple[ConceptPath, ...]:
    """The concepts the host drops or changes, in IR order."""
    held = project(universe, carriage, concepts)
    return tuple(
        concept
        for concept in universe.concepts
        if concept in concepts
        and not equal_as_json(concepts[concept], held.get(concept, UNSET))
    )


def blocked(universe: Universe, carriage: Carriage, concepts: Concepts) -> bool:
    """Whether the host drops a required concept, and so cannot hold the server."""
    held = project(universe, carriage, concepts)
    return any(
        concept in concepts and concept not in held for concept in universe.required
    )


_TRANSPORT = "transport.kind"
_PROTOCOL = "transport.protocol"
_HEADERS = "transport.headers"
# The maps whose keys are concepts of their own
_MAPS = ("transport.env", _HEADERS)
_STDIO = "stdio"
_REQUIRED = frozenset(
    {_TRANSPORT, "transport.command", "transport.args", "transport.url"}
)


def concepts_of(spec: BaseModel) -> dict[ConceptPath, Any]:
    """The concepts a spec sets; one at its default is left out.

    An optional block that is there (`oauth`) has the block with nothing set as
    its value.
    """
    concepts = dict(_set_fields(spec))
    for host, bag in spec.extensions.items():
        concepts |= {f"extensions.{host}.{key}": value for key, value in bag.items()}
    return concepts


def _set_fields(model: BaseModel, prefix: str = "") -> Iterator[tuple[str, Any]]:
    for name, info in type(model).model_fields.items():
        path, value = prefix + name, getattr(model, name)
        if name == "extensions" or path == _PROTOCOL:
            continue
        if path == _TRANSPORT:
            yield path, getattr(model, "protocol", _STDIO)
        elif path in _MAPS:
            yield from ((f"{path}.{key}", item) for key, item in value.items())
        elif isinstance(value, BaseModel):
            if info.default is None:
                yield path, type(value)()
            yield from _set_fields(value, f"{path}.")
        elif value != info.default:
            yield path, value


def spec_from[S: BaseModel](spec_type: type[S], concepts: Concepts) -> S:
    """The spec that sets these concepts and no other: `concepts_of`, backwards.

    Raises `ValidationError` when they make no spec: a required concept is
    missing, or one does not exist under the transport.
    """
    fields: dict[str, Any] = {}
    for path, value in concepts.items():
        *parents, name = _field_keys(path)
        table = fields
        for parent in parents:
            table = table.setdefault(parent, {})
        if path == _TRANSPORT:
            table |= (
                {"kind": _STDIO}
                if value == _STDIO
                else {"kind": "remote", "protocol": value}
            )
        elif isinstance(value, BaseModel):  # a block; its fields may be there already
            table.setdefault(name, {})
        else:
            table[name] = value
    return spec_type.model_validate(fields)


def _field_keys(path: ConceptPath) -> list[str]:
    """A path as the keys that lead to its value; the last one may hold dots."""
    in_map = path.startswith(("extensions.", *(f"{name}." for name in _MAPS)))
    return path.split(".", 2) if in_map else path.split(".")


def universe_of(*specs: ServerSpec) -> Universe:
    """The universe of these servers: every field, and the keys they hold."""
    remote = frozenset(get_args(Remote.model_fields["protocol"].annotation))
    concepts: list[ConceptPath] = []
    scope: dict[ConceptPath, frozenset[str]] = {}
    for path in concept_paths(ServerSpec, *specs):
        if path == _PROTOCOL:
            continue
        block, _, name = path.partition(".")
        paths = [path]
        if path in _MAPS:
            keys = {key for s in specs for key in getattr(s.transport, name, ())}
            paths = [f"{path}.{key}" for key in sorted(keys)]
        concepts += paths
        if block == "transport" and path != _TRANSPORT:
            under = frozenset({_STDIO}) if name in Stdio.model_fields else remote
            scope |= dict.fromkeys(paths, under)
    return Universe(tuple(concepts), _REQUIRED, _TRANSPORT, scope)


def align_headers(target: Concepts, source: Concepts) -> dict[ConceptPath, Any]:
    """The target's concepts, its headers spelled as the source spells them.

    Header names have no case, so without this a move keeps both spellings. Call
    it before a move and before comparing two entries. If the target has a header
    in several spellings, the source's own is the one kept.
    """
    spelling = {
        path.lower(): path for path in source if path.startswith(f"{_HEADERS}.")
    }
    respelled = {
        path: spelling[path.lower()]
        for path in target
        if path not in source and path.lower() in spelling
    }
    aligned = {path: value for path, value in target.items() if path not in respelled}
    for path, spelled in respelled.items():
        aligned.setdefault(spelled, target[path])
    return aligned


def transport_path(before: Any, after: Any) -> ConceptPath:
    """The field to name when `transport.kind` differs, in `changed` or `losses`.

    `UNSET` is a transport that is not there.
    """
    if _STDIO in (before, after) or UNSET in (before, after):
        return _TRANSPORT
    return _PROTOCOL
