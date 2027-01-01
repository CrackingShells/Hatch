"""What the codecs share: entries as tables of fields, read and written key by key.

A codec lists the `FieldMap`s of each transport its host has, by the transport as
the host shows it (`stdio`, `http`…), and an `EntryRule` for what is no field. From
these two, `decode_entry` and `encode_entry` read and write an entry, and
`carriage_of` says what the host keeps, so a plan and the write it leads to agree.

Native keys are dotted paths: `oauth.clientId` is `clientId` in the table `oauth`.
A key that is no field rides in the host's bag under its path and is written back.

A host whose entry has another shape (two concepts in one array, one key whose
meaning depends on another) rewrites it to such a table before `decode_entry` and
back after `encode_entry`. A concept it cannot hold because of another concept
goes in `refused` of `encode_entry`, never in a `carry`, which sees one value.
"""

from collections.abc import Callable, Collection, Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Any, NamedTuple

from pydantic import BaseModel, ValidationError

from hatch.files.toml import holds_null
from hatch.ir.move import (
    BAGS,
    TRANSPORT,
    UNSET,
    Carriage,
    concepts_of,
    spec_from,
    transport_path,
    universe_of,
)
from hatch.ir.template import (
    RefSyntax,
    Syntax,
    carry,
    parse_value,
    print_value,
    syntax_of,
)
from hatch.ir.types import (
    ConceptLoss,
    ConceptPath,
    Encoded,
    HostId,
    Inexpressible,
    OAuth,
    ServerSpec,
    Undecodable,
    Value,
    equal_as_json,
)

_BLOCK = "oauth"
# The concepts inside the block, each with the value that means it is unset
_IN_BLOCK = {f"{_BLOCK}.{k}": info.default for k, info in OAuth.model_fields.items()}
_REQUIRED = universe_of().required


class Carried(NamedTuple):
    """What a field keeps of a value, `UNSET` for nothing, and why if it differs.

    A reason never quotes literal text or a default, which may be secret.
    """

    value: Any
    reasons: tuple[str, ...] = ()


class Read(NamedTuple):
    """What a native value says: its IR value, and the rest, kept in the bag.

    The rest is what the host accepts and the IR has no place for, such as a
    timeout that is no whole number of milliseconds. It keeps the native key.

    With `shadows`, the rest is the concept's own value, in a form the IR cannot
    hold: a later key for the concept is not read in its place.
    """

    value: Any = UNSET
    rest: Any = UNSET
    shadows: bool = False


def _keep(key: str, value: Any) -> Carried:
    return Carried(value)


def _no_join(native: Any, rest: Any) -> None:
    return None


def join_tables(native: Mapping[str, Any], rest: Mapping[str, Any]) -> Any | None:
    """A `join` for a table: both sets of keys, if they share none."""
    return None if native.keys() & rest.keys() else {**native, **rest}


@dataclass(frozen=True)
class FieldMap:
    """One native key and the concept it holds.

    With `keyed`, the concept is a map (`transport.env`, `transport.headers`),
    `carry` is asked for one of its keys at a time, and the reader and writer take
    the whole map; otherwise `carry`'s key is empty.

    `carry` says what the key keeps of a value, and must keep that unchanged when
    asked again. `write` takes only what `carry` kept, and `read` must give it
    back. `read` gives `None` for a native value the host would reject; arrays and
    tables may be lists or tuples, dicts or `Mapping`s. `join`
    puts the rest of a `Read` back beside what `write` gave, or gives `None` when
    both cannot stand: the IR's value then wins, and the rest is a stated loss.

    Several fields may hold one concept. A value goes to the first that keeps it as
    it is, else to the first that keeps anything. On read, the first that is there
    wins, and the others stay in the bag; maps are merged, and the first wins for
    each name. So list first the key the host itself prefers. A map that is not
    first needs a `join`, for the names that it alone has are read from it.
    """

    native: str
    concept: ConceptPath
    read: Callable[[Any], Read | None]
    write: Callable[[Any], Any]
    carry: Callable[[str, Any], Carried] = _keep
    join: Callable[[Any, Any], Any | None] = _no_join
    keyed: bool = False


type Fields = Mapping[str, Sequence[FieldMap]]


