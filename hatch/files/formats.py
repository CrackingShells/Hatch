"""Reading the entries of a host file, and splicing changed ones back.

A write never re-renders the file: `read_file` finds where each entry sits,
`render` replaces, removes or adds entries at those places and keeps every
other byte. What it makes is read again before it is returned, so a splice that
does not hold exactly the entries asked for is refused, never written.

Comments outside an entry stay, also when the entry goes. Those inside it go
with it when it changes.
"""

import json
import re
import tomllib
from collections import defaultdict, deque
from collections.abc import Callable, Iterable, Iterator, Sequence
from typing import Any, NamedTuple

import tomli_w
from pydantic import Field

from hatch.files import jsonc
from hatch.ir.types import (
    ArrayAt,
    Failed,
    Frozen,
    FrozenMap,
    Layout,
    Location,
    MapAt,
    Refused,
    equal_as_json,
)

type IsEntry = Callable[[str, Any, Layout], bool]

_BOM = "\ufeff"
_MISSING = object()


def every_key(name: str, native: Any, layout: Layout) -> bool:
    """The membership test of a host whose server table holds only servers."""
    return True


class Entry(Frozen):
    """One entry as the file holds it. In an array, `native` holds its name too.

    `spans` are its places in the decoded text; TOML may spread one over several.
    """

    name: str
    layout: Layout
    native: Any
    spans: tuple[tuple[int, int], ...]


class FileView(Frozen):
    """A host file as read: its entries in file order, and all of its bytes.

    The rest of the file is what lies outside the entries' spans. `non_entries`
    holds, for every layout, the names in its table that are not entries: no new
    entry can take one. A missing file has no `data`, which is not the same as
    an empty one: `BatchWriter.write` needs to know which it was.
    """

    location: Location
    data: bytes | None = Field(repr=False)
    entries: tuple[Entry, ...]
    non_entries: FrozenMap[Layout, frozenset[str]]
    is_entry: IsEntry

    @property
    def exists(self) -> bool:
        return self.data is not None


def read_file(location: Location, is_entry: IsEntry = every_key) -> FileView | Failed:
    """Read a host file; `Failed` when it cannot be read or does not parse.

    An empty file reads as one with no entries, as a missing one does: neither
    holds anything to lose.
    """
    try:
        data = location.path.read_bytes()
    except FileNotFoundError:
        data = None
    except OSError as error:
        reason = f"cannot be read: {error.strerror}"
        return Failed(path=location.path, reason=reason)
    try:
        text = (data or b"").decode().removeprefix(_BOM)
        document = _Document(text, location, is_entry)
    except UnicodeDecodeError:
        return Failed(path=location.path, reason="is not UTF-8 text")
    except (ValueError, RecursionError) as error:
        reason = f"is not valid {location.format.upper()}: {error}"
        return Failed(path=location.path, reason=reason)
    tables = document.tables
    entries = [
        Entry(name=slot.name, layout=layout, native=slot.native, spans=slot.spans)
        for layout, table in tables.items()
        for slot in table.entries
    ]
    return FileView(
        location=location,
        data=data,
        entries=tuple(sorted(entries, key=lambda entry: entry.spans[0])),
        non_entries={layout: table.non_entries for layout, table in tables.items()},
        is_entry=is_entry,
    )


def render(
    view: FileView, entries: Iterable[tuple[str, Layout, Any]]
) -> bytes | Refused:
    """The bytes of the file holding exactly `entries`: name, layout, native value.

    An entry of the view that is not among them is removed. One with an equal
    value keeps its bytes; only changed and new ones are rendered, in the file's
    indentation, new ones after the last of their table. In an array, a native
    value holds its own name.
    """
    path = view.location.path
    wanted: dict[Layout, list[tuple[str, Any]]] = {
        layout: [] for layout in view.location.layouts
    }
    for name, layout, native in entries:
        wanted[layout].append((name, native))

    data = view.data or b""
    text = data.decode()
    bom = _BOM if text.startswith(_BOM) else ""
    original = document = _Document(
        text.removeprefix(_BOM), view.location, view.is_entry
    )
    try:
        for layout, pairs in wanted.items():
            if edits := document.tables[layout].edits(pairs):
                document = _Document(
                    _splice(document.text, edits), view.location, view.is_entry
                )
        if document is original:
            return data
        data = (bom + document.text).encode()
        if document.holds(wanted) and _same(document.rest(), original.rest()):
            return data
    except _Unwritable as error:
        return Refused(path=path, reason=str(error))
    except (TypeError, ValueError, RecursionError) as error:
        reason = f"the change cannot be written as {view.location.format.upper()}"
        return Refused(path=path, reason=f"{reason}: {error}")
    return Refused(
        path=path, reason="the change cannot be made without altering the rest"
    )


