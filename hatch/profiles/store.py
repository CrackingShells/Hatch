"""Profile files: one TOML file per profile, holding servers in the IR's words.

A file either loads whole or gives an error, and what is written is canonical:
equal profiles give the same bytes. The format is
`__reports__/future_direction/04-profile_format_v0.md`.

Nothing here writes a file: what `dump` gives goes through `BatchWriter`, like
every other write of a command.
"""

import os
import re
import tomllib
from collections.abc import Iterator, Mapping
from datetime import date, time
from math import isfinite
from pathlib import Path
from typing import Any

import tomli_w
from pydantic import BaseModel, ValidationError

from hatch.files.toml import dump_key, holds_null
from hatch.ir.types import (
    ALL,
    ConceptLoss,
    Failed,
    Frozen,
    FrozenMap,
    HostId,
    Location,
    MapAt,
    OAuth,
    ProfilePath,
    ProfileRef,
    Refusal,
    Remote,
    ServerSpec,
    Stdio,
    Value,
)
from hatch.profiles.value_syntax import SURROGATE, ValueSyntaxError, parse, render

SCHEMA = 1
_SUFFIX = ".toml"
_LAYOUT = MapAt(pointer=("servers",), dialect="profile")
# Lowercase, so that no two names are one file where the file system ignores case
_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}")

# Where a value sits in a file: its keys, and its indexes in arrays
type _KeyPath = tuple[str | int, ...]


def profiles_dir(flag: str | None, env: Mapping[str, str]) -> Path | Refusal:
    """Where profiles are looked up by name: `--profiles-dir` if given."""
    chosen = flag or env.get("HATCH_PROFILES_DIR") or "~/.hatch/profiles"
    try:
        return Path(chosen).expanduser().absolute()
    except RuntimeError:
        return Refusal(reason=f"the home directory in '{chosen}' cannot be found")


def resolve(text: str, cwd: Path) -> ProfileRef | ProfilePath | Refusal:
    """The profile a text means: a file if it has a `/` or ends in `.toml`, or a name.

    `cwd` is an absolute directory: `-C`, or where the command runs.
    """
    if "/" in text or text.endswith(_SUFFIX):
        return ProfilePath(path=cwd / text)
    if text == ALL or text in HostId:
        return Refusal(reason=f"'{text}' names a host, not a profile")
    if not _NAME.fullmatch(text):
        return Refusal(
            reason=f"'{text}' is no profile name: one has up to 64 of a-z, 0-9, '_' "
            "and '-', and starts with a letter or a digit"
        )
    return ProfileRef(name=text)


def locate(profile: ProfileRef | ProfilePath, directory: Path) -> Location:
    """The file of a profile, there or not; `directory` is where names are looked up."""
    if isinstance(profile, ProfilePath):
        path = profile.path
    else:
        path = directory / f"{profile.name}{_SUFFIX}"
    return Location(
        path=path, format="toml", layouts=(_LAYOUT,), default_layout=_LAYOUT
    )


def list_profiles(directory: Path) -> tuple[ProfileRef, ...]:
    """The profiles of the directory, by name; a file that no name reaches is not one."""
    files = directory.glob(f"*{_SUFFIX}")
    names = sorted(path.stem for path in files if path.is_file())
    found = (resolve(name, directory) for name in names)
    return tuple(profile for profile in found if isinstance(profile, ProfileRef))


def rename_profile(
    directory: Path, old: ProfileRef, new: ProfileRef
) -> Path | Refusal | Failed:
    """Give a profile's file another name, and say where it is now.

    A file that another program puts at the new name during the call is lost: no
    portable call renames a file only where there is none.
    """
    source, target = locate(old, directory).path, locate(new, directory).path
    if os.path.lexists(target):
        return Refusal(reason=f"a profile '{new.name}' exists", place=new)
    try:
        return source.rename(target)
    except FileNotFoundError:
        return Failed(path=source, reason="does not exist")
    except OSError as error:
        return Failed(path=source, reason=f"cannot be renamed: {error.strerror}")