@dataclass(frozen=True)
class EntryRule:
    """What an entry has beside its fields: its transport, and its bag.

    `shown` gives each transport of the IR (`stdio` or a remote protocol) as the
    host shows it; one it lacks is absent. `detect` tells a native entry's
    transport, `None` when the host would reject it. `writes` are the constant keys
    that tell it, per transport. `reserved` lists the other keys that are neither a
    field nor for the bag: those that `detect` reads for the transport alone, and
    those the codec handles itself.

    `oauth_table` is the table that holds the OAuth fields, for a host where it can
    be there with nothing set. Without it, such an OAuth block is a stated loss, as
    it is under a transport with no field in the table.

    `refuse_bag` gives the reason why the host cannot keep a bag value, if any.
    """

    host: HostId
    shown: Mapping[str, str]
    detect: Callable[[Mapping[str, Any]], str | None]
    writes: Mapping[str, Mapping[str, Any]] = field(default_factory=dict)
    reserved: frozenset[str] = frozenset()
    oauth_table: str | None = None
    refuse_bag: Callable[[Any], str | None] = lambda value: None

    def owns(self, key: str) -> bool:
        """Whether the key is the codec's own business, no field and no bag key."""
        return key in self.reserved or any(key in w for w in self.writes.values())


def detect_by(
    label: str | None, labels: Mapping[str, str], unlabelled: str | None
) -> Callable[[Mapping[str, Any]], str | None]:
    """A `detect` by the key `label`; without it, `command` is stdio and `url` remote.

    `unlabelled` is the transport of a `url` without a label, if the host takes one.
    """

    def detect(native: Mapping[str, Any]) -> str | None:
        if label in native:
            value = native[label]
            return labels.get(value) if isinstance(value, str) else None
        if "command" in native:
            return "stdio"
        return unlabelled if "url" in native else None

    return detect


def refuse_null(value: Any) -> str | None:
    """A `refuse_bag` for a host whose file is TOML, which has no null."""
    return "a TOML file has no null" if holds_null(value) else None


def text(
    native: str,
    concept: ConceptPath,
    refs: Sequence[RefSyntax] = (),
    *,
    syntax: Syntax | None = None,
    home_var: str = "HOME",
) -> FieldMap:
    """A string holding a `Value`, with the references the host expands in it.

    `syntax` replaces `syntax_of(refs)` for a host that takes less. `home_var` is
    the variable of the home directory on the platform.
    """
    carry_text, parse, spell = _spelling(refs, syntax, home_var)

    def read(native: Any) -> Read | None:
        value = parse(native)
        return None if value is None else Read(value)

    return FieldMap(native, concept, read, spell, lambda _, value: carry_text(value))


def text_list(
    native: str,
    concept: ConceptPath,
    refs: Sequence[RefSyntax] = (),
    *,
    syntax: Syntax | None = None,
    home_var: str = "HOME",
) -> FieldMap:
    """An array of strings, each a `Value`, as `args` is. One lost item loses all."""
    carry_text, parse, spell = _spelling(refs, syntax, home_var)

    def read(native: Any) -> Read | None:
        if not isinstance(native, list | tuple):
            return None
        values = tuple(parse(item) for item in native)
        return None if None in values else Read(values)

    def carry_all(key: str, values: tuple[Value, ...]) -> Carried:
        items = [carry_text(value) for value in values]
        reasons = tuple(dict.fromkeys(r for item in items for r in item.reasons))
        kept = tuple(item.value for item in items)
        return Carried(UNSET if UNSET in kept else kept, reasons)

    return FieldMap(
        native, concept, read, lambda values: [spell(v) for v in values], carry_all
    )


def text_table(
    native: str,
    concept: ConceptPath,
    refs: Sequence[RefSyntax] = (),
    *,
    syntax: Syntax | None = None,
    home_var: str = "HOME",
) -> FieldMap:
    """A table of strings, each a `Value`: environment variables or headers."""
    carry_text, parse, spell = _spelling(refs, syntax, home_var)

    def read(native: Any) -> Read | None:
        if not isinstance(native, Mapping):
            return None
        values = {key: parse(item) for key, item in native.items()}
        return None if None in values.values() else Read(values)

    return FieldMap(
        native,
        concept,
        read,
        lambda values: {key: spell(value) for key, value in values.items()},
        lambda _, value: carry_text(value),
        join_tables,
        keyed=True,
    )


