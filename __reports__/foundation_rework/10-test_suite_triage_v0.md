---
type: findings
topic: foundation_rework
date: 2026-12-24
version: v0
prior-version: none
key-metric: collected tests surviving to 0.9.0 per R06's cull table: 0 of 997 (prior: N/A, delta: N/A)
decision-required: confirm
---

# Foundation rework — Test suite triage (v0)

Read-only triage for the PI's answer to Q-001 (bring the suite toward `designing-tests`, cull confirms, probes, tautologies and duplicates as work touches tests). Tags: **obs** = read or ran it; **inf** = inferred, reason given. Runtimes come from one full run (`uv run pytest --durations`, `--junitxml` aggregated per file) on a shared machine, 2026-12-24, branch `topic/foundation-rework` at `a56e6f5`.

## Headline Result

metric: collected tests that outlive the strip (R06 "Culled with the strip")
value: 0 of 997
unit: tests
prior: N/A
direction: new

Every file the suite collects is on a cull list: L9 `switch`, L10 `retire_envs_packages`, L11 `retire_host_layer` or `retire_registry` (obs [source: `__reports__/future_direction/05-roadmap_design_v1.md` "Culled with the strip"; per-file counts from `uv run pytest --collect-only -q`]). The 0.9.0 suite will be the 14 guards plus whatever the leaves add. Cleanup now therefore buys only two things: a faster suite during U2–U4, and fewer tests that look like guards but are not. It buys no long-term guard quality.

## Results Tables

### 1. Collected tests by cull leaf (997 total, obs)

| Bucket (who deletes it) | Files | Tests | Skipped | Sum of test time |
|---|---|---|---|---|
| L10 `retire_envs_packages`: env, package, installer | `test_env_manip` 21, `test_python_environment_manager` 39, `test_python_installer` 17, `test_system_installer` 42, `test_docker_installer` 24, `test_hatch_installer` 4, `test_installer_base` 11, `test_dependency_orchestrator_consent` 16, `test_non_tty_integration` 8, `test_registry` 5, `test_online_package_loader` 3 | **190** | 10 (docker daemon 5, Hatching-Dev dir 4, Windows 1) | ~131 s |
| L11 `retire_registry` | `test_registry_retriever` 7 | **7** | 0 | 3.1 s |
| L9 `switch`: old CLI | `integration/cli/*` 54 (12 of them test `env list hosts/servers`, `test_cli_reporter_integration.py:1199–1931`), `regression/cli/*` 119, `test_cli_version` 5 (imports `hatch.cli_hatch`, `:24`) | **178** | 0 | ~1.7 s |
| L11 `retire_host_layer`: old IR, adapters, strategies | `integration/mcp/*` 180, `regression/mcp/*` 405, `unit/mcp/*` 37 | **622** | 16 (all "Deprecated") | <0.1 s |
| **Total** | 33 files | **997** | 26 | 133 s sum; 138.6 s wall |

The L10/L11 env, package and registry buckets (197 tests) get no cleanup effort, as briefed. One exception is a runtime item in Observations.

### 2. Tests alive until L9/L11, classified by role (800 tests, cluster level)

