# Integration Verify

**Goal**: Confirm the full logging fix behaves correctly in all four scenarios.
**Pre-conditions**:
- [ ] Branch `task/integration-verify` created from `milestone/fix-logging-clutter`
- [ ] All sibling task branches merged into milestone branch
**Success Gates**:
- ✅ All four consistency checks below pass
**References**: [R01 §Verification](../../../../../.claude/plans/lively-riding-bengio.md) — Full verification criteria

---

## Step 1: Run end-to-end verification scenarios

**Goal**: Execute each of the four verification scenarios and confirm expected output.

**Implementation Logic**:
Run the following checks in order. Each one targets a specific aspect of the fix:

1. **Default quiet mode** — no INFO lines before the table:
   `hatch env list 2>&1 | grep -E "^[0-9]{4}-[0-9]{2}-[0-9]{2}"`
   Expected: zero matches (no timestamp-prefixed log lines)

2. **Log-level escalation** — INFO messages reappear when requested:
   `hatch --log-level INFO env list 2>&1 | grep "INFO"`
   Expected: at least one match (e.g., `hatch.registry_retriever - INFO - ...` is gone,
   but `hatch.environment_manager - INFO - ...` operational messages appear)

3. **Stderr isolation** — stdout unchanged when stderr is suppressed:
   `diff <(hatch env list 2>/dev/null) <(hatch env list)`
   Expected: no diff (stdout identical regardless of stderr content)

4. **Cache-miss transient status** (manual TTY check):
   Remove `~/.hatch/cache/registry/.last_fetch_time`, then run `hatch env list`
   in an interactive terminal. Expected: dim "Refreshing registry cache..." line
   appears briefly and is overwritten by the normal table output.
   (This cannot be scripted reliably — document the result in the commit message.)

**Deliverables**: No source code changes
**Consistency Checks**:
- `hatch env list 2>&1 | grep -cE "^[0-9]{4}-[0-9]{2}-[0-9]{2}"` (expected: 0)
- `python -m pytest tests/ -x -q` (expected: PASS)
**Commit**: `chore(logging): verify log clutter fix passes all end-to-end checks`
