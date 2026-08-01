# CLI Log-Level Flag

**Goal**: Change the default log level to `WARNING` and expose a `--log-level` global flag.
**Pre-conditions**:
- [ ] Branch `task/cli-log-level-flag` created from `milestone/fix-logging-clutter`
**Success Gates**:
- ✅ `hatch env list` produces no log lines in default mode
- ✅ `hatch --log-level INFO env list` shows INFO messages
- ✅ `hatch --help` documents the new flag
**References**: [R01 §2](../../../../.claude/plans/lively-riding-bengio.md) — Approach and timing rationale

---

## Step 1: Add `--log-level` flag and default `basicConfig` to WARNING

**Goal**: Wire log-level control through the CLI argument parser.

**Implementation Logic**:
Three changes to `hatch/cli/__main__.py`, all within `main()`:

1. **Change `basicConfig` default** (line ~974):
   `level=logging.INFO` → `level=logging.WARNING`
   This silences INFO by default even before args are parsed (covers any code that
   runs between `basicConfig` and `parse_args`, though currently there is none).

2. **Add `--log-level` argument** after the `--cache-dir` block (line ~1012):
   ```python
   parser.add_argument(
       "--log-level",
       default="WARNING",
       choices=["DEBUG", "INFO", "WARNING", "ERROR"],
       help="Log verbosity level (default: WARNING)",
   )
   ```

3. **Apply the parsed level after `parse_args()`** (insert after line 1014, before manager init):
   ```python
   logging.getLogger().setLevel(getattr(logging, args.log_level))
   ```
   This must appear BEFORE `HatchEnvironmentManager(...)` is instantiated (line 1020),
   because the environment manager's `__init__` calls `get_registry()` which may emit
   logs. The existing code already initializes managers after `parse_args`, so no
   reordering is needed.

**Deliverables**: `hatch/cli/__main__.py` (~5 LOC changed/added)
**Consistency Checks**: `python -m pytest tests/ -x -q` (expected: PASS)
**Commit**: `feat(cli): add --log-level flag and default log output to WARNING`
