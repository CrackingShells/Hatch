"""Values as templates: their normal form, and what one field of a host can carry.

The rules are those of the frozen model `Template`, and guard O1 compares the two.
Nothing here knows a host: a codec describes each of its fields with a `Syntax`.

The second half spells values as text. A field lists the `RefSyntax`es its host
reads, `syntax_of` gives the `Syntax` they add up to, and `print_value` and
`parse_value` write and read the text. A field without references lists none.
"""

import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass
from functools import lru_cache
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
                return None, f"the field cannot name the variable '{var}'"
            if default is None:
                return part, None
            if not syntax.env_default:
                return EnvRef(var=var), f"the field takes no default for '{var}'"
            if not syntax.default_ok(default):
                return EnvRef(var=var), f"the field cannot write the default of '{var}'"
            return part, None
        case DirRef(dir=name):
            if syntax.dir_var(name):
                return part, None
            if name == "home" and syntax.env and syntax.var_ok(home_var):
                return (
                    EnvRef(var=home_var),
                    f"the home directory is written as the variable '{home_var}'",
                )
            return None, f"the field has no variable for the '{name}' directory"
        case HostRef(host=host, expr=expr):
            if syntax.host_refs(host, expr):
                return part, None
            return None, f"the field takes no such reference of '{host}'"


@dataclass(frozen=True)
class RefSyntax:
    """One spelling a host reads as something else than literal text.

    `pattern` matches all the text the host would expand or unescape, even where no
    part says what it means: `read` then gives `None`, and the text is refused
    rather than taken for a literal. `write` gives `None` for a part this spelling
    does not have; what it writes must read back the same before any text.

    A host that reads a shared spelling a little differently replaces `pattern`,
    with the groups `var` and `default`: `dataclasses.replace(DOLLAR_BARE, pattern=…)`.
    """

    pattern: re.Pattern[str]
    read: Callable[[re.Match[str]], Part | None]
    write: Callable[[Part], str | None]


def _env_syntax(
    pattern: str, plain: str | None = None, with_default: str | None = None
) -> RefSyntax:
    """A reference to a variable; the formats are `%` ones, of the name and default.

    Without a format, that form is never written.
    """

    def read(match: re.Match[str]) -> Part | None:
        groups = match.groupdict()
        if not groups["var"]:
            return None
        return EnvRef(var=groups["var"], default=groups.get("default"))

    def write(part: Part) -> str | None:
        match part:
            case EnvRef(var=var, default=None) if plain:
                return plain % var
            case EnvRef(var=var, default=str(default)) if with_default:
                return with_default % (var, default)
        return None

    return RefSyntax(re.compile(pattern), read, write)


_IDENTIFIER = "[A-Za-z_][A-Za-z0-9_]*"
# Windows has names such as `ProgramFiles(x86)`. The characters left out are those
# that a reference, a default or the JSON around them would read as their own.
_NAME = r"""[^\s"$:=\\{}]+"""

# `${VAR}` where nothing is known of other `${…}`, `${VAR:-default}` included: they
# are refused
DOLLAR_BRACE = _env_syntax(rf"\$\{{(?:(?P<var>{_IDENTIFIER})|[^}}]*)\}}", plain="${%s}")
# `${VAR}` and `${VAR:-default}`; any other `${…}` is literal text. A default ends at
# the first `}`: a host that nests them narrows `default_ok`
DOLLAR_BRACE_DEFAULT = _env_syntax(
    rf"\$\{{(?P<var>{_IDENTIFIER})(?::-(?P<default>[^}}]*))?\}}",
    plain="${%s}",
    with_default="${%s:-%s}",
)
# `${env:VAR}`; another `${…}` is refused unless the field lists its spelling too
ENV_COLON = _env_syntax(rf"\$\{{(?:env:(?P<var>{_NAME})|[^}}]*)\}}", plain="${env:%s}")
# `{env:VAR}`
BRACE_ENV = _env_syntax(rf"\{{env:(?:(?P<var>{_NAME})|[^}}]+)\}}", plain="{env:%s}")
# `$VAR`, read and never written: `$VAR` before a letter would name another variable.
# Every host that reads it reads `${VAR}` too
DOLLAR_BARE = _env_syntax(rf"\$(?P<var>{_IDENTIFIER})")
# `\${` for a literal `${`, beside a `${…}` spelling. It covers literals only: a host
# that also unescapes defaults, as Augment does, must refuse `\${` in `default_ok`
BACKSLASH_ESCAPE = RefSyntax(
    re.compile(r"\\\$\{"),
    read=lambda match: Lit(text="${"),
    write=lambda part: (
        part.text.replace("${", "\\${") if isinstance(part, Lit) else None
    ),
)