class _Unwritable(Exception):
    """Why a table cannot take a change."""


# A replacement of text[start:end]
type _Edit = tuple[int, int, str]


def _splice(text: str, edits: Iterable[_Edit]) -> str:
    """Apply edits; the new text takes the line ending the file uses."""
    line = re.search(r"\r?\n", text)
    newline = line[0] if line else "\n"
    parts, position = [], 0
    for start, end, new in sorted(edits, key=lambda edit: edit[:2]):
        # Two removals may both claim the blanks between them
        parts += text[position:start], new.replace("\n", newline)
        position = max(position, end)
    return "".join(parts) + text[position:]


def _same(a: Any, b: Any) -> bool:
    # `repr` settles NaN, which TOML allows and which equals nothing
    return equal_as_json(a, b) or repr(a) == repr(b)


def _nest(path: Sequence[str], value: Any) -> Any:
    for key in reversed(path):
        value = {key: value}
    return value


def _indent_at(text: str, position: int) -> str:
    """The blanks that start the line of `position`."""
    line = text.rfind("\n", 0, position) + 1
    return re.compile(r"[ \t]*").match(text, line)[0]


def _opens_line(text: str, position: int) -> bool:
    line = text.rfind("\n", 0, position) + 1
    return not text[line:position].strip(" \t")


class _Document:
    """A file's text and data, with the table of each layout found in it."""

    def __init__(self, text: str, location: Location, is_entry: IsEntry):
        if _is_blank(text, location.format):
            # Give an empty file the root a splice needs; comments stay above it
            text += "\n" * (text != "" and not text.endswith("\n")) + "{}\n"
        self.text = text
        self.data = _PARSERS[location.format](text)
        statements = list(_statements(text)) if location.format == "toml" else None
        self.tables: dict[Layout, _Table] = {}
        for layout in location.layouts:
            content = _content(self.data, layout, location.layouts, is_entry)
            self.tables[layout] = _find_table(
                text, statements, layout, content, is_entry
            )

    def holds(self, wanted: dict[Layout, list[tuple[str, Any]]]) -> bool:
        """Whether each table's entries are exactly these, in this order."""
        return all(
            len(pairs) == len(self.tables[layout].entries)
            and all(
                slot.name == name and _same(slot.native, native)
                for slot, (name, native) in zip(self.tables[layout].entries, pairs)
            )
            for layout, pairs in wanted.items()
        )

    def rest(self) -> Any:
        """The data without the entries, nor the tables that held nothing else."""
        data = self.data
        for layout, table in self.tables.items():
            if table.entries:
                data = _without(data, layout, layout.pointer, table)
        for layout in self.tables:
            data = _pruned(data, layout.pointer)
        return data


_PARSERS = {"json": json.loads, "jsonc": jsonc.loads, "toml": tomllib.loads}


def _is_blank(text: str, format: str) -> bool:
    """Whether a JSON file has no root value; TOML needs none."""
    if format == "toml":
        return False
    if format == "json":
        return not text.strip()
    return all(token.lastgroup == "comment" for token in jsonc.TOKEN.finditer(text))


def _without(node: Any, layout: Layout, pointer: Sequence[str], table: "_Table") -> Any:
    if pointer:
        child = _without(node[pointer[0]], layout, pointer[1:], table)
        return {**node, pointer[0]: child}
    if isinstance(layout, MapAt):
        names = {slot.name for slot in table.entries}
        return {name: native for name, native in node.items() if name not in names}
    natives = [id(slot.native) for slot in table.entries]
    return [native for native in node if id(native) not in natives]