def _spelling(refs: Sequence[RefSyntax], syntax: Syntax | None, home_var: str) -> tuple[
    Callable[[Value], Carried],
    Callable[[Any], Value | None],
    Callable[[Value], str],
]:
    """`carry`, `parse_value` and `print_value` for one string of a field."""
    taken = syntax or syntax_of(refs)

    def carry_text(value: Value) -> Carried:
        result = carry(taken, value, home_var)
        return Carried(UNSET if result.value is None else result.value, result.reasons)

    def parse(native: Any) -> Value | None:
        return parse_value(taken, refs, native) if isinstance(native, str) else None

    return carry_text, parse, lambda value: print_value(refs, value)


def flag(native: str, concept: ConceptPath, *, inverted: bool = False) -> FieldMap:
    """A boolean; `inverted` when the host names the opposite, as `disabled` does."""
    return FieldMap(
        native,
        concept,
        lambda value: Read(value is not inverted) if isinstance(value, bool) else None,
        lambda value: value is not inverted,
    )


def whole(native: str, concept: ConceptPath) -> FieldMap:
    """An integer, for a host that takes no other number there, as a port is."""
    return FieldMap(
        native,
        concept,
        lambda value: Read(value) if type(value) is int else None,
        lambda value: value,
    )


def milliseconds(native: str, concept: ConceptPath) -> FieldMap:
    """A timeout the host takes as any number of ms; a fraction stays in the bag."""

    def read(value: Any) -> Read | None:
        if type(value) is float:
            whole_ms = value.is_integer()
            return Read(int(value)) if whole_ms else Read(rest=value, shadows=True)
        return Read(value) if type(value) is int else None

    return FieldMap(native, concept, read, lambda value: value)


def seconds(native: str, concept: ConceptPath) -> FieldMap:
    """A timeout in seconds; one that is no whole number of ms stays in the bag.

    So does one so long that a float no longer tells its milliseconds apart.
    """
    longest = 2**53

    def write(ms: int) -> int | float:
        return ms // 1000 if ms % 1000 == 0 else ms / 1000

    def read(value: Any) -> Read | None:
        if type(value) not in (int, float) or value != value:
            return None
        # First, for a huge number cannot be multiplied or rounded
        if abs(value) < longest // 1000:
            ms = round(value * 1000)
            if write(ms) == value:
                return Read(ms)
        return Read(rest=value, shadows=True)

    def carry_ms(key: str, ms: int) -> Carried:
        if abs(ms) < longest and read(write(ms)) == Read(ms):
            return Carried(ms)
        return Carried(UNSET, ("the host cannot write a timeout this long",))

    return FieldMap(native, concept, read, write, carry_ms)


def names(native: str, concept: ConceptPath) -> FieldMap:
    """An array of names: tools or scopes."""

    def read(value: Any) -> Read | None:
        listed = isinstance(value, list | tuple)
        return Read(tuple(value)) if listed and _all_text(value) else None

    def carry_names(key: str, value: Any) -> Carried:
        if isinstance(value, str):  # every tool, `"*"`
            return Carried(UNSET, ("the host takes names here, not every tool",))
        return Carried(value)

    return FieldMap(native, concept, read, list, carry_names)


def words(native: str, concept: ConceptPath) -> FieldMap:
    """Names in one string, separated by spaces, as some hosts write scopes."""

    def carry_words(key: str, value: tuple[str, ...]) -> Carried:
        if all(name.split() == [name] for name in value):
            return Carried(value)
        return Carried(UNSET, ("the host separates these names by spaces",))

    return FieldMap(
        native,
        concept,
        lambda value: Read(tuple(value.split())) if isinstance(value, str) else None,
        " ".join,
        carry_words,
    )


def _all_text(items: Sequence[Any]) -> bool:
    return all(isinstance(item, str) for item in items)


