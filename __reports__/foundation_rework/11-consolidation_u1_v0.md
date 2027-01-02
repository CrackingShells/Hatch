---
type: findings
topic: foundation_rework
date: 2026-12-25
version: v0
prior-version: none
key-metric: full-suite wall time on the PI's machine: 14.7 s (prior: 138.6 s, delta: -123.9 s; one run each, shared machine)
decision-required: confirm
---

# Foundation rework — U1 consolidation (v0)

Consolidation interlude of checkpoint unit U1 (toolchain), cycle 002. An independent read-only
reviewer read `v0.8.5..umbod-main` without the implementers' reports. Its findings, the queue of
cycles 000 and 001, and report 10's candidates are each fixed, asked or deferred below. No file
under `hatch/` changed. Tags: **obs** = read or ran it; **inf** = deduced.

## Headline Result

| | Before | After |
|:--|:--|:--|
| Collected tests | 997 | 525 |
| Passed / skipped | 971 / 26 | 520 / 5 |
| Full run, wall time | 138.6 s | 14.7 s |

One run each on a shared machine (obs), the second on the integrated branch. Most of the gain is the non-TTY environment tests
(~113 s, report 10). Five of the skips that went away are docker tests, which run when the docker
daemon is up (inf), so expect about 515 / 10 without it.

U1's focus was "one way to run everything; no conda left". The contributor pages now meet it. The
machine does not yet: uv's `.venv` stands on miniforge's Python, and the git hooks run from
`forHatch-dev` (Q-006).

## Fixed in this interlude

| Finding | Fix |
|:--|:--|
| `how_to_contribute.md`: `python -m pytest` beside `uv run pytest`; bare `pre-commit install` for one hook type | Each command stated once; the page links to it |
| `developer_onboarding.md`: `python -m hatch …` and `hatch install` cannot run; wrong hook comment | `uv run hatch mcp --help` and `… mcp configure --help`, both run; comment corrected |
| `development_processes/index.md`, `testing_standards.md`: a `run_tests.py` that does not exist, `unittest discover` | `uv run pytest`; pytest's configuration located in `pyproject.toml` |
| Same pages: `dev_test_*`, `regression_test_*`, `feature_test_*` names, which pytest does not collect | Both pages name only `test_*.py` |
| `adding-mcp-hosts` skill: six `python -m pytest`, references to deleted tests | `uv run pytest`; points at `test_cross_host_sync.py` |
| `tests/README.md`: stale "683 passed", resolved-issues log, two dead playbook links | Removed |
| `scripts/fix_unused_test_results.py` (one-shot fixer), `wobble_results_20260210_140855.txt` (test log) | Deleted; nothing references them |
| `pyproject.toml`: ruff exclude of a missing directory | Deleted |
| `mkdocs build --strict` failed | `autorefs` listed, so `print-site` stays last. The queued cause (wrong order) was wrong: mkdocstrings appended `autorefs` after it. The site is unchanged |
| Campaign README: a `.venv` "costs little disk" | Measured figure, about 2–3 MiB |
| Report 10 candidates 1–5 (Q-001, Q-004) | See below |

### Test suite

| Step | Tests |
|:--|--:|
| Permanently skipped adapter tests | −16 |
| Per-field filtering matrix, whose expectations came from the table it tested | −377 |
| Host configuration, the same-host diagonal of cross-host sync | −11 |
| Tests that restate enums, attributes or constructor arguments | −61 |
| Non-TTY environment file (moved forward from L10 by A3) | −8, +1 |

- With field filtering disabled, `test_cross_host_sync` fails for all 11 target hosts, so the
  matrix added nothing (obs).
- The added row is `test_add_package_declined_installs_nothing` (`tests/test_env_manip.py`). Two
  rows of the non-TTY file were the only tests that caught an install going ahead after the user
  declined it. The new row catches it without creating an environment. It is not a 15th guard: it
  goes with the environment stack at L10.
- Kept against report 10, each because an injected bug showed it is the only test that fails:
  the reporter's consequence order, and the text of `ValidationError`.
- The paired verifier ran 19 mutations against the surviving and the old tests. One deletion had
  lost a guard: nothing failed when the command name vanished from every confirmation prompt,
  because `test_cli_reporter_integration.py` accepted the name *or* the verb. It now requires both,
  and fails on that mutant (obs).
