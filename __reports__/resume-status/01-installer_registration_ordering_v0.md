# Installer Self-Registration Ordering Fragility — Observation (v0)

Date: 2026-05-31

---
type: observation
topic: resume-status
spotted-during: Migrating test_data fixtures to server.json; the fixture agent found tests pass in the full suite but fail in isolation
date: 2026-05-31
domain: code
confidence: confirmed
urgency: medium
deferred-because: Pre-existing design issue unrelated to the schema migration; not a blocker for the 0.9.0 branch (full suite is green)
---

## What Was Noticed

Concrete installers register themselves with the global `installer_registry` singleton **only as a side effect of their module being imported**. Nothing in the package's public surface guarantees those modules get imported. As a result, `tests/test_env_manip.py` run **in isolation** leaves the `hatch`/`python` installer types unregistered and 2 hatch-dependency tests fail; the same tests pass in a **full-suite** run only because some *other* test module (e.g. `test_docker_installer.py`, `test_hatch_installer.py`) happens to import the installer modules first and trigger registration.

## Context

Surfaced while migrating the 16 `tests/test_data/packages` fixtures to `server.json` (commit `df57ac8` on `feat/new-pkg-schema`). The fixture work is green in the full suite (`928 passed`), but the agent flagged that isolated runs of `test_env_manip.py` fail — a latent ordering dependency, not a fixture problem. Deferred so as not to expand the schema-migration scope.

## Location Map

- `hatch/installers/registry.py:193` — `installer_registry = InstallerRegistry()` (module-level singleton)
- `hatch/installers/hatch_installer.py:231` — `installer_registry.register_installer("hatch", HatchInstaller)` (runs at import)
- `hatch/installers/docker_installer.py:614` — `register_installer("docker", DockerInstaller)` (runs at import)
- `hatch/installers/python_installer.py`, `hatch/installers/system_installer.py` — same pattern (register at import)
- `hatch/installers/__init__.py:18-25` — deliberately does **not** import the concrete installers (the `# Not necessary to expose directly` comments); only re-exports `installer_registry`
- `hatch/installers/dependency_installation_orchestrator.py:29-31` — comment claims imports "insure the installers are registered," but the visible import is only `installer_registry` (the singleton), not the concrete installer modules — verify whether this actually triggers registration
- `installer_registry.is_registered(...)` consumers: `dependency_installation_orchestrator.py:136, 396, 660`

## Evidence

```
# Full suite (registration triggered by sibling test imports)
928 passed, 26 skipped in ~127s
# Isolated (reported by fixture agent)
pytest tests/test_env_manip.py   → 2 hatch-dependency tests fail: installer type not registered
```

## Re-observation Steps

```bash
mamba run -n forHatch-dev python -m pytest tests/test_env_manip.py -q   # expect 2 failures in isolation
mamba run -n forHatch-dev python -m pytest tests/ -q                    # expect green (sibling imports register)
```

## Hand-off Questions

Working theory: registration relies on import side effects, and no import-time guarantee exists outside test-collection order. The clean fix is to make registration deterministic — either `hatch/installers/__init__.py` explicitly imports the four concrete installer modules, or `dependency_installation_orchestrator.py` imports them (its comment suggests that was the intent but the concrete-module imports appear missing).

- Does the orchestrator actually import `hatch_installer`/`python_installer`/`system_installer`/`docker_installer` modules, or only `registry`? (If only `registry`, registration never fires from that path.)
- Preferred fix location: `installers/__init__.py` (eager import of all concrete installers) vs the orchestrator vs an explicit `register_all()` call at CLI startup?
- Are there production code paths (not just tests) that could hit an unregistered installer — e.g. a fresh process that calls the orchestrator before any installer module is imported?

## Scope Boundary

This report authorizes investigating and fixing installer-registration determinism only; it does not authorize changes to the fixture set, the schema migration, or the 0.9.0 branch's merge readiness.
