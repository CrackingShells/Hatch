"""How a batch of changes to named entries is merged into one file's entries.

The rules are those of `WriteMerge.model` (`__design__/ir_spec/write_merge/`).
Layouts, entry values and the rest of the file are opaque here: the host's codec
and the file layer know what they are, and the file layer turns the result into
bytes.
"""

from collections import Counter
from collections.abc import Iterable, Sequence
from typing import Literal

from hatch.ir.types import Failed, Frozen, Refusal, equal_as_json

# Name, layout, native value: what the file layer renders
type Entry[L, E] = tuple[str, L, E]


class FileEntries[L, E, R](Frozen):
    """A file's entries in file order, and the rest of the file, passed through."""

    entries: tuple[Entry[L, E], ...]
    rest: R


# `Failed` is a file that does not parse
type Source[L, E, R] = FileEntries[L, E, R] | Literal["missing"] | Failed


class Put[E](Frozen):
    """Write `value` as the entry `name`, whether or not the file has it."""

    name: str
    value: E


class Remove(Frozen):
    """Take the entry `name` away, if the file has it."""

    name: str


class MergeContext[L, R](Frozen):
    """What a host decides: its default layout, and the rest of a new file."""

    default_layout: L
    empty_rest: R


# `FileEntries` is what the file should hold
type MergeOutcome[L, E, R] = (
    FileEntries[L, E, R] | Literal["unchanged"] | Refusal | Failed
)


def layout_for[L, E, R](ctx: MergeContext[L, R], entries: Iterable[Entry[L, E]]) -> L:
    """The layout a new entry takes beside `entries`: theirs if they share one."""
    layouts = {layout for _, layout, _ in entries}
    return layouts.pop() if len(layouts) == 1 else ctx.default_layout


def merge[L, E, R](
    ctx: MergeContext[L, R],
    source: Source[L, E, R],
    batch: Sequence[Put[E] | Remove],
) -> MergeOutcome[L, E, R]:
    """What a file should hold after `batch`; the order of `batch` does not count.

    Refused when the batch names an entry twice, or one that the file holds twice.
    """
    if isinstance(source, Failed):
        return source
    if source == "missing":
        source = FileEntries(entries=(), rest=ctx.empty_rest)

    changes = {change.name: change for change in batch}
    named = Counter(change.name for change in batch)
    held = Counter(name for name, _, _ in source.entries)
    for name in changes:
        if named[name] > 1:
            return Refusal(reason=f"the command names '{name}' twice", name=name)
        if held[name] > 1:
            return Refusal(reason=f"the file holds '{name}' twice", name=name)

    kept = []
    for name, layout, value in source.entries:
        match changes.get(name):
            case None:
                kept.append((name, layout, value))
            case Put(value=new_value):
                kept.append((name, layout, new_value))
    # After the removals: an entry on its way out does not say where a new one goes
    layout = layout_for(ctx, kept)
    added = [
        (name, layout, change.value)
        for name, change in sorted(changes.items())
        if isinstance(change, Put) and name not in held
    ]
    entries = (*kept, *added)
    if equal_as_json(entries, source.entries):
        return "unchanged"
    return FileEntries(entries=entries, rest=source.rest)
