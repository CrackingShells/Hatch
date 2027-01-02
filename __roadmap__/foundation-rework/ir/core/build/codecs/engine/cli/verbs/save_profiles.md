# Profile verbs

**Goal**: `save` records a host's servers into a profile without leaking secrets, and `profile list`, `show`, `delete` and `rename` manage the profiles directory.
**Pre-conditions**:
- [ ] `cli_frame` done
**Success Gates**:
- ⬜ G9 passes, its CLI rows included, which were seen red before `save` existed and under an injected refusal that prints the value (Progress notes)
- ⬜ Each verb's `--help` matches R02's appendix, with `--redact`, `--keep-secrets` and RD5's qualification of `--replace`
**References**: [R02 §Decisions, §Appendix](../../../../../../../../../__reports__/future_direction/02-cli_surface_study_v1.md) — decisions 2, 7, 9, 11; [R04 §Decisions, §Redaction, §Error model](../../../../../../../../../__reports__/future_direction/04-profile_format_v0.md) — P4, P6, N6, N8, N11, RD3–RD5; [R06 §Guards](../../../../../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — G9

## Step 1: Write G9's CLI rows
**Goal**: The refusal users see is guarded through the CLI before `save` exists.
**Implementation Logic**:
In `tests/guards/test_g9_secrets.py`, add `CLI_ROWS` run through `hatch.cli.frame.main` by `run_cli` of `tests/guards/cli.py`, in the `home` fixture's temporary `HOME`: a host entry with a literal token in `env` and in an `Authorization` header; plain `save` exits 2, names each place by server, concept and key, and leaves the profile file absent or byte-identical; the literal appears in neither stdout nor stderr; `--redact` writes a reference with the derived name; `--keep-secrets` writes the literal; both flags together are refused; servers `a` and `b` with different secrets under `API_KEY` are refused by `save --redact`, which names both places without their values and leaves the profile as it was, while equal secrets are saved as one `${API_KEY}` (Q-019, A15); and a profile with `TOKEN=${TOKEN}` and `LOG=info`, whose Claude Desktop entry, which cannot hold the reference, has only `LOG`, changed by hand to `debug`: after a plain `save` the profile has `LOG=debug` and still `TOKEN=${TOKEN}`. Rows are `xfail(strict=True)` while the `save` module is missing, computed at collection; the host entries are written as fixture files, so no sibling verb is needed.
**Deliverables**: `tests/guards/test_g9_secrets.py`: `CLI_ROWS`, `test_g9_save_refusal`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g9_secrets.py -k save_refusal` (expected: FAIL)
**Commit**: `test(cli): guard the save refusal on literal secrets`

## Step 2: Save from a host
**Goal**: `save` merges a host's servers into a profile, creating it when missing, as `put ∘ redact`.
**Implementation Logic**:
`hatch/cli/verbs/save_profiles.py` implements `save SOURCE --as NAME [--servers NAMES] [--replace] [--redact | --keep-secrets] [--dry-run] [--yes]`. `--as` takes a name or a path (N11); a name of a host is refused (decision 2). The engine reads the source's user scope unless a scope is given, `hatch.profiles.redaction.save` decides each entry before it is planned (A14), and the profile is written in the command's batch. Notes printed: a hand-written default dropped (P6), comments lost when the old file had a line starting with `#` (N8), null bag keys dropped with their path (N6), the created profile's path. The help text says `--replace` keeps the profile's references (RD5).
**Deliverables**: `hatch/cli/verbs/save_profiles.py`: `run_save`
**Consistency Checks**: `uv run pytest tests/guards/test_g9_secrets.py` (expected: PASS)
**Commit**: `feat(cli): save host servers into profiles`

## Step 3: Manage profiles
**Goal**: Profiles are listed, shown, deleted and renamed by one noun.
**Implementation Logic**:
In `hatch/cli/verbs/save_profiles.py`, `profile list` (`ls`, `--json`), `profile show` (`cat`, a name or a path, N11; printed in template syntax), `profile delete` (`del`, `rm`, `--yes`; `BatchWriter.remove` backs the file up in a batch, so `restore --batch` brings it back, A14) and `profile rename` (`mv`; the new name checked by N1). They manage the profiles directory only (P3).
**Deliverables**: `hatch/cli/verbs/save_profiles.py`: `run_profile_list`, `run_profile_show`, `run_profile_delete`, `run_profile_rename`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(cli): list, show, delete and rename profiles`
