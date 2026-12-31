"""Values as templates: their normal form, and what one field of a host can carry.

The rules are those of the frozen model `Template`, and guard O1 compares the two.
Nothing here knows a host: a codec describes each of its fields with a `Syntax`.
"""

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Literal

from hatch.ir.types import DirRef, EnvRef, Frozen, HostId, HostRef, Lit, Part, Value


@dataclass(frozen=True)
class Syntax:
    """What one field of one host can carry.

    A part is judged alone, wherever it is in the value (R03 A4), so a predicate
    must refuse a text that is safe in some places only.
    """

    env: bool
    env_default: bool
    dir_var: Callable[[Literal["project", "home"]], bool]
    host_refs: Callable[[HostId, str], bool]
    var_ok: Callable[[str], bool]
    default_ok: Callable[[str], bool]
    lit_ok: Callable[[str], bool]


class CarryResult(Frozen):
    """What a field holds of a value: `None` when it cannot hold it.

    `reasons` says how that differs from the value, and is empty when it does not.
    They never quote literal text or a default, which may be secret.
    """

    value: Value | None
    reasons: tuple[str, ...] = ()


def normalize(value: Iterable[Part]) -> Value:
    """The one form of a value: no empty literal, no two literals in a row."""
    normal: list[Part] = []
    for part in value:
        if isinstance(part, Lit):
            if not part.text:
                continue
            if normal and isinstance(normal[-1], Lit):
                part = Lit(text=normal.pop().text + part.text)
        normal.append(part)
    return tuple(normal)


def carry(syntax: Syntax, value: Iterable[Part], home_var: str = "HOME") -> CarryResult:
    """What the field holds of a value, in normal form: all of its parts, or nothing.

    `home_var` is the variable that holds the home directory on the platform.
    """
    carried = [_carry_part(syntax, part, home_var) for part in value]
    reasons = [reason for _, reason in carried if reason]
    kept = [part for part, _ in carried if part is not None]
    whole = len(kept) == len(carried)
    normal = normalize(kept)
    # On merged literals: `$` and `{X}` are harmless apart, and a reference together
    if whole and not all(syntax.lit_ok(p.text) for p in normal if isinstance(p, Lit)):
        whole = False
        reasons.append("the field would not keep the literal text as it is")
    return CarryResult(
        value=normal if whole else None, reasons=tuple(dict.fromkeys(reasons))
    )


def _carry_part(
    syntax: Syntax, part: Part, home_var: str
) -> tuple[Part | None, str | None]:
    """The part as the field holds it, and the reason when that is not the part."""
    match part:
        case Lit():
            return part, None
        case EnvRef(var=var, default=default):
            if not syntax.env:
                return None, "the field takes no reference to an environment variable"
            if not syntax.var_ok(var):
                return None, f"the field cannot name the variable {var!r}"
            if default is None:
                return part, None
            if not syntax.env_default:
                return EnvRef(var=var), f"the field takes no default for {var}"
            if not syntax.default_ok(default):
                return EnvRef(var=var), f"the field cannot write the default of {var}"
            return part, None
        case DirRef(dir=name):
            if syntax.dir_var(name):
                return part, None
            if name == "home" and syntax.env and syntax.var_ok(home_var):
                return (
                    EnvRef(var=home_var),
                    f"the home directory is written as the variable {home_var}",
                )
            return None, f"the field has no variable for the {name} directory"
        case HostRef(host=host, expr=expr):
            if syntax.host_refs(host, expr):
                return part, None
            return None, f"the field takes no such reference of {host}"
