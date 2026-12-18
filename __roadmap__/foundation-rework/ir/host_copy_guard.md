# Host copy guard

**Goal**: Host-to-host copy, Hatch's oldest feature, is guarded end to end before anything changes, so its rows can follow it across the switch.
**Pre-conditions**:
- [ ] `uv_toolchain` done
**Success Gates**:
- ⬜ G3's copy rows pass on today's `hatch mcp sync --from-host A --to-host B`
- ⬜ Each copy row was seen red under an injected bug (recorded in the Progress notes)
**References**: [R06 §Guards](../../../__reports__/future_direction/05-roadmap_design_v1.md) — G3; [R01 §Context](../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — host-to-host copy kept as a critical feature; [R05](../../../__reports__/future_direction/03-ir_spec_v0_host_facts.md) — the hosts' file shapes

## Step 1: Write G3's copy rows on today's command
**Goal**: Copying servers from one host to another produces the expected target file, and the target's other entries survive.
**Implementation Logic**:
`tests/guards/test_g3_cli_workflow.py`, one parameterized test through the CLI (`run_cli` sets `sys.argv` through `monkeypatch` and calls `hatch.cli.main()`, which takes no argument today, catching `SystemExit` for the exit code; a temporary `HOME` and XDG directories, real files). Each row: a source host file and a target host file, both real-shaped and citing R05; the command; the expected target, written by hand from R05 and compared after parsing (not as bytes: today's writer reformats, and the new one must not be held to its spacing). Pick rows today's code gets right, because the rows must survive the switch unchanged in meaning: Claude Code → Cursor with a stdio server and `env`; Cursor → Claude Code with a remote `url` and `headers`; a target that already holds an unrelated entry, which must survive.

Rows where today's code is wrong (F1: Kiro `disabled` to Codex) are G1's business, not G3's. The helper that runs a command is written so `cli_frame` can add the new-CLI rows and `switch` can retarget the copy rows to `apply A --to B` by changing the argv only.

Mutation check: point the command at the wrong target host, or drop the target's existing entry before writing, and watch the rows go red. Record it in the Progress notes.
**Deliverables**: `tests/guards/__init__.py`; `tests/guards/test_g3_cli_workflow.py`: `COPY_ROWS`, `run_cli`, `test_host_copy`; `tests/test_data/guards/g3/` (source, target and expected files)
**Consistency Checks**: `uv run pytest tests/guards/test_g3_cli_workflow.py -q` (expected: PASS)
**Commit**: `test(cli): guard host-to-host copy end to end`
