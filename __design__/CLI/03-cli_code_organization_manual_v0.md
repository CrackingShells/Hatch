# CLI Code Organization Pattern - Implementation Manual

**Purpose**: Practical guide for organizing Python CLI applications with clean separation of concerns
**Pattern**: Handler-based architecture with centralized routing and shared utilities
**Target**: Python CLI projects using argparse with multiple subcommands

---

## 1. Architecture Overview

### Core Principles

This pattern separates concerns into three distinct layers:

1. **Clean entry point**: `__main__.py` handles only argument parsing and routing
   - Defines CLI structure with argparse subcommands
   - Routes commands to appropriate handlers
   - No business logic or implementation details

2. **Handler modules**: Separate files for each command domain
   - One module per logical grouping (resources, config, system utilities)
   - Each handler follows consistent signature: `handle_<domain>_<action>(args) -> int`
   - Handlers contain business logic and orchestration

3. **Shared utilities**: Common functionality in dedicated utils module
   - Credential/configuration loading
   - Result reporting and formatting
   - Confirmation prompts and user interaction
   - Service connection helpers
   - Exit code constants

4. **Consistent naming**: Predictable patterns throughout
   - Modules: `cli_<domain>.py`
   - Handlers: `handle_<domain>_<action>()`
   - Exit codes: `EXIT_SUCCESS`, `EXIT_ERROR`, `EXIT_CANCELLED`

5. **Standardized exit codes**: Clear return values
   - `0` = Success
   - `1` = Error (operational failure)
   - `2` = Cancelled (user aborted)

### File Structure Pattern

```
project/
├── __main__.py              # Entry point, argparse setup, routing
├── cli_utils.py             # Shared utilities (credentials, reporting, etc.)
├── cli_<domain>.py          # Handler modules (one per command domain)
│   ├── cli_resource.py     # Resource CRUD operations
│   ├── cli_config.py       # Configuration management
│   ├── cli_system.py       # Health/version/status commands
│   └── ...                 # Additional domain modules as needed
└── entry.py                 # Optional: Server/daemon entry point
```

### Common Command Patterns

Most CLIs benefit from these standard command categories:

**Resource Management** (CRUD operations):
- `add` / `create` - Create new resources
- `remove` / `delete` / `rm` - Delete resources
- `list` / `ls` - List resources
- `update` / `modify` - Update existing resources
- `get` / `show` - Display resource details

**Configuration Management**:
- `config get` - Retrieve configuration values
- `config set` - Update configuration values
- `config list` - Show all configurations

**System Utilities**:
- `health` - Health check (often with JSON output)
- `version` - Display version information
- `status` - Show system status

---

## 2. Entry Point Pattern (`__main__.py`)

### 2.1 Structure

```python
"""
Package CLI - Command Line Interface

This module provides the command-line interface for the package.
Can be run as: python -m package_name [command]

Functions:
- main() - Main entry point for command line execution
"""

from __future__ import annotations

import sys
import argparse

# Import handler modules
from . import cli_db
from . import cli_user
from . import cli_health


def main() -> int:
    """Main entry point with argument parsing and routing."""
    parser = argparse.ArgumentParser(
        prog="package_name",
        description="Package description",
    )

    # Create subparsers for commands
    subparsers = parser.add_subparsers(dest="command", help="Command to run")

    # Define subcommands (see Section 2.2)
    _setup_db_commands(subparsers)
    _setup_user_commands(subparsers)
    _setup_health_commands(subparsers)

    # Parse arguments
    args = parser.parse_args()

    # Route to handlers (see Section 2.3)
    return _route_command(args, parser, subparsers)


if __name__ == "__main__":
    sys.exit(main())
```

### 2.2 Subcommand Definition Pattern

**Organize by extraction functions** (keeps main() clean):

