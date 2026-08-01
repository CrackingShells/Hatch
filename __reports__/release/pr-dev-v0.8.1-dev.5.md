# PR: dev ← fork/dev (since v0.8.1-dev.2)

## Documentation refresh & CI pipeline streamlining

### Documentation Improvements

**Added missing host platform documentation**
- OpenCode MCP host: Added to all host list pages, API CLI reference, and architecture documentation
- Augment Code MCP host: Added to all host list pages, API CLI reference, and architecture documentation
- LMStudio identifier correction: Fixed canonical name from `lm-studio` to `lmstudio` in API CLI reference to match `MCPHostType.LMSTUDIO`

Files updated:
- `MCPHostConfiguration.md` (user article)
- `tutorials/04.../01-host-platform-overview.md`
- `api/cli/mcp.md`
- `devs/architecture/mcp_host_configuration.md`

**Documentation content refresh**
- Updated README and landing page to emphasize multi-host configuration capabilities (primary use case)
- Removed outdated package manager positioning that buried the MCP registry feature
- Updated stale line references throughout documentation to match current codebase state
- Removed documentation for resolved known issues (non-interactive TTY handling, external dependency coupling)
- Corrected misframed descriptions regarding registry timezone fallback and simulation mode status

**Known issues appendix sync**
- Removed resolved issues from v0.4.2: TTY detection and hatch-validator dependency
- Updated cache clear paths (from `~/.hatch/cache/*` → `~/.hatch/packages/*`)
- Corrected stale line references due to refactoring

### Bug Fixes

**CI trusted publisher signature verification failure** (`fix(ci)`)

Following CI streamlining in commit `db0fb91`, GITHUB_WORKFLOW_REF in reusable workflows resolved to the calling workflow rather than the called one, causing sigstore attestations to embed `semantic-release.yml` while PyPI's trusted publisher expected `publish.yml`.

- **Root cause**: After CI streamlining, attestations referenced the top-level workflow path but PyPI's trusted publisher was configured for the reusable workflow name
- **Impact**: PyPI rejected publish attempts due to signature mismatch
- **Fix**:
  - Renamed `semantic-release.yml` → `publish.yml` (top-level trigger, matches PyPI publisher)
  - Renamed `publish.yml` → `pypi-publish.yml` (reusable sub-workflow)
  - Inlined PyPI publish jobs to satisfy trusted publishing requirements directly in the calling workflow
  - Updated Discord notification workflow dependency to consume the renamed publish job
  - Migrated `publish.yml` from `push.tags` trigger to `workflow_call` + `workflow_dispatch`, consuming `tag` directly from the `release` job
