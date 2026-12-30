# Questions

## Q-001 Amend the stale test baseline? The roadmap's uv_toolchain gate and campaign gate ('fewer than 683 tests') and INTENT's Done definition use 683, taken from an old line in tests/README.md. Under uv the suite collects 997 (971 passed, 26 skipped, 107 subtests) with no test file changed. Proposed amendment: baseline = 997 collected; uv_toolchain gate 1 reads 'passes with the current 997 tests'; campaign/INTENT gate reads 'fewer than 997'. Until answered, uv_toolchain gate 1 stays unticked (the suite does pass).
*asked: cycle-000*
*priority: soft*
*answer:* Sure, you can ammend. The important part is to progressively make the test suite compliant with /designing-tests for software. In particular, we shouldn't hesitate to refactor duplicated tests and scratch tautological tests. We must categorize between the tests that were added only because they were probes or confirmations for verifying the development cycle and the tests that are true guards of the logic implemented in our codebase and that we own. It's not because we had a bug once that we should have a test staying in the test suite: big test suite means slower dev cycle. This is breaking both sustainability and efficiency; while scalability of the test suite make it easier to maintain.
Now, this is a big work chunk. I am not asking to have dedicated leaves or full roadmap tree to it, but I want to clean up progressively every time we spot something we can fix and put in that frame. — PI, 2026-12-23

## Q-002 Accept that the release job's new 'uv lock' step (semantic-release exec prepareCmd after sr-uv-plugin bumps pyproject; uv.lock added to git assets; decision of report 01) is first exercised end to end by the 0.9.0 release? Alternative: a dry-run check before the PR is marked ready (e.g. a semantic-release --dry-run on a scratch branch), at the cost of one more cycle item.
*asked: cycle-000*
*priority: soft*
*answer:* I agree; I find it sound and risks for bugs are small given the CI is rather well exercised already and that add is small. But if possible, could we package the uv.lock with the git modifications of the version bump? Simply to avoid too many automated commits and make it just a tiny bit more leaner. If it's not worth the cost then ignore my comment. — PI, 2026-12-23

## Q-003 Amend ir/oracle_harness.md per report 02 (oracle probe) and the L1 lens verifiers? Departures from the planned leaf: (a) one 'oracle' lean_exe dispatching on "model", started once per pytest session, instead of one lean_exe per model (TemplateMain.lean, ...) and one driver process per model: each exe measures ~101 MiB whatever it holds (libLean), so six cost ~610 MiB per worktree (~2.4 GiB at four parallel leaves) vs ~102 MiB; (b) layouts as strings and name order fixed to code-point order instead of a layout enum and a Ctx carrying the order (D20 fixes name order for every host; an enum would refuse a misspelt layout, a string accepts it silently). Additions the amendment would write into the leaf: universes capped at about 8x8 in the strategies and dense-array tables in the Lean driver (list lookup measured 0.77 s/case vs 4 ms); the lake-build session fixture requested only by oracle-marked tests (never autouse); pyproject.toml stays the single registry of the 'oracle' marker (the conftest only skips); one exclusion mechanism: the collection-time skip hook with the PI's reason, and CI drops -m 'not oracle' once it exists (contributor docs then say plain 'uv run pytest'). Open choice: should the harness delete the .lake Lake writes inside __design__/*/*/ (14.6 MiB, gitignored) at session end, or keep it as a build cache? The coordinator drafts the amendment for your approval; L2 (oracle_harness) needs the answer.
*asked: cycle-000*
*priority: soft*
*answer:* As long as the frozen Lean models specs do not change and are indeed verified, you are free to do it the way you want. Indeed, as we preach sustainability, scalability and efficiency, if you foudn a way to drive the Lean verifications to be more sustainable, then don't hesitate to do it. — PI, 2026-12-23

## Q-004 Move the cull of tests/test_non_tty_integration.py (8 tests, L10 retire_envs_packages) forward to the U1 consolidation interlude? Report 10 (test-suite triage) measured it at ~113 s of a 139 s full run (82 %), one run on a shared machine; every U2-U4 unit-end full run would then take ~25 s instead of ~2.3 min. It tests the env system the strip deletes, so no guard is lost; the cost is a roadmap amendment (L10's cull list loses one file). Default if unanswered: keep it until L10.
*asked: cycle-001*
*priority: soft*
*answer:* Yes, move it forward, it wil be a big gain to the dev cycle time. — PI, 2026-12-25

