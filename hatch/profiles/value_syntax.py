"""The template strings a profile, and `--env`, write a value as.

`${VAR}`, `${VAR:-default}`, `${dir:project}`, `${dir:home}` and `${<host>:<expr>}`
are references, and `$$` is a literal `$`. The model is
`__design__/profile_format/value_syntax/ValueSyntax.lean`.
"""

import re

from hatch.ir.types import DirRef, EnvRef, Frozen, HostId, HostRef, Lit, Part, Value

# Each field runs up to what ends it, or to a `$` that starts no escape allowed there.
# An expression needs `$-` only as its first character, but the grammar reads it anywhere
_LITERAL = re.compile(r"(?:[^$]|\$\$)*")
_NAME = re.compile(r"(?:[^$}:]|\$[$}:])*")
_DEFAULT = re.compile(r"(?:[^$}]|\$[$}])*")
_EXPR = re.compile(r"(?:[^$}]|\$[$}-])*")
_ESCAPE = re.compile(r"\$(.)")
# Python puts one in `argv` for each byte that is not UTF-8; no UTF-8 file can hold it
_SURROGATE = re.compile(r"[\ud800-\udfff]")


class ValueSyntaxError(Frozen):
    """Why a text is no value, and where: `offset` counts characters from 0.

    `reason` never quotes the text, which may hold a secret.
    """

    offset: int
    reason: str


def render(value: Value) -> str:
    """The canonical text of a value: it escapes only what `parse` needs."""
    return "".join(map(_render_part, value))


def parse(text: str) -> Value | ValueSyntaxError:
    """The value a text means, in normal form, or why it means none.

    The empty text is the empty value, which is falsy: test for the error with
    `isinstance`.
    """
    if surrogate := _SURROGATE.search(text):
        return ValueSyntaxError(
            offset=surrogate.start(), reason="a character that is not valid Unicode"
        )
    parts: list[Part] = []
    at = 0
    while True:
        literal, at = _read(_LITERAL, text, at)
        if literal:
            parts.append(Lit(text=literal))
        if at == len(text):
            return tuple(parts)
        if not text.startswith("${", at):
            return ValueSyntaxError(
                offset=at,
                reason="a lone `$`: write `$$` for a literal `$`, `${VAR}` for a variable",
            )
        reference = _parse_reference(text, at)
        if isinstance(reference, ValueSyntaxError):
            return reference
        part, at = reference
        parts.append(part)


def _render_part(part: Part) -> str:
    match part:
        case Lit(text=text):
            return _escape("$", text)
        case EnvRef(var=var, default=None):
            return f"${{{_escape('$}:', var)}}}"
        case EnvRef(var=var, default=default):
            return f"${{{_escape('$}:', var)}:-{_escape('$}', default)}}}"
        case DirRef(dir=name):
            return f"${{dir:{name}}}"
        case HostRef(host=host, expr=expr):
            # A leading `-` would read as a default
            dash = "$" if expr.startswith("-") else ""
            return f"${{{host}:{dash}{_escape('$}', expr)}}}"


def _parse_reference(text: str, start: int) -> tuple[Part, int] | ValueSyntaxError:
    """The reference whose `${` is at `start`, and where the text goes on."""
    name, at = _read(_NAME, text, start + 2)
    default = expr = None
    if text.startswith(":-", at):
        default, at = _read(_DEFAULT, text, at + 2)
    elif text.startswith(":", at):
        expr, at = _read(_EXPR, text, at + 1)

    if at == len(text):
        return ValueSyntaxError(
            offset=start,
            reason="a `${` that no `}` closes: write `$${` for a literal `${`",
        )
    if text[at] == "$":
        return ValueSyntaxError(
            offset=at,
            reason="a lone `$` inside `${…}`: write `$$` for a literal `$`; "
            "references do not nest",
        )
    if not name:
        return ValueSyntaxError(offset=start, reason="a reference with an empty name")
    if expr is None:
        return EnvRef(var=name, default=default), at + 1
    if name == "dir":
        if expr not in ("project", "home"):
            return ValueSyntaxError(
                offset=start,
                reason="an unknown directory: only `${dir:project}` and `${dir:home}` exist",
            )
        return DirRef(dir=expr), at + 1
    if name not in HostId:
        return ValueSyntaxError(
            offset=start,
            reason="an unknown host before `:` (host ids are lowercase): write `:-` "
            "for a default, `$:` for a `:` in a variable's name",
        )
    return HostRef(host=HostId(name), expr=expr), at + 1


def _read(field: re.Pattern[str], text: str, at: int) -> tuple[str, int]:
    """The field at `at` without its escapes, and where it ends."""
    end = field.match(text, at).end()
    return _ESCAPE.sub(r"\1", text[at:end]), end


def _escape(special: str, text: str) -> str:
    return "".join(f"${c}" if c in special else c for c in text)
