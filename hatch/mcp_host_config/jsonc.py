"""Minimal JSONC (JSON with comments) support for host configuration files.

VS Code, Gemini CLI and OpenCode accept `//` and `/* */` comments in their
JSON config files, and VS Code also accepts trailing commas. Plain `json`
rejects such files, so Hatch used to read them as empty and rewrite them from
the server table alone, wiping every other setting.

`loads` parses JSONC. `replace_top_level_value` rewrites one top-level value
in place, keeping every byte outside it (comments, trailing commas, layout)
as it was. Both rely on one string-aware scanner, so comment markers inside
string values are left alone.
"""

import json
from typing import Any, Iterator, Optional, Tuple

_STRING, _COMMENT, _CODE = "string", "comment", "code"


def _scan(text: str) -> Iterator[Tuple[int, int, str]]:
    """Yield (start, end, kind) for strings, comments and other non-space chars."""
    i, n = 0, len(text)
    while i < n:
        if text[i] == '"':
            j = i + 1
            while j < n and text[j] != '"':
                j += 2 if text[j] == "\\" else 1
            yield i, min(j + 1, n), _STRING
            i = j + 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            j = n if j < 0 else j
            yield i, j, _COMMENT
            i = j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            j = n if j < 0 else j + 2
            yield i, j, _COMMENT
            i = j
        elif text[i].isspace():
            i += 1
        else:
            yield i, i + 1, _CODE
            i += 1


def loads(text: str) -> Any:
    """Parse JSON that may contain comments and trailing commas."""
    chars = list(text)
    tokens = list(_scan(text))
    significant = [t for t in tokens if t[2] != _COMMENT]
    for start, end, kind in tokens:
        if kind == _COMMENT:
            chars[start:end] = " " * (end - start)
    for index, (start, _end, kind) in enumerate(significant):
        if kind == _CODE and text[start] == ",":
            following = significant[index + 1] if index + 1 < len(significant) else None
            if following is None or text[following[0]] in "}]":
                chars[start] = " "
    return json.loads("".join(chars))


def _top_level_value_span(text: str, key: str) -> Optional[Tuple[int, int, int]]:
    """Return (key_start, value_start, value_end) of a root-object key, or None."""
    tokens = [t for t in _scan(text) if t[2] != _COMMENT]
    depth, i = 0, 0
    while i < len(tokens):
        start, end, kind = tokens[i]
        char = text[start]
        if kind == _CODE and char in "{[":
            depth += 1
        elif kind == _CODE and char in "}]":
            depth -= 1
        elif (
            kind == _STRING
            and depth == 1
            and i + 2 < len(tokens)
            and tokens[i + 1][2] == _CODE
            and text[tokens[i + 1][0]] == ":"
        ):
            if json.loads(text[start:end]) == key:
                value_start = value_end = tokens[i + 2][0]
                nested = 0
                for v_start, v_end, v_kind in tokens[i + 2 :]:
                    v_char = text[v_start]
                    if v_kind == _CODE and v_char in "{[":
                        nested += 1
                    elif v_kind == _CODE and v_char in "}]":
                        if nested == 0:
                            break
                        nested -= 1
                    elif v_kind == _CODE and v_char == "," and nested == 0:
                        break
                    value_end = v_end
                return start, value_start, value_end
            i += 2  # skip the key and its colon; the value is scanned normally
            continue
        i += 1
    return None


def replace_top_level_value(text: str, key: str, value: Any) -> str:
    """Set `key` in the root object of `text`, changing nothing else.

    The new value is written as indented JSON. When the key is absent it is
    inserted as the root object's first member.

    Raises:
        ValueError: If the root of `text` is not an object.
    """
    tokens = [t for t in _scan(text) if t[2] != _COMMENT]
    if not tokens or text[tokens[0][0]] != "{":
        raise ValueError("JSONC root is not an object")

    span = _top_level_value_span(text, key)
    if span is not None:
        key_start, value_start, value_end = span
        line_start = text.rfind("\n", 0, key_start) + 1
        indent = text[line_start:key_start]
        if indent.strip():
            indent = "  "
        dumped = json.dumps(value, indent=2, ensure_ascii=False)
        return (
            text[:value_start] + dumped.replace("\n", "\n" + indent) + text[value_end:]
        )

    open_brace = tokens[0][0]
    has_members = len(tokens) > 1 and text[tokens[1][0]] != "}"
    dumped = json.dumps(value, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    member = f"\n  {json.dumps(key)}: {dumped}" + ("," if has_members else "\n")
    return text[: open_brace + 1] + member + text[open_brace + 1 :]