| Cluster | Tests | Role | Plausible bug it catches, or why it catches none | Src |
|---|---|---|---|---|
| `integration/mcp/test_host_config_writes.py` (`:139`, `:158`, `:182`, `:242`) | 41 | **guard** | F2/F5 data loss (untargeted or undecodable entries dropped), Codex `arguments`→`args`, JSONC comments and settings lost. The expected values are hand-written or read back from the file. It is also the only guard on `jsonc.py` when `file_layer` (L3) moves it. | obs |
| `regression/mcp/test_claude_transport_serialization.py` | 6 | **guard** | D4 `sse→http` workaround regressing; fixtures hold hand-written expectations. Dies with D4 at L11. | obs |
| `unit/mcp/test_mistral_vibe_{adapter,strategy}.py` | 4 | **guard** | Vibe `type`/`httpUrl` leaks; array-of-tables write losing top-level keys. | obs |
| `regression/mcp/test_validation_bugs.py` | 13 | guard (weak) | allow/deny lists dropped; command+url accepted. The tool-list field names come from `fields.py`. | obs |
| `integration/mcp/test_cross_host_sync.py` | 121 | guard, partly **tautological** | Catches crashes on the serialize→re-parse→serialize path and a missing transport. The `assert_only_supported_fields` and `assert_excluded_fields_absent` checks derive their expectations from `fields.py`, the same table the adapter filter reads (`assertions.py:19–52`; filter: `adapters/base.py:243–258` → `get_supported_fields`, e.g. `codex.py:37`), so a wrong `fields.py` row passes. That is the F3 class G1 is meant to catch. | obs |
| `regression/mcp/test_field_filtering_v2.py:112` | 377 | **tautological + duplicated** | One row per (host × unsupported field), each generated from `fields.py` (`host_registry.py:347`). One row per host (11) would catch "filter not applied". The other 376 rows only repeat `fields.py`. The same property is in `test_cross_host_sync`. | obs |
| `integration/mcp/test_host_configuration.py:56` | 11 | **duplicated** | The same three assertions as the diagonal (host→same host) of `test_cross_host_sync`, plus `assert_field_mappings_applied`. | obs |
| `integration/mcp/test_adapter_serialization.py`, `regression/mcp/test_field_filtering.py` | 16 | **dead** | Every test is `@pytest.mark.skip("Deprecated - replaced by data-driven tests …")`. | obs |
| `unit/mcp/test_adapter_protocol.py` AP01–AP03 (`:57–103`) | 3 | **tautological** | `hasattr` / `callable` checks on an ABC's methods | obs |
| `unit/mcp/test_adapter_protocol.py` AP04 (`:105`) | 1 | **duplicated** | AP04 is `assert_excluded_fields_absent` (`EXCLUDED_ALWAYS = {"name"}`, `fields.py:171`), run by `test_cross_host_sync:89` (holds if every host is a `to_host`; not counted). | obs |
| `unit/mcp/test_adapter_protocol.py` AP06 (`:133`) | 1 | guard, overlapping | Maps all 11 `MCPHostType`s to their adapter class via `get_adapter`; AR02 (`test_adapter_registry.py:52–70`) covers only 9 (no augment, opencode). Keep, or extend AR02 first. | obs (paired verifier, cycle 001) |
| `unit/mcp/test_adapter_registry.py` AR04–AR08, unregister (`:80–140`) | 6 | confirm leftover | CRUD on a dict wrapper; AR01 (host list) and AR03 (unknown host raises) are the guards | obs |
| `unit/mcp/test_config_model.py` UM06 (`:71`), UM07 (`:90`), roundtrip (`:118`) | 3 | **tautological** | UM06 echoes fields. UM07 uses `model_construct`, which skips validation, so it cannot fail. The roundtrip test checks pydantic itself. UM05 and the URL and command validators are guards. | obs |
| `regression/cli/test_color_logic.py` TestColorEnum (`:20–116`) | 8 | **tautological** | Enum membership and count (`len(Color) == 15`). The NO_COLOR / tty / truecolor rows (`:118–274`, 15 tests) are guards. | obs |
| `regression/cli/test_consequence_type.py` (`:17–101`, `:189–301`) | 16 | **tautological** (enum echo, color table echo) | Restates the enum and its color table. R06 lists rendering under "deliberately not tested". | obs |
| `regression/cli/test_error_formatting.py` `:81`, `:88`, ValidationError `:104–160` | 8 | **tautological** | "class exists", "has method", dataclass attributes. The argparse exit-2 and no-ANSI-in-pipe rows (`:27–69`) are guards and the slowest CLI tests (1.6 s, subprocess). | obs |
| `regression/cli/test_result_reporter.py` `:23–170` (except `:73`), `:196` | ~15 | confirm leftover | "exists / accepts / stored" checks from the reporter's TDD. `:73` (shared mutable default) and the conversion mapping at `:204–333` are guards. | obs |
| `integration/cli/test_cli_reporter_integration.py` `:73`, `:309` | 2 | **tautological** | Assert on `inspect.getsource(cli_mcp)` text | obs |
| rest of `test_cli_reporter_integration.py` | 46 | guard (output through a mocked manager); 12 of them on `env list` | Filter, ordering and JSON output of `mcp/env list/show`. All 208 `patch(`/`MagicMock` uses mock the data source, not the assertion. | obs (count), inf (role from sampled tests) |
| `integration/cli/test_mcp_sync_detailed.py` | 4 | **mock-asserts-mock + duplicated** | Builds the `ConversionReport` by hand, patches the manager, then asserts `sync_configurations.assert_called_once()` (`:151`, `:201`) and the reporter output. The mapping is already covered by `test_result_reporter.py:204–333`. It is not a host-copy guard (G3 `host_copy_guard`, L2, is). | obs |
| `regression/cli/test_table_formatter.py`, rest of `test_result_reporter`, `test_cli_version` | ~42 | guard (rendering, version) | Rendering is retired at L9 | inf |