def _pruned(node: Any, pointer: Sequence[str]) -> Any:
    """The data without the table at `pointer` when it is empty, and its parents."""
    if not pointer or not isinstance(node, dict) or pointer[0] not in node:
        return node
    child = _pruned(node[pointer[0]], pointer[1:])
    rest = {key: value for key, value in node.items() if key != pointer[0]}
    return rest if child in ({}, []) else {**node, pointer[0]: child}


def _content(
    data: Any, layout: Layout, layouts: Sequence[Layout], is_entry: IsEntry
) -> Any:
    """What the table at the layout's pointer holds.

    `_MISSING` when there is none, or an `_Unwritable` saying what is there
    instead. An entry of another layout is not a table (R05 opencode: a flat
    server may be called `servers`).
    """
    node = data
    for depth, key in enumerate(layout.pointer):
        above = layout.pointer[:depth]
        if not isinstance(node, dict):
            return _Unwritable(f"{_dotted(above)} is not a table")
        if key not in node:
            return _MISSING
        node = node[key]
        for other in layouts:
            if isinstance(other, MapAt) and other.pointer == above:
                if is_entry(key, node, other):
                    return _Unwritable(f"{_dotted((*above, key))} is an entry")
    kind, called = (dict, "a table") if isinstance(layout, MapAt) else (list, "a list")
    if not isinstance(node, kind):
        return _Unwritable(f"{_dotted(layout.pointer)} is not {called}")
    return node


def _dotted(pointer: Sequence[str]) -> str:
    return f"'{'.'.join(pointer)}'" if pointer else "the file"


class _Slot(NamedTuple):
    """A named item of a server table, entry or not.

    `parts` are the indexes of the table's parts that hold it. It is `whole`
    when one part holds its value alone, so that the value can be replaced.
    """

    name: str
    native: Any
    parts: tuple[int, ...]
    whole: bool
    spans: tuple[tuple[int, int], ...]


class _Table:
    """The server table of one layout, and how to change it in the text."""

    def __init__(self, layout: Layout, is_entry: IsEntry, slots: Iterable[_Slot] = ()):
        self.layout = layout
        self.entries: list[_Slot] = []
        others = set()
        for slot in slots:
            if is_entry(slot.name, slot.native, layout):
                self.entries.append(slot)
            else:
                others.add(slot.name)
        self.non_entries = frozenset(others)

    def edits(self, wanted: Sequence[tuple[str, Any]]) -> list[_Edit]:
        """The edits after which the table's entries are the wanted ones."""
        waiting = defaultdict(deque)
        for slot in self.entries:
            waiting[slot.name].append(slot)
        replaced, added = [], []
        for name, native in wanted:
            if not waiting[name]:
                if name in self.non_entries:
                    where = _dotted(self.layout.pointer)
                    raise _Unwritable(f"'{name}' in {where} is not an entry")
                added.append((name, native))
                continue
            slot = waiting[name].popleft()
            if not _same(slot.native, native):
                replaced.append((slot, native))
        removed = [slot for slots in waiting.values() for slot in slots]
        if not (replaced or added or removed):
            return []
        return self.splice(replaced, removed, added)

    def splice(
        self,
        replaced: list[tuple[_Slot, Any]],
        removed: list[_Slot],
        added: list[tuple[str, Any]],
    ) -> list[_Edit]:
        raise NotImplementedError


class _Closed(_Table):
    """A table no entry can be added to, because something else is there."""

    def __init__(self, layout: Layout, is_entry: IsEntry, reason: _Unwritable):
        super().__init__(layout, is_entry)
        self.reason = reason

    def splice(self, replaced, removed, added):
        raise self.reason


class _Notation(NamedTuple):
    """How a format writes what sits between brackets."""

    token: re.Pattern
    assign: str
    joint: str
    # The brackets whose members may sit on lines of their own
    multiline: str
    # The blanks and comments that end a line
    tail: re.Pattern
    parse: Callable[[str], Any]
    path: Callable[[str], tuple[str, ...]]
    key: Callable[[Sequence[str]], str]
    # A value on one line, or on several when given an indentation unit
    value: Callable[[Any, str | None], str]


