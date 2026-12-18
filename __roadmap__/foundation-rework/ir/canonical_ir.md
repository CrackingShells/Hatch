# Canonical IR types

**Goal**: The IR of R03 exists as frozen Pydantic types in `hatch/ir/`, with the codec protocol and the plan types every later leaf builds on.
**Pre-conditions**:
- [ ] `uv_toolchain` done
**Success Gates**:
- ⬜ `hatch.ir.types` and `hatch.ir.codec` hold every type of R03 §The types, with the batch change of R06 (`Batch.files`)
- ⬜ Defaults are stored as absent (A1) and tool lists sorted and de-duplicated (I3) by validators; every model is frozen with `extra="forbid"`
- ⬜ `tests/strategies.py` generates valid `Value`s and `ServerSpec`s biased toward R03's hard cases
- ⬜ The old suite passes unchanged
**References**: [R03 §The types](../../../__reports__/future_direction/03-ir_spec_v0.md) — the spec, places, codecs and plans; [R03 §Error model](../../../__reports__/future_direction/03-ir_spec_v0.md) — errors are values; [R06 §The restore check and §Module and data layout](../../../__reports__/future_direction/05-roadmap_design_v1.md)

## Step 1: Add the server spec
**Goal**: A server entry has one canonical, host-independent type.
**Implementation Logic**:
In `hatch/ir/types.py`, as R03 writes them: `HostId` (a `StrEnum` of the twelve hosts, `copilot` included, I10), `Kind = Literal["mcp-server"]`, `Part = Lit | EnvRef | DirRef | HostRef`, `Value` (a tuple of parts; normal form is computed by `template`, not here), `Stdio`, `Remote` (with `protocol: auto | http | sse | ws`, D1, D9), `Transport` discriminated on `kind`, `ToolPolicy` (`allow` `None` means all, `deny`, `auto_approve: AllTools | tuple`), `Timeouts` (whole milliseconds, I2), `OAuth` (the D5/D10 fields and `enterprise_managed`, D22), `ServerSpec` with `extensions: Mapping[HostId, Mapping[str, JsonValue]]` (D6).

