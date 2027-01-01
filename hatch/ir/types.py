"""Types of the canonical IR: servers, the places they live in, plans and errors.

Every model is frozen and rejects unknown fields; a spec is frozen all the way
down. Validators give each meaning one representation, so equal specs mean the
same: a concept at its default is the absent concept, whether it was passed or
not. Equality misses in two places: values not in normal form can differ and
mean the same, and `True == 1` in a bag. `equal_as_json` tells the latter apart: use
it, not `==`, to decide whether something changed.

Errors are values, not exceptions, so one host failing never stops the others.
"""

from collections.abc import Iterator, Mapping
from enum import StrEnum
from pathlib import Path
from types import NoneType, UnionType
from typing import (
    Annotated,
    Any,
    Literal,
    NoReturn,
    Self,
    TypeAliasType,
    Union,
    get_args,
    get_origin,
)

from pydantic import (
    AfterValidator,
    AllowInfNan,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    Strict,
    StrictBool,
    StrictInt,
    field_validator,
    model_validator,
)


class Frozen(BaseModel):
    """The base of every IR value: immutable, and closed to unknown fields."""

    # Inputs may be secrets. `ValidationError.errors()` still holds them under
    # `input`: never put that in a reason
    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)


class FrozenDict(dict):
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


type FrozenMap[K, V] = Annotated[Mapping[K, V], AfterValidator(FrozenDict)]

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


def equal_as_json(a: Any, b: Any) -> bool:
    """Whether two values are the same JSON; IR values compare field by field.

    A boolean equals no number, though Python has `True == 1`. `1` equals `1.0`,
    and the order of keys does not count. A list equals a tuple of its items.
    A float equals the integer of the same value, however large (`1e23`).
    """
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, BaseModel) and type(a) is type(b):
        return equal_as_json(dict(a), dict(b))
    if isinstance(a, Mapping) and isinstance(b, Mapping):
        return a.keys() == b.keys() and all(equal_as_json(a[k], b[k]) for k in a)
    if isinstance(a, list | tuple) and isinstance(b, list | tuple):
        return len(a) == len(b) and all(map(equal_as_json, a, b))
    return a == b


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


class Lit(Frozen):
    """Literal text."""

    text: str


class EnvRef(Frozen):
    """A reference to an environment variable."""

    var: str = Field(min_length=1)
    default: str | None = None


class DirRef(Frozen):
    """A reference to a directory the host knows."""

    dir: Literal["project", "home"]


class HostRef(Frozen):
    """A reference only one host understands, such as VS Code's `input:<id>`."""

    host: HostId
    expr: str


Part = Lit | EnvRef | DirRef | HostRef
# Any sequence of parts is valid here; `hatch.ir.template` gives the normal form
Value = tuple[Part, ...]


class Stdio(Frozen):
    """A server the host starts as a process."""

    kind: Literal["stdio"] = "stdio"
    command: Value
    args: tuple[Value, ...] = ()
    env: FrozenMap[str, Value] = FrozenDict()
    cwd: Value | None = None
    env_file: Value | None = None


class Remote(Frozen):
    """A server the host connects to."""

    kind: Literal["remote"] = "remote"
    protocol: Literal["auto", "http", "sse", "ws"]
    url: Value
    headers: FrozenMap[str, Value] = FrozenDict()
    headers_helper: Value | None = None


Transport = Annotated[Stdio | Remote, Field(discriminator="kind")]

AllTools = Literal["*"]
ToolNames = Annotated[
    tuple[str, ...], AfterValidator(lambda names: tuple(sorted(set(names))))
]


class ToolPolicy(Frozen):
    """Which tools the host offers and which it runs without asking.

    `allow=None` allows every tool and `allow=()` none.
    """

    allow: ToolNames | None = None
    deny: ToolNames = ()
    auto_approve: AllTools | ToolNames = ()


class Timeouts(Frozen):
    """Whole milliseconds; `None` leaves the host's default."""

    startup_ms: StrictInt | None = None
    tool_ms: StrictInt | None = None


class OAuth(Frozen):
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
    AfterValidator(lambda bags: FrozenDict({h: b for h, b in bags.items() if b})),
]