def carriage_of(fields: Fields, rule: EntryRule) -> Carriage:
    """What the host keeps of a server, by the same fields `encode_entry` writes."""

    # A move asks about each value several times. Bag values stay out: as keys of a
    # cache, `True` and `1` would be one value
    @lru_cache(maxsize=4096)
    def kept(transport: Any, concept: ConceptPath, value: Any) -> Any:
        return _carry(fields, rule, transport, concept, value)[1].value

    def concept_kept(transport: Any, concept: ConceptPath, value: Any) -> Any:
        ask = kept.__wrapped__ if concept.startswith(BAGS) else kept
        return ask(transport, concept, value)

    return Carriage(
        transport=lambda transport: rule.shown.get(transport, UNSET),
        concept=concept_kept,
    )


def decode_entry(
    fields: Fields, rule: EntryRule, name: str, native: Any
) -> ServerSpec | Undecodable:
    """Read a native entry; what is no field goes to the host's bag."""

    def fail(reason: str) -> Undecodable:
        return Undecodable(name=name, raw=native, reason=reason)

    if not isinstance(native, Mapping):
        return fail("the entry is not a table")
    transport = rule.detect(native)
    if transport not in fields:
        return fail("the entry has no transport the host knows")
    own = fields[transport]
    tables = _tables(own)
    flat: dict[str, Any] = {}
    for path, value in _leaves(native, tables):
        if value is UNSET:
            return fail(f"the key '{path}' has a dot, and reads as another key")
        flat[path] = value

    entry = _read_fields(own, flat)
    if isinstance(entry, str):
        return fail(entry)
    concepts, bag = entry
    natives = {f.native for f in own}
    bag |= {k: v for k, v in flat.items() if k not in natives and not rule.owns(k)}
    concepts = _read_block(own, rule, native, concepts, bag)
    concepts |= {f"{BAGS}{rule.host}.{key}": value for key, value in bag.items()}
    try:
        return spec_from(ServerSpec, {TRANSPORT: transport, **concepts})
    except ValidationError as error:
        return fail(_invalid(own, error))


def _read_fields(
    own: Sequence[FieldMap], flat: Mapping[str, Any]
) -> tuple[dict[ConceptPath, Any], dict[str, Any]] | str:
    """What the fields read: the concepts, and what goes to the bag under their keys.

    Or the reason why the host would reject the entry, or the bag could not hold it.
    """
    concepts: dict[ConceptPath, Any] = {}
    bag: dict[str, Any] = {}
    taken: set[ConceptPath] = set()
    for field_map in own:
        key = field_map.native
        if key not in flat:
            continue
        read = _read(field_map, flat[key])
        if read is None:
            return f"the value of '{key}' cannot be read"
        given = _given(field_map, read)
        shadowed = given.keys() & taken
        left = read.rest
        if shadowed and field_map.keyed:
            names = {n: v for n, v in read.value.items() if _of(field_map, n) in taken}
            left = _unread(field_map, names, read.rest)
            if left is None:
                return f"'{key}' sets a name that another key sets"
        elif shadowed:
            left = flat[key]
        if left is not UNSET:
            bag[key] = left
        concepts |= {path: v for path, v in given.items() if path not in shadowed}
        taken |= given.keys() | ({field_map.concept} if read.shadows else set())
    return concepts, bag


def _read_block(
    own: Sequence[FieldMap],
    rule: EntryRule,
    native: Mapping[str, Any],
    concepts: Mapping[ConceptPath, Any],
    bag: Mapping[str, Any],
) -> dict[ConceptPath, Any]:
    """The concepts, with an OAuth block only if the entry has one.

    An OAuth field at its default makes none. The table does, if nothing in it says
    that it is there for something else.
    """
    found = {
        path: value
        for path, value in concepts.items()
        if path not in _IN_BLOCK or value != _IN_BLOCK[path]
    }
    table, tables = rule.oauth_table, _tables(own)
    inside = _at(native, tables, table) if table in tables else UNSET
    if isinstance(inside, Mapping):
        block = {f.native for f in own if f.concept in _IN_BLOCK} - bag.keys()
        if all(f"{table}.{key}" in block for key in inside):
            found[_BLOCK] = OAuth()
    return found


