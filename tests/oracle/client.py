"""The frozen Lean models of `__design__/`, called like a function.

The requests and answers of each model are the JSON shapes of
`__reports__/foundation_rework/02-oracle_probe_findings_v0.md` (section "Wire format"), with
the model's name under `"model"`.
"""

import json
import subprocess
import tempfile
import threading
from pathlib import Path
from typing import Any

PROJECT = Path(__file__).parent
EXECUTABLE = PROJECT / ".lake" / "build" / "bin" / "oracle"
BUILD_TIMEOUT = 600.0
CASE_TIMEOUT = 10.0


class OracleError(Exception):
    """The oracle did not answer: never a verdict on the code under test."""


class Oracle:
    """One build and one process for all the cases of a session."""

    def __init__(self) -> None:
        self._build()
        # A file, not a pipe: a pipe nobody reads fills up and blocks the process.
        self._stderr = tempfile.TemporaryFile()
        self._process = subprocess.Popen(
            [EXECUTABLE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=self._stderr,
        )
        # The first case after a build takes ~1 s, more than Hypothesis allows an example.
        self("Template", op="norm", value=[])

    @staticmethod
    def _build() -> None:
        try:
            build = subprocess.run(
                ["lake", "build", "oracle"],
                cwd=PROJECT,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                encoding="utf-8",
                errors="replace",
                timeout=BUILD_TIMEOUT,
            )
        except subprocess.TimeoutExpired as error:
            raise OracleError(
                f"`lake build oracle` did not end in {BUILD_TIMEOUT} s"
            ) from error
        if build.returncode != 0:
            raise OracleError(f"`lake build oracle` failed:\n{build.stdout}")

    def __call__(self, model: str, **case: Any) -> dict[str, Any]:
        """The model's answer to one case, e.g. `oracle("Template", op="norm", value=[])`.

        Raises `OracleError` when there is no answer to compare with: the case does not
        decode, it breaks an obligation of the model, or the process died, hung or
        answered something else than a JSON object. A case that JSON cannot carry to
        Lean is never sent: a lone surrogate raises `UnicodeEncodeError`, and `nan` or an
        infinity `ValueError`.

        Compare `ValueSyntax`'s `print` only on normal, well-formed values: no empty
        literal, no two literals in a row, no empty variable name, no host named `""` or
        `"dir"`. The model prints the others too, but its laws say nothing of them.
        """
        request = {"model": model, **case}
        # Encoded strictly: Lean would read an escaped lone surrogate as U+FFFD, and so
        # answer another case.
        line = json.dumps(request, ensure_ascii=False, allow_nan=False).encode("utf-8")
        reply = self._exchange(line + b"\n")
        try:
            answer = json.loads(reply)
        except ValueError as error:
            raise OracleError(f"malformed answer {reply!r} to {request}") from error
        if not isinstance(answer, dict):
            raise OracleError(f"malformed answer {reply!r} to {request}")
        if "error" in answer:
            raise OracleError(f"{answer['error']}, in {request}")
        return answer

    def _exchange(self, line: bytes) -> bytes:
        # Killing the process ends a blocked write or read, whichever it is.
        watchdog = threading.Timer(CASE_TIMEOUT, self._process.kill)
        watchdog.start()
        try:
            self._process.stdin.write(line)
            self._process.stdin.flush()
            reply = self._process.stdout.readline()
        except OSError:
            reply = b""
        finally:
            watchdog.cancel()
        if not reply.endswith(b"\n"):
            raise OracleError(self._death(line))
        return reply

    def _death(self, line: bytes) -> str:
        self._process.kill()
        status = self._process.wait()
        self._stderr.seek(0)
        return (
            f"the oracle process is dead (status {status}; it is killed after "
            f"{CASE_TIMEOUT} s without an answer) at case {line!r}\n"
            f"{self._stderr.read().decode('utf-8', 'replace')}"
        )

    def close(self) -> None:
        """End the process; it holds nothing worth a graceful stop."""
        self._process.kill()
        # Reaps the process and closes its pipes, whatever a failed write left in them.
        self._process.communicate()
        self._stderr.close()