```python
def _setup_resource_commands(subparsers):
    """Setup resource management subcommands."""
    resource_parser = subparsers.add_parser("resource", help="Manage resources")
    resource_subparsers = resource_parser.add_subparsers(dest="resource_command")

    # resource add
    add_parser = resource_subparsers.add_parser("add", help="Add resource")
    add_parser.add_argument("name", help="Resource name")
    add_parser.add_argument("--dry-run", action="store_true")
    add_parser.add_argument("--yes", action="store_true")
    # ... additional arguments

    # resource remove
    remove_parser = resource_subparsers.add_parser(
        "remove", aliases=["rm"], help="Remove resource"
    )
    remove_parser.add_argument("name", help="Resource name")
    remove_parser.add_argument("--dry-run", action="store_true")
    remove_parser.add_argument("--yes", action="store_true")

    # resource list
    list_parser = resource_subparsers.add_parser(
        "list", aliases=["ls"], help="List resources"
    )
    list_parser.add_argument("--json", action="store_true")
    # ... additional list options


def _setup_config_commands(subparsers):
    """Setup configuration management subcommands."""
    config_parser = subparsers.add_parser("config", help="Manage configuration")
    config_subparsers = config_parser.add_subparsers(dest="config_command")

    # config get
    get_parser = config_subparsers.add_parser("get", help="Get configuration value")
    get_parser.add_argument("key", help="Configuration key")

    # config set
    set_parser = config_subparsers.add_parser("set", help="Set configuration value")
    set_parser.add_argument("key", help="Configuration key")
    set_parser.add_argument("value", help="Configuration value")
    # ... additional set options
```

**Benefits**:
- Main function stays under 100 lines
- Easy to find and modify specific commands
- Clear grouping of related commands

### 2.3 Routing Pattern

**Hierarchical routing** for nested subcommands:

```python
def _route_command(args, parser, subparsers) -> int:
    """Route parsed arguments to appropriate handler."""

    # No command specified - show help
    if not args.command:
        parser.print_help()
        return 1

    # Resource commands
    if args.command == "resource":
        if args.resource_command == "add":
            return cli_resource.handle_resource_add(args)
        elif args.resource_command in ("remove", "rm"):
            return cli_resource.handle_resource_remove(args)
        elif args.resource_command in ("list", "ls"):
            return cli_resource.handle_resource_list(args)
        # ... additional resource commands
        else:
            subparsers.choices["resource"].print_help()
            return 1

    # Configuration commands
    elif args.command == "config":
        if args.config_command == "get":
            return cli_config.handle_config_get(args)
        elif args.config_command == "set":
            return cli_config.handle_config_set(args)
        # ... additional config commands
        else:
            subparsers.choices["config"].print_help()
            return 1

    # System utility commands
    elif args.command == "health":
        return cli_system.handle_health(args)
    elif args.command == "version":
        return cli_system.handle_version(args)
    elif args.command == "status":
        return cli_system.handle_status(args)

    # Unknown command
    else:
        parser.print_help()
        return 1
```

**Key patterns**:
- Check for missing subcommands, show help
- Support command aliases (`remove` and `rm`)
- Return handler exit codes directly
- Show subcommand help for invalid subcommands

---

## 3. Handler Module Pattern

### 3.1 Module Structure

```python
"""CLI commands for <domain> management.

This module provides CLI commands for managing <domain> resources.

Functions:
- handle_<domain>_add() - Create resource
- handle_<domain>_remove() - Delete resource
- handle_<domain>_list() - List resources
- handle_<domain>_update() - Update resource
"""

from __future__ import annotations

import sys
import json
from argparse import Namespace

# Import from cli_utils
from .cli_utils import (
    load_credentials,
    confirm_action,
    ResultReporter,
    ConsequenceType,
    EXIT_SUCCESS,
    EXIT_ERROR,
    EXIT_CANCELLED,
)

# Import domain-specific dependencies
from .domain_module import DomainClient


def handle_<domain>_add(args: Namespace) -> int:
    """Create a new resource.

    Args:
        args: Parsed command-line arguments with:
            - name: Resource name
            - dry_run: Whether to simulate only
            - yes: Skip confirmation prompt
            - <other domain-specific args>

    Returns:
        Exit code (0=success, 1=error, 2=cancelled)
    """
    # Implementation (see Section 3.2)
    pass
```

### 3.2 Handler Implementation Pattern

**Standard flow** (from Section 3 of implementation_manual_v0.md):

