"""The `oracle` fixture, and the one rule that keeps O guards out of a run."""

import os
import shutil
import subprocess
from collections.abc import Iterator

import pytest

from tests.oracle.client import PROJECT, Oracle


@pytest.fixture(scope="session")
def oracle() -> Iterator[Oracle]:
    """The Lean models, built and started when the first `oracle` test asks for them."""
    client = Oracle()
    yield client
    client.close()


# Last, so that `-m` and `-k` have already dropped the items that will not run.
@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Skip O guards where the models cannot, or by the PI's decision do not, run."""
    guards = [item for item in items if item.get_closest_marker("oracle")]
    if guards and (reason := _why_not()):
        for item in guards:
            item.add_marker(pytest.mark.skip(reason=reason))


def _why_not() -> str | None:
    if os.environ.get("CI") or not shutil.which("lake"):
        return "needs lake; O guards run locally (PI 2026-12-18)"
    if not shutil.which("elan"):
        return None
    # elan puts a `lake` on PATH that downloads the pinned toolchain (~3 GB) if it is absent.
    pin = (PROJECT / "lean-toolchain").read_text(encoding="utf-8").strip()
    listed = subprocess.run(
        ["elan", "toolchain", "list"], stdout=subprocess.PIPE, encoding="utf-8"
    )
    # A line is a toolchain, then perhaps "(default)".
    if pin in (line.split()[0] for line in listed.stdout.splitlines() if line.strip()):
        return None
    return f"needs the pinned Lean toolchain: `elan toolchain install {pin}`"
