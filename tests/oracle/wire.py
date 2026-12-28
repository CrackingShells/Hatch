"""IR values as the oracle's JSON (`V` in the header of `Oracle/Main.lean`), and back."""

from typing import Any

from hatch.ir.types import DirRef, EnvRef, HostRef, Lit, Part, Value


def value_to_wire(value: Value) -> list[dict[str, Any]]:
    """The JSON of a value, normal form or not."""
    return [_part_to_wire(part) for part in value]


def value_from_wire(wire: list[dict[str, Any]]) -> Value:
    """The value of an answer.

    Raises `ValidationError` on a part the IR cannot hold, such as a host that is no
    `HostId`: the models take any text there.
    """
    return tuple(_part_from_wire(part) for part in wire)


def _part_to_wire(part: Part) -> dict[str, Any]:
    match part:
        case Lit(text=text):
            return {"lit": text}
        case EnvRef(var=var, default=default):
            return {"env": var, "default": default}
        case DirRef(dir=name):
            return {"dir": name}
        case HostRef(host=host, expr=expr):
            return {"host": host.value, "expr": expr}


def _part_from_wire(wire: dict[str, Any]) -> Part:
    match wire:
        case {"lit": text}:
            return Lit(text=text)
        case {"env": var, "default": default}:
            return EnvRef(var=var, default=default)
        case {"dir": name}:
            return DirRef(dir=name)
        case {"host": host, "expr": expr}:
            return HostRef(host=host, expr=expr)
    raise ValueError(f"no part has the keys {sorted(wire)}")