```python
def handle_<domain>_add(args: Namespace) -> int:
    """Create a new resource."""

    # 1. Initialize reporter
    reporter = ResultReporter("domain add", dry_run=args.dry_run)

    # 2. Declare consequences
    reporter.add(ConsequenceType.ADD, f"Resource '{args.name}'")

    # 3. Handle dry-run early exit
    if args.dry_run:
        reporter.report_result()
        return EXIT_SUCCESS

    # 4. Load credentials/connect
    credentials = load_credentials(args)
    if not credentials.get("required_credential"):
        print("Error: Missing credential", file=sys.stderr)
        return EXIT_ERROR

    client = connect_to_service(credentials)
    if not client:
        return EXIT_ERROR

    # 5. Runtime checks (adjust consequences if needed)
    if resource_exists(args.name):
        print(f"Error: Resource '{args.name}' already exists", file=sys.stderr)
        return EXIT_ERROR

    # 6. Confirmation prompt
    if not confirm_action(reporter.report_prompt() + "\n\nProceed?", args):
        print("Operation cancelled", file=sys.stderr)
        return EXIT_CANCELLED

    # 7. Execute operations
    try:
        client.create_resource(args.name)
        reporter.report_result()
        return EXIT_SUCCESS
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return EXIT_ERROR
```

### 3.3 Handler Organization

**Group related handlers** in same module:

```python
# cli_resource.py - Resource operations
def handle_resource_add(args: Namespace) -> int: ...
def handle_resource_remove(args: Namespace) -> int: ...
def handle_resource_list(args: Namespace) -> int: ...
def handle_resource_update(args: Namespace) -> int: ...

# cli_config.py - Configuration operations
def handle_config_get(args: Namespace) -> int: ...
def handle_config_set(args: Namespace) -> int: ...
def handle_config_list(args: Namespace) -> int: ...

# cli_system.py - System/utility commands
def handle_health(args: Namespace) -> int: ...
def handle_version(args: Namespace) -> int: ...
def handle_status(args: Namespace) -> int: ...
```

**Naming convention**: `handle_<domain>_<action>()`

---

## 4. Shared Utilities Module (`cli_utils.py`)

### 4.1 Module Structure

```python
"""CLI utilities for commands.

This module provides shared utilities for CLI commands including:
- Credential loading from environment files
- Result reporting with color-coded output
- Confirmation prompts with dry-run support
- Service connection utilities
- Exit code constants

Functions:
- load_credentials() - Load credentials from env file or environment
- confirm_action() - Interactive confirmation with --yes bypass
- connect_to_service() - Connect to service with error handling

Classes:
- ResultReporter - Color-coded result reporting
- ConsequenceType - Action type definitions

Constants:
- EXIT_SUCCESS, EXIT_ERROR, EXIT_CANCELLED
"""

from __future__ import annotations

import os
import sys
from typing import Dict, Any
from argparse import Namespace
from enum import Enum

# Exit codes
EXIT_SUCCESS = 0
EXIT_ERROR = 1
EXIT_CANCELLED = 2
```

### 4.2 Essential Utilities

**Credential loading**:
```python
def load_credentials(args: Namespace) -> Dict[str, Any]:
    """Load credentials from environment file or environment variables.

    Args:
        args: Parsed arguments with optional env_file attribute

    Returns:
        Dictionary with credentials and connection info
    """
    # Load from dotenv file if specified
    if hasattr(args, 'env_file') and args.env_file:
        try:
            from dotenv import load_dotenv
            load_dotenv(args.env_file, override=True)
        except ImportError:
            print("Warning: python-dotenv not installed", file=sys.stderr)

    # Return credentials dictionary
    return {
        "api_key": os.getenv("API_KEY"),
        "url": getattr(args, 'url', None) or os.getenv("SERVICE_URL"),
        # ... more credentials
    }
```

**Confirmation prompts**:
```python
def confirm_action(message: str, args: Namespace) -> bool:
    """Prompt for confirmation unless --yes flag is set.

    Args:
        message: Confirmation message to display
        args: Parsed arguments with optional 'yes' attribute

    Returns:
        True if confirmed or --yes flag set, False otherwise
    """
    if hasattr(args, 'yes') and args.yes:
        return True

    try:
        response = input(f"{message} [y/N]: ").strip().lower()
        return response in ('y', 'yes')
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled", file=sys.stderr)
        return False
```

