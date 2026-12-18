**🚀 New MCP CLI Feature: Easier Filtering!**

We've just added a new `filter_name` positional argument to MCP discovery and listing commands, making it even simpler to filter results:

**Before:**
```bash
# Filter by host (flag-based)
hatch mcp list servers --host claude-desktop

# Filter by server (flag-based)
hatch mcp list hosts --server weather-server
```

**After:**
```bash
# Filter by name (positional - simpler!)
hatch mcp list servers weather-server
hatch mcp list hosts claude-desktop

# Still works with regex patterns
hatch mcp list servers "^weather.*"

# Can combine both approaches
hatch mcp list servers weather --host ".*desktop"
```

**What changed?**
- All `hatch mcp` discovery and listing commands now support optional positional filtering
- Works alongside existing flag-based filters (`--host`, `--server`)
- More intuitive syntax for common filtering tasks

**Updated commands:**
- `hatch mcp discover hosts`
- `hatch mcp discover servers`
- `hatch mcp list hosts`
- `hatch mcp list servers`
- `hatch mcp show hosts`
- `hatch mcp show servers`

Check out the updated [CLI reference](docs/articles/users/CLIReference.md) for more examples and details! 🎉
