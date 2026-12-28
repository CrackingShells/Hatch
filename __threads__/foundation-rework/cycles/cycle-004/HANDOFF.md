---
cycle: 4
topic: foundation-rework
artifacts:
- __reports__/foundation_rework/17-ir_oracle_copy_guard_v0.md
- hatch/ir/types.py
- hatch/ir/codec.py
- tests/strategies.py
- tests/oracle
- tests/guards/test_g3_cli_workflow.py
roadmap_refs:
- __roadmap__/foundation-rework/ir/canonical_ir.md
- __roadmap__/foundation-rework/ir/oracle_harness.md
- __roadmap__/foundation-rework/ir/host_copy_guard.md
next_decision: 'L2 is done (IR types, Lean oracle, host-copy guard). Next: level L3, five leaves in parallel (template, value_syntax, move, write_merge, file_layer). Q-017 (does apply keep a host''s extra env variable or header) shapes move and the planner; Q-016 (does restore delete a file Hatch created) waits until L8.'
outcome: open
---
# Cycle 004 HANDOFF

Outcome: **open**

Next decision: L2 is done (IR types, Lean oracle, host-copy guard). Next: level L3, five leaves in parallel (template, value_syntax, move, write_merge, file_layer). Q-017 (does apply keep a host's extra env variable or header) shapes move and the planner; Q-016 (does restore delete a file Hatch created) waits until L8.
