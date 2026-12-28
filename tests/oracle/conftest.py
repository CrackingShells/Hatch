"""The `oracle` fixture, and the one rule that keeps O guards out of a run."""

import os
import shutil
from collections.abc import Iterator

import pytest

from tests.oracle.client import Oracle


@pytest.fixture(scope="session")
def oracle() -> Iterator[Oracle]:
    """The Lean models, built and started when the first `oracle` test asks for them."""
    client = Oracle()
    yield client
    client.close()


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Skip O guards where the models cannot, or by the PI's decision do not, run."""
    if shutil.which("lake") and not os.environ.get("CI"):
        return
    skip = pytest.mark.skip(reason="needs lake; O guards run locally (PI 2026-12-18)")
    for item in items:
        if item.get_closest_marker("oracle"):
            item.add_marker(skip)
