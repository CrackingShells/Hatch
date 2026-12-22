# Foundation Rework Reports

Probe, observation and consolidation reports of the umbod topic `foundation-rework`, which
implements the roadmap `__roadmap__/foundation-rework/` (design in
`__reports__/future_direction/`, R01–R08). Numbering follows the campaign README: `01`–`02`
U1, `03` codecs, `04` switch, `05` L10, `06` L11; `11`–`15` the consolidation interludes of
U1–U5. Each level's merge lists its reports here.

## Status

- Latest uv lock probe: `01-uv_lock_probe_findings_v0.md` (L1, `uv_toolchain` step 1)
- Latest oracle probe: `02-oracle_probe_findings_v0.md` (L1, `oracle_probe`, PR1)
- Current assessment: U1 (L1) implemented in cycle 000; the PI is asked about the test
  baseline (Q-001), the release `uv lock` step (Q-002) and an amendment to `oracle_harness`
  (Q-003); U1's consolidation interlude is next

## Documents

### L1 — U1 toolchain (cycle 000, 2026-12-22)

1. `01-uv_lock_probe_findings_v0.md` — the sr-uv-plugin bump leaves `uv.lock` stale
   (`--locked` rejects, `--frozen` accepts); decision: refresh it with `uv lock` in the
   release job and commit it as a release asset
2. `02-oracle_probe_findings_v0.md` — all six frozen Lean models answer JSON-lines cases
   unchanged from one core-Lean executable; instance per model, wire format, build cost
   (~4 s cold, ~102 MiB per exe), per-case cost (12–113 µs on a persistent process), the
   skip rule, and two departures from `oracle_harness` that need an amendment
