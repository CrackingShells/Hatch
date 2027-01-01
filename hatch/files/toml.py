"""Where the statements of a TOML file sit, and how to write its keys and values.

`tomllib` gives a file's values but not their places, and `tomli_w` writes whole
documents. `statements` finds each header and key in the text, so that a write
can replace some and keep every other byte. It does not check the syntax:
`tomllib.loads` does.
"""

import re
import tomllib
from collections.abc import Iterator, Mapping, Sequence
from typing import Any, NamedTuple

import tomli_w

TOKEN = re.compile(
    r"""
      (?P<string>  \"{3}(?:[^\\]|\\.)*?\"{3,5} | '{3}.*?'{3,5}
                 | "(?:[^"\\\n]|\\.)*" | '[^'\n]*' )
    | (?P<comment> \#[^\r\n]* )
    | (?P<newline> \n )
    | (?P<mark>    [{}\[\],=] )
    | (?P<word>    [^\s"'{}\[\],=\#]+ )
    """,
    re.VERBOSE | re.DOTALL,
)

# As in `jsonc`
TO_BRACKET = re.compile(
    r"""
    (?: [^"'\#{}\[\]]+
      | \"{3}(?:[^\\]|\\.)*?\"{3,5} | '{3}.*?'{3,5}
      | "(?:[^"\\\n]|\\.)*" | '[^'\n]*'
      | \#[^\r\n]*
    )*+ [{}\[\]]
    """,
    re.VERBOSE | re.DOTALL,
)


def key_path(key: str) -> tuple[str, ...]:
    """The parts of a TOML key, dotted or quoted."""
    node, path = tomllib.loads(f"{key} = 0"), []
    while isinstance(node, dict):
        ((part, node),) = node.items()
        path.append(part)
    return tuple(path)


def dump_key(path: Sequence[str]) -> str:
    return ".".join(tomli_w.dumps({part: 0}).removesuffix(" = 0\n") for part in path)


def holds_null(value: Any) -> bool:
    """Whether a null is in the value, which TOML cannot write."""
    inner = value.values() if isinstance(value, Mapping) else value
    nested = isinstance(value, Mapping | list | tuple) and any(map(holds_null, inner))
    return value is None or nested


def dump_inline(value: Any, unit: str | None = None) -> str:
    """A value on one line, as an inline table may hold it; `tomli_w` breaks lists."""
    if isinstance(value, dict):
        pairs = [f"{dump_key((k,))} = {dump_inline(v)}" for k, v in value.items()]
        return "{ " + ", ".join(pairs) + " }" if pairs else "{}"
    if isinstance(value, list | tuple):
        return "[" + ", ".join(map(dump_inline, value)) + "]"
    return tomli_w.dumps({"v": value}).removeprefix("v = ").removesuffix("\n")


class Statement(NamedTuple):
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


def statements(text: str) -> Iterator[Statement]:
    """The statements of a valid TOML text, in order."""
    header: tuple[str, ...] = ()
    tokens = TOKEN.finditer(text)
    for token in tokens:
        if token.lastgroup in ("comment", "newline"):
            continue
        start = text.rfind("\n", 0, token.start()) + 1
        opens_item = text.startswith("[[", token.start())
        is_header = token[0] == "["
        first = token.start() + is_header + opens_item
        if opens_item:
            next(tokens)
        stop = "]" if is_header else "="
        while token[0] != stop:
            token = next(tokens)
        path = key_path(text[first : token.start()])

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
            yield Statement(path, len(path), start, end, opens_item=opens_item)
        else:
            value = (value_start, value_end)
            yield Statement(header + path, len(header), start, end, value)
