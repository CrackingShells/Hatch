# Developer Onboarding

This article is about:

- Quick start guide for new developers joining the Hatch project
- Essential knowledge and resources for getting productive quickly
- Step-by-step onboarding process from setup to first contribution

## Welcome to Hatch Development

This guide will help you get up to speed quickly as a new developer on the Hatch package manager project. Follow this step-by-step process to understand the system and make your first contribution.

## Step 1: Understand What Hatch Is

### Project Overview

Hatch is a package management system designed for MCP server packages, environments, and registry interactions.

### Key Concepts

- **Environments** - Isolated spaces for package installations
- **Installers** - Modular components that handle different dependency types
- **Registry** - Remote package discovery and retrieval system
- **Orchestrator** - Coordinates multi-type dependency installation

## Step 2: Set Up Your Development Environment

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs Python 3.12 itself if your machine lacks it
- Git for version control
- Node.js and npm, for the commit tooling (commitlint, commitizen)
- Code editor
- Terminal/command line access

### Clone and Setup

```bash
# Clone the repository
git clone https://github.com/CrackingShells/Hatch.git
cd Hatch

# Create .venv/ and install Hatch with the dev group, exactly as uv.lock pins it
uv sync --frozen

# Install the commit-message hooks
npm install
uv run pre-commit install --hook-type pre-commit --hook-type commit-msg
```

`uv sync` creates the environment in `.venv/` at the repository root; there is nothing to activate. Run every command through `uv run`, which uses that environment. When you change a dependency in `pyproject.toml`, run `uv lock` and commit `uv.lock` with it.

### Work in Several Worktrees

Each git worktree gets its own `.venv/`; uv shares its download cache between them, so an extra environment costs little disk.

```bash
git worktree add ../hatch-my-topic -b feat/my-topic
cd ../hatch-my-topic
uv sync --frozen
```

Removing the worktree (`git worktree remove ../hatch-my-topic`) removes its `.venv/` with it.

### Verify Installation

```bash
# Run the test suite (oracle tests need Lean's `lake`; skip them without it)
uv run pytest -m "not oracle"

# Test CLI functionality
uv run hatch --help
```

## Step 3: Explore the Codebase

### Start with High-Level Architecture

1. **Read** [System Overview](../architecture/system_overview.md) - Understand the big picture
2. **Examine** [Component Architecture](../architecture/component_architecture.md) - Detailed component breakdown

### Key Files to Understand

```txt
hatch/
├── cli/                            # Modular CLI package
│   ├── __main__.py                # Entry point and routing
│   ├── cli_utils.py               # Shared utilities
│   ├── cli_env.py                 # Environment handlers
│   ├── cli_package.py             # Package handlers
│   ├── cli_mcp.py                 # MCP handlers
│   └── cli_system.py              # System handlers
├── environment_manager.py          # Environment lifecycle management
├── package_loader.py              # Package loading and validation
├── registry_retriever.py          # Package downloads and caching
└── installers/                    # Installation system
    ├── dependency_installation_orchestrator.py
    ├── installer_base.py
    └── [specific installers]
```

### Explore by Running Examples

```bash
# Create a test environment
python -m hatch env create test-env

# List environments
python -m hatch env list

# Install a package (if available)
python -m hatch install example-package

# Clean up
python -m hatch env remove test-env
```

## Step 4: Understand the Development Workflow

### Testing Strategy

Hatch uses a three-tier testing approach:

- **Development tests** (`dev_test_*.py`) - Temporary validation during development
- **Regression tests** (`regression_test_*.py`) - Permanent tests preventing regressions
- **Feature tests** (`feature_test_*.py`) - Permanent tests for new features

### Running Tests

```bash
# Run all tests (oracle tests need Lean's `lake`; skip them without it)
uv run pytest -m "not oracle"

# Run one directory or file
uv run pytest tests/regression/
uv run pytest tests/test_env_manip.py -v

# Run tests whose name matches an expression
uv run pytest -k environment
```

### Code Quality Standards

- Follow organization-wide Python coding standards
- Write comprehensive docstrings
- Implement proper error handling and logging
- Include progress reporting for long-running operations

## Step 5: Make Your First Contribution

### Choose a Good First Issue

Look for issues labeled:

- `good first issue` - Beginner-friendly tasks
- `documentation` - Documentation improvements
- `testing` - Test additions or improvements

### Simple Contribution Ideas

1. **Add a test case** - Find a component with incomplete test coverage
2. **Improve documentation** - Add examples or clarify existing docs
3. **Fix a small bug** - Look for simple bug reports
4. **Add error handling** - Improve error messages or edge case handling

### Follow the Contribution Process

1. **Create a branch** - Use descriptive naming compatible with automated versioning (`feat/`, `fix/`, `docs/`)
2. **Make your changes** - Follow coding standards and include tests
3. **Test thoroughly** - Ensure all tests pass
4. **Submit a pull request** - Follow the [contribution guidelines](../contribution_guides/how_to_contribute.md)

## Step 6: Learn Advanced Topics

### As You Get More Comfortable

1. **Installer Framework** - Learn how to [add new installers](../implementation_guides/adding_installers.md)
2. **Orchestration System** - Understand [installation orchestration](../implementation_guides/installation_orchestration.md)
3. **Registry Integration** - Work with [registry systems](../implementation_guides/registry_integration.md)

### Community

- **GitHub Issues** - Bug reports and feature requests
- **GitHub Discussions** - Questions and general discussion
- **Pull Request Reviews** - Learn from code review feedback

## Next Steps

### After Your First Contribution

1. **Reflect on the process** - What was easy? What was challenging?
2. **Identify areas of interest** - Which parts of the system interest you most?
3. **Take on larger tasks** - Gradually work on more complex features
4. **Help other new contributors** - Share your onboarding experience

### Becoming a Regular Contributor

1. **Specialize in an area** - Become an expert in specific components
2. **Review others' contributions** - Help with code reviews and testing
3. **Improve documentation** - Keep documentation current and helpful
4. **Mentor new developers** - Help onboard future contributors

Welcome to the Hatch development community! We're excited to have you contribute to making package management better for the CrackingShells ecosystem.
