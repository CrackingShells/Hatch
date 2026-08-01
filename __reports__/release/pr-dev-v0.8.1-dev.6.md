# PR: dev ← fork/dev (since v0.8.1)

## CLI Enhancement: Filter Name Positional Argument

### Feature

**Added `filter_name` positional argument to MCP discovery and listing commands**

Enhanced MCP CLI commands to support optional positional filtering by name. This provides a more intuitive syntax for filtering results compared to flag-based filtering.

#### Affected Commands

- `hatch mcp discover hosts [filter_name]` - Filter by host name
- `hatch mcp discover servers [filter_name]` - Filter by server name (deprecated command)
- `hatch mcp list hosts [filter_name]` - Filter by host name
- `hatch mcp list servers [filter_name]` - Filter by server name
- `hatch mcp show hosts [filter_name]` - Filter by host name
- `hatch mcp show servers [filter_name]` - Filter by server name

#### Usage Examples

```bash
# Filter hosts by name (positional)
hatch mcp list hosts claude-desktop

# Filter servers by name (positional)
hatch mcp list servers weather-server

# Filter with regex pattern
hatch mcp list servers "^weather.*"

# Combined: positional filter + flag-based filter
hatch mcp list servers weather --host ".*desktop"
```

### Documentation

**Updated documentation to reflect new positional argument**

- Updated CLI reference documentation with new syntax and examples
- Added usage examples for positional filtering
- Clarified relationship between positional and flag-based filtering
- Updated command examples throughout documentation

Files updated:
- `docs/articles/api/cli/mcp.md` - Updated API reference with new parameters
- `docs/articles/users/CLIReference.md` - Updated command syntax and examples
- `docs/articles/users/GettingStarted.md` - Added filtering examples
- `docs/articles/users/MCPHostConfiguration.md` - Updated usage examples
- `README.md` - Updated quick start examples

### Implementation

**CLI Code Changes**

Added `filter_name` positional argument (optional) to all discovery and listing parsers in `hatch/cli/__main__.py`:

```python
mcp_discover_hosts_parser.add_argument(
    "filter_name",
    nargs="?",
    help="Filter by host name",
)
```

This argument is optional (`nargs="?"`) and accepts regex patterns for flexible matching.

### Backward Compatibility

All existing flag-based filtering (`--host`, `--server`) continues to work as before. The new positional argument provides an alternative syntax for simpler use cases.
