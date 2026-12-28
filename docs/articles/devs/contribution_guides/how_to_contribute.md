# Contributing to Hatch

Thank you for your interest in contributing to Hatch! This guide covers how a change is written, how it reaches `main`, and how a release follows from it.

## Commit messages

We use [Conventional Commits](https://www.conventionalcommits.org/). Commit types decide the version bump and the changelog, so pick them with care.

### Format

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

The header is at most 72 characters, the description starts in lower case and has no trailing period.

### Types

The allowed types are the `type-enum` in `.commitlintrc.json`. What each one does to the version comes from the `releaseRules` in `.releaserc.json` (see [Versioning](#versioning)).

| Type | Use it for | Release |
|:--|:--|:--|
| `feat` | New features | patch |
| `fix` | Bug fixes | patch; `fix(docs)` releases nothing |
| `perf` | Performance improvements | patch |
| `refactor` | Code restructuring without behaviour change | patch |
| `style` | Formatting-only code changes | patch |
| `docs` | Documentation under `docs/` and docstrings | none; `docs(README)` releases a patch, because the README is the PyPI page |
| `test` | Adding or updating tests | none |
| `build` | Packaging and build configuration | none |
| `ci` | CI workflows and release configuration | none |
| `chore` | Maintenance and tooling; `chore(release)` is reserved for the bump commit CI writes | none |
| `revert` | Reverting an earlier commit | patch when the body has the `This reverts commit <sha>.` line `git revert` writes; a revert of a commit not yet released cancels out with it |
| `report` | Reports under `__reports__/` (findings, analyses, notices) | none, not in the changelog |
| `roadmap` | Roadmap documents under `__roadmap__/` (campaigns, leaf tasks, status updates) | none, not in the changelog |
| `canon` | Design and prose canons under `__canons__/` and `__design__/` | none, not in the changelog |
| `merge` | Merge-commit subjects only, that is PR titles (see [Branches and integration](#branches-and-integration)) | none, not in the changelog |

A `BREAKING CHANGE:` footer or a `!` after the type (`feat!:`) releases a **minor** version while Hatch is below 1.0. The exception is a type with an explicit `release: false` rule (`test`, `chore`, `report`, `roadmap`, `canon`, `merge`, `fix(docs)`): that rule wins, and the commit releases nothing. Put a breaking change on the commit that makes it.

`report`, `roadmap` and `canon` exist so that `docs` stays for real documentation: reports, roadmaps and canons are first-class artifacts of how this project works, and they would otherwise drown documentation changes in the log.

Scopes are free-form. Name the unit or area changed (`feat(mcp-codex): …`, `fix(mcp-hosts): …`). For `report`/`roadmap`/`canon` commits, use the topic or campaign directory name (`report(future_direction): …`, `roadmap(fix-logging-clutter): …`).

### Examples

```bash
feat(registry): add new package source support
fix(installer): resolve package conflict resolution
docs(api): update package manager API documentation
test: add integration tests for package management
report(offline-registry): keep architecture analysis of shipped hotfix
roadmap(fix-logging-clutter): mark leaf tasks done

# Breaking changes (use sparingly until v1.0.0)
feat!: change package configuration format
```

### Enforcement

commitlint checks every message against `.commitlintrc.json`:

- **Locally**, through the `commit-msg` hook in `.pre-commit-config.yaml` ([developer onboarding](../development_processes/developer_onboarding.md#clone-and-setup) installs it).
- **In CI**, on every pull request (all commits in the PR, plus the merge message the PR will produce: its title and body) and on every push to `main` (the pushed range).

For guided messages, `npm install` then `npm run commit` prompts with the types from `.commitlintrc.json`.

## Integration lanes

Every merge to `main` can release: the release job runs on each push to `main` and cuts a release when the new commits carry a release type. So the lane a change takes depends on what it would release and what it could break.

Released paths: `hatch/**`, `pyproject.toml` (version and dependencies), `README.md` (the PyPI long description). semantic-release does not scope releases by path, so a release-type commit releases wherever it lands. Give changes outside the released paths a type that releases nothing.

Release-type commits: `feat`, `fix`, `perf`, `refactor`, `style`, `docs(README)` (patch), a `BREAKING CHANGE` footer or `!` on any type without a `release: false` rule (minor). `fix(docs)` releases nothing.

| Lane | This repository |
|:--|:--|
| Reviewed PR | A campaign or multi-leaf feature branch landing (the foundation rework, for example); `BREAKING CHANGE`; `.github/workflows/**`, `.releaserc.json`, `.commitlintrc.json`, `package.json`, `package-lock.json`, `.pre-commit-config.yaml`, repository settings; persisted contracts: the `hatch` CLI interface and the on-disk formats Hatch writes, such as host configuration files; doubt |
| Self-merge PR | A release-type commit, or any change under a released path, that is self-contained: one area of `hatch/`, no machinery, no persisted contract, undone by one revert. CI gates every PR (tests and commit checks) and `main` requires no approving review, so this lane is open |
| Direct | Releases nothing and touches no released path: `__reports__/` (`report`), `__roadmap__/` (`roadmap`), design canons (`canon`), `docs/**` (`docs`; Read the Docs builds the site, semantic-release does not release it), typo and link fixes outside released paths. `git pull --ff-only`, integrate with a `--no-ff` merge if branched, push to `main`; if `main` refuses the push, open a PR instead |

When two lanes both seem to fit, take the heavier one. CI still checks the commit range and releases on a Direct push, so a wrong lane is caught, but a version published to PyPI cannot be published again.

## Versioning

Releases are cut by CI after a merge to `main`; never run release commands locally and never push tags by hand.

- **Tool**: semantic-release (`.releaserc.json`) with `@artessan-devs/sr-uv-plugin`, which writes the version into `pyproject.toml`.
- **Tag format**: `v<version>`, for example `v0.8.4`.
- **Changelog**: `CHANGELOG.md` and the GitHub Release notes, both generated from the commits.
- **Published to**: PyPI as [`hatch-xclam`](https://pypi.org/project/hatch-xclam/), on every release.
- **Channels**: `main` only. There is no `dev` or prerelease channel.

Hatch is below 1.0: `feat` and `fix` both release a patch, and breaking changes release a minor version. The full flow is in the [release policy](./release_policy.md).

## Branches and integration

1. **Fork and branch.** Fork `CrackingShells/Hatch`, and branch from an up-to-date `main` as `<type>/<topic>` (`feat/augment-host-support`, `fix/host-config-corruption`).
2. **Set up and test.** `uv sync --frozen` and `npm install`, then run the suite with `uv run pytest` ([developer onboarding](../development_processes/developer_onboarding.md#step-2-set-up-your-development-environment)). Oracle tests need Lean's `lake` and the toolchain pinned in `tests/oracle/lean-toolchain`; they skip themselves without either, and never download it. CI runs the same command on every PR, without `lake`.
3. **Open a PR into `CrackingShells/Hatch:main`.** CI runs the tests, the commit-range check and the merge-message check (PR title and body). Topic-branch pushes alone run nothing, so open the PR early. A PR with merge conflicts gets no checks: rebase it.
4. **Rebase before merge.** Rebase onto the current `main` and push with `--force-with-lease`. The head that merges must be the head CI went green on.
5. **Merge commits only.** Squash and rebase merges are disabled: the release tool and the changelog read one commit at a time.
6. **Pull `main` after the merge.** The release job may have added a `chore(release): <version> [skip ci]` commit.

### PR title

The PR title becomes the merge-commit subject, so it follows the commit rules with the type `merge`:

```
merge(<scope>): <what lands and why>
```

- The scope names the unit landing (`merge(mcp-hosts): keep untargeted entries as they were read`).
- At most **64 characters**: GitHub appends ` (#<number>)` to the subject, and the result must fit the 72-character header limit. CI checks the title with that suffix appended.
- Never a release type: `fix:` or `feat:` in a title would add a changelog entry or a bump on top of the commits the PR wraps.
- No version numbers: the release job assigns the version.

### PR body

The PR body becomes the merge-commit body, so it stays in `git log`. Write what lands, why, and how it was tested. Include:

- **What** changed and **why**
- **How** (for non-trivial changes)
- **Testing**: what you ran
- **Breaking changes**, if any. Declare them on the commits that make them (`!` or a `BREAKING CHANGE:` footer). A footer in the PR body lands on the merge commit, and the `merge` type releases nothing, so it would not bump the version.

Never put a skip marker (`[skip ci]` and the like) in a PR body: it would land in the merge commit and skip the release.

### Checklist

- [ ] Commits and PR title follow the conventions above
- [ ] The test suite passes ([how to run it](#branches-and-integration))
- [ ] Tests added for new behaviour
- [ ] Documentation updated where needed
- [ ] Breaking changes declared on the commits that make them

## Code style

### Python

- Follow PEP 8; `black` and `ruff` run through pre-commit
- Use type hints where appropriate
- Write docstrings for public functions and classes
- Keep functions focused and small

### Package manager considerations

- Maintain compatibility with existing package formats
- Ensure proper error handling for package operations
- Document any package manager-specific functionality

### Documentation

- Update relevant documentation for changes
- Use clear, concise language
- Include code examples where helpful

## Testing

Run the suite as in step 2 of [Branches and integration](#branches-and-integration). See [Testing Standards](../development_processes/testing_standards.md) for how tests are organised and written.

## Getting help

- **Issues**: Report bugs or request features via GitHub Issues
- **Discussions**: Ask questions in GitHub Discussions
- **Documentation**: Check existing documentation for guidance

## Code of conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow GitHub's community guidelines
