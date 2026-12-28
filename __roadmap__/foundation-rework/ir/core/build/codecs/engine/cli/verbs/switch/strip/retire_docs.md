# Retire the package docs

**Goal**: No page of the docs site describes environments, packages, installers or the package registry, the obsolete limits audit is closed, and the issue and pull request templates ask for what Hatch 0.9 has.
**Pre-conditions**:
- [ ] `switch` done
**Success Gates**:
- ⬜ The pages and sections step 1 lists are gone, `mkdocs.yml` names none of them, and the site builds
- ⬜ `__roadmap__/audits/limits_known_issues` is closed through `dirtree-rdm`
- ⬜ `.github/ISSUE_TEMPLATE/` holds `bug_report.yml`, `feature_request.yml`, `documentation.yml`, `host_issue.yml` and `config.yml` only, and no form asks about environments, packages or the registry
- ⬜ `.github/PULL_REQUEST_TEMPLATE.md` exists, the example title its comment gives passes commitlint with ` (#99)` appended, and it holds no skip marker and no breaking-change line
**References**: [R01 §Strip boundary](../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — docs row; [R06 §Decision ledger, R01](../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — Strip: docs; `docs/articles/`, `mkdocs.yml`; Q-012 (PI 2026-12-27, `__threads__/foundation-rework/QUESTIONS.md`) — the templates; [R02 §Appendix](../../../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — the commands the forms name; `.github/workflows/pr-title.yml` and `docs/articles/devs/contribution_guides/how_to_contribute.md` ("PR title", "PR body") — the merge rules

## Step 1: Inventory the pages
**Goal**: Each page is known to be deleted whole, edited here, or rewritten in `finalize/user_docs`.
**Implementation Logic**:
The docs counterpart of PR5. Question: which pages, sections, tutorials and nav entries describe only removed features, and which mix them with kept ones? Candidates: `docs/articles/api/` pages of the deleted modules (`environment_manager`, `python_environment_manager`, `installers/`, `package_loader`, `registry_explorer`, `template_generator`) and `docs/articles/api/cli/` (the old CLI modules `switch` deleted), whose `:::` directives fail once the code is gone; the tutorials `02-environments` and `03-author-package`; the implementation guides `adding_installers`, `installation_orchestration`, `package_loader_extensions`, `registry_integration`; the registry sections of `SecurityAndTrust.md` and `LimitsAndKnownIssues.md`. Decision: delete whole pages here, cut sections here, and leave pages that keep a purpose to `finalize`.
**Deliverables**: `__reports__/foundation_rework/05-retire_docs_inventory_findings_v0.md`
**Consistency Checks**: every page under `docs/articles/` has a disposition in the report (expected: PASS)
**Commit**: `report(foundation-rework): inventory the docs of removed features`

## Step 2: Delete the pages and sections
**Goal**: The site no longer documents removed features.
**Implementation Logic**:
Delete the pages step 1 marks, cut the marked sections, and remove their `mkdocs.yml` nav entries and the links to them from the pages that stay (the strict build fails on a dangling one); pages that keep a purpose keep their paths, so `finalize` edits them in place.
**Deliverables**: the deleted pages; `mkdocs.yml` nav; `SecurityAndTrust.md`, `LimitsAndKnownIssues.md`; the kept pages that linked to a deleted one
**Consistency Checks**: `uv run --group docs mkdocs build --strict` (expected: PASS)
**Commit**: `docs(articles): retire the package, registry and installer pages`

## Step 3: Close the limits audit
**Goal**: The audit roadmap whose findings concern the removed stack is closed, not left open.
**Implementation Logic**:
With `dirtree-rdm`, set the open nodes of `__roadmap__/audits/limits_known_issues` to `blocked`, with an amendment entry saying the foundation rework removed the code they audit. Nothing is deleted (`blocked` is terminal).
**Deliverables**: `__roadmap__/audits/limits_known_issues/` READMEs and leaves
**Consistency Checks**: `dirtree-rdm validate __roadmap__/audits/limits_known_issues` (expected: PASS)
**Commit**: `roadmap(audits): close the limits audit of the removed stack`

## Step 4: Rework the issue forms
**Goal**: A reporter is asked about hosts, scopes and servers, not about features 0.9 removed.
**Implementation Logic**:
In `.github/ISSUE_TEMPLATE/`, with the commands `switch` now serves (check each against `uv run hatch --help`).

`host_issue.yml` (new) replaces `environment_issue.yml` and `package_issue.yml`, which are deleted. It is for a host's configuration read or written wrongly; title `[Host]: `, labels `bug` and `needs-triage` (both exist; GitHub drops a label the repository lacks). Fields:
- checklist: no duplicate found; every secret in the pasted text replaced (tokens, keys, passwords, `Authorization` headers);
- host and host version: two `input` fields, the host named as `hatch hosts` prints it. Not a dropdown: adding a host stays one codec module, one fixture file and its registry entry;
- scope: dropdown user, project, local, not sure;
- transport: dropdown stdio, http, sse, ws, not sure;
- command: the exact `hatch` command;
- configuration: the server's entry as it stands in the host's file (`hatch hosts` prints the path), before and after the command if it wrote, redacted; the description repeats the warning, because issues are public;
- what happened, with the full output, and what was expected;
- system: OS, `hatch --version`, Python version.

The three forms that stay lose their environment, package and registry parts:
- `bug_report.yml`: "Hatch package manager" becomes "Hatch"; `bug_category` keeps CLI, performance (without "large environments") and other, drops package, environment, registry, template, installer and validation, and gains profiles and backups; its text sends host problems to the host form. `environment` keeps OS, Hatch version (`hatch --version`) and Python version, renamed `system_info`. `package_info` goes. `diagnostics` asks for `hatch --version`, `hatch hosts` and `hatch list`, with the redaction warning. The placeholders of `command_run`, `reproduction`, `logs`, `workarounds` and `additional_context` lose the old commands, caches and environments.
- `feature_request.yml`: the same description fix; `feature_category` drops package, environment, registry, template, installation and package validation, and gains hosts (a new host, or a concept a host supports) and profiles; the placeholders of `problem_statement`, `use_cases`, `cli_design`, `implementation_ideas` and `compatibility` take examples from the verbs over places.
- `documentation.yml`: `doc_section` drops package management, environment management and template generation, and gains hosts and profiles; the placeholders of `context` and `additional_examples` follow.

`config.yml` keeps its entries; "Related Projects" names the registry and validator as other repositories, which stays true. In it and in the forms, the documentation link `https://crackingshells.github.io/Hatch/` (404 on 2026-12-28) becomes the README's `https://hatch.readthedocs.io/en/latest/`. The forms drop `assignees: []`, which the forms schema rejects. The links to `Troubleshooting/ReportIssues.md` stay: `user_docs` rewrites that page at its path.
**Deliverables**: `.github/ISSUE_TEMPLATE/host_issue.yml`; `bug_report.yml`, `feature_request.yml`, `documentation.yml`, `config.yml`; `environment_issue.yml` and `package_issue.yml` deleted
**Consistency Checks**: `uvx check-jsonschema --builtin-schema vendor.github-issue-forms` on the four forms and `--builtin-schema vendor.github-issue-config` on `config.yml`; `git grep --untracked -nEi 'environment|conda|mamba|registry|package|hatch (env|create|validate)' -- .github/ISSUE_TEMPLATE ':(exclude).github/ISSUE_TEMPLATE/config.yml' | grep -vi 'environment variable'` (a server's variables may be named) and `git grep --untracked -n 'crackingshells.github.io' -- .github` print nothing (expected: PASS)
**Commit**: `docs(templates): ask for hosts and scopes in the issue forms`

## Step 5: Add the pull request template
**Goal**: A contributor writes a title and body that pass the PR Title check and read well in `git log`.
**Implementation Logic**:
`.github/PULL_REQUEST_TEMPLATE.md`, short. `pr-title.yml` lints the title with ` (#<number>)` appended, then the body, as the merge commit's message, so everything left in the template lands in `git log`:
- one HTML comment, which says to delete it, holds the rules: title `merge(<scope>): <what lands and why>`, at most 64 characters (72 with the suffix), lower-case start, no final period, never a release type and no version number; one example title in backticks, with a real scope (`merge(mcp-hosts): keep untargeted entries as they were read`); breaking changes are declared on the commits that make them, not here; each commit follows the same convention; the link to `how_to_contribute.md` on `main` for the rest;
- then three prompts in bold: what and why; how, if not obvious; testing (what was run). No checklist: its boxes would land in the merge commit.

The template describes skip markers in words and never spells one, and no line of it starts with "breaking change": left in a body, the first would skip the release and the second reads as a footer.
**Deliverables**: `.github/PULL_REQUEST_TEMPLATE.md`
**Consistency Checks**: after `npm ci`, `printf '%s (#99)\n' "$(grep -m1 -oE 'merge\([a-z0-9-]+\): [^`]+' .github/PULL_REQUEST_TEMPLATE.md)" | npx commitlint --verbose` lints the template's own example; `grep -nEi '\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|^[[:space:]*-]*breaking[ -]change[[:space:]:]' .github/PULL_REQUEST_TEMPLATE.md` prints nothing (expected: PASS)
**Commit**: `docs(templates): add a pull request template`
