# Inspect verbs

**Goal**: `list`, `show`, `diff` and `hosts` read hosts and profiles through the engine, and `diff` hands the set relation to the shell.
**Pre-conditions**:
- [ ] `cli_frame` done
**Success Gates**:
- ⬜ G3's `diff` and piped-output rows pass
- ⬜ Each verb's `--help` matches R02's appendix with the settled questions applied
**References**: [R02 §Decisions, §Output, §Appendix](../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — decisions 2, 3, 4, 8, 11, Detection, `--json`; [R03 D17, D21](../../../../../../../../../__reports__/future_direction/03-ir_spec_v0.md) — exit codes; [R06 §Guards](../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G3

## Step 1: Read hosts with list, show and hosts
**Goal**: Users see what each host holds, per location, and which hosts are installed.
**Implementation Logic**:
`hatch/cli/verbs/inspect.py` implements `list` (`ls`) and `show` (`cat`), the modules `cli_frame`'s `VERBS` table names, each `[PLACE ...] [--servers NAMES] [--json]`: hosts only, user plus the project directory's scopes, labelled, absence neutral (R02 decisions 3, 4); a place that could not be read prints its path and reason, the others are still shown, and the exit code is 2 (A9); given a profile, they point to `profile show` and exit 2 (decision 11). `hosts [--json]` lists installed hosts, their scopes and files, and the detection notes `codec_registry` keeps. `--json` output follows R02's appendix.
**Deliverables**: `hatch/cli/verbs/inspect.py`: `run_list`, `run_show`, `run_hosts`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): list and show servers at hosts`

## Step 2: Compare places with diff
**Goal**: `diff` compares any two places by concept and exits with their set relation.
**Implementation Logic**:
In `hatch/cli/verbs/inspect.py`, `diff LEFT [RIGHT] [--servers NAMES] [--json]`: with one place, against every installed host (R02 decision 8); markers `+ ~ = · !`; exit code from `planner.exit_code` (0, 1, 3, 4, 5; D17, D21) and 2 on error, a place that could not be read included: the engine sets it; the other places are still shown when it is on the right, and only its refusal when it is LEFT (A9). The help text replaces R02's "Exit 0 no difference, 1 differences" with D17's codes.
**Deliverables**: `hatch/cli/verbs/inspect.py`: `run_diff`
**Consistency Checks**: `uv run pytest tests/guards/test_g3_cli_workflow.py -k "new_cli and diff"` (expected: PASS)
**Commit**: `feat(cli): compare any two places with diff`
