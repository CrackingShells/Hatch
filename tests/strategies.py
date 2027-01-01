"""Hypothesis strategies for valid IR values, shared by the generated guards.

They lean toward what R03 and R04 name as hard: reference syntax inside
literals, defaults, empty strings, empty blocks and nulls.
"""

from collections.abc import Collection, Mapping

from hypothesis import strategies as st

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