**Service connection** (with error handling):
```python
def connect_to_service(credentials: dict):
    """Connect to service with standardized error handling.

    Args:
        credentials: Dictionary with connection info

    Returns:
        Service client instance, or None on error
    """
    try:
        client = ServiceClient(
            url=credentials["url"],
            api_key=credentials["api_key"]
        )
        # Validate connection
        client.ping()
        return client
    except ConnectionError as e:
        print(f"Error: Cannot connect to service: {e}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"Error: Unexpected error: {e}", file=sys.stderr)
        return None
```

---

## 5. Advanced Patterns

### 5.1 Nested Subcommands

**Two-level nesting** (e.g., `resource config add`):

```python
# In __main__.py
resource_parser = subparsers.add_parser("resource", help="Manage resources")
resource_subparsers = resource_parser.add_subparsers(dest="resource_command")

# First level: resource config
config_parser = resource_subparsers.add_parser("config", help="Manage config")
config_subparsers = config_parser.add_subparsers(dest="resource_config_command")

# Second level: resource config add
add_parser = config_subparsers.add_parser("add", help="Add config")
add_parser.add_argument("key", help="Config key")
# ... additional arguments

# Routing
if args.command == "resource":
    if args.resource_command == "config":
        if args.resource_config_command == "add":
            return cli_resource.handle_config_add(args)
        # ... additional nested commands
```

### 5.2 Command Aliases

**Support multiple names** for same command:

```python
# Definition
remove_parser = db_subparsers.add_parser(
    "remove",
    aliases=["rm", "delete"],  # Aliases
    help="Remove database"
)

# Routing (check all variants)
if args.db_command in ("remove", "rm", "delete"):
    return cli_db.handle_db_remove(args)
```

### 5.3 JSON Output Mode

**Structured output** for automation:

```python
def handle_resource_list(args: Namespace) -> int:
    """List resources with optional JSON output."""
    resources = get_resources()

    if getattr(args, 'json', False):
        # Machine-readable output
        print(json.dumps(resources, indent=2))
    else:
        # Human-readable output
        print(f"Resources ({len(resources)}):")
        for resource in resources:
            print(f"  - {resource['name']}")
            # ... additional fields

    return EXIT_SUCCESS
```

---

## 6. Testing Strategy

### 6.1 Handler Tests

```python
def test_handle_resource_add_success(mock_client):
    """Test successful resource creation."""
    args = Namespace(
        name="test_resource",
        dry_run=False,
        yes=True,  # Skip confirmation
    )

    result = cli_resource.handle_resource_add(args)
    assert result == EXIT_SUCCESS
    mock_client.create_resource.assert_called_once_with("test_resource")


def test_handle_resource_add_dry_run(capsys):
    """Test dry-run mode."""
    args = Namespace(name="test_resource", dry_run=True, yes=True)

    result = cli_resource.handle_resource_add(args)
    assert result == EXIT_SUCCESS

    captured = capsys.readouterr()
    assert "[ADDED - DRY-RUN]" in captured.out
    assert "test_resource" in captured.out
```

### 6.2 Integration Tests

```python
def test_cli_integration():
    """Test full CLI flow."""
    from package_name.__main__ import main

    # Mock sys.argv
    sys.argv = ["prog", "resource", "add", "test_resource", "--yes"]

    result = main()
    assert result == EXIT_SUCCESS
```

---

## 7. Best Practices

### 7.1 Module Organization

✅ **DO**:
- One handler module per command domain
- Group related commands in same module
- Keep `__main__.py` under 400 lines
- Extract subcommand setup to functions

❌ **DON'T**:
- Mix handler logic in `__main__.py`
- Create one file per command (too granular)
- Put utilities in handler modules

### 7.2 Naming Conventions

✅ **DO**:
- `handle_<domain>_<action>()` for handlers
- `cli_<domain>.py` for handler modules
- `cli_utils.py` for shared utilities
- `EXIT_SUCCESS`, `EXIT_ERROR`, `EXIT_CANCELLED` constants

### 7.3 Error Handling

✅ **DO**:
- Print errors to stderr
- Return appropriate exit codes
- Provide helpful error messages
- Suppress library warnings in CLI context

