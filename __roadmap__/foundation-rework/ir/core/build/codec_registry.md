# Codec registry

**Goal**: Codecs are found lazily per (host, kind) for the running platform, installed hosts are detected as today, and G1 stands over every host before any codec exists.
**Pre-conditions**:
- [ ] `template`, `move` (`Carriage`, `Codec.carriage`) and `file_layer` done
**Success Gates**:
- ⬜ `hatch.codecs.registry` returns a codec by (host, kind) without importing the others, and detects installed hosts by the loop of `MCPHostRegistry.detect_available_hosts`
- ⬜ G1 exists over all twelve hosts, every row red (expected-fail) for want of a codec, and seen failing with `--runxfail`
- ⬜ `Codec` has `is_entry`, and G1's fixture rows read their files through it
- ⬜ A codec leaf adds only its own files: no shared file needs editing to register a codec or its fixtures
**References**: [R03 §The types](../../../../../__reports__/future_direction/03-ir_spec_v0.md) — codecs in a lazily imported registry, no abstract factory, built per platform (T5); [R06 §Host detection, §Guards, §Trust boundaries and fixtures](../../../../../__reports__/future_direction/05-roadmap_design_v1.md) — the ported loop, G1, fixture rules; `hatch/mcp_host_config/host_management.py` — `detect_available_hosts`

## Step 1: Add the registry and the detection loop
**Goal**: The engine gets a host's codec by id, and `all` means every installed host.
**Implementation Logic**:
`hatch/codecs/registry.py`: `get_codec(host, kind="mcp-server")` imports, for the kind `mcp-server`, `hatch.codecs.<module>` by convention (`claude-code` → `claude_code`); an unknown kind is a `Refusal`, and a future kind gets its own subpackage (Inv 10) and calls its `build(platform)`, so nothing is imported until asked and no table of codecs is kept by hand; a missing module is a `Refusal` naming the host. `detect_installed()` ports the loop of `MCPHostRegistry.detect_available_hosts`, calling each codec's `is_available()`; the old bare `except Exception: continue` becomes "not available" with the reason kept as a note that `hosts` shows (errors are values, R03). `hatch/codecs/common.py`: composition helpers every map-shaped codec can use: `FieldMap` (native key ↔ concept path, with the field's `Syntax` and printer/parser from `template`), `decode_entry`, `encode_entry` (both through `concepts_of` and `spec_from` of `move`, so env and headers are carried, and their losses stated, key by key, A11; unknown keys collected into the host's bag, D6), `carriage_of(field_maps, transport_rule)`, which fills a codec's `carriage` (`move` added the member) from the same field maps, one per transport, answering `transport.env.<KEY>` and `transport.headers.<NAME>` from the field map of the whole map, and the same `Syntax` `encode_entry` uses, so plan and write agree except for the dependencies P23b leaves to `encode`. `Codec` in `hatch/ir/codec.py` gains `is_entry(name, native, layout) -> bool`, the membership test `read_file` takes (T3, A9); a host whose server table holds only servers uses `every_key` of `hatch/files/formats.py`. `kiro`, the exemplar, may extend `common.py`; the other codec leaves do not edit it.
**Deliverables**: `hatch/codecs/__init__.py`; `hatch/codecs/registry.py`: `get_codec`, `detect_installed`, `module_name`; `hatch/codecs/common.py`: `FieldMap`, `decode_entry`, `encode_entry`, `carriage_of`; `hatch/ir/codec.py`: `Codec.is_entry`
**Consistency Checks**: `uv run pytest -q` (expected: PASS)
**Commit**: `feat(codecs): find codecs lazily and detect installed hosts`

## Step 2: Write G1 over every host
**Goal**: The projection law is guarded per host before any codec exists, with rows that turn real when a codec leaf adds its module.
**Implementation Logic**:
`tests/test_data/codecs/registry.py`: finds `tests/test_data/codecs/<module>.py` by the same convention; each host's module (written by its codec leaf) declares fixture rows: a real-shaped file citing R05, the address and layout, and, per entry name, the spec it must decode to or `Undecodable`, written by hand from R05. `tests/guards/test_g1_projection.py`, one test parameterized over all twelve `HostId`s and two input sources; test ids are the codec module names (`claude_code`, not `claude-code`), so `-k <module>` selects one host. Fixture rows: the file is read with `read_file` and the codec's `is_entry`, and decoding its entries gives the hand-written specs, and `Undecodable` where the row says so, no name more or less; encoding the specs back and decoding again gives the same specs with no loss stated (same-host fidelity, bag keys included). Generated rows (`server_specs()` of `tests/strategies.py`): for each spec, `encode` states as losses exactly the concepts where the spec and its read-back differ (compared after decode, F1), both taken through `concepts_of` of `move`: a lost variable is `transport.env.<KEY>`, a lost header `transport.headers.<NAME>`, never the whole map (A11), and a codec that does not use `encode_entry` names its losses the same way, and `Inexpressible` exactly when a required concept is lost. A host whose codec module does not exist gets its rows as `xfail(strict=True, reason="no codec for <host> yet")`, computed at collection, so the codec leaf turns them real by adding its module and nothing else.

Keep the test ids per host, and record the generated rows' measured time, with a stand-in codec for all twelve since none exists yet (estimate: 2.4-2.5 s at 100 examples).

Seen failing: run with `--runxfail` and watch every row fail for want of a codec; record it.
**Deliverables**: `tests/test_data/codecs/__init__.py`, `tests/test_data/codecs/registry.py`: `fixture_rows`, `FixtureRow`; `tests/guards/test_g1_projection.py`: `test_g1_fixtures`, `test_g1_generated`
**Consistency Checks**: `uv run pytest --runxfail tests/guards/test_g1_projection.py` (expected: FAIL)
**Commit**: `test(codecs): guard the projection law for every host`