def encode_entry(
    fields: Fields,
    rule: EntryRule,
    spec: ServerSpec,
    refused: Mapping[ConceptPath, str] | None = None,
) -> Encoded | Inexpressible:
    """Write a spec as a native entry, stating each concept it loses.

    `refused` gives the concepts the host cannot hold beside others of this spec,
    each with the reason.
    """
    concepts = concepts_of(spec)
    source = concepts.pop(TRANSPORT)
    transport = rule.shown.get(source, UNSET)
    lost: dict[ConceptPath, str] = {}
    if transport is UNSET:
        lost[TRANSPORT] = f"the host has no '{source}' transport"
    elif transport != source:
        reason = f"the host shows '{source}' as '{transport}'"
        lost[transport_path(source, transport)] = reason

    plain, bag, changed = _keep_concepts(
        fields, rule, transport, concepts, refused or {}
    )
    lost |= changed
    if _REQUIRED & concepts.keys() - {field_map.concept for field_map in plain}:
        return Inexpressible(losses=_losses(lost))

    own = fields[transport]
    tables = _tables(own)
    native: dict[str, Any] = {}
    for key, value in rule.writes.get(transport, {}).items():
        _put(native, tables, key, value)
    for field_map, value in plain.items():
        _put(native, tables, field_map.native, field_map.write(value))
    for key, reason in _write_bag(native, own, plain, bag).items():
        lost[f"{BAGS}{rule.host}.{key}"] = reason
    if _BLOCK in concepts.keys() - lost.keys():
        if not _write_block(native, own, rule, plain):
            lost[_BLOCK] = "the host cannot write an OAuth block with nothing set"
    return Encoded(native=native, losses=_losses(lost))


def _keep_concepts(
    fields: Fields,
    rule: EntryRule,
    transport: Any,
    concepts: Mapping[ConceptPath, Any],
    refused: Mapping[ConceptPath, str],
) -> tuple[dict[FieldMap, Any], dict[str, Any], dict[ConceptPath, str]]:
    """What the host keeps: the value of each field, and its bag.

    Then the concepts it drops or changes, each with the reason.
    """
    plain: dict[FieldMap, Any] = {}
    bag: dict[str, Any] = {}
    lost: dict[ConceptPath, str] = {}
    for concept, value in concepts.items():
        field_map, kept = _carry(fields, rule, transport, concept, value)
        if concept in refused:
            kept = Carried(UNSET, (refused[concept],))
        if not equal_as_json(kept.value, value):
            reason = "; ".join(kept.reasons) or "the host does not keep it as it is"
            lost[concept] = reason
        if kept.value is UNSET:
            continue
        if concept.startswith(BAGS):
            bag[concept.split(".", 2)[2]] = kept.value
        elif field_map and field_map.keyed:
            name = concept.removeprefix(f"{field_map.concept}.")
            plain.setdefault(field_map, {})[name] = kept.value
        elif field_map:
            plain[field_map] = kept.value
    return plain, bag, lost


def _write_block(
    native: dict[str, Any],
    own: Sequence[FieldMap],
    rule: EntryRule,
    plain: Mapping[FieldMap, Any],
) -> bool:
    """Whether the entry has an OAuth block, its table added if no field brings it."""
    if any(field_map.concept in _IN_BLOCK for field_map in plain):
        return True
    table, tables = rule.oauth_table, _tables(own)
    if table not in tables or _at(native, tables, table) is not UNSET:
        return False
    _put(native, tables, table, {})
    return True


