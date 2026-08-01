# Discord announcement — dev (since v0.8.1-dev.1)

**Hatch update dropping soon 🐣**

Two things in this one:

**Augment Code is now a supported MCP host.** If you use Augment, you can now manage your MCP servers through `hatch` like any other host — configure, sync, backup, the full workflow.

**The CLI got a lot quieter.** Commands no longer print a wall of log lines before showing you anything useful. If you ever need the verbose output for debugging, it's now opt-in:
```
hatch --log-level INFO env list
```
And when the registry cache needs refreshing, you'll see a brief dim indicator instead of a raw log line — it disappears as soon as the output is ready.