_JSON = _Notation(
    token=jsonc.TOKEN,
    assign=":",
    joint=": ",
    multiline="{[",
    # `(?!\*/)`: a comment must not run on into the next one to reach a line end
    tail=re.compile(
        r"[ \t]*(?:(?://[^\r\n]*|/\*(?:(?!\*/).)*\*/)[ \t]*)*(?=\r?\n)", re.DOTALL
    ),
    parse=jsonc.loads,
    path=lambda key: (json.loads(key),),
    key=lambda path: json.dumps(path[0], ensure_ascii=False),
    value=lambda native, unit: json.dumps(
        native, ensure_ascii=False, allow_nan=False, indent=unit
    ),
)


class _Bracketed(_Table):
    """A table written between brackets: a JSON object or array, or TOML inline.

    `opening` is the deepest bracket on the way to the table, and `below` what
    is left of the pointer there: nothing when the bracket is the table's own.
    """

    def __init__(
        self,
        layout: Layout,
        is_entry: IsEntry,
        content: Any,
        notation: _Notation,
        text: str,
        opening: int,
        below: tuple[str, ...],
    ):
        self.text, self.notation, self.opening = text, notation, opening
        self.below, self.missing = below, content is _MISSING
        self.members, self.closing = self._members(opening)
        while self.below:
            step = self._step()
            if step is None:
                break
            self.opening, self.below = step
            self.members, self.closing = self._members(self.opening)
        slots = () if self.missing else self._slots(layout, content)
        super().__init__(layout, is_entry, slots)

    def _members(self, opening: int) -> tuple[list[jsonc.Member], int]:
        return jsonc.members(
            self.text, opening, self.notation.token, self.notation.assign
        )

    def _step(self) -> tuple[int, tuple[str, ...]] | None:
        """The bracket one step closer to the table; of equal keys the last counts."""
        for member in reversed(self.members):
            path = self.notation.path(member.key)
            if path == self.below[: len(path)] and self.text[member.value] in "{[":
                return member.value, self.below[len(path) :]
        return None

    def _slots(self, layout: Layout, content: Any) -> Iterator[_Slot]:
        spans = [(member.start, member.end) for member in self.members]
        if isinstance(layout, ArrayAt):
            for index, native in enumerate(content):
                name = _own_name(native, layout)
                if name is not None:
                    yield _Slot(name, native, (index,), True, (spans[index],))
            return
        depth = len(self.below)
        spread = defaultdict(list)
        for index, member in enumerate(self.members):
            path = self.notation.path(member.key)
            if path[:depth] != self.below:
                continue
            if len(path) > depth + 1:
                spread[path[depth]].append(index)
                continue
            # From the text, because JSON may hold a name twice
            native = self.notation.parse(self.text[member.value : member.end])
            yield _Slot(path[depth], native, (index,), True, (spans[index],))
        for name, parts in spread.items():
            places = tuple(spans[index] for index in parts)
            yield _Slot(name, content[name], tuple(parts), False, places)

    def splice(self, replaced, removed, added):
        text, members = self.text, self.members
        edits, gone = [], {index for slot in removed for index in slot.parts}
        for slot, native in replaced:
            first = members[slot.parts[0]]
            new = self._value(native, _indent_at(text, first.start))
            if slot.whole:
                edits.append((first.value, first.end, new))
            else:
                key = self.notation.key((*self.below, slot.name))
                edits.append((first.start, first.end, key + self.notation.joint + new))
                gone.update(slot.parts[1:])
        for index in gone:
            edits += self._removal(members[index])

        left = [member for index, member in enumerate(members) if index not in gone]
        last = left[-1] if left else None
        if added:
            edits += self._addition(last, self._items(added))
        elif last and last.comma is not None and members[-1].comma is None:
            if last is not members[-1]:
                edits.append((last.comma, last.comma + 1, ""))
        return edits

    @property
    def _spread_out(self) -> bool:
        """Whether members go on lines of their own; an empty bracket opens up."""
        if self.text[self.opening] not in self.notation.multiline:
            return False
        if not self.members:
            return True
        return "\n" in self.text[self.opening : self.members[0].start]

    def _value(self, native: Any, indent: str) -> str:
        unit = self._unit() if self._spread_out else None
        return self.notation.value(native, unit).replace("\n", "\n" + indent)

    def _unit(self) -> str:
        """One level of the file's indentation, from the first indented line."""
        first = re.search(r"^([ \t]+)[^\s/*#]", self.text, re.MULTILINE)
        return first[1] if first else "  "

    def _removal(self, member: jsonc.Member) -> Iterator[_Edit]:
        """Take a member out with its comma, and its lines when it fills them."""
        text, start, end = self.text, member.start, member.end
        if member.comma is not None:
            if text[end : member.comma].strip():
                yield member.comma, member.comma + 1, ""
            else:
                end = member.comma + 1
        blanks = re.compile(r"[ \t]*(\r?\n)?").match(text, end)
        alone = _opens_line(text, start)
        if alone and blanks[1]:
            yield start - len(_indent_at(text, start)), blanks.end(), ""
        elif alone or member.comma is not None:
            yield start, end + len(blanks[0].rstrip("\r\n")), ""
        else:
            yield len(text[:start].rstrip(" \t")), end, ""

    def _addition(self, last: jsonc.Member | None, items: list[str]) -> Iterator[_Edit]:
        """Put items after the last member left, or first in an empty bracket."""
        text = self.text
        if last is None:
            position = self.opening + 1
        elif last.comma is None:
            position = last.end
            yield position, position, ","
        else:
            position = last.comma + 1
        if not self._spread_out:
            pad = " " if last or text[self.opening] == "{" else ""
            yield position, position, pad + ", ".join(items) + (pad if not last else "")
            return
        if tail := self.notation.tail.match(text, position):
            position = tail.end()
        indent = self._item_indent()
        new = ",".join(f"\n{indent}{item}" for item in items)
        if "\n" not in text[self.opening : self.closing]:
            new += "\n" + _indent_at(text, self.opening)
        yield position, position, new

    def _item_indent(self) -> str:
        for member in reversed(self.members):
            if _opens_line(self.text, member.start):
                return _indent_at(self.text, member.start)
        return _indent_at(self.text, self.opening) + self._unit()

    def _items(self, added: list[tuple[str, Any]]) -> list[str]:
        """The new members; a missing table comes as one, holding them all."""
        indent = self._item_indent()
        if isinstance(self.layout, ArrayAt):
            natives = [native for _, native in added]
            if not self.missing:
                return [self._value(native, indent) for native in natives]
            table = natives
        elif not self.missing:
            pairs = [((*self.below, name), native) for name, native in added]
            return [self._pair(path, native, indent) for path, native in pairs]
        else:
            table = dict(added)
        head, *below = self.below
        return [self._pair((head,), _nest(below, table), indent)]

    def _pair(self, path: Sequence[str], native: Any, indent: str) -> str:
        key = self.notation.key(path)
        return key + self.notation.joint + self._value(native, indent)


