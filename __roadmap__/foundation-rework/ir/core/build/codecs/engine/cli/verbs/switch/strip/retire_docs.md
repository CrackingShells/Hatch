# Retire the package docs

**Goal**: No page of the docs site describes environments, packages, installers or the package registry, and the obsolete limits audit is closed.
**Pre-conditions**:
- [ ] `switch` done
**Success Gates**:
- ⬜ The pages and sections step 1 lists are gone, `mkdocs.yml` names none of them, and the site builds
- ⬜ `__roadmap__/audits/limits_known_issues` is closed through `dirtree-rdm`
**References**: [R01 §Strip boundary](../../../../../../../../../../../__reports__/future_direction/01-foundation_rework_architecture_v1.md) — docs row; [R06 §Decision ledger, R01](../../../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — Strip: docs; `docs/articles/`, `mkdocs.yml`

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
