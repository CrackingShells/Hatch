# Registry UX

**Goal**: Silence registry startup INFO logs and replace the network-fetch notification with a dim transient stderr status line.
**Pre-conditions**:
- [ ] Branch `task/registry-ux` created from `milestone/fix-logging-clutter`
**Success Gates**:
- ✅ `hatch env list` shows no registry INFO lines on a cache hit
- ✅ Cache-miss run shows a dim, transient "Refreshing registry cache..." line that disappears
- ✅ `hatch env list 2>/dev/null` output is identical to a normal run's stdout
**References**: [R01 §3-4](../../../../.claude/plans/lively-riding-bengio.md) — INFO→DEBUG list and transient status design

---

## Step 1: Remove `setLevel` and demote startup INFO logs to DEBUG

**Goal**: Stop `registry_retriever.py` from forcing INFO and emitting URL logs on every invocation.

**Implementation Logic**:
Four changes to `hatch/registry_retriever.py`:

1. Remove `self.logger.setLevel(logging.INFO)` from `__init__` (~line 40).

2. Change `self.logger.info(f"Operating in simulation mode with registry at: ...")` → `.debug(...)` (~line 62).

3. Change `self.logger.info(f"Operating in online mode with registry at: ...")` → `.debug(...)` (~line 72).
   Both of these fire in `__init__` on every CLI invocation — the URL is an internal
   implementation detail, not user-actionable information.

4. Change both `self.logger.info(f"Fetching registry from {self.registry_url}")` occurrences
   (~lines 183, 214) → `.debug(...)`.
   Keep the fallback-to-yesterday WARNING (`"Today's registry not found, falling back..."`)
   at WARNING — it signals a real delay worth surfacing.

**Deliverables**: `hatch/registry_retriever.py` (~5 LOC changed)
**Consistency Checks**: `python -m pytest tests/ -x -q` (expected: PASS)
**Commit**: `refactor(registry): demote startup and fetch INFO logs to DEBUG`

---

## Step 2: Add transient dim status for real network fetches

**Goal**: Surface a brief, non-cluttering visual cue when the registry cache is stale and a network fetch is required.

**Implementation Logic**:
Two additions to `hatch/registry_retriever.py`:

1. **Add `import sys`** at the top of the file (alongside existing imports).

2. **Add two module-level helper functions** after the imports, before the class:
   ```python
   def _print_registry_status(msg: str) -> None:
       if sys.stderr.isatty():
           print(f"\033[2m{msg}\033[0m", end="\r", file=sys.stderr, flush=True)

   def _clear_registry_status() -> None:
       if sys.stderr.isatty():
           print(" " * 60, end="\r", file=sys.stderr, flush=True)
   ```
   - `\033[2m` is the ANSI dim attribute; `\033[0m` resets.
   - `end="\r"` keeps the cursor on the same line so the next terminal output
     overwrites (transient effect) without printing a newline.
   - Guarded by `isatty()`: completely silent when output is piped or in CI.
   - No import from `cli_utils` — `registry_retriever` is a library module;
     ANSI codes are stdlib, not a CLI concern.

3. **Wrap the remote fetch call** in `get_registry()` (the `else` branch around
   `_fetch_remote_registry()`, ~line 300-302):
   ```python
   else:
       _print_registry_status("  Refreshing registry cache...")
       registry_data = self._fetch_remote_registry()
       _clear_registry_status()
   ```
   The simulation-mode path (`_read_local_cache()`) does not receive the status
   print — it is fast and local, no user-visible delay expected.

**Deliverables**: `hatch/registry_retriever.py` (~15 LOC added)
**Consistency Checks**: `python -m pytest tests/ -x -q` (expected: PASS)
**Commit**: `feat(registry): show transient dim status when refreshing cache from network`
