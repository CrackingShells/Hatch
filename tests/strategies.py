"""Hypothesis strategies for valid IR values, shared by the generated guards.

They lean toward what R03 and R04 name as hard: reference syntax inside
literals, defaults, empty strings, empty blocks and nulls.
"""

from collections.abc import Collection, Iterator, Mapping, Sequence
from copy import deepcopy
from typing import Any

from hypothesis import strategies as st

from hatch.codecs.common import FieldMap, Fields
from hatch.ir.move import UNSET, concepts_of, universe_of
from hatch.ir.types import (
    DirRef,
    EnvRef,
    HostId,
    HostRef,
    Lit,
    OAuth,
    Part,
    Remote,
    ServerSpec,
    Stdio,
    Timeouts,
    ToolPolicy,
    Transport,
    Value,
)

# No lone surrogate: neither a UTF-8 file nor the Lean oracle can hold one
CHARACTERS = st.characters(exclude_categories=["Cs"])
_HARD_TEXT = ["$", "$$", "${", "${X}", "${X:-d}", "{env:X}", "$X", "}", ":", "-", "\\"]
_TEXT = st.one_of(
    st.sampled_from(["", "npx", "Bearer ", *_HARD_TEXT]),
    st.text(st.sampled_from("${}:-\\aX "), max_size=6),
    st.text(CHARACTERS, max_size=6),
)
_NAMES = st.sampled_from(["TOKEN", "HOME", "a:b", "X}"]) | _TEXT.filter(bool)
_TOOLS = st.lists(st.sampled_from(["read", "write", "delete", "a.b"]), max_size=5)

_LITERALS = st.builds(Lit, text=_TEXT)
_REFERENCES = st.one_of(
    st.builds(EnvRef, var=_NAMES, default=st.none() | _TEXT),
    st.builds(DirRef, dir=st.sampled_from(["project", "home"])),
    st.builds(HostRef, host=st.sampled_from(HostId), expr=_TEXT),
)


def parts() -> st.SearchStrategy[Part]:
    """Any part, the empty literal included."""
    return _LITERALS | _REFERENCES


@st.composite
def values(draw: st.DrawFn) -> Value:
    """A value in normal form: no empty literal, no two literals in a row.

    `st.lists(parts())` gives values that are not.
    """
    literals = st.none() | _LITERALS.filter(lambda part: part.text)
    value = [draw(literals)]
    for reference in draw(st.lists(_REFERENCES, max_size=2)):
        value += [reference, draw(literals)]
    return tuple(part for part in value if part is not None)


def transports() -> st.SearchStrategy[Transport]:
    """Both transports, every remote protocol included."""
    mappings = st.dictionaries(_NAMES, values(), max_size=3)
    return st.one_of(
        st.builds(
            Stdio,
            command=values(),
            args=st.lists(values(), max_size=3),
            env=mappings,
            cwd=st.none() | values(),
            env_file=st.none() | values(),
        ),
        st.builds(
            Remote,
            protocol=st.sampled_from(["auto", "http", "sse", "ws"]),
            url=values(),
            headers=mappings,
            headers_helper=st.none() | values(),
        ),
    )


def bag_values() -> st.SearchStrategy:
    """JSON values for a bag key: nested tables, arrays and nulls."""
    scalars = st.one_of(
        st.none(),
        st.booleans(),
        st.integers(),
        st.floats(allow_nan=False, allow_infinity=False),
        _TEXT,
    )
    return st.recursive(
        scalars,
        lambda inner: st.lists(inner, max_size=3)
        | st.dictionaries(_NAMES, inner, max_size=3),
        max_leaves=6,
    )


def _oauth() -> st.SearchStrategy[OAuth]:
    optional = st.none() | values()
    return st.one_of(
        st.just(OAuth()),
        st.just(OAuth(enterprise_managed=True)),
        st.builds(
            OAuth,
            client_id=optional,
            client_secret=optional,
            scopes=st.lists(_NAMES, max_size=3),
            callback_port=st.none() | st.integers(1024, 65535),
            redirect_uri=optional,
            issuer=optional,
            auth_server_metadata_url=optional,
            client_metadata_url=optional,
            enterprise_managed=st.booleans(),
        ),
    )


