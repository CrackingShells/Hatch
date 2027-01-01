"""G7: a profile Hatch writes reads back the same, and is rewritten byte for byte.

Consumer: everyone whose profiles are in git or a dotfiles repository. A change
of bytes that changes no server is noise in every diff, and a server that reads
back otherwise is a silent change of every host it is applied to.

Files under `tests/test_data/guards/profiles/` are written by hand from R04
(`__reports__/future_direction/04-profile_format_v0.md`), never by running
Hatch. `worked_example.toml` is R04's own.
"""

from pathlib import Path
from typing import Any

import pytest
from hypothesis import given
from hypothesis import strategies as st

from hatch.ir.types import (
    DirRef,
    EnvRef,
    HostId,
    Lit,
    OAuth,
    Refusal,
    Remote,
    ServerSpec,
    Stdio,
    Timeouts,
    ToolPolicy,
    Value,
    equal_as_json,
)
from tests.strategies import CHARACTERS, server_specs

DATA = Path(__file__).resolve().parents[1] / "test_data" / "guards" / "profiles"


def lit(text: str) -> Value:
    return (Lit(text=text),)


WORKED_EXAMPLE = {
    "io.github.acme/search": ServerSpec(
        transport=Stdio(
            command=lit("uvx"),
            args=(lit("acme-search"), lit("--budget=$5")),
            env={
                "LOG_LEVEL": (EnvRef(var="LOG_LEVEL", default="info"),),
                "ACME_TOKEN": (EnvRef(var="ACME_TOKEN"),),
            },
        ),
        timeouts=Timeouts(startup_ms=20000),
        extensions={HostId.CODEX: {"required": True}},
    ),
    "github": ServerSpec(
        transport=Remote(
            protocol="http",
            url=lit("https://api.githubcopilot.com/mcp/"),
            headers={"Authorization": (*lit("Bearer "), EnvRef(var="GITHUB_TOKEN"))},
        ),
        tools=ToolPolicy(deny=("delete_repository",)),
    ),
    "filesystem": ServerSpec(
        transport=Stdio(
            command=lit("npx"),
            args=(
                lit("-y"),
                lit("@modelcontextprotocol/server-filesystem"),
                (DirRef(dir="project"),),
            ),
        ),
        enabled=False,
    ),
}

# Out of order everywhere; capitals sort before small letters, by code point
EDGES = {
    "a": ServerSpec(
        transport=Stdio(
            command=lit("npx"), env={"a": lit("3"), "Z": lit("2"), "A": lit("1")}
        ),
        tools=ToolPolicy(allow=()),
        oauth=OAuth(enterprise_managed=True),
        extensions={
            HostId.CODEX: {
                "trust": True,
                "tools": {"x.y": {"rank": 1, "mode": "ask"}},
                "ratio": 1.0,
                "price": "$5",
                "kept": {"b": 1},
            }
        },
    ),
    "B": ServerSpec(
        transport=Remote(
            protocol="auto",
            url=(),
            headers={
                "accept": lit("b"),
                "X-Trace": (EnvRef(var="TRACE", default=""),),
                "Accept": lit("a"),
            },
        ),
        tools=ToolPolicy(auto_approve="*"),
        oauth=OAuth(),
    ),
}


def _holds_null(value: Any) -> bool:
    if isinstance(value, dict):
        return any(map(_holds_null, value.values()))
    return value is None or isinstance(value, tuple) and any(map(_holds_null, value))


_SERVERS = st.dictionaries(
    st.sampled_from(["a", "B", "a.b", "", 'q"', "é\n"])
    | st.text(CHARACTERS, max_size=4),
    # Invariant 1 of R04 leaves out nulls, which TOML cannot hold
    server_specs().filter(lambda spec: not _holds_null(spec.extensions)),
    max_size=3,
)