def _own_name(native: Any, layout: ArrayAt) -> str | None:
    """The name an item of an array gives itself, if it does."""
    name = native.get(layout.key_field) if isinstance(native, dict) else None
    return name if isinstance(name, str) else None


def _toml_path(key: str) -> tuple[str, ...]:
    """The parts of a TOML key, dotted or quoted."""
    node, path = tomllib.loads(f"{key} = 0"), []
    while isinstance(node, dict):
        ((part, node),) = node.items()
        path.append(part)
    return tuple(path)


def _toml_key(path: Sequence[str]) -> str:
    return ".".join(tomli_w.dumps({part: 0}).removesuffix(" = 0\n") for part in path)


def _toml_inline(value: Any, unit: str | None = None) -> str:
    """A value on one line, as an inline table may hold it; `tomli_w` breaks lists."""
    if isinstance(value, dict):
        pairs = [f"{_toml_key((k,))} = {_toml_inline(v)}" for k, v in value.items()]
        return "{ " + ", ".join(pairs) + " }" if pairs else "{}"
    if isinstance(value, list | tuple):
        return "[" + ", ".join(map(_toml_inline, value)) + "]"
    return tomli_w.dumps({"v": value}).removeprefix("v = ").removesuffix("\n")


_TOML = _Notation(
    token=re.compile(
        r"""
          (?P<string>  \"{3}(?:[^\\]|\\.)*?\"{3,5} | '{3}.*?'{3,5}
                     | "(?:[^"\\\n]|\\.)*" | '[^'\n]*' )
        | (?P<comment> \#[^\r\n]* )
        | (?P<newline> \n )
        | (?P<mark>    [{}\[\],=] )
        | (?P<word>    [^\s"'{}\[\],=\#]+ )
        """,
        re.VERBOSE | re.DOTALL,
    ),
    assign="=",
    joint=" = ",
    multiline="[",
    tail=re.compile(r"[ \t]*(?:\#[^\r\n]*)?(?=\r?\n)"),
    parse=lambda value: tomllib.loads(f"v = {value}")["v"],
    path=_toml_path,
    key=_toml_key,
    value=_toml_inline,
)


