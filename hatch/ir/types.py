"""Types of the canonical IR: what a server is, whatever host it lives on.

Every model is frozen all the way down and rejects unknown fields. Validators
give each meaning one representation, so two specs mean the same exactly when
they are equal: a concept at its default is the absent concept, whether it was
passed or not.
"""

from collections.abc import Iterator, Mapping
from enum import StrEnum
from types import NoneType, UnionType
from typing import Annotated, Any, Literal, NoReturn, Union, get_args, get_origin

from pydantic import (
    AfterValidator,
    AllowInfNan,
    BaseModel,
    ConfigDict,
    Field,
    Strict,
    StrictBool,
    StrictInt,
)


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class _FrozenDict(dict):
    """A dict that cannot change, so frozen models holding one are hashable.

    It stays a dict so that `json` and `tomli_w` write it as one. `d | other`
    gives a plain, mutable dict.
    """

    def _refuse(self, *args: Any, **kwargs: Any) -> NoReturn:
        raise TypeError("IR mappings are immutable")

    __setitem__ = __delitem__ = __ior__ = _refuse
    clear = pop = popitem = setdefault = update = _refuse

    def __hash__(self) -> int:
        return hash(frozenset(self.items()))

    def __reduce__(self) -> tuple:
        return type(self), (dict(self),)


type FrozenMap[K, V] = Annotated[Mapping[K, V], AfterValidator(_FrozenDict)]

# pydantic's JsonValue with arrays as tuples and tables as frozen mappings
type FrozenJson = (
    None
    | StrictBool
    | StrictInt
    | Annotated[float, Strict(), AllowInfNan(False)]
    | str
    | tuple[FrozenJson, ...]
    | FrozenMap[str, FrozenJson]
)


class HostId(StrEnum):
    """The agent hosts Hatch reads and writes; the set is closed."""

    CLAUDE_CODE = "claude-code"
    CLAUDE_DESKTOP = "claude-desktop"
    VSCODE = "vscode"
    COPILOT = "copilot"
    CURSOR = "cursor"
    KIRO = "kiro"
    GEMINI = "gemini"
    CODEX = "codex"
    MISTRAL_VIBE = "mistral-vibe"
    OPENCODE = "opencode"
    AUGMENT = "augment"
    LMSTUDIO = "lmstudio"


Kind = Literal["mcp-server"]


class Lit(_Frozen):
    """Literal text."""

    text: str


class EnvRef(_Frozen):
    """A reference to an environment variable."""

    var: str = Field(min_length=1)
    default: str | None = None


class DirRef(_Frozen):
    """A reference to a directory the host knows."""

    dir: Literal["project", "home"]


class HostRef(_Frozen):
    """A reference only one host understands, such as VS Code's `input:<id>`."""

    host: HostId
    expr: str


Part = Lit | EnvRef | DirRef | HostRef
# Any sequence of parts is valid here; `hatch.ir.template` gives the normal form
Value = tuple[Part, ...]


class Stdio(_Frozen):
    """A server the host starts as a process."""

    kind: Literal["stdio"] = "stdio"
    command: Value
    args: tuple[Value, ...] = ()
    env: FrozenMap[str, Value] = _FrozenDict()
    cwd: Value | None = None
    env_file: Value | None = None


class Remote(_Frozen):
    """A server the host connects to."""

    kind: Literal["remote"] = "remote"
    protocol: Literal["auto", "http", "sse", "ws"]
    url: Value
    headers: FrozenMap[str, Value] = _FrozenDict()
    headers_helper: Value | None = None


Transport = Annotated[Stdio | Remote, Field(discriminator="kind")]

AllTools = Literal["*"]
ToolNames = Annotated[
    tuple[str, ...], AfterValidator(lambda names: tuple(sorted(set(names))))
]


class ToolPolicy(_Frozen):
    """Which tools the host offers and which it runs without asking.

    `allow=None` allows every tool and `allow=()` none.
    """

    allow: ToolNames | None = None
    deny: ToolNames = ()
    auto_approve: AllTools | ToolNames = ()


class Timeouts(_Frozen):
    """Whole milliseconds; `None` leaves the host's default."""

    startup_ms: StrictInt | None = None
    tool_ms: StrictInt | None = None


class OAuth(_Frozen):
    """OAuth settings of a server; `OAuth()` is a block with nothing set."""

    client_id: Value | None = None
    client_secret: Value | None = None
    scopes: tuple[str, ...] = ()
    callback_port: StrictInt | None = None
    redirect_uri: Value | None = None
    issuer: Value | None = None
    auth_server_metadata_url: Value | None = None
    client_metadata_url: Value | None = None
    enterprise_managed: StrictBool = False


Extensions = Annotated[
    FrozenMap[HostId, FrozenMap[str, FrozenJson]],
    AfterValidator(lambda bags: _FrozenDict({h: b for h, b in bags.items() if b})),
]


class ServerSpec(_Frozen):
    """One MCP server.

    `extensions` holds, per host, the native keys only that host defines. A
    host with no such key has no bag.
    """

    transport: Transport
    enabled: StrictBool = True
    tools: ToolPolicy = ToolPolicy()
    timeouts: Timeouts = Timeouts()
    oauth: OAuth | None = None
    extensions: Extensions = _FrozenDict()


# A dotted field path of a spec: `transport.headers`, `extensions.codex.required`
ConceptPath = str


def concept_paths(
    spec_type: type[BaseModel], *specs: BaseModel
) -> tuple[ConceptPath, ...]:
    """The concepts of a kind, in field order, computed from its spec type.

    The type does not know the keys of `extensions`, so those listed are the
    ones the given specs hold. An optional block (`oauth`) is a concept beside
    its fields, because an empty block differs from no block.
    """
    bag_keys = {
        f"extensions.{host}.{key}"
        for spec in specs
        for host, bag in spec.extensions.items()
        for key in bag
    }
    return (*dict.fromkeys(_field_paths(spec_type)), *sorted(bag_keys))


def _field_paths(model: type[BaseModel], prefix: str = "") -> Iterator[ConceptPath]:
    for name, field in model.model_fields.items():
        if name == "extensions":
            continue
        kind = field.annotation
        options = get_args(kind) if get_origin(kind) in (Union, UnionType) else (kind,)
        blocks = [
            t for t in options if isinstance(t, type) and issubclass(t, BaseModel)
        ]
        if not blocks or NoneType in options:
            yield prefix + name
        for block in blocks:
            yield from _field_paths(block, f"{prefix}{name}.")