Classification is per cluster. Rows marked inf were sampled, not read line by line.

### 3. What R06 replaces anyway, and what is worth doing now

| Old tests | Replaced by | Worth touching before then? |
|---|---|---|
| `test_cross_host_sync`, `test_host_configuration`, `test_field_filtering_v2`, `unit/mcp/*` | G1 per codec (L4 red, L5 green); removed at L11 | Only the cheap deletions in §4. The rest dies with the old host layer. |
| `test_host_config_writes` | G4 (L3 `file_layer`), G1 Codex `args` row | No. It is the live guard while `jsonc.py` moves. |
| `regression/cli/*`, `integration/cli/*` | G3 (exit codes, no color in pipes); R06 leaves rendering untested | Only the tautological rows in §4 |
| `test_cli_version` | No successor among the 14 guards | See Steering Questions |
| env, package and registry buckets | Nothing; they are deleted | No, except the runtime item |

## Observations

| Signal | Baseline / Expected | Observed [source] | Interpretation |
|---|---|---|---|
| Wall time of one full run | R06 asks for the full suite at each unit end | 138.6 s; `test_non_tty_integration.py` alone sums to 113.3 s (82 %), 8 tests, one of them 52.8 s [obs: `--durations` run] | One L10 file accounts for most of the suite's runtime. It creates real environments (`create_environment`, `:261`) [inf: from the call; slowness not profiled]. Nothing before L10 edits `environment_manager` [source: roadmap README Gotchas], so these tests guard no code the campaign changes until then. |
| Network in the default run | R06 rules out network after the strip | `test_registry_retriever.py::test_online_mode` 2.0 s [obs: duration] | It probably hits the registry over the network [inf: from the test name, not traced]. It is removed at L11. |
| Marginal runtime of `test_field_filtering_v2` (377 tests) | — | Not measurable. The non-env subset ran in 5.8–8.1 s with or without the file, run to run [obs: 4 runs] | Delete it for clarity and count, not for speed. Do not claim a time saving. |
| Count gate "fewer than 997" | Q-001 amendment | The strip removes every current test [obs: §1] | The gate is met by the strip alone, so count is not the steering signal. The signal is whether each kept test is a guard. |
| `tests/README.md:134` | — | Still reads "683 passed, 26 skipped" [obs] | Stale. Fix it at the next touch of `tests/` (it is the stale line Q-001 came from). |

## Candidate list for the U1 consolidation interlude

These change no product behaviour and keep every guard. Each line is one commit (`test` type).