class ServerSpec(Frozen):
    """One MCP server.

    `extensions` holds, per host, the native keys only that host defines. A
    host with no such key has no bag.
    """

    transport: Transport
    enabled: StrictBool = True
    tools: ToolPolicy = ToolPolicy()
    timeouts: Timeouts = Timeouts()
    oauth: OAuth | None = None
    extensions: Extensions = FrozenDict()


# A dotted field path of a spec: `transport.headers`, `extensions.codex.required`
ConceptPath = str


def concept_paths(
    spec_type: type[BaseModel], *specs: BaseModel
) -> tuple[ConceptPath, ...]:
    """The concepts of a kind, in field order, computed from its spec type.

    Every spec type has `extensions`, as `ServerSpec` does. The type does not
    know its keys, so those listed are the ones the given specs hold. An optional
    block (`oauth`) is a concept too, because an empty block differs from no
    block: it compares only whether the block is present, and its fields are
    their own concepts.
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
        options = tuple(_options(field.annotation))
        blocks = [
            t for t in options if isinstance(t, type) and issubclass(t, BaseModel)
        ]
        if not blocks or NoneType in options:
            yield prefix + name
        for block in blocks:
            yield from _field_paths(block, f"{prefix}{name}.")


def _options(kind: Any) -> Iterator[Any]:
    """The members of a union, or the type alone, seen through aliases.

    A generic alias must use its parameters in the order it declares them.
    """
    origin = get_origin(kind)
    if isinstance(kind, TypeAliasType):
        yield from _options(kind.__value__)
    elif isinstance(origin, TypeAliasType):
        yield from _options(origin.__value__[get_args(kind)])
    elif origin is Annotated:
        yield from _options(get_args(kind)[0])
    elif origin in (Union, UnionType):
        for option in get_args(kind):
            yield from _options(option)
    else:
        yield kind


class ScopeName(StrEnum):
    """Where a host keeps a configuration; the set is closed."""

    USER = "user"
    PROJECT = "project"
    LOCAL = "local"


def _absolute(path: Path) -> Path:
    if not path.is_absolute():
        raise ValueError(f"{path} is not absolute")
    return path


AbsolutePath = Annotated[Path, AfterValidator(_absolute)]


class Address(Frozen):
    """One file of one host. `project_dir` is where the command looks from."""

    host: HostId
    scope: ScopeName
    project_dir: AbsolutePath


# Every installed host, in `HostPattern.host`; no profile can have this name
ALL: Literal["all"] = "all"
# Every scope the host has, in `HostPattern.scope`
ANY: Literal["*"] = "*"


class ProfileRef(Frozen):
    """A profile by name, in the profiles directory."""

    name: str

    @field_validator("name")
    @classmethod
    def _not_a_host(cls, name: str) -> str:
        if name == ALL or name in HostId:
            raise ValueError(f"'{name}' names a host, not a profile")
        return name


class ProfilePath(Frozen):
    """A profile by file, wherever it is."""

    path: AbsolutePath


Place = Address | ProfileRef | ProfilePath


class HostPattern(Frozen):
    """Host addresses as typed: `HOST`, `HOST:SCOPE`, `HOST:*`, `all:*`.

    `scope=None` means none was given; the verb decides which it means.
    """

    host: HostId | Literal["all"]
    scope: ScopeName | Literal["*"] | None = None


class ScopeDecl(Frozen):
    """A scope a host has, described as the host defines it."""

    name: ScopeName
    needs_project: bool
    description: str


class MapAt(Frozen):
    """Entries keyed by name in the table at `pointer`."""

    pointer: tuple[str, ...]
    dialect: str


class ArrayAt(Frozen):
    """Entries in the array at `pointer`, each naming itself in `key_field`."""

    pointer: tuple[str, ...]
    key_field: str
    dialect: str


Layout = MapAt | ArrayAt

# Name, layout, native value
type Entry[L, E] = tuple[str, L, E]


class Location(Frozen):
    """The file behind an address, and where entries sit in it.

    `notes` tell the user what the host does with the file (shadowing, trust).
    """

    path: Path
    format: Literal["json", "jsonc", "toml"]
    layouts: tuple[Layout, ...]
    default_layout: Layout
    notes: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _default_among_layouts(self) -> Self:
        if self.default_layout not in self.layouts:
            raise ValueError("the default layout is not one of the layouts")
        return self


class Undecodable(Frozen):
    """A native entry the host itself would reject, kept as read."""

    name: str
    raw: Any
    reason: str


class ConceptLoss(Frozen):
    """A concept the target does not hold as the source has it."""

    concept: ConceptPath
    reason: str


class Encoded(Frozen):
    """A native entry, with what it could not carry."""

    native: Any
    losses: tuple[ConceptLoss, ...] = ()


class Inexpressible(Frozen):
    """A server the host cannot hold, because a required concept is lost."""

    losses: tuple[ConceptLoss, ...]


class Refusal(Frozen):
    """Something Hatch will not do, decided before any file is touched.

    `reason` is a full clause ("the file holds 'x' twice"). `place` and `name` say
    what is refused, when it is one place or one entry.
    """

    reason: str
    place: Place | None = None
    name: str | None = None


class Failed(Frozen):
    """A file that could not be read or written; it is left as it was.

    `reason` is a predicate whose subject is `path` ("is read-only").
    """

    path: Path
    reason: str


class Relation(StrEnum):
    """How what the target would hold compares with what it holds."""

    ONLY_LEFT = "+"
    DIFFERS = "~"
    SAME = "="
    ONLY_RIGHT = "·"
    INEXPRESSIBLE = "!"


class Action[S](Frozen):
    """What a verb does to one entry; a `put` holds the spec to write."""

    kind: Literal["none", "put", "remove", "skip"]
    spec: S | None = None

    @model_validator(mode="after")
    def _spec_iff_put(self) -> Self:
        if (self.kind == "put") != (self.spec is not None):
            raise ValueError("an action holds a spec exactly when it is a put")
        return self


class EntryPlan[S](Frozen):
    """One entry name of a place: how its two sides relate and what is done.

    `changed` lists the concepts whose value on the right changes, dropped
    ones included; `losses` those of the source the target cannot hold.
    """

    name: str
    left: S | Undecodable | None
    right: S | Undecodable | None
    relation: Relation
    changed: tuple[ConceptPath, ...] = ()
    losses: tuple[ConceptLoss, ...] = ()
    action: Action[S]
    note: str | None = None


class PlacePlan(Frozen):
    """What a verb does at one place.

    `failed` says why the place could not be read. It then has no entries, which
    does not mean that it is empty.
    """

    place: Place
    location: Location
    exists: bool
    entries: tuple[EntryPlan, ...]
    failed: Failed | None = None

    @model_validator(mode="after")
    def _no_entries_if_failed(self) -> Self:
        if self.failed is not None and self.entries:
            raise ValueError("a place that could not be read has no entries")
        return self


Verb = Literal["diff", "apply", "unapply", "add", "remove", "save"]


class Plan(Frozen):
    """What a command would do; diff, dry run, prompt and result render it.

    `source` is `None` for the verbs that take none (`add`, `remove`).
    """

    verb: Verb
    argv: tuple[str, ...]
    project_dir: AbsolutePath
    source: Place | None
    places: tuple[PlacePlan, ...]
    refusals: tuple[Refusal, ...] = ()


class Written(Frozen):
    """A file Hatch wrote or removed, as `restore` needs it.

    `path` is the name Hatch was given, possibly a link; the file itself, written
    or created, is at the path it resolves to.
    `created` says that no file was there before the write, so there was nothing
    to back up. Without it, `backup=None` means that the user wanted none.
    `sha256` is of the bytes written, `None` when the file was removed.
    """

    path: Path
    backup: Path | None
    sha256: str | None
    created: StrictBool

    @model_validator(mode="after")
    def _no_backup_of_nothing(self) -> Self:
        if self.created and self.backup is not None:
            raise ValueError("a created file has no backup")
        return self


class Unchanged(Frozen):
    """A file that already held what the plan writes; it was not touched."""

    path: Path


class Refused(Frozen):
    """A file Hatch could read but would not write; it is left as it was.

    `reason` is a full clause, as in `Refusal`.
    """

    path: Path
    reason: str


Outcome = Written | Unchanged | Failed | Refused


class Batch(Frozen):
    """The files one command wrote."""

    id: str
    argv: tuple[str, ...]
    started_at: AwareDatetime
    files: tuple[Written, ...] = ()


class Applied(Frozen):
    """A plan carried out: one outcome per place, in the plan's order.

    `batch` is `None` when nothing was written.
    """

    plan: Plan
    outcomes: tuple[Outcome, ...]
    batch: Batch | None