def server_specs(
    hosts: Collection[HostId] = tuple(HostId),
) -> st.SearchStrategy[ServerSpec]:
    """Any server, with bag keys for some of `hosts`."""
    milliseconds = st.none() | st.integers(1, 600_000)
    bags = st.dictionaries(_NAMES, bag_values(), max_size=3)
    return st.builds(
        ServerSpec,
        transport=transports(),
        enabled=st.booleans(),
        tools=st.builds(
            ToolPolicy,
            allow=st.none() | _TOOLS,
            deny=_TOOLS,
            auto_approve=st.just("*") | _TOOLS,
        ),
        timeouts=st.builds(Timeouts, startup_ms=milliseconds, tool_ms=milliseconds),
        oauth=st.none() | _oauth(),
        extensions=(
            st.dictionaries(st.sampled_from(list(hosts)), bags, max_size=2)
            if hosts
            else st.just({})
        ),
    )


def holdable_server_specs(
    hosts: Collection[HostId] = tuple(HostId),
    natives: Mapping[HostId, Collection[str]] | None = None,
) -> st.SearchStrategy[ServerSpec]:
    """Servers most hosts can hold: `server_specs`, where few lose no required concept.

    The command, arguments and URL are mostly plain text, and sometimes a reference
    or a literal that looks like one. A variable or header may have the one shape
    that a host with no reference syntax takes: `NAME=${NAME}`, and
    `Authorization: Bearer ${X}`.

    `natives` gives the keys each host has for its settings, as dotted paths. The
    host's bag then has some of them, and unknown keys in the tables they are in.
    """
    plain = ["npx", "-y", "https://x.test/mcp"]
    texts = st.sampled_from(
        [(Lit(text=text),) for text in plain * 7]
        + [(Lit(text="$X"),), (EnvRef(var="TOKEN"),)]
    )
    references = st.sampled_from(["TOKEN", "HOME"]).map(lambda var: EnvRef(var=var))
    settings = st.fixed_dictionaries(
        {
            host: st.dictionaries(_setting_keys(keys), _SETTINGS, max_size=3)
            for host, keys in (natives or {}).items()
        }
    )

    def held(
        spec: ServerSpec,
        text: Value,
        args: list[Value],
        reference: EnvRef | None,
        bags: dict[HostId, dict],
    ) -> ServerSpec:
        transport = spec.transport
        if isinstance(transport, Stdio):
            shaped = {"TOKEN": (reference,)} if reference else {}
            changes = {"command": text, "args": args, "env": transport.env | shaped}
        else:
            bearer = (Lit(text="Bearer "), reference)
            shaped = {"Authorization": bearer} if reference else {}
            changes = {"url": text, "headers": transport.headers | shaped}
        kept = {host: {**spec.extensions.get(host, {}), **bags[host]} for host in bags}
        # Built again, so that the maps are frozen as in any spec
        changed = type(transport)(**{**dict(transport), **changes})
        extensions = {**spec.extensions, **kept}
        fields = {**dict(spec), "transport": changed, "extensions": extensions}
        return ServerSpec(**fields)

    return st.builds(
        held,
        server_specs(hosts),
        texts,
        st.lists(texts, max_size=2),
        st.none() | references,
        settings,
    )


# What a setting may hold that the IR cannot, or that only looks like one
_SETTINGS = bag_values() | st.sampled_from(
    [100, 0.0005, 1500.5, 1e306, True, "auto", "TOKEN", ["TOKEN"], {"TOKEN": "X"}, {}]
)


def _setting_keys(natives: Collection[str]) -> st.SearchStrategy[str]:
    tables = {key.rpartition(".")[0] for key in natives} - {""}
    known = st.sampled_from(sorted({*natives, *tables}))
    unknown = [f"{table}.unknown" for table in sorted(tables)]
    return known | st.sampled_from(unknown) if unknown else known