class _Statement(NamedTuple):
    """A TOML header or key with its value: whole lines, comment at the end included.

    `path` starts at the root; the first `under` parts of it come from the header
    above, all of them when this is a header. `value` is where a key's value sits.
    """

    path: tuple[str, ...]
    under: int
    start: int
    end: int
    value: tuple[int, int] | None = None
    opens_item: bool = False

    @property
    def is_header(self) -> bool:
        return self.value is None


def _statements(text: str) -> Iterator[_Statement]:
    """The statements of a valid TOML text, in order."""
    header: tuple[str, ...] = ()
    tokens = _TOML.token.finditer(text)
    for token in tokens:
        if token.lastgroup in ("comment", "newline"):
            continue
        start = token.start() - len(_indent_at(text, token.start()))
        opens_item = text.startswith("[[", token.start())
        is_header = token[0] == "["
        first = token.start() + is_header + opens_item
        if opens_item:
            next(tokens)
        stop = "]" if is_header else "="
        while token[0] != stop:
            token = next(tokens)
        path = _toml_path(text[first : token.start()])

        value_start, value_end, depth = None, token.end(), 0
        for token in tokens:
            if token.lastgroup == "newline" and depth == 0:
                end = token.end()
                break
            if token.lastgroup in ("comment", "newline"):
                continue
            if value_start is None:
                value_start = token.start()
            if token.lastgroup == "mark" and not is_header:
                depth += (token[0] in "{[") - (token[0] in "}]")
            value_end = token.end()
        else:
            end = len(text)
        if is_header:
            header = path
            yield _Statement(path, len(path), start, end, opens_item=opens_item)
        else:
            value = (value_start, value_end)
            yield _Statement(header + path, len(header), start, end, value)


