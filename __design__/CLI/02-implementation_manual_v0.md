# CLI Result Reporting Pattern - Implementation Manual

**Purpose**: Practical guide for implementing declarative consequence tracking in CLI applications
**Pattern**: Color-coded, tense-aware result reporting with dry-run support
**Target**: Python CLI projects using argparse, click, or typer

---

## 1. Pattern Overview

### Core Concept

Separate **action planning** from **execution** using a consequence collector that renders differently based on context:
- **Confirmation prompts**: Present tense, dim colors (pending actions)
- **Execution results**: Past tense, bright colors (completed actions)
- **Dry-run mode**: Past tense with suffix, shows what would happen

### Visual Design

```
Confirmation Prompt (dim, present tense):
  [ADD] Database 'testdb'
  [GRANT] Permission rw: alice → testdb

Execution Result (bright, past tense):
  [ADDED] Database 'testdb'
  [GRANTED] Permission rw: alice → testdb

Dry-run Result (bright + gray suffix):
  [ADDED - DRY-RUN] Database 'testdb'
  [GRANTED - DRY-RUN] Permission rw: alice → testdb
```

---

## 2. Core Components

### 2.1 Color Enum

```python
from enum import Enum

class Color(Enum):
    """ANSI color codes with intensity variants."""
    # Bright colors for execution results
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    # Dim colors for confirmation prompts
    GREEN_DIM = "\033[2;32m"
    RED_DIM = "\033[2;31m"
    YELLOW_DIM = "\033[2;33m"
    # Utility
    GRAY = "\033[90m"
    RESET = "\033[0m"
```

### 2.2 ConsequenceType Enum

```python
class ConsequenceType(Enum):
    """Action types with dual-tense labels and semantic colors."""
    # Format: (prompt_label, result_label, prompt_color, result_color)
    ADD = ("ADD", "ADDED", Color.GREEN_DIM, Color.GREEN)
    REMOVE = ("REMOVE", "REMOVED", Color.RED_DIM, Color.RED)
    UPDATE = ("UPDATE", "UPDATED", Color.YELLOW_DIM, Color.YELLOW)
    GRANT = ("GRANT", "GRANTED", Color.GREEN_DIM, Color.GREEN)
    REVOKE = ("REVOKE", "REVOKED", Color.RED_DIM, Color.RED)
    EXISTS = ("EXISTS", "EXISTS", Color.GRAY, Color.GRAY)

    def __init__(self, prompt_label: str, result_label: str,
                 prompt_color: Color, result_color: Color):
        self.prompt_label = prompt_label
        self.result_label = result_label
        self.prompt_color = prompt_color
        self.result_color = result_color
```

**Semantic color mapping**:
- Green: Constructive actions (ADD, CREATE, GRANT)
- Red: Destructive actions (REMOVE, DELETE, REVOKE)
- Yellow: Modifications (UPDATE, CHANGE)
- Gray: Informational (EXISTS, SKIP)

### 2.3 ResultReporter Class

```python
class ResultReporter:
    """Consequence collector and formatter."""

    def __init__(self, command_name: str, dry_run: bool = False):
        self.command_name = command_name
        self.dry_run = dry_run
        self.consequences = []  # List of (ConsequenceType, message) tuples

    def add(self, consequence_type: ConsequenceType, message: str):
        """Add a consequence to report."""
        self.consequences.append((consequence_type, message))

    def report_prompt(self) -> str:
        """Generate confirmation prompt (present tense, dim colors)."""
        if not self.consequences:
            return ""

        lines = ["The following actions will be performed:"]
        for ct, msg in self.consequences:
            color = ct.prompt_color.value
            reset = Color.RESET.value
            lines.append(f"  {color}[{ct.prompt_label}]{reset} {msg}")

        return "\n".join(lines)

    def report_result(self):
        """Print execution results (past tense, bright colors)."""
        if not self.consequences:
            return

        suffix = " (dry-run)" if self.dry_run else ""
        print(f"{self.command_name}{suffix}:")

        for ct, msg in self.consequences:
            if self.dry_run:
                color = ct.result_color.value
                reset = Color.RESET.value
                print(f"{color}[{ct.result_label} - DRY-RUN]{reset} {msg}")
            else:
                color = ct.result_color.value
                reset = Color.RESET.value
                print(f"{color}[{ct.result_label}]{reset} {msg}")

        if self.dry_run:
            print(f"\n{Color.GRAY.value}No changes made. Remove --dry-run to execute.{Color.RESET.value}")
```

---

## 3. Standard Command Flow

### 3.1 Command Handler Pattern

