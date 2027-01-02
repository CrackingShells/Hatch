# uv.lock across a release bump — Findings (v0)

Date: 2026-12-22

---
type: findings
topic: foundation_rework
date: 2026-12-22
version: v0
prior-version: none
key-metric: lock accepted after bump: --locked no, --frozen yes (prior: N/A, delta: N/A)
decision-required: none
---

## Headline Result

metric: `uv sync --locked` after a semantic-release version bump
value: rejected (exit 1); `uv sync --frozen` accepted (exit 0)
unit: exit code
prior: N/A (first run)
direction: new

**Answer.** Yes: the bump commit leaves a stale `uv.lock`. `uv sync --locked` and `uv lock --check` reject it; `uv sync --frozen` does not mind and installs the bumped version from source; a plain `uv run` or `uv sync` silently rewrites one line of the lock.

**Decision.** Release-asset route: add `uv.lock` to `@semantic-release/git`'s assets and run `uv lock` in the release's prepare phase, after `@artessan-devs/sr-uv-plugin`, through `@semantic-release/exec` (`^7.1.0`, peer `semantic-release >=24.1.0`). The release job installs uv with `astral-sh/setup-uv`. CI and leaves still use `--frozen`. Applied in step 2 of `uv_toolchain`.

## Question

The release job's `@artessan-devs/sr-uv-plugin` writes the new version into `pyproject.toml`, and `@semantic-release/git` commits only `CHANGELOG.md` and `pyproject.toml` `[source: .releaserc.json]`. `uv.lock` records the root package's version. Does the bump commit leave a lock that `uv sync --locked` rejects, and does `uv sync --frozen` mind?

## Method

1. Read what the plugin writes. The repository pins the fork `LittleCoinCoin/sr-uv-plugin` at commit `2cac1907` `[source: package.json; package-lock.json]`. Its `prepare` step parses `pyproject.toml` with `@iarna/toml`, sets `project.version` to `nextRelease.version`, and writes the file back with `toml.stringify`; it touches no other file `[source: github.com/LittleCoinCoin/sr-uv-plugin@2cac1907 src/semantic-release-pyproject.ts]`. The npm release 1.1.0 ships the same logic `[source: npm pack @artessan-devs/sr-uv-plugin@1.1.0, dist/index.js]`.
2. In a scratch copy (`git archive HEAD` of `task/uv_toolchain` at `b9c7025`, under the session scratchpad, deleted afterwards) with uv 0.9.18: `uv lock`, `uv sync --locked` (baseline), then change `version = "0.8.5"` to `"0.8.6"` as the plugin does, then run each command in the table below. Nothing was pushed; no release command ran.

The re-serialisation by `toml.stringify` was not replayed: the committed `pyproject.toml` is already in that format (indented sub-tables), and uv compares parsed metadata, not text `[assumption: uv's lock freshness check reads the parsed project metadata; consistent with the one-line lock diff observed]`.

## Results Tables

### Commands after the bump (lock generated at 0.8.5, `pyproject.toml` at 0.8.6)

| Command | Exit | Effect on `uv.lock` | Message / effect |
|:--|:--|:--|:--|
| `uv sync --locked` (baseline, before bump) | 0 | none | 59 packages resolved |
| `uv sync --locked` | 1 | none | "The lockfile at `uv.lock` needs to be updated, but `--locked` was provided." |
| `uv lock --check` | 1 | none | same message with `--check` |
| `uv sync --frozen` | 0 | none | rebuilds the editable root; installed `hatch-xclam==0.8.6` |
| `uv run --frozen python -c "...version('hatch-xclam')"` | 0 | none | prints `0.8.6` |
| `uv run python -c ...` (no flag) | 0 | rewritten | diff: line 308 `version = "0.8.5"` → `"0.8.6"`, nothing else |

`[source: scratch run, 2026-12-22, uv 0.9.18]`

### The two routes

| Route | Lock on `main` after a release | Cost |
|:--|:--|:--|
| Release asset (`uv lock` after the bump, `uv.lock` committed with it) | exact | one npm devDependency (`@semantic-release/exec`), one `setup-uv` step in the release job, one entry in `.releaserc.json` |
| `--frozen` everywhere, accept the lag | one line stale after each release | every plain `uv run`/`uv sync` by a contributor or agent rewrites `uv.lock`, leaving an unexplained diff; `--locked` can never be used as a CI consistency check |

## Observations

| Signal | Baseline / Expected | Observed [source] | Interpretation |
|--------|--------------------|--------------------|----------------|
| Plugin's write set | `pyproject.toml` only | `pyproject.toml` only `[source: fork src/semantic-release-pyproject.ts]` | nothing else in the release touches the lock |
| `--locked` after bump | reject if the root version is part of the lock check | rejects `[source: scratch run]` | the bump commit leaves the lock stale |
| `--frozen` after bump | accept | accepts and installs 0.8.6 `[source: scratch run]` | CI and leaves keep working under either route |
| `uv lock` after bump | re-resolve or patch | patches one line, no other pin moves `[source: scratch run, diff]` | running `uv lock` in the release is cheap and cannot drift dependency pins |
| Plain `uv run` after bump | no write | rewrites the lock `[source: scratch run]` | the lag route leaves stray diffs in worktrees |

## Steering Questions

- [later] `@semantic-release/exec` 8.x needs Node ≥ 26.13 and a `@semantic-release/core` peer `[source: npm view @semantic-release/exec@8.0.1]`; 7.x is pinned until `semantic-release` itself moves.

## What I am uncertain about

- The first end-to-end run of the release's `uv lock` step is the 0.9.0 release; the probe ran `uv lock` on the bumped file, not the release job.
- Side effect seen while running the suite under uv (step 2, not the probe): `test_add_package_with_mixed_dependency_types` runs `python -m pip install numpy` in the test interpreter, so numpy lands in `.venv` until the next `uv sync --frozen` removes it `[source: uv sync --frozen output after a full run, 2026-12-22]`. Agents re-run `uv sync --frozen` before trusting a `.venv`; the strip removes that test.
- The plugin's `toml.stringify` re-serialisation of a `[dependency-groups]` table was not replayed; the plugin rewrites the whole file, so a formatting change of that table at release time is possible, but uv reads it semantically `[assumption: see Method]`.

## Pointers

- `.releaserc.json`, `package.json`, `package-lock.json`
- https://github.com/LittleCoinCoin/sr-uv-plugin/blob/2cac1907f1ac67b0d91e10f67756e16692942b9e/src/semantic-release-pyproject.ts
- `__roadmap__/foundation-rework/uv_toolchain.md` (step 1, step 2)
