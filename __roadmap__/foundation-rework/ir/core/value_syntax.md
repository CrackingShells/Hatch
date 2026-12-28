# Profile value syntax

**Goal**: Profile values print and parse as R04's template strings exactly as `ValueSyntax.model` does, so profiles in git and `--env` on the command line mean one thing.
**Pre-conditions**:
- [ ] `canonical_ir` and `oracle_harness` done
**Success Gates**:
- ⬜ O5 passes locally against `ValueSyntax.model`
- ⬜ O5 was seen red under each implementation ValueSyntax excludes (Progress notes)
**References**: [R04 §Value syntax](../../../../__reports__/future_direction/04-profile_format_v0.md) — P2, VD1–VD4; [R08 value_syntax](../../../../__design__/profile_format/value_syntax/) — `ValueSyntax.lean`, `intent.toml`; [R06 §Guards](../../../../__reports__/future_direction/05-roadmap_design_v1.md) — O5

## Step 1: Write O5 before the code
**Goal**: The profile value syntax has a differential guard that fails until it exists.
**Implementation Logic**:
`tests/oracle/test_o5_value_syntax.py`, marked `oracle` and `xfail(strict=True, reason="O5 before hatch.profiles.value_syntax")`. Two directions: generated values (`values()` of `tests/strategies.py`, sent through `value_to_wire` and `value_from_wire` of `tests/oracle/wire.py`) printed by Hatch and by the model must give the same string; generated strings (biased toward `$`, `}`, `:`, `-`, unclosed `${`, `$VAR`, empty names and escapes) parsed by both must give the same value or both fail. Printing then parsing must give the value back (canonical printer, P2).
**Deliverables**: `tests/oracle/test_o5_value_syntax.py`: `test_o5_print`, `test_o5_parse`
**Consistency Checks**: `uv run pytest -m oracle --runxfail tests/oracle/test_o5_value_syntax.py` (expected: FAIL)
**Commit**: `test(profiles): guard the value syntax against its model`

## Step 2: Implement the printer and parser
**Goal**: `hatch.profiles.value_syntax` agrees with the model on every generated case.
**Implementation Logic**:
`hatch/profiles/value_syntax.py`: `render(value) -> str` (canonical: escapes only what must be escaped, VD1–VD3) and `parse(text) -> Value | ValueSyntaxError` (strict: `$VAR` is not a reference, an unescaped `}` or `:` where the grammar forbids it fails, empty names are rejected, VD4). The error names the offset and the reason; it never echoes a value it was not asked to show. Remove the marker; apply each excluded implementation (escaping `$` only before `{`; reading `$VAR`; unescaped `}` or `:`; escaping more than needed; lenient `$`) and record each going red.
**Deliverables**: `hatch/profiles/__init__.py`; `hatch/profiles/value_syntax.py`: `render`, `parse`, `ValueSyntaxError`
**Consistency Checks**: `uv run pytest -m oracle tests/oracle/test_o5_value_syntax.py` (expected: PASS)
**Commit**: `feat(profiles): print and parse profile template strings`