## Q-005 Guard 'hatch --version' in the new CLI? tests/test_cli_version.py (5 tests, imports hatch.cli_hatch) dies at L9 switch and none of R06's 14 guards covers --version (report 10). Options: (a) add it as a G3 row (the verb/CLI guard), which is an amendment widening an existing guard, not a 15th guard; (b) leave --version unguarded, as R06 leaves rendering. Default if unanswered: (b), revisit at the L6-L8 CLI leaves.
*asked: cycle-001*
*priority: soft*
*answer:* Seems reasonable and seems like you have it figured out so you can proceed with option a): widening an existing one (or refactoring existing tests) to guard version behavior. — PI, 2026-12-25

## Q-006 Pin uv's Python and uv itself in pyproject.toml? .python-version fixes 3.12 but not its source: with miniforge active, uv built this checkout's .venv on ~/miniforge3 although a uv-managed 3.12.12 is installed. Proposed: [tool.uv] python-preference = "only-managed" (checked: it picks the managed build) and required-version, so CI's setup-uv and contributors use one uv. Cost: machines without a managed 3.12 download one, and each .venv is recreated. Related, on your machine only: .git/hooks still runs pre-commit from forHatch-dev, and .kiro/steering/project-specific.md still says mamba activate; if you agree, the next cycle reinstalls the hooks from the uv venv, keeping umbod's chained wrapper, and you can then delete forHatch-dev. Default if unanswered: nothing changes; keep forHatch-dev.
*asked: cycle-002*
*priority: soft*
*answer:* Yes, I want to avoid using named environements in the future. If you can already reliably operate that change, do it, and move to pinned Python and uv. — PI, 2026-12-27

## Q-007 Make the release workflow's publish-test job test the wheel? It is the only job still on setup-python and pip install -e ., and it imports an editable checkout, so a packaging fault in the wheel reaches PyPI. Proposed: uv build, install the wheel in a clean environment, import hatch, run hatch --version. It changes the release process, so it is asked. Default if unanswered: unchanged until L12 release_metadata, then asked again before 0.9.0.
*asked: cycle-002*
*priority: soft*
*answer:* Do what's best as a trade-off between stabler deployments and our three development cycle axes of sustainability, scalability, and efficiency. (My read is that your suggestion is worth applying). — PI, 2026-12-27

## Q-008 Keep one version of black and ruff? The pre-commit hooks pin black 23.12.1 and ruff 0.1.9; the dev group locks 26.12.0 and 0.17.8, which no doc or CI step runs, and locked black would reformat 4 files the hook accepts. Options: (a) drop both from the dev group and lint through uv run pre-commit run; (b) make the hooks run the locked versions, plus one reformat commit. Recommended: (a), nothing is reformatted. Default if unanswered: unchanged.
*asked: cycle-002*
*priority: soft*
*answer:* Yes, duplication of version is very bad practice: keep one, preferrably anything that is LTS if there is, otherwise the most recent one. As for where to apply the hooks, I would like to avoid spurrious dedicated commit, if possible fold the changes in the commit itself. — PI, 2026-12-27

## Q-009 Keep one docs dependency list? The docs extra in pyproject.toml lacks the material theme and print-site plugin that mkdocs.yml needs (only docs/requirements.txt has them, unpinned), so the L10 (retire_docs) and L12 checks that build with the extra cannot pass as written; the extra also ships to PyPI users, and Read the Docs uses Python 3.13 against the project's 3.12. Proposed: a locked docs dependency group replaces both the extra and docs/requirements.txt, and Read the Docs installs from it on 3.12. Default if unanswered: asked again before L10.
*asked: cycle-002*
*priority: soft*
*answer:* The docs matter is a bit more complicated for two reasons: 1) I am not a ReadTheDocs expert but I would prefer the use its usual deployment default. Hence, if 3.13 is the default python, then our project or docs deployment must be adapted accordingly, which contradicts the answer in question Q-006 --> but that's okay, we can simply harmonize everything to the Python version that satisfies all conditions. 2) I heard that Material them is being deprecated in favor of Zensical --> we will need to operate that migration soon as well, maybe not in this roadmap, however. But possibly in parallel in another topic is it doesn't touche the same files or after you have finished touching the corresponding files).
Hence, this requires analysis and coordination. — PI, 2026-12-27

