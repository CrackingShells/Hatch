# CLI frame

**Goal**: The new CLI has its parser, global flags, verb registry and one renderer, beside the old modules, and G3's new-CLI rows stand red until each verb registers.
**Pre-conditions**:
- [ ] `engine` done
**Success Gates**:
- ⬜ `uv run python -c "from hatch.cli.frame import main; main(['--help'])"` prints R02's top-level help, with `copilot` in the host list
- ⬜ G3's new-CLI rows exist, expected-fail while a verb they need has no module, and were seen failing with `--runxfail`
- ⬜ The old commands still run through `hatch`
**References**: [R02 §The surface, §Decisions, §Output, §Appendix](../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — help texts, aliases, output rules 1–7, the mocks; [R03 I10](../../../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — `copilot`; [R06 §Guards, §Deliberately not tested](../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G3, rendering reviewed by the PI

## Step 1: Write G3's new-CLI rows
**Goal**: The workflow through the new CLI is guarded before any verb exists.
**Implementation Logic**:
In `tests/guards/test_g3_cli_workflow.py`, beside the copy rows of `host_copy_guard`, add `NEW_ROWS` run through `hatch.cli.frame.main` in a temporary `HOME`: `apply claude-code --to cursor` produces the expected target file; running it again writes nothing and takes no backup; `diff claude-code cursor` then exits 0; `diff` rows exit 1, 3, 4 and 5 for the four set relations and 2 on an unknown place; output piped (not a TTY) carries no ANSI escape. Row ids start with `copy`, `noop`, `diff` or `chain` (apply then diff). Each row names the verbs it needs and is `xfail(strict=True)` while any of their modules is missing (`importlib.util.find_spec`, computed at collection, importing nothing), so the verb leaves turn rows green without editing this file; `chain` rows go green when the level's leaves are merged. Expected files are written by hand.
**Deliverables**: `tests/guards/test_g3_cli_workflow.py`: `NEW_ROWS`, `test_new_cli`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g3_cli_workflow.py -k new_cli` (expected: FAIL)
**Commit**: `test(cli): guard the verbs-over-places workflow`

## Step 2: Build the parser and the verb registry
**Goal**: Verbs plug into one parser with R02's global flags, groups and aliases.
**Implementation Logic**:
`hatch/cli/frame.py`: `main(argv=None) -> int`; global flags `-C, --directory`, `--profiles-dir` (else `$HATCH_PROFILES_DIR`, else `~/.hatch/profiles`), `--log-level`, `--version`; the top-level help of R02's appendix, with `copilot` added to the host list (I10) and the settled questions applied (`profile show` exists). `VERBS`: a static table of R02's verbs, written here once for all of them, each with its group (Inspect, Change hosts, Profiles, Maintenance), aliases (`ls`, `cat`, `rm`, `undo`, `del`, `mv`), one-line help and module path under `hatch.cli.verbs`. Each verb module defines `add_arguments(parser)` and `run(args) -> int`; it is imported only when the verb runs or its help is asked (a confirm, deliberately not guarded), and a verb whose module is missing answers "not available yet" with exit 2. So a verb leaf adds its module and edits no shared file. No `--kind` flag (R02 decision 10). Errors print one line and exit 2.
**Deliverables**: `hatch/cli/frame.py`: `main`, `VERBS`, `GROUPS`; `hatch/cli/verbs/__init__.py`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): add the parser and verb registry of the new CLI`

## Step 3: Write the renderer
**Goal**: Every verb prints plans, results and refusals in one format.
**Implementation Logic**:
`hatch/cli/render.py`: the mode in the header and `project: <dir>` on every output (R02 decision 3); one marker column `+ ~ = · !` with color on the marker only; values printed with `value_syntax.render`; grouped by location, the tree printed once; a summary line that matches the exit code; color off when `NO_COLOR` is set or the output is not a TTY; three weights, absence in gray (R02 decision 4); location notes from the engine; the confirmation prompt, `--yes` and `--dry-run`. Stated losses print their concept and reason, never a value a secret place holds. The layout is reviewed by the PI against R02's mocks; only the absence of color when piped is guarded (G3).
**Deliverables**: `hatch/cli/render.py`: `render_plan`, `render_result`, `render_refusal`, `confirm`, `use_color`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): render plans and results in one format`
