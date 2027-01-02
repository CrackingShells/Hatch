# CLI frame

**Goal**: The new CLI has its parser, global flags, verb registry and one renderer, beside the old modules, G3's `version` row passes, and its verb rows stand red until each verb registers.
**Pre-conditions**:
- [ ] `engine` done
**Success Gates**:
- ⬜ `uv run python -c "from hatch.cli.frame import main; main(['--help'])"` prints R02's top-level help, with `copilot` in the host list
- ⬜ G3's new-CLI rows exist and were seen failing with `--runxfail`; the verb rows are expected-fail while a verb they need has no module, and the `version` row passes with no marker left
- ⬜ The old commands still run through `hatch`
**References**: [R02 §The surface, §Decisions, §Output, §Appendix](../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — help texts, aliases, output rules 1–7, the mocks; [R03 I10](../../../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — `copilot`; [R06 §Guards, §Deliberately not tested](../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G3, rendering reviewed by the PI

## Step 1: Write G3's new-CLI rows
**Goal**: The workflow through the new CLI is guarded before any verb exists.
**Implementation Logic**:
In `tests/guards/test_g3_cli_workflow.py`, beside the copy rows of `host_copy_guard`, add `NEW_ROWS` run through `hatch.cli.frame.main` in the `home` fixture's temporary `HOME`, by `run_cli` of `tests/guards/cli.py`, which catches `SystemExit` for the exit code (argparse's `--version` raises `SystemExit(0)`). Rows, their expected files written by hand:
- `apply claude-code --to cursor` produces the expected target file;
- `copy_overlay`: the source has `LOG=info`, Cursor's same-name entry has `LOG=debug` and `TOKEN=x`: after `apply` Cursor has `LOG=info` and `TOKEN=x`, and after `apply --replace` only `LOG=info` (PI, Q-017);
- `copy_vibe_header`: the source has `X-Key: ${K}`, Vibe's same-name entry `Authorization: ${T}`: `apply` writes `X-Key` alone and prints that `Authorization` goes, and a second `apply` writes nothing (M5, Q-020, A15);
- `copy_header_case`: the source has `Authorization`, Cursor's same-name entry `authorization`: after `apply` Cursor has one of them, with the source's value (A16);
- `copy_other_transport`: `save` of a local server with `env` onto a profile whose same-name server is remote with `headers` leaves no `url` or `headers`, and the other way round no `command` or `env`. The target is a profile because a host's codec drops these keys by itself, and would hide a planner that keeps them (A16);
- running it again writes nothing and takes no backup;
- two more `noop` rows on Codex, since O4 runs the planner with an identity `hold` and guards neither `hold`, `losses` nor the alignment of headers (A14): a second `apply` writes nothing when the file spells `authorization` in another case than the source, nor when Codex can hold only part of the source's OAuth, and the first `apply` prints that loss;
- `diff claude-code cursor` then exits 0;
- `diff` rows exit 1, 3, 4 and 5 for the four set relations;
- `diff claud-code cursor` exits 2 and its error calls `claud-code` an unknown profile (R02 decision 2);
- `diff` of two hosts that differ on one server, piped (not a TTY), marks that server with `~` (R02 decision 8) and carries no ANSI escape;
- `--version` exits 0 and prints exactly `hatch <version>` plus a newline (A4), the expected version read in the test with `importlib.metadata.version("hatch-xclam")`, unpatched and never written as a number.

Ids and markers:
- row ids start with `copy`, `noop`, `diff`, `chain` (apply then diff) or `version`;
- each verb row names the verbs it needs and is `xfail(strict=True)` while any of their modules is missing (`importlib.util.find_spec`, computed at collection, importing nothing), so the verb leaves turn rows green without editing this file;
- the unknown-place and piped rows assert the verb's own words because a missing verb also exits 2 without color, and a row that passes early fails under `strict`;
- `chain` rows go green when the level's leaves are merged;
- the `version` row needs no verb, only the frame, so it carries a plain `xfail(strict=True, reason="G3 before hatch.cli.frame")` that step 2 removes.
**Deliverables**: `tests/guards/test_g3_cli_workflow.py`: `NEW_ROWS`, `test_new_cli`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g3_cli_workflow.py -k new_cli` (expected: FAIL)
**Commit**: `test(cli): guard the verbs-over-places workflow`

## Step 2: Build the parser and the verb registry
**Goal**: Verbs plug into one parser with R02's global flags, groups and aliases.
**Implementation Logic**:
`hatch/cli/frame.py`: `main(argv=None) -> int`; global flags `-C, --directory`, `--profiles-dir` (else `$HATCH_PROFILES_DIR`, else `~/.hatch/profiles`), `--log-level`, `--version`; the parser sets `prog="hatch"` (today's takes it from `sys.argv[0]`), and `--version` prints `hatch <version>` as today: the metadata of the distribution `hatch-xclam` (not `hatch`, the import name), or `unknown (development mode)` when it is not installed, read in the frame and not imported from `cli_utils`, which `switch` deletes; the top-level help of R02's appendix, with `copilot` added to the host list (I10) and the settled questions applied (`profile show` exists). `VERBS`: a static table of R02's verbs, written here once for all of them, each with its group (Inspect, Change hosts, Profiles, Maintenance), aliases (`ls`, `cat`, `rm`, `undo`, `del`, `mv`), one-line help and module path under `hatch.cli.verbs`. Each verb module defines `add_arguments(parser)` and `run(args) -> int`; it is imported only when the verb runs or its help is asked (a confirm, deliberately not guarded), and a verb whose module is missing answers "not available yet" with exit 2. So a verb leaf adds its module and edits no shared file. No `--kind` flag (R02 decision 10). Errors print one line and exit 2.

This commit removes the `version` row's marker.
**Deliverables**: `hatch/cli/frame.py`: `main`, `VERBS`, `GROUPS`; `hatch/cli/verbs/__init__.py`; `tests/guards/test_g3_cli_workflow.py`: the `version` row without its marker
**Consistency Checks**: `uv run pytest tests/guards/test_g3_cli_workflow.py -k "new_cli and version"` and `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): add the parser and verb registry of the new CLI`

## Step 3: Write the renderer
**Goal**: Every verb prints plans, results and refusals in one format.
**Implementation Logic**:
`hatch/cli/render.py`: the mode in the header and `project: <dir>` on every output (R02 decision 3); one marker column `+ ~ = · !` with color on the marker only; values printed with `value_syntax.render`; grouped by location, the tree printed once; a summary line that matches the exit code; color off when `NO_COLOR` is set or the output is not a TTY; three weights, absence in gray (R02 decision 4); location notes from the engine; a place whose plan has `failed` shows its path and reason, never an empty place (A9); the confirmation prompt, `--yes` and `--dry-run`. Stated losses print their concept and reason, never a value a secret place holds: `redaction.secret_places` names these, and is deleted if the output does not need it (A16). The layout is reviewed by the PI against R02's mocks; only the absence of color when piped is guarded (G3).
**Deliverables**: `hatch/cli/render.py`: `render_plan`, `render_result`, `render_refusal`, `confirm`, `use_color`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): render plans and results in one format`