## Q-010 Approve amendment A5, five roadmap corrections from the U1 interlude? (1) cli_frame: G3's rows 'diff exits 2 on an unknown place' and 'piped output has no ANSI escape' would pass while the verb is missing, because a missing verb also exits 2 without color; under xfail(strict) that fails step 2's own check. Fix: those rows also assert something only the real verb prints. (2) release_metadata: also drop the dev dependency pip, which only the env and package tests use. (3) agent_docs: include developer_onboarding.md's testing-tier section. (4) retire_docs: also remove the issue templates environment_issue.yml and package_issue.yml, and the environment, package and registry parts of bug_report.yml, feature_request.yml and documentation.yml. (5) codecs/codex step 2: one hand-written HTTP fixture row with a static http_headers table, since a wrong native key would encode and decode consistently and pass the generated cases. Needed by L5 for (5), L7 for (1). Default if unanswered: not applied, asked again before L5.
*asked: cycle-002*
*priority: soft*
*answer:* Ok for 1,2, and 5.
- About 3: Testing instructions should not be per-repo anymore in CrackingShells org. Now it follows our skill `/designing-tests` for software AND whatever idiomatic testing libraries a given language has. Which is arguably PyTests for Python; not our attempts to make the in-house Wobble.
- About 4: Why retire the templates? Aren't issue and PR templates nice for standardizing public-facing communications? — PI, 2026-12-27

## Q-011 Hotfix a silent tool-list loss in 0.8.x? Copying a server from Gemini to Codex drops includeTools and excludeTools without a word, so a deny list disappears and the denied tools become available on Codex. Cause: CODEX_FIELD_MAPPINGS maps both names, but CODEX_FIELDS lacks them, so they are filtered out before the mapping (checked: command plus both lists serializes to the command only). The new codecs replace this code at L5 and reach users with 0.9.0. Options: (a) leave it to the codecs; (b) a small fix through its own PR to main. Recommended: (b) if anyone uses 0.8.x for this copy, else (a). Default if unanswered: (a).
*asked: cycle-002*
*priority: soft*
*answer:* No hot fix (option a) leave it to the codecs work. — PI, 2026-12-27

## Q-012 Issue templates: rework them for 0.9 instead of only deleting? You asked in Q-010 why retire them. You are right that templates standardize public communication, and bug_report, feature_request, documentation and config stay. The proposal only concerned environment_issue.yml and package_issue.yml: their fields ask for conda versions, 'hatch env create' output and registry details, all of which 0.9.0 removes. Revised proposal, as amendment A7 of the roadmap: (a) one new host_issue.yml (which host, which scope, transport, the command, redacted config) replaces those two; the three that stay lose their environment, package and registry fields; and the repository, which has no pull request template, gets a short one built from the merge rules the PR Title check enforces. (b) Same as (a) without the pull request template. (c) Leave all templates as they are. Recommended: (a). Work lands with the strip (L10-L12). Default if unanswered: not applied, asked again before L10.
*asked: cycle-003*
*priority: soft*
*answer:* Right, I agree with option a). — PI, 2026-12-27

## Q-013 Stop shipping the test suite to PyPI users? The wheel holds 74 files of a top-level 'tests' package beside hatch's 45 (checked by building it at this cycle's commit), so installing hatch-xclam puts a 'tests' package in the user's site-packages, where it can shadow or clash with another one. Cause: setuptools' packages.find in pyproject.toml has no include. Proposed: include = ['hatch*'], one line, added to the roadmap leaf release_metadata (L12), plus a check in the release workflow's wheel test that the wheel holds only hatch. No roadmap leaf covers it, so it is asked. Default if unanswered: not applied, asked again before L12.
*asked: cycle-003*
*priority: soft*
*answer:* You are correct, packaging the tests inside the main app was a rookie mistake from the begining of this project. Remove the tests from the wheel. — PI, 2026-12-27

