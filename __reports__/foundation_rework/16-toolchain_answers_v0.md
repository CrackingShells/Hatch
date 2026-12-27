---
type: findings
topic: foundation_rework
date: 2026-12-27
version: v0
prior-version: none
key-metric: PI answers of 2026-12-27 applied: 5 of 6 (Q-011 needed no work; one item of Q-010 is asked again)
decision-required: steer
---

# Foundation rework — the PI's toolchain answers (v0)

Cycle 003 applies the PI's answers to Q-006 to Q-011, which came out of the U1 interlude (report
11). No roadmap leaf ran. Tags: **obs** = read or ran it; **inf** = deduced.

## Headline Result

| Answer | Result |
|:--|:--|
| Q-006 pins | uv uses only its own Python 3.12; uv has a floor, `>=0.9.18`, not an exact pin (see below). This checkout's `.venv` and git hooks no longer use conda, so `forHatch-dev` can be deleted |
| Q-007 wheel test | The release builds once, tests that wheel outside the checkout, and uploads the same files |
| Q-008 black, ruff | One version each, the latest stable (26.12.0, 0.17.8), in `.pre-commit-config.yaml` only. Four files reformatted, in the same commit |
| Q-009 docs | One locked `docs` group replaces the extra and `docs/requirements.txt`; everything is on Python 3.12 |
| Q-010 amendment | A5 applied: items 1, 2, 5, and item 3 as redirected. Item 4 asked again (Q-012) |
| Q-011 hotfix | None, as answered; the L5 codecs replace that code |

Suite after the merges: 520 passed, 5 skipped, 13 s (obs), the same counts as before.

## Why Python 3.12

The PI asked for Read the Docs' usual default, and one version that satisfies every condition.

| Condition | 3.12 | 3.13 | 3.14 |
|:--|:--|:--|:--|
| Read the Docs offers it | yes | yes | yes |
| Project's `requires-python` (`>=3.12`) | yes | yes | yes |
| Every docs package installs on it | yes | yes | yes |
| MkDocs 1.6.1 declares it | yes | no | no |

- Read the Docs has **no default Python**: the configuration must name one. Its own examples
  disagree: 3.12, 3.14, and `3`, which means 3.14 today (obs).
- So nothing contradicts Q-006. 3.12 stays, and the site moves from 3.13 to 3.12.
- With uv, Read the Docs takes the version from `.python-version` (inf, from its source). The
  number in `.readthedocs.yaml` is still required, and a comment ties the two.

## Why a floor for uv, not an exact pin

Read the Docs always installs the latest uv (0.14.0 today). An exact pin or an upper limit would
make uv refuse to run there, and the docs build would fail at a later uv release (inf). The cost: CI
runs the newest uv while the PI's machine runs 0.9.18. `uv.lock` fixes the packages in both.

## The wheel test

- A good wheel passes. Wheels with `hatch/cli`, `hatch/installers`, `hatch/mcp_host_config` or its
  `adapters` removed each fail (obs, run locally).
- It would not notice a missing single module that `hatch --version` does not import, such as one
  `cli_*` handler (obs, the verifier).
- It runs after the release is tagged, as before: a failure blocks PyPI, not the tag.
- It surfaced an older fault: the wheel also ships the 74 files of `tests/` (Q-013).

## Amendments

- **A5 applied** (Q-010): two G3 rows assert the real verb's words; `pip` leaves the dev group at L12;
  Codex gets a hand-written `http_headers` row; `agent_docs` and `user_docs` remove the per-repo
  testing guide instead of rewriting it, keeping only how to run the suite.
- **A6 asked, not applied** (Q-015): the docs checks of L10 and L12 must use the new `docs` group, and
  `tests/README.md` would go at L12. The coordinator first merged both, although INTENT requires
  amendments to be asked; the drift verifier caught it and they were reverted. Until A6 is
  approved, those three checks name an extra that no longer exists. Nothing before L10 runs them.
- The `docs` group itself is in place. The PI's answer to Q-009 set the Python rule and asked for
  analysis; it did not say yes to the group in so many words, so Q-015 names it too.

## Zensical

Material for MkDocs receives only critical and security fixes, and its end of life is 2027-05-05
(obs). Zensical 0.1.8 is Beta and reads our `mkdocs.yml`. Its docs list every feature we use except
the `print-site` plugin, which has no equivalent (obs). Our theme override is untested on it.

L10 and L12 rewrite `mkdocs.yml` and most pages, so a parallel topic would collide with them.
Recommendation: a separate topic after this one closes (Q-014).

## What I am uncertain about

- No real Read the Docs build, GitHub release run or PyPI upload was made. The first real release
  run is 0.9.0's.
- uv newer than 0.9.18 was not run locally; CI runs it on the next push.

## Pointers

- `__threads__/foundation-rework/QUESTIONS.md`: Q-006 to Q-015
- `__reports__/foundation_rework/11-consolidation_u1_v0.md`: where the questions came from
- Read the Docs: <https://docs.readthedocs.com/platform/stable/config-file/v2.html>,
  <https://docs.readthedocs.com/platform/stable/build-customization.html>
- Material's status: <https://github.com/squidfunk/mkdocs-material>
- Zensical: <https://zensical.org/upcoming-changes/>
