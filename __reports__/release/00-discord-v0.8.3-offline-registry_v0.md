# Discord — Stable Release Announcement: v0.8.3

Channel: releases/announcements. Post after the dev→main PR merges and the release is live.

---

## <:hatch_icon_light_bg_transparent:1412018696561623120> *Hatch!* v0.8.3 is now live!

A patch release fixing how Hatch behaves when it can't reach the registry. 🐛🌐

### 🔧 The fix
Previously, if you had no connection (or the registry was unreachable) and no cached data, Hatch would crash with a traceback. That's fixed:
- **Read-only commands no longer crash offline** — e.g. `hatch mcp list servers` keeps working from cache.
- **Remote installs fail gracefully** — instead of a traceback, you now get a clear "registry is unavailable" message telling you to reconnect or use a local package.
- **No change for local installs** — installing from a local path always worked offline and still does.