def _write_bag(
    native: dict[str, Any],
    own: Sequence[FieldMap],
    plain: Mapping[FieldMap, Any],
    bag: Mapping[str, Any],
) -> dict[str, str]:
    """Add the bag to an entry that has the settings `plain`.

    Gives the keys that cannot stand beside them, each with the reason.
    """
    tables = _tables(own)
    order = {f.native: at for at, f in enumerate(own)}
    # The place in `own` of the key that the host takes each concept from
    first = {
        path: order[f.native]
        for f, value in plain.items()
        for path in _given(f, Read(value))
    }
    lost: dict[str, str] = {}
    # A key that another shadows comes after it. One where a table can be comes
    # last: it stands only without the table
    for key in sorted(bag, key=lambda key: (key in tables, order.get(key, -1))):
        value, reason = bag[key], None
        written = _at(native, tables, key)
        if key in order:
            at, field_map = order[key], own[order[key]]
            read = _read(field_map, value)
            if any(first.get(path, at) >= at for path in _given(field_map, read)):
                reason = f"the host would read '{key}' as another setting"
            elif read.shadows and first.get(field_map.concept, at) > at:
                reason = f"the host would read '{key}' in place of another setting"
            elif written is not UNSET:
                value = field_map.join(written, value)
                if value is None:
                    reason = f"another setting of the entry is written as '{key}'"
            if read.shadows:
                first.setdefault(field_map.concept, at)
        elif written is not UNSET:
            reason = f"other settings of the entry are written in '{key}'"
        if reason is None:
            _put(native, tables, key, value)
        else:
            lost[key] = reason
    return lost


def _losses(lost: Mapping[ConceptPath, str]) -> tuple[ConceptLoss, ...]:
    return tuple(ConceptLoss(concept=c, reason=reason) for c, reason in lost.items())


def _carry(
    fields: Fields, rule: EntryRule, transport: Any, concept: ConceptPath, value: Any
) -> tuple[FieldMap | None, Carried]:
    """What the host keeps of one value under a transport it shows, and in which field.

    It depends on nothing else of the entry: `encode_entry` adds what does.
    """
    if transport is UNSET:
        return None, Carried(UNSET, ("the host has no such transport",))
    own = fields[transport]
    if concept.startswith(BAGS):
        return None, _carry_bag(fields, rule, transport, concept, value)
    if isinstance(value, BaseModel):  # the block, which its fields bring along
        held = any(f.concept.startswith(f"{concept}.") for f in own)
        return None, Carried(value) if held else _NO_FIELD
    tried = [
        (f, f.carry(concept.removeprefix(f.concept).removeprefix("."), value))
        for f in own
        if f.concept == concept or f.keyed and concept.startswith(f"{f.concept}.")
    ]
    for found in tried:
        if equal_as_json(found[1].value, value):
            return found
    for found in tried:
        if found[1].value is not UNSET:
            return found
    reasons = tuple(dict.fromkeys(r for _, kept in tried for r in kept.reasons))
    return None, Carried(UNSET, reasons) if tried else _NO_FIELD


_NO_FIELD = Carried(UNSET, ("the host has no such setting",))


def _carry_bag(
    fields: Fields, rule: EntryRule, transport: str, concept: ConceptPath, value: Any
) -> Carried:
    """What the host keeps of one bag key: the key as it is, or nothing."""
    _, host, key = concept.split(".", 2)
    if host != rule.host:
        return Carried(UNSET, (f"only '{host}' has this key",))
    own = fields[transport]
    tables = _tables(own)
    # Tables of every transport: one that this transport lacks is not opened
    known = {table for each in fields.values() for table in _tables(each)}
    reason = rule.refuse_bag(value)
    if rule.owns(key):
        reason = f"Hatch writes '{key}' itself"
    elif found := next((f for f in own if f.native == key), None):
        if not _reads_back(own, found, value):
            reason = f"'{key}' is a setting of the entry to this host"
    elif key in tables:
        if isinstance(value, Mapping):
            reason = f"'{key}' is a table of settings to this host"
    elif any(f.native == key for each in fields.values() for f in each) or (
        key == rule.oauth_table and not any(f.concept in _IN_BLOCK for f in own)
    ):
        reason = f"the host takes '{key}' only with another transport"
    elif _split(key, [*known, *(f.native for f in own)])[0] != _split(key, tables)[0]:
        reason = f"the host has no table for '{key}' in this entry"
    return Carried(value) if reason is None else Carried(UNSET, (reason,))


def _reads_back(own: Sequence[FieldMap], field_map: FieldMap, value: Any) -> bool:
    """Whether a bag value on a field's key can come back to the bag as it is.

    What the field reads from it can, if a field the host prefers may shadow it.
    """
    read = _read(field_map, value)
    if read is None:
        return False
    if read.value is UNSET:
        return equal_as_json(read.rest, value)
    shadowed = any(_overlap(f, field_map) for f in own[: own.index(field_map)])
    if not field_map.keyed:
        return shadowed
    unread = _unread(field_map, read.value, read.rest)
    return shadowed and equal_as_json(unread, value)