class LoadNote(Frozen):
    """A default someone wrote by hand. The profile reads the same without it.

    `key` is the TOML key path inside the server's table.
    """

    server: str
    key: str


class Profile(Frozen):
    """Servers by name. `notes` are about the file it was loaded from."""

    servers: FrozenMap[str, ServerSpec]
    notes: tuple[LoadNote, ...] = ()


class ProfileLoadError(Frozen):
    """Why a file is no profile.

    `key` is the TOML key path at fault, `None` when it is the file. `reason` is a
    predicate whose subject is that key or file ("is required"), and never quotes a
    value, which may be a secret.
    """

    path: Path
    key: str | None
    reason: str


def load(path: Path) -> Profile | ProfileLoadError:
    """Read a profile file; one that is not there is an error."""
    try:
        data = path.read_bytes()
    except FileNotFoundError:
        return ProfileLoadError(path=path, key=None, reason="does not exist")
    except OSError as error:
        reason = f"cannot be read: {error.strerror}"
        return ProfileLoadError(path=path, key=None, reason=reason)
    return loads(data, path)


def loads(data: bytes, path: Path) -> Profile | ProfileLoadError:
    """The profile these bytes of the file at `path` hold, or the first error.

    For a caller that keeps the bytes, as `BatchWriter.write` needs them.
    """
    try:
        # Some editors start a file with a BOM
        document = tomllib.loads(data.decode("utf-8-sig"))
        return _profile(document)
    except _Invalid as error:
        key = _dotted(error.key) if error.key else None
        return ProfileLoadError(path=path, key=key, reason=error.reason)
    except UnicodeDecodeError:
        reason = "is not UTF-8 text"
    except (ValueError, RecursionError) as error:
        reason = f"is not valid TOML: {error}"
    return ProfileLoadError(path=path, key=None, reason=reason)


def dump(profile: Profile) -> bytes | Refusal:
    """The canonical bytes of a profile, or which server TOML cannot hold.

    A JSON host file can hold half a character (`"\\ud800"`), and no UTF-8 file can.

    TOML has no null: the keys `drop_nulls` drops are not written. Call it first
    to tell the user which.
    """
    document: dict[str, Any] = {"schema": SCHEMA}
    if profile.servers:
        document["servers"] = {
            name: _table(drop_nulls(spec)[0])
            for name, spec in sorted(profile.servers.items())
        }
    try:
        return tomli_w.dumps(document).encode()
    except UnicodeEncodeError:
        # Not passed on: the error holds the whole text
        pass
    at = _invalid_text(document, ())
    # Escaped, because a key can be the text at fault
    name, key = (
        text.encode(errors="backslashreplace").decode()
        for text in (str(at[1]), _dotted(at))
    )
    return Refusal(
        reason=f"`{key}` holds a character that is not valid Unicode", name=name
    )


def _invalid_text(value: Any, at: _KeyPath) -> _KeyPath | None:
    """Where the first text that is not valid Unicode is, a key or a value."""
    if isinstance(value, str):
        return at if SURROGATE.search(value) else None
    if isinstance(value, Mapping):
        items = value.items()
    else:
        items = enumerate(value) if isinstance(value, list) else ()
    for key, item in items:
        below = (*at, key)
        if isinstance(key, str) and SURROGATE.search(key):
            return below
        if found := _invalid_text(item, below):
            return found
    return None


def drop_nulls(spec: ServerSpec) -> tuple[ServerSpec, tuple[ConceptLoss, ...]]:
    """The server as a profile can hold it, and the bag keys that it loses.

    A null takes the innermost key that holds it along, which for one inside an
    array is the array's own.
    """
    lost: list[ConceptLoss] = []

    def kept(table: Mapping[str, Any], path: tuple[str, ...]) -> dict[str, Any]:
        result = {}
        for key, value in table.items():
            if isinstance(value, Mapping):
                result[key] = kept(value, (*path, key))
            elif holds_null(value):
                reason = "a profile cannot hold a null"
                lost.append(ConceptLoss(concept=dump_key((*path, key)), reason=reason))
            else:
                result[key] = value
        return result

    bags = kept(spec.extensions, ("extensions",))
    if not lost:
        return spec, ()
    fields = dict(spec) | {"extensions": bags}
    return ServerSpec.model_validate(fields), tuple(lost)