Frozen models, `extra="forbid"`. Validators normalise at the edges: a concept at its default is absent (A1: `enabled=True`, `None` timeouts, empty tool lists, `OAuth()` with nothing set is kept, as R04's G7 row needs); tool lists sorted and de-duplicated (I3). A `concept_paths(spec_type)` function computes the `ConceptPath`s from the type, bag keys as `extensions.<host>.<key>`, so no list is kept by hand (R03 risk "the concept list drifts").

Confirms may check the validators while building; they are culled before the leaf closes.
**Deliverables**: `hatch/ir/__init__.py`; `hatch/ir/types.py`: `HostId`, `Kind`, `Lit`, `EnvRef`, `DirRef`, `HostRef`, `Part`, `Value`, `Stdio`, `Remote`, `Transport`, `AllTools`, `ToolPolicy`, `Timeouts`, `OAuth`, `ServerSpec`, `ConceptPath`, `concept_paths`
**Consistency Checks**: `uv run python -c "import hatch.ir.types"` and `uv run pytest -q` pass (expected: PASS)
**Commit**: `feat(ir): add the canonical server spec`

## Step 2: Add places, layouts and error values
**Goal**: Every verb can name where it reads and writes, and every failure is a value.
**Implementation Logic**:
In `hatch/ir/types.py`: `ScopeName` (closed: user, project, local; I1), `Address(host, scope, project_dir)` with an absolute `project_dir` (R02 decision 3), `ProfileRef(name)` (its validator refuses a `HostId` and `all`, R02 decision 2, N1), `ProfilePath` for a place given as a path (N11), `Place = Address | ProfileRef | ProfilePath`, `HostPattern(host | ALL, scope | ANY | None)` for `HOST`, `HOST:*`, `all:*` (Q1), `ScopeDecl`, `Layout = MapAt(pointer, dialect) | ArrayAt(pointer, key_field, dialect)` (T3), `Location(path, format, layouts, default_layout, notes)` (T6). Errors (R03 §Error model): `Undecodable(name, raw, reason)`, `ConceptLoss(concept, reason)`, `Encoded(native, losses)`, `Inexpressible(losses)`, `Refusal(reason, …)`, `Failed(path, reason)`.
**Deliverables**: `hatch/ir/types.py`: `ScopeName`, `Address`, `ProfileRef`, `ProfilePath`, `Place`, `HostPattern`, `ScopeDecl`, `MapAt`, `ArrayAt`, `Layout`, `Location`, `Undecodable`, `ConceptLoss`, `Encoded`, `Inexpressible`, `Refusal`, `Failed`
**Consistency Checks**: `uv run pytest -q` passes (expected: PASS)
**Commit**: `feat(ir): add places, layouts and error values`

## Step 3: Add the codec protocol and the plan types
**Goal**: Codecs, the planner, the engine and restore share one contract.
**Implementation Logic**:
In `hatch/ir/codec.py`, `Codec[S]` (a `typing.Protocol`, generic over the spec type so later kinds reuse it, Inv 10): `host`, `kind`, `is_available() -> bool | Refusal` (ported per host in the codec leaves, R06 §Host detection), `scopes()`, `locate(address)`, `native_name(name)`, `decode(name, native, layout)`, `encode(name, spec, layout)`. Codecs are built per platform (T5), so the protocol takes no platform argument.

In `hatch/ir/types.py`, the plan types: `Relation` (`+ ~ = · !`), `Action` (none, put, remove, skip), `EntryPlan(name, left, right, relation, changed, losses, action, note)`, `PlacePlan`, `Plan(verb, argv, project_dir, source, places, refusals)`, the outcomes `Written(path, backup, sha256)`, `Unchanged`, `Failed`, `Refused`, `Applied(plan, outcomes, batch)` and `Batch(id, argv, started_at, files)` with `files: tuple[Written, ...]`. R03's outcome `Written(backup)` and R06's per-file record are one type: the outcome of a written place is the record restore reads (R06 §The restore check, PI 2026-12-18). `backup` is `None` when the user passed `--no-backup` (R02 appendix).
**Deliverables**: `hatch/ir/codec.py`: `Codec`; `hatch/ir/types.py`: `Relation`, `Action`, `EntryPlan`, `PlacePlan`, `Plan`, `Written`, `Unchanged`, `Refused`, `Outcome`, `Applied`, `Batch`
**Consistency Checks**: `uv run python -c "from hatch.ir.codec import Codec"` and `uv run pytest -q` pass (expected: PASS)
**Commit**: `feat(ir): add the codec protocol and plan types`

## Step 4: Add generators for the IR
**Goal**: The guards that generate inputs (G1, G7, O1, O2, O5, O6) share one source of valid IR values.
**Implementation Logic**:
`tests/strategies.py` (Hypothesis, dev group only): `parts()`, `values()`, `transports()`, `server_specs(hosts=…)`. Bias toward what R03 and R04 name as hard: `$`, `}`, `:` and `${` inside literals; `EnvRef` with and without defaults, defaults holding `$`; `DirRef(home | project)`; `HostRef`; empty strings; tool lists with duplicates and `AllTools`; every `Remote.protocol`; OAuth with only `enterprise_managed`; bag keys with nested tables and nulls (N6). The strategies build values through the types' validators, so they never produce what the types reject. They are test helpers, not tests.
**Deliverables**: `tests/strategies.py`: `parts`, `values`, `transports`, `server_specs`, `bag_values`
**Consistency Checks**: `uv run python -c "import strategies"` from `tests/` and `uv run pytest -q` pass (expected: PASS)
**Commit**: `test(ir): add Hypothesis strategies for the IR types`