def _of(field_map: FieldMap, name: str) -> ConceptPath:
    return f"{field_map.concept}.{name}"


def _given(field_map: FieldMap, read: Read) -> dict[ConceptPath, Any]:
    """The concepts a field reads, each name of a map being one."""
    if read.value is UNSET:
        return {}
    if field_map.keyed:
        return {_of(field_map, name): value for name, value in read.value.items()}
    return {field_map.concept: read.value}


def _unread(field_map: FieldMap, names: Mapping[str, Any], rest: Any) -> Any | None:
    """The native value of a map's shadowed names and its rest, for the bag."""
    native = field_map.write(names)
    return native if rest is UNSET else field_map.join(native, rest)


def _overlap(one: FieldMap, other: FieldMap) -> bool:
    """Whether two fields may hold the same concept, such as one header of a map."""
    a, b = f"{one.concept}.", f"{other.concept}."
    return a.startswith(b) or b.startswith(a)


def _read(field_map: FieldMap, native: Any) -> Read | None:
    """`read`, where a map with no key is no value, as in the IR."""
    read = field_map.read(native)
    empty = read is not None and field_map.keyed and not read.value
    return read._replace(value=UNSET) if empty else read


@lru_cache(maxsize=256)
def _tables_of(natives: tuple[str, ...]) -> frozenset[str]:
    tables = set()
    for native in natives:
        parts = native.split(".")[:-1]
        tables |= {".".join(parts[: i + 1]) for i in range(len(parts))}
    return frozenset(tables)


def _tables(own: Sequence[FieldMap]) -> frozenset[str]:
    """The paths of the tables that hold fields."""
    return _tables_of(tuple(f.native for f in own))


def _split(path: str, tables: Collection[str]) -> tuple[str, str]:
    """The table a path is in, empty for the entry itself, and its key there.

    The key may have dots: only the tables of fields are ever opened.
    """
    inside = (t for t in tables if path.startswith(f"{t}."))
    table = max(inside, key=len, default="")
    return table, path.removeprefix(f"{table}.") if table else path


def _leaves(
    native: Mapping[str, Any], tables: Collection[str], table: str = ""
) -> Iterator[tuple[str, Any]]:
    """Each path of an entry and its value, the tables of fields opened.

    `UNSET` for a key with a dot whose path is the one of another key.
    """
    for key, value in native.items():
        path = f"{table}.{key}" if table else key
        if _split(path, tables) != (table, key):
            yield path, UNSET
        elif path in tables and isinstance(value, Mapping):
            yield from _leaves(value, tables, path)
        else:
            yield path, value


def _steps(path: str, tables: Collection[str]) -> list[str]:
    """The keys that lead to the value at a path."""
    table, key = _split(path, tables)
    return [*table.split("."), key] if table else [key]


def _at(native: Any, tables: Collection[str], path: str) -> Any:
    for key in _steps(path, tables):
        if not isinstance(native, Mapping) or key not in native:
            return UNSET
        native = native[key]
    return native


def _put(
    native: dict[str, Any], tables: Collection[str], path: str, value: Any
) -> None:
    *parents, key = _steps(path, tables)
    for name in parents:
        native = native.setdefault(name, {})
    native[key] = value


def _invalid(own: Sequence[FieldMap], error: ValidationError) -> str:
    """Why the IR refuses an entry, by the native key of the first error.

    Never the value.
    """
    first = error.errors(include_input=False)[0]
    loc = [str(name) for name in first["loc"]]
    if loc[0] == "extensions":
        natives = loc[2:3]
    else:
        # pydantic puts the kind of the transport in the path too
        path = ".".join(loc[:1] + loc[2:] if loc[0] == "transport" else loc)
        natives = [f.native for f in own if f"{path}.".startswith(f"{f.concept}.")]
    keys = [f"'{native}'" for native in natives]
    if first["type"] == "missing":
        return f"the entry has no {' or '.join(keys)}"
    return f"Hatch cannot hold the value of {keys[-1] if keys else 'a key'}"
