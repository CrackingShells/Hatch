# Profile store

**Goal**: Profiles are TOML files that load strictly, dump canonically, resolve by name or path, and save from a host by `put ∘ redact` without ever writing a literal secret unasked.
**Pre-conditions**:
- [ ] `move` and `value_syntax` done
**Success Gates**:
- ⬜ G7 and G8 pass; G9's detection rows pass
- ⬜ O6 passes locally against `Redaction.model`, and was seen red under each implementation Redaction excludes
- ⬜ G7, G8 and G9's detection rows were seen red under the injected bugs of R06's table (unsorted mappings, a written default, `allow = []` lost, a lenient loader, a `Bearer` scheme taken for a secret), one at a time; O6 under Redaction's excluded implementations (Progress notes)
**References**: [R04 §Decisions](../../../../../__reports__/future_direction/04-profile_format_v0.md) — P1–P8, N1–N11; [R04 §Redaction](../../../../../__reports__/future_direction/04-profile_format_v0.md) — RD1–RD5, the invariants and the error model; [R04 worked example](../../../../../__reports__/future_direction/04-profile_format_v0.md); [R08 redaction](../../../../../__design__/profile_format/redaction/) — `Redaction.lean`, `intent.toml` (N9 is a per-key fact, tested here, not proved); [R06 §Guards](../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G7, G8, G9, O6

## Step 1: Write G7 and G8 before the code
**Goal**: The TOML layer is guarded for round trip, canonical bytes and rejection before it exists.
**Implementation Logic**:
`tests/guards/test_g7_profile_roundtrip.py` and `tests/guards/test_g8_profile_errors.py`, both `xfail(strict=True)` naming their guard. G7: generated profiles, built in the test from names and `server_specs()` of `tests/strategies.py`, which has no profile strategy, and R04's worked example; `load(dump(p)) == p`; a Hatch-written file dumps back byte for byte; mappings sorted; no default written; `allow = []` kept apart from `allow` absent; `OAuth()` kept; the null rule (N6) applied to the innermost table key with its loss stated. G8: one row per error class (unknown key outside a bag, `schema = 2`, no `schema`, both `command` and `url`, a TOML date in a bag, an unparseable value string, an empty name); each fails with file, TOML key path and reason, returns no partial profile, and writes nothing. Expected bytes and messages are written by hand from R04.
**Deliverables**: `tests/guards/test_g7_profile_roundtrip.py`: `test_g7_round_trip`, `test_g7_canonical_bytes`; `tests/guards/test_g8_profile_errors.py`: `ERROR_ROWS`, `test_g8_load_errors`; `tests/test_data/guards/profiles/`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g7_profile_roundtrip.py tests/guards/test_g8_profile_errors.py` (expected: FAIL)
**Commit**: `test(profiles): guard profile round trip and load errors`

## Step 2: Write O6 and G9's detection rows before the code
**Goal**: Save outcomes are guarded against the Redaction model, and secret detection against N9's rules.
**Implementation Logic**:
`tests/oracle/test_o6_redaction.py` (marked `oracle`, `xfail(strict=True)`): a source host, a profile entry and a host entry (`carry_tables` and `specs()` over `universes()`, `tests/oracle/universes.py`) and `secrets()` (secret places, literal-ness and the `derive` function), every mode (`plain`, `redact` and `keep` on the wire, `keep` for `--keep-secrets`) with and without `--replace`; outcomes of `save_concepts` (step 5; refused with which places, or saved with which entry and notes) compared with the driver. `tests/guards/test_g9_secrets.py` detection rows (`xfail(strict=True)`): env keys and header names matching N9's words case-insensitively, `Authorization`, `Proxy-Authorization`, `Cookie`, `oauth.client_secret`; literal-ness (a bare `Bearer ` scheme is not a secret, `Bearer abc` is; a reference with a non-empty default is); derived reference names and their collisions (refuse); `args` and `url` warn only. The refusal rows that go through the CLI are added by `verbs/save_profiles`.
**Deliverables**: `tests/oracle/test_o6_redaction.py`: `test_o6_save_outcomes`; `tests/guards/test_g9_secrets.py`: `DETECTION_ROWS`, `test_g9_detection`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o6_redaction.py` and `uv run pytest --runxfail tests/guards/test_g9_secrets.py` (expected: FAIL)
**Commit**: `test(profiles): guard redaction and secret detection`

## Step 3: Load and dump profile files
**Goal**: A profile file maps to and from `ServerSpec`s exactly as R04's entry shape says.
**Implementation Logic**:
`hatch/profiles/store.py`: `Profile(servers)`; `load(path) -> Profile | ProfileLoadError` with `tomllib`: `schema = 1` required, higher refused, older upgraded (N2); entries flattened, transport by key, snake_case fields, values parsed by `value_syntax` (its error is tested with `isinstance`, since the empty value is falsy; it already refuses an unknown host in a reference, so `load` checks host ids under `extensions` only and adds the file and key path; its `offset` counts characters of the decoded string, not of the file, and the message says so, A12), bag verbatim under `extensions.<host>` (N3); unknown keys outside a bag fail with file and key (N5); a hand-written default accepted and dropped with a note (P6); no provenance (P7). `dump(profile) -> bytes` with `tomli-w`: canonical, mappings sorted, defaults absent (N4), the null rule with stated losses (N6). Remove G7's and G8's markers; inject each G7 and G8 bug of R06's table in turn and record it going red.
**Deliverables**: `hatch/profiles/store.py`: `Profile`, `load`, `dump`, `ProfileLoadError`, `LoadNote`
**Consistency Checks**: `uv run pytest tests/guards/test_g7_profile_roundtrip.py tests/guards/test_g8_profile_errors.py` (expected: PASS)
**Commit**: `feat(profiles): load and dump profile files`

## Step 4: Resolve profile places
**Goal**: A bare name resolves in the profiles directory and a path is a profile file, as R04 and R02 say.
**Implementation Logic**:
In `hatch/profiles/store.py`: `profiles_dir(flag, env)`: `--profiles-dir`, else `$HATCH_PROFILES_DIR`, else `~/.hatch/profiles` (R02 decision 9); `resolve(text, cwd) -> ProfileRef | ProfilePath | Refusal`: a text with `/` or ending in `.toml` is a path, relative to `-C` when given (N11, P3), else a name checked against `[a-z0-9][a-z0-9_-]{0,63}` with host ids and `all` refused (N1); no search path, no shadowing. `list_profiles(dir)` and `rename_profile` manage the directory only. Deleting a profile is `BatchWriter.remove(path, before)` of `hatch/files/batch.py`, which backs the file up and records `Written.sha256 = None`, so there is no `delete_profile` (A14). G12 guards this through the engine; confirms here are culled.
**Deliverables**: `hatch/profiles/store.py`: `profiles_dir`, `resolve`, `list_profiles`, `rename_profile`; `hatch/files/batch.py`: `BatchWriter.remove`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(profiles): resolve profile names and paths`

## Step 5: Detect secrets and save by put ∘ redact
**Goal**: Saving a host entry into a profile refuses, redacts or keeps literal secrets exactly as the model and N9 say.
**Implementation Logic**:
`hatch/profiles/redaction.py`: `secret_places(spec)` and `is_literal_secret(value)` per N9 (RD1: per-key facts, the model takes them as given); `derived_name(server, key)` and collision detection; `Secrets(secret, literal, derive)`, the model's secret facts as functions; and `save_concepts(universe, secrets, mode, replace, source_carriage, profile_entry, host_entry)`, the model's `modelSave` on concept → value mappings, which O6 runs. It is `redact`, with the same arguments but `replace`, then `move.put`, or the redacted entry itself with `--replace`.

`save(server, mode, replace, source_carriage, profile_entry, host_entry) -> Saved(spec, notes, losses) | SaveRefused(concepts)` wraps it for `ServerSpec`s, with N9's facts as `Secrets`. Each env key and each header is its own concept here (RD1), as `transport.env.<KEY>` and `transport.headers.<NAME>`. `save` splits both entries, aligns their headers (`move.align_headers`, A11), calls `save_concepts` on them, and joins the result, all with `move`'s adapter; it has no rule of its own. The carriage of one key is the codec's carriage of a map holding only that key. In both: plain save refuses new literals and names places only, never values (P4); `--redact` replaces only what plain save would refuse with a derived reference; `--keep-secrets` lets new literals in; held literals are not new in any mode (RD3); the profile's references stick in every mode (P5, RD4); `--replace` redacts then copies (RD5). Remove O6's and G9's markers; apply each excluded implementation of Redaction (references not sticking; refusing held literals; `--redact` dropping the secret; plain save writing it; `--redact` rewriting held literals; `--replace` copying unredacted) and record each going red.
**Deliverables**: `hatch/profiles/redaction.py`: `secret_places`, `is_literal_secret`, `derived_name`, `Secrets`, `redact`, `save_concepts`, `save`, `Saved`, `SaveRefused`, `SaveMode`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o6_redaction.py` and `uv run pytest tests/guards/test_g9_secrets.py` (expected: PASS)
**Commit**: `feat(profiles): save from hosts without leaking secrets`
