# WORKLOG — foundation-rework cycle-003

## Decision record

Pre-run sync: `CrackingShells/main` has no commit missing from `umbod-main`; the last CI run of
draft PR #59 is green. The PI answered Q-006 to Q-011 (2026-12-27) and acked. INBOX is empty.

This cycle applies those answers and runs no leaf: INTENT gives a cycle that iterates on the
PI's review its own cycle. L2 is next.

Plan:
1. Q-010: amendment A5, items 1, 2 and 5 as asked, item 3 as the PI redirected it (no per-repo
   testing guide). Item 4 (issue templates) got a question back, so it is asked again, not applied.
2. Q-009: research Read the Docs' Python, uv support and the Zensical migration first; the
   Python version chosen there decides Q-006's pin.
3. Q-006, Q-007, Q-008: pins, wheel test before publishing, one version of black and ruff with the
   reformat folded into the same commit. Then the machine-only part of Q-006 (git hooks, steering).
4. Q-011: nothing to do; the codecs (L5) fix it.
Each implementer has its own worktree and its own read-only verifier; at most two implementers.

## Work executed

Report: `__reports__/foundation_rework/16-toolchain_answers_v0.md`.

- **Research** (read-only): Read the Docs has no default Python, 3.12 satisfies every condition, and
  Read the Docs always installs the latest uv, so uv gets a floor and not a pin.
- **Amendments A5, A6** (`task/a5-amendment`, 6 commits, merged). Paired verifier: pass-with-fixes;
  the three fixes in the leaves applied, the fourth (name what was derived rather than answered) is
  in the report. `dirtree-rdm validate` passes.
- **Toolchain** (`task/toolchain-pins`, 5 commits, merged). Paired verifier: pass, four optional
  findings. Applied: a comment tying the two Python numbers. Kept: `contents: read` on
  `publish-pypi` (harmless), and Read the Docs also installing the dev group (no key excludes it).
  The wheel shipping `tests/` is asked as Q-013.
- **This machine** (Q-006): `.venv` recreated on uv's Python 3.12.12; `.git/hooks/commit-msg` and
  `pre-commit.framework` run from that `.venv`, umbod's chained wrapper unchanged; the git-ignored
  `.kiro/steering/project-specific.md` describes uv. The commits of this cycle after that change went
  through the new hooks. `forHatch-dev` was not deleted: that is the PI's to do.
- **Integrated check** at 0efae64: 520 passed, 5 skipped.
- **Asked** (soft): Q-012 issue templates, Q-013 `tests/` in the wheel, Q-014 Zensical.
- **Given back**: both worktrees with their `.venv`s, both task branches, the agents' scratch builds.

## Verifier verdict

## Continuity notes

- Next cycle (004) is L2, U2's first level: `canonical_ir`, `oracle_harness`, `host_copy_guard`. No
  open question blocks it. Cycle 002's note on `host_copy_guard`'s `run_cli` still holds.
- A5 and A6 are used; the next amendment is A7 (Q-012 proposes to use it).
- umbod writes trailing whitespace into `QUESTIONS.md`; the hook strips it at the next commit. Restage it.
- The git hooks need the main checkout's `.venv`: after deleting it, run `uv sync --frozen`.
- The managing-roadmaps copy loaded in the app has non-executable binaries; use the plugin cache copy
  of `dirtree-rdm`.
