"""Writing files so that one command can be undone.

Every file a command writes goes through one `BatchWriter`. No file changes
before its backup and the batch's record are on disk, so what `restore` reads
is complete even when the command is killed.

A batch is a directory under `BACKUP_ROOT` named by the batch's id. It holds
the backups and `batch.json`, a `Batch`. Host files and command lines may hold
secrets, so only the user can read any of it.
"""

import hashlib
import os
import secrets
import shutil
import stat
import tempfile
from datetime import datetime
from pathlib import Path

from pydantic import ValidationError

from hatch.ir.types import Batch, Failed, Unchanged, Written

# Expanded at each use, so it follows HOME
BACKUP_ROOT = Path("~/.hatch/backups")
_RECORD = "batch.json"


class BatchWriter:
    """Writes the files of one command, and records them as one batch.

    Nothing is made on disk until a file has to change.
    """

    def __init__(self, argv: tuple[str, ...], root: Path = BACKUP_ROOT):
        started_at = datetime.now().astimezone()
        self._batch = Batch(
            id=f"{started_at:%Y%m%d-%H%M%S}-{secrets.token_hex(3)}",
            argv=argv,
            started_at=started_at,
        )
        self._directory = root.expanduser() / self._batch.id

    def write(
        self, path: Path, data: bytes, before: bytes | None, *, backup: bool = True
    ) -> Written | Unchanged | Failed:
        """Make the file at `path` hold `data`, all at once or not at all.

        `before` is what `data` was made from: the file as read, or `None` when
        there was none. A file that holds something else by now is left alone,
        since writing would undo another program's edit.

        A link is followed: the file it leads to changes, the link stays. An
        existing file keeps its mode, a new one is the user's alone. A file
        written twice in one batch keeps its first backup, so that restoring
        gives what was there before the command.
        """
        return self._change(path, data, before, backup)

    def remove(
        self, path: Path, before: bytes, *, backup: bool = True
    ) -> Written | Failed:
        """Take the file at `path` away, under the same rules as `write`.

        `before` is the file as read. Of a link, the file it leads to goes and the
        link stays, so that restoring puts the file back where it was. A file that
        this batch created is still recorded as created: restoring leaves none.
        """
        return self._change(path, None, before, backup)

    def _change(
        self, path: Path, data: bytes | None, before: bytes | None, backup: bool
    ) -> Written | Unchanged | Failed:
        """`write`, or `remove` when `data` is `None`."""
        target = Path(os.path.realpath(path))
        batch = self._batch
        try:
            current = _bytes_at(target)
            if current != before:
                return Failed(path=path, reason="changed since it was read")
            # Nothing to put in a file that is not there: do not make an empty one
            if data == (current or b""):
                return Unchanged(path=path)
            if current is not None and not os.access(target, os.W_OK):
                return Failed(path=path, reason="is read-only")

            self._directory.mkdir(mode=0o700, parents=True, exist_ok=True)
            first = next(
                (f for f in batch.files if os.path.realpath(f.path) == str(target)),
                None,
            )
            if first is not None:
                kept, created = first.backup, first.created
            else:
                kept, created = None, current is None
                if backup and not created:
                    kept = self._directory / f"{len(batch.files)}-{target.name}"
                    _replace(kept, current)
            written = Written(
                path=path,
                backup=kept,
                sha256=None if data is None else hashlib.sha256(data).hexdigest(),
                created=created,
            )
            others = tuple(file for file in batch.files if file is not first)
            self._record(batch.model_copy(update={"files": (*others, written)}))
            if data is None:
                os.unlink(target)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                _replace(target, data)
        except OSError as error:
            self._undo(batch)
            done = "removed" if data is None else "written"
            return Failed(path=path, reason=f"cannot be {done}: {error.strerror}")
        return written

    def close(self) -> Batch | None:
        """The batch as recorded, or `None` when nothing was written."""
        return self._batch if self._batch.files else None

    def _record(self, batch: Batch) -> None:
        _replace(self._directory / _RECORD, batch.model_dump_json(indent=2).encode())
        self._batch = batch

    def _undo(self, before: Batch) -> None:
        """Forget a write that failed; its file was not touched."""
        self._batch = before
        try:
            if before.files:
                self._record(before)
            else:
                shutil.rmtree(self._directory, ignore_errors=True)
        except OSError:
            # The record then names a hash the file does not have, which `restore`
            # takes for a later edit and leaves alone
            pass


def _bytes_at(path: Path) -> bytes | None:
    try:
        return path.read_bytes()
    except FileNotFoundError:
        return None


def _replace(target: Path, data: bytes) -> None:
    """Put a file holding `data` at `target`, whose readers see the old or the new."""
    descriptor, name = tempfile.mkstemp(dir=target.parent, prefix=f".{target.name}.")
    try:
        with open(descriptor, "wb") as file:
            file.write(data)
            file.flush()
            os.fsync(file.fileno())
        if target.exists():
            os.chmod(name, stat.S_IMODE(target.stat().st_mode))
        os.replace(name, target)
    except BaseException:
        os.unlink(name)
        raise


def read_batch(id: str, root: Path = BACKUP_ROOT) -> Batch | Failed:
    """The batch with this id; `Failed` when there is none or its record is broken."""
    record = root.expanduser() / id / _RECORD
    try:
        batch = Batch.model_validate_json(record.read_bytes())
    except FileNotFoundError:
        return Failed(
            path=record, reason=f"does not exist, so there is no batch '{id}'"
        )
    except OSError as error:
        return Failed(path=record, reason=f"cannot be read: {error.strerror}")
    except ValidationError:
        return Failed(path=record, reason="is not a batch record")
    if batch.id != id:
        return Failed(path=record, reason=f"is the record of batch '{batch.id}'")
    return batch


def list_batches(root: Path = BACKUP_ROOT) -> tuple[Batch | Failed, ...]:
    """Every batch, newest first, then the directories whose record is broken."""
    root = root.expanduser()
    directories = sorted(root.iterdir()) if root.is_dir() else []
    read = [read_batch(d.name, root) for d in directories if d.is_dir()]
    batches = [batch for batch in read if isinstance(batch, Batch)]
    batches.sort(key=lambda batch: batch.started_at, reverse=True)
    return (*batches, *(broken for broken in read if isinstance(broken, Failed)))
