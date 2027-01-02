"""Minimal JSONC (JSON with comments) support for host configuration files.

VS Code, Gemini CLI and OpenCode accept `//` and `/* */` comments in their
JSON config files, and VS Code also accepts trailing commas. Plain `json`
rejects such files.

`loads` parses JSONC. `members` finds where each member of an object or array
sits in the text, so that a write can replace some and keep every other byte.
Both rely on one string-aware token pattern, so comment markers inside string
values are left alone. Neither checks the syntax beyond that: `loads` does.
"""

import json
import re
from typing import Any, NamedTuple

# Each runs to the end of the text when it is not closed
_STRING = r'"[^"\\]*(?:\\.[^"\\]*)*(?:"|\Z)'
_COMMENT = r"//[^\r\n]* | /\*.*?(?:\*/|\Z)"

TOKEN = re.compile(
    rf"""
      (?P<string>  {_STRING} )
    | (?P<comment> {_COMMENT} )
    | (?P<mark>    [{{}}\[\],:] )
    | (?P<word>    [^\s"{{}}\[\],:/]+ | \S )
    """,
    re.VERBOSE | re.DOTALL,
)

# Up to the next bracket. Possessive, so that a text without one fails at once
TO_BRACKET = re.compile(
    rf"""
    (?: [^"/{{}}\[\]]+
      | {_STRING}
      | {_COMMENT} | /
    )*+ [{{}}\[\]]
    """,
    re.VERBOSE | re.DOTALL,
)


def loads(text: str) -> Any:
    """Parse JSON that may contain comments and trailing commas."""
    blanks = []
    comma = None
    for token in TOKEN.finditer(text):
        if token.lastgroup == "comment":
            blanks.append(token.span())
            continue
        if comma and token[0] in ("}", "]"):
            blanks.append(comma)
        comma = token.span() if token[0] == "," else None
    parts, position = [], 0
    for start, end in sorted(blanks):
        # Same length and lines, so an error names its place in the real file
        parts += text[position:start], re.sub(r"[^\r\n]", " ", text[start:end])
        position = end
    return json.loads("".join(parts) + text[position:])


class Member(NamedTuple):
    """Where one member of an object or array sits in the text.

    It runs from `start` to `end`, its value from `value`. `key` is as written,
    `None` in an array; `comma` is where the comma after it is, if any.
    """

    start: int
    value: int
    end: int
    key: str | None
    comma: int | None


def members(
    text: str,
    opening: int,
    token: re.Pattern = TOKEN,
    to_bracket: re.Pattern = TO_BRACKET,
    assign: str = ":",
) -> tuple[list[Member], int]:
    """The members of the object or array opening at `opening`, and its closing.

    The text must be valid. The patterns and `assign` let TOML's inline tables and
    arrays be read by the same walk. It goes token by token at the top only, and
    from bracket to bracket inside a value: host files reach megabytes.
    """
    found: list[Member] = []
    start = value = key = None
    end = position = opening + 1

    while part := token.search(text, position):
        position = part.end()
        if part.lastgroup in ("comment", "newline"):
            continue
        mark = part[0] if part.lastgroup == "mark" else None
        if mark in (",", "}", "]"):
            if start is not None:
                comma = part.start() if mark == "," else None
                found.append(Member(start, value, end, key, comma))
            if mark != ",":
                return found, part.start()
            start = value = key = None
            continue
        if mark == assign and key is None:
            key, value = text[start:end], None
            continue
        if start is None:
            start = part.start()
        if value is None:
            value = part.start()
        depth = 1 if mark in ("{", "[") else 0
        while depth:
            bracket = to_bracket.match(text, position)
            if bracket is None:
                raise ValueError("the object or array does not close")
            position = bracket.end()
            depth += 1 if text[position - 1] in "{[" else -1
        end = position
    raise ValueError("the object or array does not close")


def replace_top_level_value(text: str, key: str, value: Any) -> str:
    """Set `key` in the root object of `text`, changing nothing else.

    The new value is written as indented JSON. When the key is absent it is
    inserted as the root object's first member.

    Raises:
        ValueError: If the root of `text` is not an object.
    """
    tokens = (t for t in TOKEN.finditer(text) if t.lastgroup != "comment")
    root = next(tokens, None)
    if root is None or root[0] != "{":
        raise ValueError("JSONC root is not an object")

    found, _ = members(text, root.start())
    for member in found:
        if json.loads(member.key) == key:
            line_start = text.rfind("\n", 0, member.start) + 1
            indent = text[line_start : member.start]
            if indent.strip():
                indent = "  "
            dumped = json.dumps(value, indent=2, ensure_ascii=False)
            return (
                text[: member.value]
                + dumped.replace("\n", "\n" + indent)
                + text[member.end :]
            )

    dumped = json.dumps(value, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    inserted = f"\n  {json.dumps(key)}: {dumped}" + ("," if found else "\n")
    return text[: root.end()] + inserted + text[root.end() :]
