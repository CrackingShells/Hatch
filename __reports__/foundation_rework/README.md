# Foundation Rework Reports

Probe, observation and consolidation reports of the umbod topic `foundation-rework`, which
implements the roadmap `__roadmap__/foundation-rework/` (design in
`__reports__/future_direction/`, R01–R08). Numbering follows the campaign README: `01`–`02`
U1, `03` codecs, `04` switch, `05` L10, `06` L11; `10` the test-suite triage; `11`–`15` the consolidation
interludes of U1–U5; `16` on, cycle reports. Each level's merge lists its reports here.

## Status

- Latest uv lock probe: `01-uv_lock_probe_findings_v0.md` (L1, `uv_toolchain` step 1)
- Latest oracle probe: `02-oracle_probe_findings_v0.md` (L1, `oracle_probe`, PR1)
- Latest test-suite triage: `10-test_suite_triage_v0.md` (cycle 001, PI frame of Q-001)
- Latest consolidation: `12-consolidation_u2_v0.md` (cycle 007, U2)
- Latest PI-review cycle: `16-toolchain_answers_v0.md` (cycle 003, Q-006 to Q-011)
- Latest level: `19-planner_profiles_registry_v0.md` (cycle 006, L4)
- Current assessment: U1 (L1) implemented, consolidated and settled in cycles 000 to 003; U2 (L2 to L4)
  implemented in cycles 004 to 006 and consolidated in cycle 007; the codecs (U3) are next, `kiro` first

## Documents

### L1 — U1 toolchain (cycle 000, 2026-12-22)

1. `01-uv_lock_probe_findings_v0.md` — the sr-uv-plugin bump leaves `uv.lock` stale
   (`--locked` rejects, `--frozen` accepts); decision: refresh it with `uv lock` in the
   release job and commit it as a release asset
2. `02-oracle_probe_findings_v0.md` — all six frozen Lean models answer JSON-lines cases
   unchanged from one core-Lean executable; instance per model, wire format, build cost
   (~4 s cold, ~102 MiB per exe), per-case cost (12–113 µs on a persistent process), the
   skip rule, and two departures from `oracle_harness` that need an amendment

### Test-suite triage (cycle 001, 2026-12-24)

3. `10-test_suite_triage_v0.md` — every one of the 997 collected tests is on R06's strip
   cull list; for the U1 interlude, ≈446 tautological, duplicated or dead tests can go with no
   guard lost; `test_non_tty_integration.py` is 113 s of a 139 s run (Q-004); `hatch
   --version` has no successor guard (Q-005). Running inventory for the PI's progressive
   cleanup frame

### U1 consolidation interlude (cycle 002, 2026-12-25)

4. `11-consolidation_u1_v0.md` — independent review of U1, each finding fixed, asked or deferred;
   suite cut from 997 to 525 tests and from ~139 s to ~15 s with the guards kept; amendments A3
   and A4 applied; Q-006 to Q-011 raised

### PI review of U1 (cycle 003, 2026-12-27)

5. `16-toolchain_answers_v0.md` — uv's own Python 3.12 everywhere, Read the Docs included; a uv
   floor instead of a pin; the released wheel tested before upload; one version of black and ruff;
   one docs group; amendment A5; Zensical assessed; Q-012 to Q-015 raised

### L2 — IR types, oracle, host-copy guard (cycle 004, 2026-12-28)

6. `17-ir_oracle_copy_guard_v0.md` — `hatch/ir/`, one executable for the six Lean models, three
   end-to-end copy rows; what the level reviews caught; amendments A6 to A10; Q-016 and Q-017 raised

### L3 — move, values, write merge, file layer (cycle 005, 2026-12-31)

7. `18-core_and_file_layer_v0.md` — the host-independent rules checked against four Lean models, safe
   writes in JSON, JSONC and TOML; what the reviews caught; amendments A11 and A12; Q-018 raised

### L4 — planner, profiles, codec registry (cycle 006, 2027-01-01)

8. `19-planner_profiles_registry_v0.md` — what each command would do, profiles that never store a secret unasked,
   the frame the twelve codecs plug into; U2's checkpoint; amendments A13 and A14; Q-019 to Q-021 raised

### U2 consolidation interlude (cycle 007, 2027-01-02)

9. `12-consolidation_u2_v0.md` — independent reviews of U2's source and tests, each finding fixed or
   deferred; G1 no longer trusts the code it checks; one owner per rule in the file layer and the
   codecs' common code; amendments A15 and A16