- Mutations only the deleted tests caught, accepted: swapped or missing colours (R06 leaves
  rendering untested), a `dry_run` default of true (callers that omit it only report errors), and
  duplicate adapter registration (only the built-in defaults register).

### Amendments applied

- **A3** (Q-004): `test_non_tty_integration.py` leaves L10's cull list.
- **A4** (Q-005): G3 gains a `version` row, written by `cli_frame` and named by `switch` as the
  replacement of `test_cli_version.py`. The count stays at 14 guards.

## Asked

| Finding | Question |
|:--|:--|
| `.venv` built on miniforge; uv's own version not pinned; git hooks and `.kiro/steering` on the retired environment | Q-006 |
| `publish-test` tests an editable checkout through pip, not the wheel | Q-007 |
| black and ruff at two versions each | Q-008 |
| Two docs dependency lists that disagree; the L10 and L12 docs checks cannot pass with the extra | Q-009 |
| Amendment A5: two G3 rows that would pass before their verb exists; `pip` dev dependency without an owner; onboarding test tiers; issue templates about environments and packages; no fixture row for Codex `http_headers` | Q-010 |
| Gemini to Codex drops tool allow and deny lists silently (0.8.x) | Q-011 |

## Deferred, with reason

| Finding | Reason | Handled by |
|:--|:--|:--|
| Rest of `testing_standards.md` (unittest style, test tiers) | The leaf rewrites the page | `agent_docs` (L12) |
| `-m "not oracle"` repeated in six places | The leaf replaces it with one skip hook | `oracle_harness` step 4 (L2) |
| "Install from source" with `pip install -e .` in the user pages | Not contributor setup; the pages are rewritten | `user_docs` (L12) |
| `cs-wobble` in the dev group | 16 test files import it until the strip | `release_metadata` (L12) |
| Codex `headers` to `http_headers` is barely guarded: a disabled mapping fails one sync row, but a missing row, a wrong name or a dropped value passes | Old host layer, replaced before release; G1 catches a dropped value, and Q-010 asks for the fixture row that catches a wrong name | `codecs/codex` (L5) |
| Host counts in the `adding-mcp-hosts` skill and `mcp_host_configuration.md` (8 hosts; there are 11), and the latter's Codex `args` to `arguments` mapping, which does not exist | The leaf rewrites both | `agent_docs` (L12) |
| Tests that create empty `.hatch` directories under the user's `HOME` | Old environment and CLI tests; passing `cache_dir` was tried and changes nothing | `switch` (L9), `retire_envs_packages` (L10) |
| `retire_host_layer` names deleted test files in its start list | It starts from R06's list and checks it on a throwaway branch, so a missing file misleads nobody | `retire_host_layer` (L11) |

## Where each reviewer finding went

The reviewer returned 22 findings, numbered here in its order.

| Outcome | Findings |
|:--|:--|
| Fixed | 4, 5 (`how_to_contribute.md`), 6, 7 (onboarding commands), 8 (`run_tests.py`), 10 (skill), 11, 12 (`tests/README.md`), 15 (one-shot fixer, test log), 16 (ruff exclude) |
| Asked | 1, 2, 3, 18 (Q-006), 17 (Q-007), 14 (Q-008), 13 (Q-009), 22 (Q-010) |
| Deferred | 19 (install from source), 20 (`not oracle`) |
| Split | 9: file names fixed, the onboarding tiers in Q-010, the rest of `testing_standards.md` deferred. 21: `cs-wobble` deferred, `pip` in Q-010, `hypothesis` needs nothing (L2's oracle guards use it) |

The other rows come from the queue of cycles 000 and 001 (`mkdocs`, the `.venv` cost), report 10,
and the implementers and verifiers of this interlude.

## What I am uncertain about

- No `uv build` or release dry run was made. The workflow findings come from reading it.
- That an upgrade or removal of miniforge breaks the `.venv` is deduced, not tried.
- The tool-list loss was reproduced at the adapter (`CodexAdapter.serialize`), not through a full
  `hatch mcp sync` run.

## Pointers

- `__reports__/foundation_rework/10-test_suite_triage_v0.md`: candidates and per-test pointers
- `__roadmap__/foundation-rework/README.md`: "Consolidation interlude", Amendment Log
- `__threads__/foundation-rework/QUESTIONS.md`: Q-006 to Q-011