@st.composite
def native_entries(
    draw: st.DrawFn, fields: Fields, transport: str, bare: Mapping[str, Any]
) -> dict[str, Any]:
    """Entries a host may have in its file: `bare` with more of its keys set.

    A setting has a value its field reads, and the keys of one concept are often
    there together. Few entries have a key of another transport, for a host may
    reject it. No value is null, which a TOML file cannot hold.
    """
    entry = deepcopy(dict(bare))
    settings = _native_settings(fields[transport])
    aliases = [keys for keys in settings if len(keys) > 1]
    for keys in draw(st.lists(st.sampled_from(settings + aliases * 3), max_size=4)):
        some = st.lists(st.sampled_from(sorted(keys)), min_size=1, unique=True)
        for path in draw(st.just(sorted(keys)) | some):
            _set_native(entry, path, draw(st.sampled_from(keys[path])))

    own = {field_map.native for field_map in fields[transport]}
    tables = {path.rpartition(".")[0] for path in own} - {""}
    unknown = ["unknown", *(f"{table}.unknown" for table in sorted(tables))]
    others = {f.native for each in fields.values() for f in each} - own
    groups = [unknown] * 6 + [sorted(tables)] * 2 + [sorted(others)]
    strays = st.sampled_from([keys for keys in groups if keys]).flatmap(st.sampled_from)
    for path in draw(st.lists(strays, max_size=2)):
        _set_native(entry, path, draw(st.sampled_from(_NATIVES)))
    if draw(st.integers(0, 9)) == 9:  # a key with a dot, which is in no table
        entry[f"{draw(st.sampled_from(sorted(own)))}.unknown"] = True
    return entry


_NATIVES: list[Any] = [
    *(True, False, 1, 100, 30_000, 0.0005, 0.5, 1500.5, 1e306),
    *("", "npx", "a b", "auto", "TOKEN", "$X", "${TOKEN}", "https://x.test/mcp"),
    *([], ["read"], ["read", "write"], ["*"], ["TOKEN"]),
    *({}, {"TOKEN": "X"}, {"TOKEN": "${TOKEN}"}, {"Authorization": "TOKEN"}),
    # Beside those, maps that share one name of two
    *(["TOKEN", "OTHER"], {"Authorization": "X", "OTHER": "TOKEN"}),
    {"read": {"limit": 5}},
]


def _native_settings(own: Sequence[FieldMap]) -> list[dict[str, list[Any]]]:
    """For each concept with a key that `bare` may lack, its keys and their values.

    The variables are one concept here, and so are the headers.
    """
    settings: dict[str, dict[str, list[Any]]] = {}
    for field_map in own:
        read = [value for value in _NATIVES if field_map.read(value) is not None]
        concept = ".".join(field_map.concept.split(".")[:2])
        values = read + list(_written(field_map))
        if values:
            settings.setdefault(concept, {})[field_map.native] = values
    required = universe_of().required
    return [
        keys for path, keys in settings.items() if len(keys) > 1 or path not in required
    ]


def _written(field_map: FieldMap) -> Iterator[Any]:
    """What a field writes, for the values that only its host spells this way."""
    for spec in _FULL:
        kept = {
            path.removeprefix(field_map.concept).removeprefix("."): value
            for path, value in concepts_of(spec).items()
            if path == field_map.concept
            or field_map.keyed
            and path.startswith(f"{field_map.concept}.")
        }
        kept = {key: field_map.carry(key, value).value for key, value in kept.items()}
        kept = {key: value for key, value in kept.items() if value is not UNSET}
        if kept:
            yield field_map.write(kept if field_map.keyed else kept[""])


def _set_native(entry: dict[str, Any], path: str, value: Any) -> None:
    *tables, key = path.split(".")
    for table in tables:
        if not isinstance(entry.get(table), dict):
            entry[table] = {}
        entry = entry[table]
    entry[key] = deepcopy(value)


_TOKEN, _PLAIN = EnvRef(var="TOKEN"), (Lit(text="plain"),)
# Every concept set, each transport once
_FULL = (
    ServerSpec(
        transport=Stdio(
            command=_PLAIN,
            args=(_PLAIN,),
            env={"TOKEN": (_TOKEN,), "OTHER": _PLAIN},
            cwd=_PLAIN,
            env_file=_PLAIN,
        ),
        enabled=False,
        tools=ToolPolicy(allow=("read",), deny=("write",), auto_approve="*"),
        timeouts=Timeouts(startup_ms=1500, tool_ms=2000),
    ),
    ServerSpec(
        transport=Remote(
            protocol="http",
            url=_PLAIN,
            headers={"Authorization": (Lit(text="Bearer "), _TOKEN), "X": (_TOKEN,)},
            headers_helper=_PLAIN,
        ),
        enabled=False,
        tools=ToolPolicy(allow=(), deny=("write",), auto_approve=("read",)),
        oauth=OAuth(
            client_id=_PLAIN,
            client_secret=_PLAIN,
            scopes=("read",),
            callback_port=8080,
            redirect_uri=_PLAIN,
            issuer=_PLAIN,
            auth_server_metadata_url=_PLAIN,
            client_metadata_url=_PLAIN,
            enterprise_managed=True,
        ),
    ),
)