def _directory(text: str, name: Literal["project", "home"]) -> RefSyntax:
    """A fixed text for a directory, listed before any `${VAR}` that matches it too."""
    part = DirRef(dir=name)
    return RefSyntax(
        re.compile(re.escape(text)),
        read=lambda match: part,
        write=lambda written: text if written == part else None,
    )


# The directories as VS Code, Cursor and Augment spell them
WORKSPACE_FOLDER = _directory("${workspaceFolder}", "project")
USER_HOME = _directory("${userHome}", "home")


def syntax_of(refs: Sequence[RefSyntax]) -> Syntax:
    """The `Syntax` of a field that reads `refs`: it carries what reads back the same.

    A host that needs less narrows it with `dataclasses.replace`.
    """

    def reads_back(*parts: Part) -> bool:
        return _scan(refs, _spell(refs, parts)) == parts

    # A literal can also spoil the reference after it, as `${X:-` or a final `\` do
    followers = [
        (part,)
        for part in (EnvRef(var="A"), DirRef(dir="project"), DirRef(dir="home"))
        if reads_back(part)
    ]
    # Reading and planning an entry ask about each of its strings several times
    memo = lru_cache(maxsize=4096)
    return Syntax(
        env=reads_back(EnvRef(var="A")),
        env_default=reads_back(EnvRef(var="A", default="d")),
        dir_var=lambda name: reads_back(DirRef(dir=name)),
        host_refs=lambda host, expr: reads_back(HostRef(host=host, expr=expr)),
        var_ok=memo(lambda var: reads_back(EnvRef(var=var))),
        default_ok=memo(lambda default: reads_back(EnvRef(var="A", default=default))),
        lit_ok=memo(
            lambda text: all(
                reads_back(Lit(text=text), *follower) for follower in [(), *followers]
            )
        ),
    )


def print_value(refs: Sequence[RefSyntax], value: Value) -> str:
    """The text of a value the field carries; the first spelling that has a part wins.

    Raises `ValueError` on a reference that no spelling has: `carry` comes first.
    """
    text = _spell(refs, value)
    if text is None:
        raise ValueError("the field cannot spell this value; carry it first")
    return text


def parse_value(syntax: Syntax, refs: Sequence[RefSyntax], text: str) -> Value | None:
    """The value of a field's text, or `None` when the field carries no such value."""
    value = _scan(refs, text)
    return value if value is not None and carry(syntax, value).value == value else None


def _spell(refs: Sequence[RefSyntax], value: Iterable[Part]) -> str | None:
    texts = []
    for part in value:
        written = (text for ref in refs if (text := ref.write(part)) is not None)
        text = next(written, part.text if isinstance(part, Lit) else None)
        if text is None:
            return None
        texts.append(text)
    return "".join(texts)


def _scan(refs: Sequence[RefSyntax], text: str | None) -> Value | None:
    """The parts of a text as the host reads it, from left to right.

    Where several spellings match at one place, the first that reads a part wins.
    """
    if text is None:
        return None
    parts: list[Part] = []
    at = 0
    while found := [(ref, m) for ref in refs if (m := ref.pattern.search(text, at))]:
        start = min(match.start() for _, match in found)
        here = [(ref, match) for ref, match in found if match.start() == start]
        read = ((ref.read(match), match.end()) for ref, match in here)
        part, end = next((r for r in read if r[0] is not None), (None, at))
        if part is None:
            return None
        parts += [Lit(text=text[at:start]), part]
        at = end
    parts.append(Lit(text=text[at:]))
    return normalize(parts)
