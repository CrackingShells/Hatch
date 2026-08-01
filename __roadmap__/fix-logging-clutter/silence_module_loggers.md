# Silence Module Loggers

**Goal**: Remove the forced `setLevel(logging.INFO)` override from all non-registry modules so they inherit from the root logger.
**Pre-conditions**:
- [ ] Branch `task/silence-module-loggers` created from `milestone/fix-logging-clutter`
**Success Gates**:
- ✅ 7 module files no longer call `self.logger.setLevel(logging.INFO)` or `logger.setLevel(logging.INFO)`
**References**: [R01 §1](../../../../.claude/plans/lively-riding-bengio.md) — Module list and rationale

---

## Step 1: Remove `setLevel(INFO)` from core and installer modules

**Goal**: Make all non-registry module loggers inherit level from the root logger.

**Implementation Logic**:
Delete the single `self.logger.setLevel(logging.INFO)` line (or `logger.setLevel(logging.INFO)`
for the module-level pattern in `docker_installer.py`) from each of the following files.
No other changes — these are pure deletions:

1. `hatch/package_loader.py` — `self.logger.setLevel(logging.INFO)` in `__init__`
2. `hatch/python_environment_manager.py` — same pattern in `__init__`
3. `hatch/environment_manager.py` — same pattern in `__init__`
4. `hatch/installers/python_installer.py` — same pattern in `__init__`
5. `hatch/installers/docker_installer.py` — module-level `logger.setLevel(logging.INFO)` (not inside a class)
6. `hatch/installers/system_installer.py` — same pattern in `__init__`
7. `hatch/installers/dependency_installation_orchestrator.py` — same pattern in `__init__`

After removal, each module's logger will use `NOTSET` and propagate to its parent
(`hatch.*` namespace → root), whose level is controlled by `basicConfig` in `main()`.

**Deliverables**: 7 files, ~1 line deleted each
**Consistency Checks**: `python -m pytest tests/ -x -q` (expected: PASS)
**Commit**: `refactor(logging): remove forced setLevel(INFO) from all module loggers`