class _Sections(_Table):
    """A table written as TOML statements, under headers or as dotted keys."""

    def __init__(
        self,
        layout: Layout,
        is_entry: IsEntry,
        content: Any,
        text: str,
        statements: list[_Statement],
    ):
        self.text, self.statements = text, statements
        slots = () if content is _MISSING else self._slots(layout, content)
        super().__init__(layout, is_entry, slots)

    def _slots(self, layout: Layout, content: Any) -> Iterator[_Slot]:
        depth = len(layout.pointer)
        inside = [
            (index, statement)
            for index, statement in enumerate(self.statements)
            if statement.path[:depth] == layout.pointer
        ]
        if isinstance(layout, ArrayAt):
            items: list[list[int]] = []
            for index, statement in inside:
                if statement.opens_item and len(statement.path) == depth:
                    items.append([])
                items[-1].append(index)
            for native, parts in zip(content, items):
                name = _own_name(native, layout)
                if name is not None:
                    yield _Slot(name, native, tuple(parts), False, self._runs(parts))
            return
        spread = defaultdict(list)
        for index, statement in inside:
            if len(statement.path) > depth:
                spread[statement.path[depth]].append(index)
        for name, parts in spread.items():
            first = self.statements[parts[0]]
            whole = not first.is_header and len(first.path) == depth + 1
            yield _Slot(name, content[name], tuple(parts), whole, self._runs(parts))

    def _runs(self, parts: Sequence[int]) -> tuple[tuple[int, int], ...]:
        """The spans of statements; neighbours are one, with what is between.

        Comments above a header may be about anything, such as a server that is
        commented out, so they stay outside.
        """
        runs: list[list[int]] = []
        for previous, index in zip((None, *parts), parts):
            here = self.statements[index]
            if previous == index - 1:
                between = self.text[runs[-1][1] : here.start]
                if not (here.is_header and between.strip()):
                    runs[-1][1] = here.end
                    continue
            runs.append([here.start, here.end])
        return tuple((start, end) for start, end in runs)

    def splice(self, replaced, removed, added):
        edits = []
        for slot, native in replaced:
            first = self.statements[slot.parts[0]]
            if slot.whole:
                edits.append((*first.value, _toml_inline(native)))
                continue
            (start, end), *others = slot.spans
            new = self._written(slot.name, native, first)
            if not self.text[start:end].endswith("\n"):
                new = new.removesuffix("\n")
            edits.append((start, end, new))
            edits += [self._removal(*span) for span in others]
        for slot in removed:
            edits += [self._removal(*span) for span in slot.spans]
        if added:
            edits.append(self._addition(added))
        return edits

    def _is_key(self, statement: _Statement) -> bool:
        """Whether an entry begun here is named in a key, not in a header."""
        return isinstance(self.layout, MapAt) and (
            statement.under <= len(self.layout.pointer)
        )

    def _written(self, name: str, native: Any, like: _Statement) -> str:
        """An entry in the style of the statement `like`, and fit for its place."""
        pointer = self.layout.pointer
        if self._is_key(like):
            path = (*pointer, name)[like.under :]
            return f"{_toml_key(path)} = {_toml_inline(native)}\n"
        if isinstance(self.layout, ArrayAt):
            header, body = tomli_w.dumps(_nest(pointer, native)).split("\n", 1)
            return f"[{header}]\n{body}"
        return tomli_w.dumps(_nest((*pointer, name), native))

    def _removal(self, start: int, end: int) -> _Edit:
        """Take lines out; a section goes with the blank lines above it."""
        text = self.text
        if text[start:end].lstrip().startswith("["):
            above = len(text[:start].rstrip())
            if above:
                start = text.index("\n", above) + 1
            else:
                start = 0
                end = re.compile(r"(?:[ \t]*\r?\n)*").match(text, end).end()
        return start, end, ""

    def _addition(self, added: list[tuple[str, Any]]) -> _Edit:
        """Put entries after the last one, in its style, or after their table."""
        pointer = self.layout.pointer
        last = max((slot.parts[-1] for slot in self.entries), default=None)
        if last is not None and self._is_key(self.statements[last]):
            position, apart = self.statements[last].end, ""
            like = self.statements[last]
        else:
            if last is None:
                inside = [
                    index
                    for index, statement in enumerate(self.statements)
                    if statement.path[: len(pointer)] == pointer
                ]
                last = inside[-1] if inside else len(self.statements) - 1
            # A header would capture the keys that follow it in the same section
            while last + 1 < len(self.statements):
                if self.statements[last + 1].is_header:
                    break
                last += 1
            at_end = last + 1 >= len(self.statements)
            position = len(self.text) if at_end else self.statements[last].end
            like, apart = _Statement((*pointer, ""), len(pointer) + 1, 0, 0), "\n"
        new = apart.join(self._written(name, native, like) for name, native in added)
        above = self.text[:position]
        if above and not above.endswith("\n"):
            new = "\n" + apart + new
        elif above.strip() and not re.search(r"\n[ \t]*\r?\n\Z", above):
            new = apart + new
        return position, position, new


def _find_table(
    text: str,
    statements: list[_Statement] | None,
    layout: Layout,
    content: Any,
    is_entry: IsEntry,
) -> _Table:
    if isinstance(content, _Unwritable):
        return _Closed(layout, is_entry, content)
    pointer = layout.pointer
    if statements is None:
        root = next(t for t in jsonc.TOKEN.finditer(text) if t.lastgroup != "comment")
        return _Bracketed(layout, is_entry, content, _JSON, text, root.start(), pointer)
    for statement in statements:
        length = len(statement.path)
        if not statement.is_header and statement.path == pointer[:length]:
            opening, below = statement.value[0], pointer[length:]
            return _Bracketed(layout, is_entry, content, _TOML, text, opening, below)
    return _Sections(layout, is_entry, content, text, statements)