```python
def handle_command(args) -> int:
    """Standard pattern for CLI commands with result reporting."""

    # 1. Initialize reporter
    reporter = ResultReporter("command name", dry_run=args.dry_run)

    # 2. Declare consequences (planning phase)
    reporter.add(ConsequenceType.ADD, f"Resource '{args.name}'")
    if args.with_option:
        reporter.add(ConsequenceType.UPDATE, f"Option '{args.option}'")

    # 3. Handle dry-run early exit
    if args.dry_run:
        reporter.report_result()
        return 0

    # 4. Load credentials/connect to services
    # (only needed for actual execution)

    # 5. Generate confirmation prompt
    if not confirm_action(reporter.report_prompt() + "\n\nProceed?", args):
        print("Operation cancelled", file=sys.stderr)
        return 2

    # 6. Execute operations
    try:
        # Perform actual operations
        pass
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    # 7. Report results
    reporter.report_result()
    return 0
```

### 3.2 Confirmation Helper

```python
def confirm_action(message: str, args) -> bool:
    """Prompt for confirmation unless --yes flag is set."""
    if hasattr(args, 'yes') and args.yes:
        return True

    try:
        response = input(f"{message} [y/N]: ").strip().lower()
        return response in ('y', 'yes')
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled", file=sys.stderr)
        return False
```

---

## 4. CLI Integration

### 4.1 With argparse

```python
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('name', help='Resource name')
parser.add_argument('--dry-run', action='store_true',
                   help='Simulate without executing')
parser.add_argument('--yes', action='store_true',
                   help='Skip confirmation prompts')

args = parser.parse_args()
exit_code = handle_command(args)
sys.exit(exit_code)
```

### 4.2 With click

```python
import click

@click.command()
@click.argument('name')
@click.option('--dry-run', is_flag=True, help='Simulate without executing')
@click.option('--yes', is_flag=True, help='Skip confirmation prompts')
def command(name, dry_run, yes):
    """Command description."""
    args = argparse.Namespace(name=name, dry_run=dry_run, yes=yes)
    sys.exit(handle_command(args))
```

### 4.3 With typer

```python
import typer

app = typer.Typer()

@app.command()
def command(
    name: str,
    dry_run: bool = typer.Option(False, help='Simulate without executing'),
    yes: bool = typer.Option(False, help='Skip confirmation prompts')
):
    """Command description."""
    args = argparse.Namespace(name=name, dry_run=dry_run, yes=yes)
    raise typer.Exit(handle_command(args))
```

---

## 5. Advanced Patterns

### 5.1 Runtime Consequence Adjustment

When runtime checks change planned actions:

```python
# Initial optimistic plan (for dry-run)
reporter = ResultReporter("db add", dry_run=args.dry_run)
reporter.add(ConsequenceType.ADD, f"User '{username}'")

if not args.dry_run:
    # Runtime check
    if user_exists(username):
        # Rebuild reporter with accurate consequences
        reporter = ResultReporter("db add", dry_run=False)
        reporter.add(ConsequenceType.EXISTS, f"User '{username}' (already exists)")
```

### 5.2 Cascading Consequences

Show side effects of operations:

```python
reporter.add(ConsequenceType.REMOVE, f"Database '{db_name}'")

# Query affected users
affected_users = get_users_with_access(db_name)
for username, permission in affected_users:
    reporter.add(ConsequenceType.REVOKE,
                f"Permission: {username} → {db_name} (was: {permission})")
```

### 5.3 Multi-line Structured Output

For complex configurations:

```python
reporter.add(ConsequenceType.ADD, f"Database configuration '{key}'")
reporter.add(ConsequenceType.ADD, f"  URL: {url}")
reporter.add(ConsequenceType.ADD, f"  Database: {database}")
reporter.add(ConsequenceType.ADD, f"  Username: {username}")
```

---

## 6. Customization Guide

### 6.1 Adding New Consequence Types

```python
class ConsequenceType(Enum):
    # Existing types...

    # Add domain-specific types
    DEPLOY = ("DEPLOY", "DEPLOYED", Color.GREEN_DIM, Color.GREEN)
    ROLLBACK = ("ROLLBACK", "ROLLED BACK", Color.YELLOW_DIM, Color.YELLOW)
    ARCHIVE = ("ARCHIVE", "ARCHIVED", Color.GRAY, Color.GRAY)
```

### 6.2 Custom Color Schemes