## Q-014 Docs: move to Zensical in its own topic once this one closes, and may the single print page go? Research of 2026-12-27: Material for MkDocs gets only critical and security fixes and reaches end of life on 2027-05-05. Zensical (0.1.8, Beta) reads our mkdocs.yml and documents support for mkdocstrings, autorefs, our theme features and a strict build, but not the print-site plugin, which builds the one-page printable copy of the docs; no equivalent was found. Our overrides/main.html is untested on it. L10 and L12 of this roadmap rewrite mkdocs.yml and most pages, so a parallel topic would touch the same files. Options: (a) new topic after this one closes, print page dropped; (b) same, but wait until Zensical has a print page, with 2027-05-05 as the limit; (c) start now in parallel and accept conflicts. Recommended: (a). Default if unanswered: Material stays, asked again when this topic closes.
*asked: cycle-003*
*priority: soft*
*answer:* Yes, Zensical migration will go in its own topic. No print page needed for now. — PI, 2026-12-27

## Q-015 Approve amendment A6, two roadmap changes that follow from your answers but that you did not approve? (1) Docs checks: this cycle replaced the docs extra by a locked 'docs' dependency group (Q-009: Python 3.12 satisfies all your conditions), so the checks of retire_docs (L10), agent_docs and user_docs (L12), which still say 'uv run --extra docs mkdocs build', can no longer run. They become 'uv run --group docs mkdocs build --strict'; because strict fails on dangling links, retire_docs also cuts links to the pages it deletes, and agent_docs merges before user_docs. (2) tests/README.md, another per-repo testing guide (tiers, mocking rules, Wobble decorators), is deleted in release_metadata (L12), as Q-010's answer implies for testing_standards.md. Both are drafted (commits e60e668 and d557e6a, reverted) and would be reapplied as they are. The docs group itself is in place; if you prefer another arrangement, say so and it is changed. Default if unanswered: not applied, asked again before L10.
*asked: cycle-003*
*priority: soft*
*answer:* Yes on both. You don't need to explicitly ask these kind of questions: they are sound and reasoned engineering decisions derived from my instructions. Of course, report that you are moving forward that way but don't use questions to flood me with technical details: I have many other projects to run and you are responsible for the sanity of the codebase past the co-designing together. — PI, 2026-12-27

## Q-016 When Hatch created a file and you then run 'hatch restore', should it delete that file? Example: 'hatch apply dev --to cursor' on a machine with no ~/.cursor/mcp.json creates it; undoing that command means the file did not exist before. Options: (a) delete it, but only if its content is still exactly what Hatch wrote (otherwise stop and show the difference, as for any edited file, unless --force); (b) keep it and list it as not restorable. Recommended: (a), because R02 decision 6 says restore puts a file back as it was before Hatch wrote it. Default if unanswered: Hatch records from the next cycle on which files it created, so both stay possible, and this is asked again before the restore command is written (L8).
*asked: cycle-004*
*priority: soft*
*answer:* I agree with recommended option a. — PI, 2026-12-30

## Q-017 When 'hatch apply' writes a server to a host that already has it, and the host's entry holds an environment variable or header your profile does not mention, should that extra one stay? Example: the profile has LOG=info, Cursor's entry has LOG=debug and TOKEN=x. Options: (a) keep it: Cursor ends with LOG=info and TOKEN=x, the same rule 'hatch save' already follows; a variable you delete from a profile then stays on hosts until 'apply --replace'; (b) remove it: Cursor ends with LOG=info only, because the whole set of variables is taken from the profile. Recommended: (a), one rule for every move, as you asked for merging (R03 M5). Default if unanswered: (b), which is what R03's definition of a concept says today; the next cycle builds the merge so that either answer changes one place, and this is asked again before the planner is finished (L4).
*asked: cycle-004*
*priority: soft*
*answer:* Indeed, option a. The way I see it application is an overlay. And if the user wants a strict application, then the `--replace` flag is here to do that. This also, as you mention, keeps a unique rule. — PI, 2026-12-30

