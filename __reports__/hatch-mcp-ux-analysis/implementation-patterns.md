# Implementation Patterns: hatch mcp Handlers

**Document:** Implementation Architecture & Design Patterns
**Scope:** All 13 handlers in `hatch/cli/cli_mcp.py`
**Version:** v0 (2026-04-07)

---

## 1. Standard Handler Pattern

All 13 handlers follow identical signature and structure:

```python
def handle_mcp_<command>(args: Namespace) -> int:
    """Docstring with:
    - Brief description
    - Args section documenting args.* attributes
    - Returns: int (EXIT_SUCCESS or EXIT_ERROR)
    """
    try:
        # 1. Extract arguments from args namespace
        param1 = getattr(args, "param1", None)
        param2: str = args.param2

        # 2. Validation (regex patterns, enum values, etc.)
        try:
            compiled_pattern = re.compile(param1)
        except re.error as e:
            format_validation_error(ValidationError(...))
            return EXIT_ERROR

        # 3. Query/Mutation logic
        # For mutations: show dry-run preview first
        reporter = ResultReporter("hatch mcp command", dry_run=dry_run)
        reporter.add(ConsequenceType.ACTION, "description")

        if dry_run:
            reporter.report_result()
            return EXIT_SUCCESS

        # 4. Confirmation (for mutations)
        prompt = reporter.report_prompt()
        if prompt:
            print(prompt)

        if not request_confirmation("Proceed?", auto_approve):
            format_info("Operation cancelled")
            return EXIT_SUCCESS

        # 5. Execute operation
        result = manager.operation(...)

        # 6. Report results
        if result.success:
            reporter.report_result()
            return EXIT_SUCCESS
        else:
            reporter = ResultReporter("hatch mcp command")
            reporter.report_error("Failed", details=[...])
            return EXIT_ERROR

    except Exception as e:
        reporter = ResultReporter("hatch mcp command")
        reporter.report_error("Failed", details=[f"Reason: {str(e)}"])
        return EXIT_ERROR
```

**Handler Types:**
- **Query Handlers** (discover, list, show, backup list): No dry-run/confirm
- **Mutation Handlers** (configure, remove, sync, backup restore/clean): Full dry-run/confirm workflow

---

## 2. Shared Utilities Integration

### 2.1 Output Formatting
- `ResultReporter(command_name, dry_run=False)` — Tracks consequences
- `ConsequenceType` enum — CREATE, UPDATE, REMOVE, RESTORE, SYNC, etc.
- `reporter.add(type, message)` — Add consequence
- `reporter.report_result()` — Output past-tense result
- `reporter.report_prompt()` — Output present-tense prompt

### 2.2 Error Handling
- `ValidationError(message, field=None, suggestion=None)` — Structured error
- `format_validation_error(error)` — Print formatted error
- `format_info(message)` — Print info (cancellation messages)

### 2.3 Table Output (List Commands)
- `TableFormatter(columns)` — Render aligned tables
- `ColumnDef(name, width, align)` — Column definition
- `formatter.add_row([...])` — Add data row
- `formatter.render()` — Return formatted table string

### 2.4 Parsing Utilities
- `parse_env_vars(["KEY=VALUE", ...])` → dict
- `parse_header(["KEY: VALUE", ...])` → dict
- `parse_input(["type,id,desc", ...])` → list of dicts
- `parse_host_list("host1,host2 | all")` → [str]
- `request_confirmation("Prompt?", auto_approve)` → bool

---

## 3. Manager Integration Pattern

Managers are attached to args namespace in `__main__.py:1085-1089`:

```python
args.env_manager = HatchEnvironmentManager()
args.mcp_manager = MCPHostConfigurationManager()
```

Handlers access managers:
- **Query handlers:** Use `args.env_manager` for environment data
- **Mutation handlers:** Create `MCPHostConfigurationManager()` for operations
- **Backup handlers:** Create `MCPHostConfigBackupManager()` for backup ops

---

## 4. Configuration Management Pattern

For `configure` and `sync` operations:

1. **Input Normalization** — Parse CLI args into unified data structure
2. **Conversion Report** — Generate `generate_conversion_report()` showing changes
3. **Dry-Run Preview** — Display report with present-tense labels
4. **Confirmation** — User confirms changes
5. **Execution** — Call manager method with validated config
6. **Result Display** — Show past-tense execution results

---

## 5. Regex Filtering Pattern

Consistent across discover, list, show commands:

```python
filter_name: Optional[str] = getattr(args, "filter_name", None)
filter_re = None
if filter_name:
    try:
        filter_re = re.compile(filter_name)
    except re.error as e:
        format_validation_error(ValidationError(...))
        return EXIT_ERROR

# Apply filter in data processing:
if filter_re and not filter_re.search(name):
    continue
```

---

## 6. JSON Output Pattern

Query handlers support `--json` flag:

```python
json_output: bool = getattr(args, "json", False)

if json_output:
    data = [...]
    print(json.dumps({"key": data}, indent=2))
    return EXIT_SUCCESS

# Otherwise: formatted table/text output
```

---

## Key Implementation Files

| File | Lines | Purpose |
|------|-------|---------|
| `hatch/cli/__main__.py` | 1-50 | Entry point & docstring |
| `hatch/cli/__main__.py` | 413-852 | Parser setup (_setup_mcp_commands) |
| `hatch/cli/__main__.py` | 934-1010 | Command routing (_route_mcp_command) |
| `hatch/cli/cli_mcp.py` | 1-100 | Module docstring, imports, helper functions |
| `hatch/cli/cli_mcp.py` | 147-2500+ | 13 handler function implementations |
| `hatch/cli/cli_utils.py` | Full | Shared utilities (formatter, error, parser) |
