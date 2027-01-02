"""Reading and parsing a file, with one wording for what can go wrong."""

from collections.abc import Callable
from pathlib import Path

from hatch.ir.types import Failed


def bytes_at(path: Path) -> bytes | None:
    """The bytes of a file, `None` when there is none; raises other `OSError`s."""
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def read_bytes(path: Path) -> bytes | None | Failed:
    """`bytes_at`, with `Failed` for a file that cannot be read."""
    try:
        return bytes_at(path)
    except OSError as error:
        return Failed(path=path, reason=f"cannot be read: {error.strerror}")


def parse_bytes[T](
    path: Path, data: bytes, format: str, parse: Callable[[str], T]
) -> T | Failed:
    """What `parse` makes of the text in `data`, the bytes of the file at `path`."""
    try:
        # Some editors start a file with a BOM
        return parse(data.decode("utf-8-sig"))
    except UnicodeDecodeError:
        return Failed(path=path, reason="is not UTF-8 text")
    except (ValueError, RecursionError) as error:
        return Failed(path=path, reason=f"is not valid {format.upper()}: {error}")
