# Hatch MCP Command UX Patterns Analysis

**Report Suite Version:** v0
**Analysis Date:** 2026-04-07
**Status:** COMPLETE ✓

---

## Overview

This analysis provides comprehensive documentation of the **user experience (UX) patterns and implementation details** of all 13 subcommands under `hatch mcp` in the codebase. Every statement is grounded in actual code locations with line numbers and excerpts.

### What This Analysis Covers

1. **Command Structure** — Complete 3-tier hierarchy mapping all subcommands
2. **Argument Patterns** — Argument/option signature for each of 13 subcommands
3. **Code Components** — Implementation files, classes, functions, and utilities
4. **Design Patterns** — 6 established consistent patterns + 5 standardization opportunities
5. **Evidence Grounding** — 100% of claims backed by code references

### Who Should Read This

- **UX/CLI Architects** — Design standardization across other commands
- **Contributors** — Implement new subcommands following established patterns
- **Reviewers** — Validate consistency of new CLI commands
- **Documentation Teams** — Reference patterns for CLI documentation

---

## Report Documents

### 1. **analysis-v0.md** — Main Analysis Report
**Purpose:** Comprehensive technical analysis with full evidence grounding

**Sections:**
- Executive Summary
- Command Structure Analysis (3-tier hierarchy)
- Argument & Option Patterns (all 13 subcommands)
- Code Components & Implementation
- Identified Patterns (6 consistent, 5 inconsistencies)
- Evidence & Code Grounding (with excerpts)
- Summary of Key Findings

**Key Content:**
- 13 handler implementations mapped to line numbers
- Argument signatures for every subcommand
- Shared utilities (ResultReporter, TableFormatter, ValidationError)
- Pattern analysis with examples
- Code excerpts demonstrating patterns

---

### 2. **command-hierarchy.txt** — Visual Command Map
**Purpose:** Quick reference tree view of command structure

**Content:**
- ASCII tree showing all 13 subcommands
- Handler locations (file + line number)
- Argument signatures for each command
- Mutation vs. Query classification
- Consistency metrics
- Standardization gaps summary

**Use Case:** Print or reference when learning command structure

---

### 3. **implementation-patterns.md** — Pattern Reference
**Purpose:** Template and guide for implementing new commands

**Sections:**
- Standard Handler Pattern template (with code structure)
- Shared Utilities Integration (how to use each utility)
- Manager Integration Pattern
- Configuration Management Pattern
- Regex Filtering Pattern
- JSON Output Pattern
- Key Implementation Files (with line ranges)

**Use Case:** Implement new subcommands following the established patterns

---

## Quick Start

### Finding Information

**Q: What's the complete command hierarchy?**
→ Start with `command-hierarchy.txt` for visual overview

**Q: How do I implement a new subcommand?**
→ Read `implementation-patterns.md` for the standard template

**Q: What UX patterns should I follow?**
→ See "Identified Patterns" in `analysis-v0.md` section 4

**Q: Where is handler X implemented?**
→ Check `command-hierarchy.txt` for handler locations

**Q: What utilities should I use?**
→ See "Code Components" in `analysis-v0.md` section 3

---

## Key Findings Summary

### Established Patterns (Follow These)
1. **Handler Signature:** All handlers use `(args: Namespace) -> int`
2. **Error Handling:** Try-except with ValidationError and ResultReporter
3. **Confirmation Workflow:** Dry-run → ResultReporter → confirm → execute
4. **Output Formatting:** JSON, Table (TableFormatter), or hierarchical text
5. **Semantic Colors:** HCL color palette with GREEN/RED/YELLOW/BLUE semantics
6. **Regex Filtering:** Optional positional filter_name + pattern matching

### Standardization Gaps (Fix These)
1. **Short Aliases:** Inconsistent availability (some have `-f`, others don't)
2. **Help Text:** `[hosts: all]` annotation incomplete across options
3. **Mutual Exclusivity:** Filter options lack argparse exclusivity groups
4. **Positional Naming:** Use consistent names (filter_name vs. host vs. server_name)
5. **Error Path:** Mix of ResultReporter and print() — standardize error reporting

---

## Code Scope

| Component | File | Lines | Details |
|-----------|------|-------|---------|
| Parser Setup | `__main__.py` | 413-852 | Command parser definitions |
| Command Routing | `__main__.py` | 934-1010 | Handler dispatch logic |
| Handlers | `cli_mcp.py` | 147-2500+ | 13 handler implementations |
| Utilities | `cli_utils.py` | Full | Shared formatting & parsing |

**Total Code Analyzed:** 3,675+ lines
**Evidence Coverage:** 100% - All major patterns backed by code references

---

## Recommendations

1. **Standardize Short Aliases** — Add `-D` for `--dry-run`, `-A` for `--auto-approve`
2. **Complete Help Text Annotations** — Audit all options for `[hosts: X]` metadata
3. **Add Explicit Mutual Groups** — Use `add_mutually_exclusive_group()` for filter options
4. **Unify Error Path** — Always use ResultReporter, never bare print() for errors
5. **Document Patterns** — Reference this analysis in contributor guide

---

**Generated:** 2026-04-07
**Analyst:** Sensor Agent
**Evidence Model:** 100% Code-Grounded