class _Invalid(Exception):
    """What is wrong in a file, and at which key."""

    def __init__(self, key: _KeyPath, reason: str):
        self.key, self.reason = key, reason


def _dotted(path: _KeyPath) -> str:
    """A key path as TOML writes it, with `[0]` for the first item of an array."""
    parts = [f"[{p}]" if isinstance(p, int) else f".{dump_key((p,))}" for p in path]
    return "".join(parts).removeprefix(".")


def _profile(document: dict[str, Any]) -> Profile:
    # Before the other keys, which a newer schema may add to
    if "schema" not in document:
        raise _Invalid(("schema",), "is required")
    schema = document["schema"]
    if type(schema) is not int:
        raise _Invalid(("schema",), "should be an integer")
    if schema != SCHEMA:
        reason = f"is {schema}, and this Hatch reads only {SCHEMA}"
        raise _Invalid(("schema",), reason)
    for key in document:
        if key not in ("schema", "servers"):
            raise _Invalid((key,), "is an unknown key")

    servers, notes = {}, []
    for name, raw in _as_table(document.get("servers", {}), ("servers",)).items():
        spec = _server(raw, ("servers", name))
        servers[name] = spec
        notes += [
            LoadNote(server=name, key=_dotted(key))
            for key in _unwritten(raw, _table(spec))
        ]
    return Profile(servers=servers, notes=tuple(notes))


def _as_table(raw: Any, at: _KeyPath) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise _Invalid(at, "should be a table")
    return raw


def _server(raw: Any, at: _KeyPath) -> ServerSpec:
    """The server of one table: checked here, and by the types of the IR."""
    table = _as_table(raw, at)
    if "command" in table and "url" in table:
        raise _Invalid(at, "has both `command` and `url`: a server has one of them")
    if "command" not in table and "url" not in table:
        raise _Invalid(at, "has neither `command` nor `url`: a server has one of them")
    stdio = "command" in table
    own, other = (Stdio, Remote) if stdio else (Remote, Stdio)

    transport: dict[str, Any] = {"kind": own.model_fields["kind"].default}
    fields: dict[str, Any] = {"transport": transport}
    for key, value in table.items():
        if key in ("kind", "transport"):
            raise _Invalid((*at, key), "is an unknown key")
        if key in own.model_fields:
            transport[key] = value
        elif key in other.model_fields:
            needed = "url" if stdio else "command"
            raise _Invalid((*at, key), f"is only for a server with a `{needed}`")
        else:
            fields[key] = value
    transport |= _values(own, transport, at)
    if isinstance(oauth := fields.get("oauth"), dict):
        fields["oauth"] = oauth | _values(OAuth, oauth, (*at, "oauth"))
    bags = (*at, "extensions")
    for host, bag in _as_table(fields.get("extensions", {}), bags).items():
        if host not in HostId:
            raise _Invalid((*bags, host), "is an unknown host")
        _check_json(_as_table(bag, (*bags, host)), (*bags, host))

    try:
        return ServerSpec.model_validate(fields)
    except ValidationError as error:
        raise _first_invalid(error, table, at) from None


def _values(
    block: type[BaseModel], table: dict[str, Any], at: _KeyPath
) -> dict[str, Any]:
    """The fields of a table that hold template strings, parsed."""
    return {
        key: read(table[key], (*at, key))
        for key, field in block.model_fields.items()
        if key in table and (read := _READERS.get(field.annotation))
    }


def _value(raw: Any, at: _KeyPath) -> Value:
    if not isinstance(raw, str):
        raise _Invalid(at, "should be a string")
    value = parse(raw)
    if isinstance(value, ValueSyntaxError):
        # In the file the string may be longer: an escape is one character here
        where = f"character {value.offset + 1} of the string it means"
        raise _Invalid(at, f"holds {value.reason} ({where})")
    return value