def _reversed(value: Any) -> Any:
    """The same JSON, its tables in the opposite order."""
    if isinstance(value, dict):
        return {key: _reversed(value[key]) for key in reversed(value)}
    if isinstance(value, list | tuple):
        return [_reversed(item) for item in value]
    return value


@given(servers=_SERVERS)
def test_g7_round_trip(servers: dict[str, ServerSpec]) -> None:
    """Every profile reads back as it was, and the order of its tables is no change."""
    from hatch.profiles.store import Profile, dump, loads

    profile = Profile(servers=servers)
    data = dump(profile)
    read = loads(data, Path("p.toml"))

    assert isinstance(read, Profile), read
    assert equal_as_json(read, profile)
    assert dump(read) == data
    shuffled = Profile.model_validate(_reversed(profile.model_dump()))
    assert dump(shuffled) == data


@pytest.mark.parametrize(
    "name, servers", [("worked_example", WORKED_EXAMPLE), ("edges", EDGES)]
)
def test_g7_canonical_bytes(name: str, servers: dict[str, ServerSpec]) -> None:
    """A profile is written as R04 shows it, defaults absent and tables sorted."""
    from hatch.profiles.store import Profile, dump, load

    path = DATA / f"{name}.toml"
    profile = Profile(servers=servers)

    assert dump(profile).decode() == path.read_text(encoding="utf-8")
    assert load(path) == profile


def test_g7_written_defaults_are_dropped() -> None:
    """A default written by hand is accepted, named in a note, and not written again."""
    from hatch.profiles.store import Profile, dump, load

    read = load(DATA / "hand_written.toml")

    assert isinstance(read, Profile), read
    assert dump(read) == (DATA / "hand_written.canonical.toml").read_bytes()
    assert {note.server for note in read.notes} == {"fs"}
    assert sorted(note.key for note in read.notes) == [
        "args",
        "enabled",
        "env",
        "extensions.codex",
        "oauth.enterprise_managed",
        "oauth.scopes",
        "timeouts",
        "tools.deny",
    ]


@pytest.mark.parametrize(
    "bag, key",
    [
        ({"k": "sk-123\ud800"}, "servers.a.extensions.codex.k"),
        ({"k": [{"x\ud800": 1}]}, 'servers.a.extensions.codex.k[0]."x\\ud800"'),
    ],
    ids=["value", "key"],
)
def test_g7_invalid_unicode_is_refused(bag: dict[str, Any], key: str) -> None:
    """JSON can hold half a character, and TOML cannot: the refusal says only where."""
    from hatch.profiles.store import Profile, dump

    bad = EDGES["a"].model_copy(update={"extensions": {HostId.CODEX: bag}})
    refusal = dump(Profile(servers={"B": EDGES["B"], "a": bad}))

    assert isinstance(refusal, Refusal), refusal
    assert refusal.name == "a" and f"`{key}`" in refusal.reason
    assert "sk-123" not in repr(refusal)
    refusal.reason.encode()


def test_g7_null_drops_the_innermost_key() -> None:
    """A null takes its own key with it, or its array's, and no more; each is stated."""
    from hatch.profiles.store import Profile, drop_nulls, dump

    edges = EDGES["a"]
    bag = dict(edges.extensions[HostId.CODEX])
    bag |= {
        "x": None,
        "list": (1, None),
        "tables": ({"a": None},),
        "kept": {"b": 1, "a.b": None, "deep": None},
    }
    with_nulls = edges.model_copy(update={"extensions": {HostId.CODEX: bag}})
    spec, losses = drop_nulls(with_nulls)

    assert spec == edges
    assert {loss.concept for loss in losses} == {
        "extensions.codex.x",
        "extensions.codex.list",
        "extensions.codex.tables",
        'extensions.codex.kept."a.b"',
        "extensions.codex.kept.deep",
    }
    assert len(losses) == 5 and all("null" in loss.reason for loss in losses)
    servers = {"a": with_nulls, "B": EDGES["B"]}
    assert dump(Profile(servers=servers)) == (DATA / "edges.toml").read_bytes()
