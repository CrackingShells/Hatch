# Release Policy

How Hatch is versioned, released and published, and what to do when a release goes wrong. The contributor-facing rules (commit types, integration lanes, PR titles) are in [How to Contribute](./how_to_contribute.md).

This article is about:

- How semantic-release computes versions from commits
- The single CI workflow that gates pull requests and cuts releases
- Publishing to PyPI
- Recovering from a missed or failed release

## Principles

- **One channel.** Releases come from `main` only. There is no `dev` branch and no prerelease series; the old `v*-dev.N` tags are kept as history.
- **A release is a consequence of merging.** CI cuts it after a change lands on `main`. There are no release PRs, no local release commands and no hand-made tags.
- **Every release is published.** Each version tagged on `main` is uploaded to PyPI as `hatch-xclam`.

## Versioning

Hatch uses [semantic-release](https://semantic-release.gitbook.io/) with Conventional Commits. The rules live in `.releaserc.json`.

While Hatch is below 1.0, the major number stays at 0:

| Commits since the last tag | Release |
|:--|:--|
| A `BREAKING CHANGE:` footer or a `!` after the type, on any type not listed as "none" below | minor (0.8.4 → 0.9.0) |
| `feat`, `fix`, `perf`, `refactor`, `style`, `docs(README)` | patch (0.8.4 → 0.8.5) |
| A revert made with `git revert` (body `This reverts commit <sha>.`) of an already released commit | patch |
| `fix(docs)`, `docs`, `test`, `build`, `ci`, `chore`, `report`, `roadmap`, `canon`, `merge` | none |

The highest bump among the commits wins. A type with an explicit `release: false` rule releases nothing even with a breaking footer, because that rule wins. Merge commits use the `merge` type, so a merge never adds a bump of its own on top of the commits it wraps, not even from a `BREAKING CHANGE:` footer in the PR body. Declare breaking changes on the commits that make them.

The rules are parsed with `conventional-changelog-conventionalcommits`, pinned in `package.json`. commit-analyzer and release-notes-generator need its v8+ API; with an older copy they fall back to defaults without a warning, which drops `!` breaking headers and the changelog sections.

### Version files

- `pyproject.toml` holds the version, written by `@artessan-devs/sr-uv-plugin`.
- `CHANGELOG.md` is generated from the commits.
- Both are written only by the release job. Do not edit the version or the changelog by hand.

## The workflow

`.github/workflows/publish.yml` does everything. Its name is load-bearing: PyPI trusted publishing is bound to `publish.yml` and the `pypi` environment.

| Trigger | Jobs that run |
|:--|:--|
| Pull request into `main` | `tests`, `commits` |
| Push to `main` (any lane) | `tests`, `commits`, then `release` and, if a version was cut, the publish jobs |
| `workflow_dispatch` on `main` | as a push, without the commit-range check |

```
tests ─┐
       ├─> release ─> publish-test ─> publish-pypi ─> notify-discord
commits┘
```

- **`tests`**: `uv sync --frozen` and `uv run pytest` on Python 3.12 (from `.python-version`). Oracle tests need Lean's `lake`, which CI does not install: they skip themselves in CI and run locally.
- **`commits`**: commitlint over the PR's commits, or over the pushed range on `main`.
- **`release`**: runs only on `main`, after both gates succeed. It mints a GitHub App token (secrets `SEMANTIC_RELEASE_APP_ID` and `SEMANTIC_RELEASE_PRIVATE_KEY`) and runs semantic-release. When the commits warrant a release, it writes `pyproject.toml` and `CHANGELOG.md`, runs `uv lock` so `uv.lock` carries the new version, commits the three files as `chore(release): <version> [skip ci]`, tags `v<version>` and creates the GitHub Release.
- **`publish-test`**: builds the tagged commit with `uv build`, installs the wheel in a clean environment outside the checkout, and checks that `hatch` imports and `hatch --version` runs. It hands `dist/` on as a workflow artifact.
- **`publish-pypi`**: uploads that same `dist/`, without rebuilding it, with trusted publishing (OIDC, `pypi` environment). `skip-existing: true` makes a retry harmless.
- **`notify-discord`**: announces the release.

A second workflow, `.github/workflows/pr-title.yml`, lints the merge commit a PR will produce: the title with GitHub's ` (#<number>)` suffix appended, then the PR body. It re-runs when the title or body is edited.

PR runs cancel superseded ones. A run in progress on `main` is never cancelled, because a cancelled release can leave a tag without its Release. GitHub keeps only one queued run per group, so a burst of pushes to `main` can replace a queued run with a newer one. The release still covers everything since the last tag, but the replaced push's commit-range check does not run.

The `[skip ci]` marker on the bump commit keeps it from starting another run. Never put a skip marker in a topic commit or a PR body: the PR body becomes the merge-commit body, and the marker would skip the release.

## When a release does not appear

A merge with no release-type commit releases nothing; that is correct. Otherwise:

1. **Check the run.** `gh run list --branch main --commit <merge-sha>`. No run: look for a skip marker in the merge commit's message.
2. **A gate failed.** Fix it on `main` through the right lane; the next push releases everything since the last tag.
3. **The release job failed.** Start a fresh run with **Actions → Semantic Release → Run workflow** on `main` (`gh workflow run publish.yml --ref main`). Re-running the old run reuses its original commit, so prefer a fresh dispatch once `main` has moved. semantic-release derives what is unreleased from the last tag, so a fresh run picks up where the failed one stopped.
4. **The bump push was rejected.** If something lands on `main` while the release job runs, the job's push of the bump commit is not a fast-forward and the job fails before tagging. Nothing was published. The run started by the new push releases everything together; if none started, dispatch a fresh run.
5. **The upload failed after the tag.** A fresh dispatch finds nothing new to release, so it does not publish. Re-run the failed `publish-pypi` job from the original run instead; `skip-existing` makes this safe.

Never tag by hand or run semantic-release locally outside `--dry-run`.

## Previewing a release

To see what the next release would be without cutting it:

```bash
npm ci
GH_TOKEN=$(gh auth token) npx semantic-release --dry-run --no-ci
```

A dry run prints the next version and the release notes, and tags nothing.