def _value_list(raw: Any, at: _KeyPath) -> list[Value]:
    if not isinstance(raw, list):
        raise _Invalid(at, "should be an array")
    return [_value(item, (*at, index)) for index, item in enumerate(raw)]


def _value_table(raw: Any, at: _KeyPath) -> dict[str, Value]:
    return {key: _value(item, (*at, key)) for key, item in _as_table(raw, at).items()}


# By the type of a field: how a file's raw value is read, and how it is written
_READERS = {
    Value: _value,
    Value | None: _value,
    tuple[Value, ...]: _value_list,
    FrozenMap[str, Value]: _value_table,
}
_WRITERS = {
    Value: render,
    Value | None: render,
    tuple[Value, ...]: lambda values: [render(value) for value in values],
    FrozenMap[str, Value]: lambda values: {k: render(v) for k, v in values.items()},
}


def _check_json(raw: Any, at: _KeyPath) -> None:
    """Refuse the values of a bag that TOML has and JSON does not."""
    if isinstance(raw, dict):
        for key, value in raw.items():
            _check_json(value, (*at, key))
    elif isinstance(raw, list):
        for index, item in enumerate(raw):
            _check_json(item, (*at, index))
    elif isinstance(raw, date | time):
        raise _Invalid(at, "is a date or time, which JSON does not have")
    elif isinstance(raw, float) and not isfinite(raw):
        raise _Invalid(at, "is nan or inf, which JSON does not have")


# What TOML calls the type an IR error asks for, by the start of the error's type
_TOML_TYPES = {
    "bool": "a boolean",
    "dict": "a table",
    "int": "an integer",
    "model": "a table",
    "string": "a string",
    "tuple": "an array",
}


def _first_invalid(error: ValidationError, table: Any, at: _KeyPath) -> _Invalid:
    """What the IR's types refuse, at its key in the file.

    `loc` also names the types tried, which are no keys of the file. For a union,
    the error found deepest is of the type that was meant.
    """
    found: dict[_KeyPath, list[str]] = {}
    for detail in error.errors(include_input=False, include_url=False):
        node, key = table, []
        for part in detail["loc"]:
            if isinstance(node, dict) and part in node:
                node = node[part]
            elif isinstance(node, list) and isinstance(part, int):
                node = node[part]
            else:
                continue
            key.append(part)
        match detail["type"]:
            case "missing":
                key.append(detail["loc"][-1])
                reason = "is required"
            case "extra_forbidden":
                reason = "is an unknown key"
            case kind:
                wanted = _TOML_TYPES.get(kind.removesuffix("_type"))
                reason = (
                    f"should be {wanted}"
                    if wanted
                    else detail["msg"].removeprefix("Input ")
                )
        found.setdefault((*at, *key), []).append(reason)
    key = max(found, key=len)
    first, *others = found[key]
    return _Invalid(
        key, " or ".join([first, *(o.removeprefix("should be ") for o in others)])
    )


def _table(block: BaseModel) -> dict[str, Any]:
    """The TOML table of a server, or of a block of it, without its defaults."""
    table: dict[str, Any] = {}
    for key, field in type(block).model_fields.items():
        value = getattr(block, key)
        if key == "kind" or value == field.default:
            continue
        if key == "transport":
            table |= _table(value)
        elif isinstance(value, BaseModel):
            table[key] = _table(value)
        else:
            write = _WRITERS.get(field.annotation)
            table[key] = _sorted(write(value) if write else value)
    return table


def _sorted(value: Any) -> Any:
    """The same value with every table in it in the order of its keys."""
    if isinstance(value, Mapping):
        return {key: _sorted(value[key]) for key in sorted(value)}
    if isinstance(value, list | tuple):
        return [_sorted(item) for item in value]
    return value


def _unwritten(raw: dict[str, Any], table: dict[str, Any]) -> Iterator[_KeyPath]:
    """The keys of a table that Hatch does not write, because they are defaults."""
    for key, value in raw.items():
        if key not in table:
            yield (key,)
        elif isinstance(value, dict):
            yield from ((key, *below) for below in _unwritten(value, table[key]))
