# Run Tests

**Goal**: Execute the full MCP test suite and confirm all OpenCode cases pass with no regressions.
**Pre-conditions**:
- [ ] Branch `task/verify-opencode-integration` created from `milestone/opencode-mcp-host`
- [ ] `wire_registrations.md` merged
- [ ] `add_test_fixtures.md` merged
**Success Gates**:
- ✅ MCP test suite passes with opencode test cases present in output
- ✅ Full regression suite passes
**References**:
- [R01 §8](../../../../../../__reports__/opencode_mcp_host/01-architecture_analysis_v0.md) — Risk register (R-1: round-trip crash; R-2: args dropped; R-4: oauth:false omitted)

---

## Step 1: Run MCP-specific tests and verify OpenCode cases are exercised

**Goal**: Confirm adapter, field-filter, and round-trip tests pass for the opencode host.

**Implementation Logic**:
Run the targeted MCP test suites. Inspect output to confirm opencode-specific cases
appear (they are auto-generated from `canonical_configs.json` + `host_registry.py`).
Pay special attention to:
- Serialize round-trip: local transport command merge + env→environment rename
- Field filter: `args` present in output (Risk R-2 / Invariant I-2)
- `oauth: false` emitted when `opencode_oauth_disable=True` (Risk R-4)

If any test fails, fix the root cause in the relevant task branch before committing here.

**Consistency Checks**: `python -m pytest tests/integration/mcp/ tests/unit/mcp/ tests/regression/mcp/ -v` (expected: PASS, opencode cases visible in `-v` output)
**Commit**: `test(mcp): verify opencode adapter integration — all MCP tests pass`

---

## Step 2: Run full regression suite

**Goal**: Confirm no regressions introduced by the OpenCode implementation across the entire test suite.

**Implementation Logic**:
Run the complete test suite. If failures are unrelated to OpenCode changes, investigate
before assuming they are pre-existing — the risk of introducing a silent regression through
wiring changes (registry, backup, reporting) is non-zero.

**Consistency Checks**: `python -m pytest` (expected: PASS)
**Commit**: `chore(mcp): confirm no regressions from OpenCode MCP host implementation`