| # | Change | Tests removed | Runtime | Risk / note |
|---|---|---|---|---|
| 1 | Delete `test_adapter_serialization.py` and `regression/mcp/test_field_filtering.py` (permanently skipped, self-declared superseded) | −16 (all of them skipped) | none measurable | none |
| 2 | Delete `test_field_filtering_v2.py`, plus the now-dead `generate_unsupported_field_test_cases` (`host_registry.py:347`) and `FilterTestCase` | −377 | not measurable (§Observations) | Rows for fields no fixture carries lose their (tautological) check. `test_cross_host_sync` still runs the filter. |
| 3 | Fold `assert_field_mappings_applied` into `test_cross_host_sync`, then delete `test_host_configuration.py` | −11 | none measurable | One assertion moves; no property is lost |
| 4 | Delete the tautological rows: AP01–AP04 (AP06 stays: it guards the augment and opencode mapping); UM06, UM07, roundtrip; TestColorEnum; consequence enum and color table; error-formatting existence and ValidationError rows; `getsource` rows (§2 for each pointer) | ≈ −42 | negligible | Per-row edits across about 8 files. Confirm-leftovers (AR04–AR08, reporter "exists/stored") are optional in the same pass (≈ −20). |
| 5 | **Ask, do not apply:** move L10's cull of `test_non_tty_integration.py` forward to U1 | −8 | **≈ −113 s of 139 s per full run** (measured in the full run) | It moves part of a strip leaf's cull earlier, which is a roadmap change, so it goes through `umbod ask`. The alternative keeps the 2-minute run at every U2–U4 unit end. |

Items 1–4 total ≈ −446 tests (45 % of the collected count). Item 5 alone carries the runtime gain.

**Defer, with reason:**

- `test_cross_host_sync` (121 rows): partly tautological, but it is the only check of the old sync path until G1. It dies at L11.
- `test_mcp_sync_detailed` (4) and the rest of the old-CLI rendering tests: they die at L9, and R06 leaves rendering unguarded on purpose. Deleting them now saves little.
- Everything else in the env, package and registry buckets: it goes with its modules at L10/L11. PR5 at each strip leaf can reuse §1 as its cull list.

## Steering Questions

Raised through `umbod ask`, not answered here:

- Candidates 1–4: no question. The PI's answer to Q-001 (2026-12-23) already asks for duplicated and tautological tests to be removed when spotted; the U1 interlude (cycle-002) applies them as refactors, no guard touched.
- Candidate 5 (move `test_non_tty_integration.py`'s cull from L10 to U1): Q-004.
- `hatch --version` has no successor among the 14 guards once `test_cli_version.py` dies at L9: Q-005.

## Pointers

- `__reports__/future_direction/05-roadmap_design_v1.md` — "Guards", "Culled with the strip", "Deliberately not tested"
- `__reports__/future_direction/01-foundation_rework_architecture_v1.md` — "Strip Boundary"
- `__roadmap__/foundation-rework/README.md` — Gotchas (Tests), checkpoint units
- `__threads__/foundation-rework/QUESTIONS.md` — Q-001
- `tests/test_data/mcp_adapters/{assertions.py,host_registry.py}` — fields.py-derived expectations

## What I am uncertain about

- Roles for `test_cli_reporter_integration.py` (46 rows), `test_table_formatter.py` and the rest of `test_result_reporter.py` come from samples and outlines, not a line-by-line read. The "≈" counts in candidate 4 may shift by a few tests.
- Runtimes come from one full run on a shared machine. The 113 s for `test_non_tty_integration.py` is large enough to survive noise; sub-second figures are not.
- Whether `test_registry_retriever::test_online_mode` uses the network, and why the non-TTY tests are slow, is inferred, not traced.
- R06 hedges `test_cli_version.py` ("if it imports the old CLI"). It does import `hatch.cli_hatch` (`:24`), so I counted it under L9.
