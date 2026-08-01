# Contributing to Hatch

Thank you for your interest in contributing to Hatch! This guide will help you get started with our development workflow and contribution standards.

## Commit Message Format

We use [Conventional Commits](https://www.conventionalcommits.org/) for automated versioning and changelog generation.

### Format

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

### Types

- **feat**: New features (triggers minor version bump)
- **fix**: Bug fixes (triggers patch version bump)
- **docs**: Documentation changes
- **refactor**: Code refactoring without functional changes
- **test**: Adding or updating tests
- **chore**: Maintenance tasks, dependency updates
- **ci**: Changes to CI/CD configuration
- **perf**: Performance improvements
- **style**: Code style changes (formatting, etc.)
- **report**: Reports under `__reports__/` (findings, analyses, notices) — no release, not in changelog
- **roadmap**: Roadmap documents under `__roadmap__/` (campaigns, leaf tasks, status updates) — no release, not in changelog
- **canon**: Design/prose canons under `__canons__/` and `__design__/` — no release, not in changelog

Scopes stay free-form; for `report`/`roadmap`/`canon` commits, use the topic or campaign directory name as the scope (e.g. `report(future_direction): …`, `roadmap(fix-logging-clutter): …`).

### Examples

```bash
# Good commit messages
feat: add support for new package registry
fix: resolve dependency resolution timeout
docs: update package manager documentation
refactor: simplify package installation logic
test: add integration tests for package management
chore: update dependencies to latest versions

# Breaking changes (use sparingly until v1.0.0)
feat!: change package configuration format
fix!: remove deprecated package manager methods

# With scope
feat(registry): add new package source support
fix(installer): resolve package conflict resolution
docs(api): update package manager API documentation
```

### Using Commitizen

For guided commit messages, use commitizen:

```bash
# Install dependencies first
npm install

# Use commitizen for guided commits
npm run commit
# or
npx cz
```

This will prompt you through creating a properly formatted commit message.

## Development Workflow

### 1. Fork and Clone

```bash
git clone https://github.com/YOUR_USERNAME/Hatch.git
cd Hatch
```

### 2. Set Up Development Environment

```bash
# Install Python dependencies
pip install -e .

# Install Node.js dependencies for semantic-release
npm install
```

### 3. Create Feature Branch

```bash
git checkout -b feat/your-feature-name
# or
git checkout -b fix/your-bug-fix
```

### 4. Make Changes

- Write code following existing patterns
- Add tests for new functionality
- Update documentation as needed
- Follow PEP 8 style guidelines
- Ensure package manager functionality works correctly

### 5. Test Your Changes

```bash
# Run basic import test
python -c "import hatch; print('Hatch package imports successfully')"

# Test package manager functionality when available
```

### 6. Commit Changes

```bash
# Use commitizen for guided commits
npm run commit

# Or commit manually with conventional format
git commit -m "feat: add your feature description"
```

### 7. Push and Create Pull Request

```bash
git push origin feat/your-feature-name
```

Then create a pull request on GitHub.

## Pull Request Guidelines

### Title Format

Use conventional commit format for PR titles:
- `feat: add new package management functionality`
- `fix: resolve package installation issue`
- `docs: update installation guide`

### Description

Include in your PR description:
- **What**: Brief description of changes
- **Why**: Reason for the changes
- **How**: Implementation approach (if complex)
- **Testing**: How you tested the changes
- **Package Manager Impact**: Any effects on package management functionality
- **Breaking Changes**: Any breaking changes (if applicable)

### Checklist

- [ ] Code follows existing style and patterns
- [ ] Tests added for new functionality
- [ ] Documentation updated (if needed)
- [ ] Commit messages follow conventional format
- [ ] All tests pass
- [ ] Package manager functionality preserved
- [ ] No breaking changes (unless intentional and documented)

## Code Style

### Python

- Follow PEP 8 style guidelines
- Use type hints where appropriate
- Write docstrings for public functions and classes
- Keep functions focused and small
- Use meaningful variable and function names

### Package Manager Considerations

- Maintain compatibility with existing package formats
- Follow package management best practices
- Ensure proper error handling for package operations
- Document any package manager-specific functionality

### Documentation

- Update relevant documentation for changes
- Use clear, concise language
- Include code examples where helpful
- Keep README.md up to date

## Testing

### Running Tests

```bash
# Basic import test
python -c "import hatch; print('Hatch package imports successfully')"

# Add comprehensive test commands when test suite is available
```

### Writing Tests

- Add tests for new features
- Test edge cases and error conditions
- Test package management operations
- Use descriptive test names
- Follow existing test patterns

## Release Process

Extensive details can be found in the [release policy](./release_policy.md) article.

Releases are fully automated using semantic-release:

1. **Commits are analyzed** for conventional commit format
2. **Version is calculated** based on commit types
3. **Changelog is generated** from commit messages
4. **Version files are updated** (pyproject.toml, CHANGELOG.md)
5. **Changes are committed** back to repository using GitHub App
6. **GitHub release is created** with release notes and tags

### Version Impact

The semantic versioning is currently configured to keep the major number to **0**.

- `feat:` commits → Patch version (0.6.1 → 0.6.2)
- `fix:` commits → Patch version (0.6.1 → 0.6.2)
- `feat!:` or `BREAKING CHANGE:` → Minor version (0.6.1 → 0.7.0)
- Other types → No release

## Getting Help

- **Issues**: Report bugs or request features via GitHub Issues
- **Discussions**: Ask questions in GitHub Discussions
- **Documentation**: Check existing documentation for guidance
- **Code**: Look at existing code for patterns and examples

## Code of Conduct

- Be respectful and inclusive
- Focus on constructive feedback
- Help others learn and grow
- Follow GitHub's community guidelines

Thank you for contributing to Hatch! 🚀