```python
# Monochrome theme (for color-blind users)
class Color(Enum):
    GREEN = "\033[1m"      # Bold
    RED = "\033[1m"        # Bold
    YELLOW = "\033[0m"     # Normal
    GREEN_DIM = "\033[0m"  # Normal
    RED_DIM = "\033[0m"    # Normal
    YELLOW_DIM = "\033[2m" # Dim
    GRAY = "\033[2m"       # Dim
    RESET = "\033[0m"
```

### 6.3 Cross-Platform Support (Colorama)

```python
from colorama import Fore, Style, init

init(autoreset=True)  # Auto-reset colors

class Color(Enum):
    GREEN = Fore.GREEN + Style.BRIGHT
    RED = Fore.RED + Style.BRIGHT
    YELLOW = Fore.YELLOW + Style.BRIGHT
    GREEN_DIM = Fore.GREEN + Style.DIM
    RED_DIM = Fore.RED + Style.DIM
    YELLOW_DIM = Fore.YELLOW + Style.DIM
    GRAY = Fore.BLACK + Style.BRIGHT
    RESET = Style.RESET_ALL
```

---

## 7. Testing

### 7.1 Output Format Tests

```python
def test_result_format(capsys):
    """Verify execution result format."""
    reporter = ResultReporter("test command", dry_run=False)
    reporter.add(ConsequenceType.ADD, "Test item")
    reporter.report_result()

    captured = capsys.readouterr()
    assert "[ADDED]" in captured.out
    assert "Test item" in captured.out

def test_dry_run_format(capsys):
    """Verify dry-run result format."""
    reporter = ResultReporter("test command", dry_run=True)
    reporter.add(ConsequenceType.ADD, "Test item")
    reporter.report_result()

    captured = capsys.readouterr()
    assert "[ADDED - DRY-RUN]" in captured.out
    assert "No changes made" in captured.out
```

### 7.2 Prompt Generation Tests

```python
def test_prompt_generation():
    """Verify confirmation prompt format."""
    reporter = ResultReporter("test command", dry_run=False)
    reporter.add(ConsequenceType.ADD, "Item 1")
    reporter.add(ConsequenceType.REMOVE, "Item 2")

    prompt = reporter.report_prompt()
    assert "[ADD]" in prompt  # Present tense
    assert "[REMOVE]" in prompt
    assert "will be performed" in prompt
```

---

## 8. Best Practices

### 8.1 Consequence Ordering

Order consequences by impact:
1. Destructive actions (REMOVE, REVOKE)
2. Constructive actions (ADD, CREATE)
3. Modifications (UPDATE)
4. Informational (EXISTS)

### 8.2 Message Clarity

- Use specific identifiers: `"Database 'testdb'"` not `"Database"`
- Include context: `"Permission rw: alice → testdb"` not `"Permission granted"`
- Show previous state: `"(was: rw)"` for revocations

### 8.3 Error Handling

```python
try:
    # Execute operations
    reporter.report_result()
    return 0
except SpecificError as e:
    print(f"Error: {e}", file=sys.stderr)
    return 1
except Exception as e:
    print(f"Error: Unexpected error: {e}", file=sys.stderr)
    return 1
```

---

## 9. Complete Example

```python
#!/usr/bin/env python3
"""Example CLI with result reporting pattern."""

import sys
import argparse
from enum import Enum

# [Include Color, ConsequenceType, ResultReporter classes from above]

def handle_user_add(args):
    """Add a user with result reporting."""
    reporter = ResultReporter("user add", dry_run=args.dry_run)
    reporter.add(ConsequenceType.ADD, f"User '{args.username}'")

    if args.dry_run:
        reporter.report_result()
        return 0

    if not confirm_action(reporter.report_prompt() + "\n\nProceed?", args):
        print("Operation cancelled", file=sys.stderr)
        return 2

    try:
        # Simulate user creation
        print(f"Creating user {args.username}...")
        reporter.report_result()
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('username')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--yes', action='store_true')

    args = parser.parse_args()
    sys.exit(handle_user_add(args))
```

---

## 10. Quick Reference

**Initialization**:
```python
reporter = ResultReporter("command name", dry_run=args.dry_run)
```

**Add consequences**:
```python
reporter.add(ConsequenceType.ADD, "message")
```

**Dry-run exit**:
```python
if args.dry_run:
    reporter.report_result()
    return 0
```

**Confirmation**:
```python
if not confirm_action(reporter.report_prompt() + "\n\nProceed?", args):
    return 2
```

**Report results**:
```python
reporter.report_result()
return 0
```

---

**Implementation Time**: 1-2 hours for basic setup
**Lines of Code**: ~150 LOC (Color + ConsequenceType + ResultReporter)
**Dependencies**: Python stdlib only (optional: colorama for Windows)
