# Restore and backups

**Goal**: `restore` puts back every file one command wrote, profiles included, and stops on a file changed since Hatch wrote it; `backups list` and `clean` manage the batches.
**Pre-conditions**:
- [ ] `cli_frame` done
**Success Gates**:
- ⬜ G11 passes, and was seen red before `restore` existed and under an injected restore that skips the hash check (Progress notes)
- ⬜ Each verb's `--help` matches R02's appendix
**References**: [R02 §Decisions, §Appendix](../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — decision 6, Q2, `backups clean`, `--json`; [R04 N7](../../../../../../../../../__reports__/future_direction/04-profile_format_v0.md); [R06 §The restore check, §Module and data layout, §Guards](../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — the per-file hash, `~/.hatch/backups/<batch-id>/`, G11

## Step 1: Write G11 before the code
**Goal**: Restore by batch is guarded through the CLI before it exists.
**Implementation Logic**:
`tests/guards/test_g11_restore.py`, `xfail(strict=True)` while the `restore` module is missing. In the `home` fixture's temporary `HOME`, batches are written through `engine.execute` (L6), so G11 needs no sibling verb, and `restore` runs by `run_cli` of `tests/guards/cli.py`: a plan writing two host files and one writing a profile (N7). `restore --batch ID --yes` puts every file back byte for byte; after a hand edit to one host file, restore restores the other, shows the difference for the edited one, leaves it as edited, and exits 1 (R02's mock: "1 restored, 1 stopped"); with `--force` it restores both. A file the command created is deleted by restore when its bytes are still those Hatch wrote; after a hand edit it is left, its difference shown, and the exit code is 1; `--force` deletes it (Q-016, A11). A profile the command removed comes back; if a file stands there again with other bytes, it is left and the exit code is 1, unless `--force` (A14). Expected bytes are the files as they were before each command.
**Deliverables**: `tests/guards/test_g11_restore.py`: `test_g11_restore_batch`, `test_g11_stops_on_outside_edit`, both with rows for a created file
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g11_restore.py` (expected: FAIL)
**Commit**: `test(cli): guard restore by batch and its edit check`

## Step 2: Restore files
**Goal**: Users undo one command everywhere, or one host's last write, without overwriting a later edit.
**Implementation Logic**:
`hatch/cli/verbs/restore_backups.py` implements `restore [HOSTS] [--batch ID] [--force] [--dry-run] [--yes]` (`undo`). A bare host means its user scope, `:scope` names another, and `--batch` excludes a host list; nothing is inferred (Q2). Batches are read with `read_batch` and `list_batches` and files written with a `BatchWriter` of `hatch/files/batch.py`; `BACKUP_ROOT` holds a `~`, so `backups clean` expands it (A12). Before asking, it prints each file, its backup time and the command that wrote it (the batch's argv). For each `Written`, the current file's sha256 is compared with the recorded one; a difference shows the current file against the backup and stops that file unless `--force`; the others are restored, and any stopped file makes the exit code 1. Files are restored with the file layer's atomic write, given the bytes `restore` read. A file whose bytes already equal its backup counts as restored: a command killed between its record and its replace leaves that (A12). Profile files in the batch are restored too (N7). A file with no backup that Hatch did not create (`backup=None`, `created=False`: `--no-backup` was passed) cannot be restored and is listed as such. A file the command created (`Written.created`, A9) is restored by deleting it, at `os.path.realpath` of its path since that may be a link (A12), under the same hash check: an edited one stops unless `--force` (PI, Q-016, A11). The difference shown is the current file against no file, so all of it: only the hash of what Hatch wrote is kept, so the edit alone cannot be shown. It needs no backup, so `--no-backup` does not matter here. The list printed before asking says "delete" for it, with no backup time. If it is already gone, there is nothing to do and it counts as restored, without a hash check; this holds for created files only. Its directory stays. A file the command removed has `Written.sha256 = None` (A14): absent, its backup is written back, with mode 0600; equal to the backup, it counts as restored, which is also what a command killed between its record and the removal leaves; anything else stops unless `--force`. A profile renamed since is not found by the old batch. The old `~/.hatch/mcp_host_config_backups/` is not read.
**Deliverables**: `hatch/cli/verbs/restore_backups.py`: `run_restore`
**Consistency Checks**: `uv run pytest tests/guards/test_g11_restore.py` (expected: PASS)
**Commit**: `feat(cli): restore the files a command wrote`

## Step 3: List and clean backups
**Goal**: Users find batch ids and keep the backup directory bounded.
**Implementation Logic**:
In `hatch/cli/verbs/restore_backups.py`, `backups list [HOSTS] [--json]` (`ls`) groups backups by batch, newest first, with time, command and files; `backups clean [--older-than DAYS] [--keep N] [--dry-run]` deletes whole batches only, never part of one, and prints what it removed.
**Deliverables**: `hatch/cli/verbs/restore_backups.py`: `run_backups_list`, `run_backups_clean`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): list and clean backup batches`