❌ **DON'T**:
- Let exceptions bubble to user
- Mix stdout and stderr output
- Return inconsistent exit codes

---

## 8. Complete Example

**Minimal CLI structure** (150 LOC total):

```python
# __main__.py (80 LOC)
import sys
import argparse
from . import cli_resource, cli_utils

def main() -> int:
    parser = argparse.ArgumentParser(prog="myapp")
    subparsers = parser.add_subparsers(dest="command")

    # resource add
    resource_parser = subparsers.add_parser("resource")
    resource_sub = resource_parser.add_subparsers(dest="resource_command")
    add = resource_sub.add_parser("add")
    add.add_argument("name")
    add.add_argument("--dry-run", action="store_true")
    add.add_argument("--yes", action="store_true")
    # ... additional commands

    args = parser.parse_args()

    if args.command == "resource" and args.resource_command == "add":
        return cli_resource.handle_resource_add(args)
    # ... additional routing

    parser.print_help()
    return 1

if __name__ == "__main__":
    sys.exit(main())


# cli_resource.py (40 LOC)
from argparse import Namespace
from .cli_utils import *

def handle_resource_add(args: Namespace) -> int:
    reporter = ResultReporter("resource add", args.dry_run)
    reporter.add(ConsequenceType.ADD, f"Resource '{args.name}'")

    if args.dry_run:
        reporter.report_result()
        return EXIT_SUCCESS

    if not confirm_action(reporter.report_prompt() + "\n\nProceed?", args):
        return EXIT_CANCELLED

    # Execute operation
    print(f"Creating resource {args.name}...")
    reporter.report_result()
    return EXIT_SUCCESS


# cli_utils.py (30 LOC - simplified)
EXIT_SUCCESS = 0
EXIT_ERROR = 1
EXIT_CANCELLED = 2

def confirm_action(message: str, args) -> bool:
    if hasattr(args, 'yes') and args.yes:
        return True
    response = input(f"{message} [y/N]: ").strip().lower()
    return response in ('y', 'yes')

# ... ResultReporter, ConsequenceType from implementation_manual_v0.md
```

---

## 9. Migration Guide

### From Monolithic CLI

**Before** (single file, 500+ LOC):
```python
# cli.py
def main():
    parser = argparse.ArgumentParser()
    # 100 lines of argument setup
    args = parser.parse_args()

    # 400 lines of handler logic mixed with routing
    if args.command == "resource":
        if args.resource_command == "add":
            # 50 lines of inline logic
            ...
        elif args.resource_command == "remove":
            # 50 lines of inline logic
            ...
    # ... more inline handlers
```

**After** (organized, 3+ files):
```python
# __main__.py (100 LOC)
def main():
    # Argument setup
    # Routing only

# cli_resource.py (200 LOC)
def handle_resource_add(args): ...
def handle_resource_remove(args): ...
# ... additional handlers

# cli_config.py (150 LOC)
def handle_config_get(args): ...
def handle_config_set(args): ...
# ... additional handlers

# cli_utils.py (200 LOC)
# Shared utilities
```

**Migration steps**:
1. Create `cli_utils.py`, move shared functions
2. Create handler modules (one per domain), move command logic
3. Refactor `__main__.py` to routing only
4. Add exit code constants
5. Standardize handler signatures
6. Add tests for each handler module

---

## 10. Quick Reference

**File structure**:
```
__main__.py       # Entry point, argparse, routing
cli_<domain>.py   # Handler modules
cli_utils.py      # Shared utilities
```

**Handler signature**:
```python
def handle_<domain>_<action>(args: Namespace) -> int:
    """Command description."""
    # Return EXIT_SUCCESS, EXIT_ERROR, or EXIT_CANCELLED
```

**Standard imports**:
```python
from .cli_utils import (
    EXIT_SUCCESS, EXIT_ERROR, EXIT_CANCELLED,
    load_credentials, confirm_action,
    ResultReporter, ConsequenceType,
)
```

---

**Implementation Time**: 2-4 hours for refactoring existing CLI
**Maintenance**: Easier to add new commands, test handlers independently
**Scalability**: Supports 50+ commands without becoming unwieldy
