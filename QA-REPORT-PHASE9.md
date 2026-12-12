# QA Report: Phase 9, Product Hardening and Full Regression

**Product:** Test case generator, a Claude artifact
**Artifact:** https://claude.ai/artifact/1TDpASDHf3ZyhWMTJAZaAp (private to its owner)
**Versions:** the Phase 8 base was `1797053480-7bf7`. Phase 9 was published as **`1797056424-4539`** on 12 Dec 2026.
**Date of testing:** 12 Dec 2026

## 1. Read this first: what was and was not tested

| Kind of test | Count | How it was run |
|---|---|---|
| Automated, no AI involved | 114 | Scripts drove the real page (clicks, typing, change events) in the Claude desktop app's built-in Chromium browser. They then read the page and the browser storage. |
| Mocked AI | 24 | The same scripts, but `window.claude` was replaced by a test double that returns fixed answers. These tests check how the **app** handles Claude's answers: counts, batching, malformed lines, findings, apply, undo and stale state. They say **nothing** about the quality of real Claude output. |
| Visual and layout | 6 | Page width and clipping were measured at 1024, 768 and 375 px. Screenshots are in `screenshots/phase9/`. |
| **Real Claude inside the artifact** | 0 run, **Blocked** | The built-in browser is not signed in to claude.ai. The artifact URL shows "Sign in to view this page". I cannot enter a password, so no real-Claude test was run. See section 7. |

- **Total executed: 144 tests. 144 passed and 0 failed in the final run.**
  - 136 of them ran again from scratch on a fresh browser origin (`127.0.0.1:8791`, with empty storage), after the last code change. The run started with seeding a workspace in the **old Phase 8 build**, then opening it in the new build.
  - The other 8 (storage blocked, two tabs, and the generation lock) ran once, on the build with every logic fix. Only CSS changed after that.
- "Pass" in this report means the test was **executed** and its check succeeded. Nothing is marked Pass from reading the code.
- Every first-run failure is listed in section 5. Most were mistakes in my test scripts. The product bugs were fixed and retested.
- This is **not** a security certification. Section 8 lists the exact security checks that were performed.
- Evidence:
  - The raw results (JSON, one file per stage) are in `qa-evidence-phase9/results/`.
  - `R-*.json` files are the final fresh-origin regression. The other files are the first run.
  - The test scripts that produced them are in `qa-evidence-phase9/`.

### Test environment
- **Browser:** the Claude desktop app's built-in browser (Chromium), on macOS.
- **Viewports:** desktop (1024 px wide in the pane), tablet 768×1024, and mobile 375×812 (emulated, mouse input). Light and dark colour scheme.
- **Server:** the page was served by a local static server on `localhost:8791` and `127.0.0.1:8791`, with no caching.
- **Storage:** browser `localStorage`, the same API the artifact uses.

## 2. What was inspected before changing anything

I read the whole single-file app: about 270 KB of HTML, CSS and JavaScript. I also read the stored data model:

- `tcg.lib.v1`: the library, with requirement items, counters and the active requirement.
- `tcg.rec.<key>`: one record per requirement. It holds the text, cases, versions, AI review, review history and change history.
- `tcg.scratch.v1`: the unsaved draft.
- `tcg.runs.v1`: test runs and their append-only execution results.

Cases carry a permanent internal `key`. Runs and results point at the `(requirement key, case key)` pair, not at the visible ID.

Risks found by inspection, before any test ran:

1. **Test Case IDs were unique only inside one requirement.** Each requirement had its own counter. So two requirements with module LOGIN both had `TC-LOGIN-001`, and duplicating a requirement copied its IDs.
2. **Links that Claude made counted as coverage.** This was true even when nobody had confirmed them.
3. **AI findings had only a per-review number.** They had no permanent finding ID.
4. **Imported backups were rendered without escaping in places.** Some numeric fields (review number, finding number, version number and others) were written into the page as raw text, so a crafted backup could inject HTML.
5. **CSV/TSV exports did not guard spreadsheet formulas.** A cell such as `=HYPERLINK(...)` would run in Excel.
6. **Imported JSON could carry `__proto__` keys** into `Object.assign`.
7. **Archive and Delete gave no impact information** and offered no way to keep the cases. Deleting a requirement left run items saying "No longer in its requirement".
8. **Import kept clashing case IDs and internal keys**, so the same IDs and keys existed twice after an import.

## 3. What was changed (implementation)

All changes are additions or fixes. No feature was removed, and stored data is migrated in place, never deleted.

### Test Case IDs
- **Workspace-wide ID allocation.** A counter per prefix (`LIB.seq`) is used, and the allocator skips any ID already used anywhere in the workspace. The check covers run items and recorded results too.
- **One-time migration** for existing data:
  - Duplicate IDs are found case-insensitively. Records the user created keep their IDs; later copies and the demo sample are renumbered.
  - Each rename is written to that requirement's history (`caseid`, with the old and new ID).
  - Duplicate internal keys are repaired, and the run items and results that use them are re-pointed.
  - The migration runs once (`LIB.gid`) and shows a message listing the renamed IDs.
- **Editable Test Case ID field** in the case detail.
  - Validation: letters, digits, `.`, `-` and `_`, up to 40 characters, unique in the workspace ignoring case. Errors are announced with `aria-invalid` and a `role=alert` message.
  - A rename updates the case's AI findings and review state, pending and rejected suggestions, and the history. Undo is offered.
  - Recorded results keep the ID that was used when the case ran.
- **Duplicating a requirement** gives the copied cases new workspace-unique IDs and new keys. The history records the old → new pairs.

### RTM
- **Coverage now counts confirmed links only.** A confirmed link is a manual link, an accepted suggestion, or a Claude link the user confirmed.
  - New status: **Not confirmed**. New KPIs: **Confirmed coverage** and **Linked, incl. not confirmed**.
  - The tab badge shows confirmed coverage, and there is a new "Not confirmed" filter.
  - Low-confidence links never count.
- **Mapping reason** is stored per link, for example "Linked by hand on the test case", "Accepted suggestion: shares the terms coupon, code" or "Reassigned by hand from REQ-003". It is shown in the RTM.
- **Reassign** moves a link from one requirement line to another, with Undo.
- **Mapping export** has 17 columns:
  - Requirement ID, Requirement name and Version;
  - line ID and line text;
  - Test case ID, title, type, priority and platform;
  - source, **reason**, confidence and **confirmed**;
  - mapping status, checks and coverage status.
  - It also has rows for unmapped lines and orphan cases.
- **RTM summary export** gains four columns: confirmed links, links not confirmed, mapping reasons and requirement name.

### AI review
- Every finding gets a **permanent ID** (`FND-00001` …) that is unique in the workspace and stays the same across reloads, re-reviews and imports.
- The finding ID is shown on each card, in the Apply preview and in the copied text.

### Requirement lifecycle
- **Archive and Delete** show their impact first: case count, saved versions, AI review data, run items and recorded results, and the library-wide report.
- A new **Move cases** dialog is offered from Archive, from Delete and from a single case's detail panel.
  - Moved cases keep their ID, key and execution history. Their old requirement-line links are removed and they are marked Needs review.
  - Both requirements record the move in their history.
  - Runs still find the case and show "Moved from RQ-x".
- Deleting a case that has run results, and **Clear all**, now ask first and explain the impact.
- **The requirement box, module and platforms are read-only while Claude writes cases.** Press Stop to edit.

### Import and backup
- **Import only adds, never overwrites:**
  - clashing requirement IDs, case IDs and run IDs get new ones;
  - every imported case gets a new internal key;
  - run items and results are re-pointed to the imported copies;
  - finding IDs are reassigned;
  - retest links to the earlier result are kept.
- **Security cleaning on import:**
  - over 25 MB is refused;
  - the JSON reviver drops `__proto__`, `constructor` and `prototype`;
  - every numeric field is forced to a number;
  - invalid case IDs are renamed, with a history entry;
  - types, priorities and statuses are normalised;
  - steps that are objects are kept as JSON text.
- **Formula guard on every CSV/TSV cell.** A cell starting with `=`, `+`, `@`, a tab, a CR, or a `-` that is not a plain number gets a leading apostrophe.

### Layout
- The Execution table no longer pushes the page wider than the window.
- Long unbroken text wraps in cards, tables and lists.
- The Move dialog fits a 375×812 screen.

## 4. Bugs found, fixed and retested

| Bug | Severity | Module | Found by | Problem | Root cause and fix | Retest |
|---|---|---|---|---|---|---|
| P9-BUG-01 | Critical | Test Case IDs | Inspection; reproduced by seeding the old build (MIG-01) | The same Test Case ID existed in several requirements, so reports, runs and RTM exports were ambiguous. | The counter was per requirement. Added a workspace allocator, a one-time migration with history, and new IDs on duplicate. | MIG-01…08, ID-02…05, ID-12, GEN-04, BK-06: Pass |
| P9-BUG-02 | Major | RTM | Inspection | Unconfirmed Claude links counted as coverage. | Coverage used every link that was not low confidence. Now only confirmed links count; added the Not confirmed status and KPIs. | RTM-01…04, 15, 16: Pass |
| P9-BUG-03 | Major | AI review | Inspection | Findings had no permanent ID. | Added `fid` (FND-nnnnn) with a workspace counter, migrated old findings, and reassign on import. | AIR-01, 02, 07, 08, 11, BK-07: Pass |
| P9-BUG-04 | Major | Security | Inspection | A crafted backup could inject HTML through numeric fields. | Raw interpolation of imported numbers. Now forced through `num()` on load and import. | SEC-03, SEC-04: Pass (22 payloads, none ran) |
| P9-BUG-05 | Major | Security | Inspection | Spreadsheet formula injection in exports. | No guard in the cell writer. Added a formula prefix guard. | RTM-20: Pass |
| P9-BUG-06 | Minor | Security | Inspection | `__proto__` keys from imported JSON reached `Object.assign`. | Added a reviver that drops prototype keys. | SEC-05: Pass |
| P9-BUG-07 | Major | Lifecycle | Inspection | Archive and Delete gave no impact information or reassignment option. Deleted requirements orphaned run items. | Added impact dialogs and the Move workflow; runs find moved cases by key. | LC-05…17: Pass |
| P9-BUG-08 | Major | Backup | Inspection | Import produced duplicate case IDs and internal keys. | Clashing IDs are renamed; keys and run pointers are rebuilt. | BK-04, 05, 08: Pass |
| P9-BUG-09 | Minor | RTM | Code review while writing RTM-17 | When requirement lines were renumbered, links and confirmations moved but **mapping reasons** stayed on the old line ID. | `follow()` did not remap `mr`. It now does. | RTM-23: Pass |
| P9-BUG-10 | Major | RTM | Test P9-RTM-13 (first run) | **Rejected and pending suggestions** kept the old line IDs after an edit renumbered the lines. A rejection then blocked the wrong line. | `follow()` did not remap `S.rej` and `S.sugg`. It now does, and drops entries for removed lines. | RTM-13, RTM-22: Pass |
| P9-BUG-11 | Minor | RTM | Visual check | The help text and bar legend still said "a link counts unless its confidence is low", with no Not confirmed legend entry. | Updated the text, the bar caption and the legend. | Screenshot 06: checked |
| P9-BUG-12 | Major | Backup | Code review while writing BK tests | Import dropped the link from a retest result to the result it retested (`prev` set to null). | Built an old → new result-number map during import. | BK-09: Pass (6 of 6 retest links kept) |
| P9-BUG-13 | Major | Backup / Security | Security test design | Imported case IDs such as `<img …>` or `TC 2 with spaces` were kept, although typing them is refused. | Migration now renames invalid IDs to valid workspace-unique ones, with a history entry; the import preview says so. | SEC-03, SEC-06: Pass |
| P9-BUG-14 | Minor | Backup | P9-SEC-06 evidence | A step stored as an object became "[object Object]". | Objects are now kept as JSON text. | SEC-09: Pass |
| P9-BUG-15 | Major | Generation | Seen during a test run: requirement text changed while "Add more" was still writing | The requirement text, module and platforms could be edited while Claude was writing, so new links could point at shifted lines. | `setBusy` now locks those fields during generation, not during AI review. | LC-18: Pass |
| P9-BUG-16 | Minor (existed before Phase 9) | Layout | P9-UI-05 at 1024 px (first run failed: page 1112 px wide) | The Execution tab scrolled sideways. | A visually hidden "Actions" label escaped the scroll box, because `.scroll` was not positioned. Added `position:relative`. | UI-05 at 1024, 768 and 375: Pass |
| P9-BUG-17 | Minor | Layout | Mobile screenshots 03 and 04 | Long unbroken titles ran to the card edge, and the Move dialog's buttons were below the fold at 375×812. | Added `overflow-wrap:anywhere` and a shorter list on short screens. | UI-05 at 375: Pass; Move button now ends at 753 of 812 px (screenshot 05) |

**Open critical or major bugs: none known.**

## 5. Failures during the runs that were not product bugs

These first-run failures were caused by my test scripts. Each script was corrected and the whole stage was run again; the final results above come from the corrected runs.

| Test | What failed | Why it was a test error |
|---|---|---|
| RTM-11 | No suggestion was offered. | The test requirement had a heading line ("Checkout coupons") that became REQ-001 and attracted the match. The data was changed to bullet lines only. |
| RTM-16 | The expected list was REQ-002 and REQ-003. | REQ-003 had a manual link from RTM-07, so it is correctly counted as confirmed. The expectation was fixed. |
| RTM-18, RTM-19 | The renamed ID was not found. | On a re-run, the fixed new ID was already used by the previous run, so the rename was correctly refused. A unique ID is now used per run. |
| LC (stage E) | A script error. | The helper tried to "open" the requirement that was already open, which has no Open button. |
| GEN-01, GEN-07 | The first ID was not 001, and there were 106 instead of 110 cases. | An aborted earlier attempt had already used the module prefix, and the wait condition fired before "Add more" had started. A unique module per run and a proper wait fixed both. |
| EX-08 | The history was empty. | History opens inline (`aria-expanded`), not in a dialog. The selector was fixed. |
| EX-10 | The stored title matched. | On the re-run, the case title was already the edited text. A unique title was used. |
| BK-04 | The preview text did not match. | The app says "get new ones"; my regex expected other words. |
| STO-01 | The edit was saved while storage was "full". | Replacing a value of the same size fits in the quota. The test now adds 30,000 characters. The helper also read storage instead of the page. |

## 6. Results by module

| Module | Tests | Pass | Fail |
|---|---|---|---|
| Data migration | 8 | 8 | 0 |
| Test Case IDs | 11 | 11 | 0 |
| Requirement IDs | 1 | 1 | 0 |
| RTM | 22 | 22 | 0 |
| Security | 10 | 10 | 0 |
| AI review | 11 | 11 | 0 |
| Requirement lifecycle | 17 | 17 | 0 |
| Accessibility | 13 | 13 | 0 |
| Generation | 9 | 9 | 0 |
| Execution | 12 | 12 | 0 |
| Reports | 4 | 4 | 0 |
| Backup | 10 | 10 | 0 |
| Storage | 10 | 10 | 0 |
| Compatibility | 6 | 6 | 0 |
## 7. Real Claude inside the artifact

| Test ID | Scenario | Test data | Expected | Actual | Result | Evidence |
|---|---|---|---|---|---|---|
| P9-RC-01 | Generate test cases with real Claude in the published artifact (version 4539) | A labelled test requirement, "Phase 9 real Claude check (QA test data)", count 3, Web | Exactly 3 cases; workspace-unique IDs; links show "Not confirmed" | The artifact URL in the built-in browser shows "Sign in to view this page". The browser is not signed in to claude.ai, and I may not enter passwords. | **Blocked** | Browser tab on claude.ai/artifact/1TDpASDHf3ZyhWMTJAZaAp |
| P9-RC-02 | AI review with real Claude | Same requirement | Findings with FND IDs, Apply preview, Undo | Not run | **Blocked** | – |
| P9-RC-03 | One-time migration of the owner's real stored data on first open of version 4539 | The owner's real library in artifact storage | Duplicate IDs renamed with history; nothing lost | Not observed | **Not tested** | – |

To unblock: sign in to claude.ai in the built-in browser pane, or import only the claude.ai cookies from your own browser. The real-Claude checks can then be run. Their test data will be clearly labelled and removed afterwards.

## 8. Security checks actually performed (not a certification)

- **Stored XSS (SEC-01):** `<img onerror>`, `<svg onload>` and `</textarea><script>` payloads were placed in:
  - the requirement text and the case fields returned by mocked Claude (title, type, priority, preconditions, steps, data, expected, Gherkin, links);
  - a manual case edit;
  - run name, environment, build and tester;
  - a Fail result (tester, actual, defect, evidence, notes);
  - every field of an AI finding, including the fix preview.

  All six tabs, the history and library panels, and both report scopes were then rendered.
  **Result:** no payload ran, no element had an inline event handler, no script element was added, and there were no `javascript:` links.
- **Poisoned backup (SEC-03 … 07):**
  - HTML in 22 fields, including the numeric ones;
  - `__proto__` and `constructor.prototype` keys;
  - invalid IDs, objects instead of strings, a non-object entry, a case list of numbers, an invalid run and an invalid status.

  **Result:** the preview rendered as text, nothing ran, `Object.prototype` was unchanged, IDs were repaired with history, and invalid entries were skipped and reported.
- **Malformed input:** text that is not JSON and JSON that is not a backup were refused with nothing changed (BK-02, BK-03). Invalid counts were refused (GEN-05, GEN-06). Invalid IDs were refused (ID-06, UI-04). A 288,000-character requirement saved in 237 ms (SEC-08).
- **Formula injection** in the CSV/TSV exports (RTM-20).
- **Storage:**
  - full storage: STO-01 … 03;
  - storage blocked (a `localStorage` getter that throws): STO-04 … 07;
  - two tabs editing the same workspace: TAB-01 … 03;
  - reload: ID-09, AIR-11, EX-12.
- **Not performed:**
  - penetration testing of claude.ai or of the artifact sandbox;
  - a Content Security Policy review (the host controls it);
  - fuzzing;
  - dependency scanning (the app has no external libraries).

## 9. Not tested

| Area | Reason |
|---|---|
| Real Claude generate and AI review in the artifact | Blocked: the built-in browser is not signed in (section 7). |
| Migration of the owner's real stored data | It happens when the owner opens version 4539. It was tested only on seeded copies (MIG-01 … 08). |
| Full browser restart (quit and relaunch) | Not possible from this session. Page reload and tab close/reopen were tested. |
| Real screen reader (VoiceOver or NVDA) | Not available. Accessible names, dialog roles, `aria-invalid`, `role=alert` and focus return were checked in the DOM (UI-01 … 04, LC-17). |
| File downloads inside the artifact (Download CSV/JSON) | They need the artifact's download permission and would save files to your Mac. The copy-to-clipboard fallback was tested (BK-01, EX-11, RTM-19, RTM-21, REP-03). |
| Firefox, Safari, real phones and tablets | Only Chromium with emulated viewports (mouse input). |
| Keyboard-only walk-through of every screen | Only Escape, focus moving into the dialog and focus return were tested. |
| Scale beyond about 1,150 cases or a 600 KB backup | This was the largest workspace tested (BK-06). |

## 10. Limitations that remain

1. **Data lives in this browser's artifact storage only.** There is no sync between browsers or devices. Export a backup regularly.
2. **Claude's existing links now show as "Not confirmed".** After this update, coverage percentages drop until you confirm them: open a requirement in Traceability and use **Confirm all**.
3. **The migration renames duplicate IDs** in later copies and in the demo sample. Spreadsheets or Jira items exported earlier with the old IDs will not match. Each rename is in that requirement's History.
4. **IDs of replaced or deleted cases are not reused,** so numbering can have gaps. This is deliberate, so a number never points at two different cases over time.
5. **Requirement line IDs (REQ-001 …) follow the line position.** Edits are followed automatically, but heavy rewrites may not be followed. Start a line with your own ID (for example `FR-12:`) to fix it.
6. **Suggested links are keyword-based,** not semantic. A suggestion never counts as coverage until you accept it.
7. **The Evidence field stores a file name or reference only,** not the file.
8. **Two tabs:** the second tab to save locks itself and asks for a reload. Changes are not merged.
9. **Full or blocked storage:** work stays on the page only. The page warns you and asks you to export a backup.
10. **Mocked-AI tests prove only how the app handles Claude's answers,** not how good those answers are. Real-Claude behaviour is untested in this phase (section 7).

## 11. Detailed results

Columns: Test ID, Module, Scenario, Test data, Expected, Actual (shortened from the evidence file), Result, Evidence, Bug severity, Fix applied, Retest result.

### Automated (no AI involved) — 114 tests

| Test ID | Module | Scenario | Test data | Expected | Actual | Result | Evidence | Bug severity | Fix applied | Retest result |
|---|---|---|---|---|---|---|---|---|---|---|
| P9-MIG-01 | Data migration | Old workspace with the same Test Case IDs in 3 requirements opens in the new version | pre-Phase-9 build: RQ-001 sample (TC-LOGIN-001..012), RQ-002 (TC-LOGIN-001..003), RQ-003 duplicate of RQ-002 (TC-LOGIN-001..003) | All 18 case IDs unique across the workspace; a message lists the renamed IDs | 18 IDs, unique=true; message: Made 6 test case IDs unique across the workspace: RQ-003 TC-LOGIN-001 → TC-LOGIN-013, RQ-003 TC-LOGIN-002 → TC-LOGIN-014, RQ-003 TC-LOGIN-003 → TC-LOGIN-015, RQ-001 TC-LOGIN-001 → TC-LOGIN-016, RQ-00… | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-02 | Data migration | Which records keep their original IDs | Same as MIG-01 | User requirement created first (RQ-002) keeps TC-LOGIN-001..003; later copy RQ-003 and the demo sample get new numbers | RQ-002 TC-LOGIN-001,TC-LOGIN-002,TC-LOGIN-003; RQ-003 TC-LOGIN-013,TC-LOGIN-014,TC-LOGIN-015; RQ-001 renamed: TC-LOGIN-016,TC-LOGIN-017,TC-LOGIN-018… | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-03 | Data migration | No other case data changes during migration | All cases of RQ-001..003 | Every case field except the ID is identical before and after; requirement text identical; no case lost | 18 of 18 cases identical apart from the ID; 3 of 3 requirement texts identical | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-04 | Data migration | Renames are recorded in requirement history | RQ-001 and RQ-003 after migration | A "caseid" history entry per renamed case with old and new ID | RQ-001: 3 entries, RQ-003: 3 entries, e.g. {"at":1797056224060,"v":1,"kind":"caseid","from":"TC-LOGIN-003","to":"TC-LOGIN-015","why":"dup","f":0} | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-05 | Data migration | AI findings keep pointing to the right case and get permanent IDs | RQ-002 review with 2 findings (made by the old build, no finding IDs) | Findings keep case IDs TC-LOGIN-001/002 (RQ-002 kept them); each has a unique FND-nnnnn ID | [["FND-00001","TC-LOGIN-001"],["FND-00002","TC-LOGIN-002"]] | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-06 | Data migration | Execution history is unchanged and still resolves to the executed case | RUN-001 results #1 Pass and #2 Fail recorded for the sample TC-LOGIN-001 (old build) | Stored results byte-identical; the run row for that case shows its new ID with both results | ex identical=true; result #1 rec=RQ-001, recorded cid TC-LOGIN-001, case now TC-LOGIN-016 | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-07 | Data migration | Execution tab shows current IDs, no duplicates | RUN-001 after migration | 18 rows, 18 different case IDs; the executed case shows Fail (latest) under its new ID | 18 rows, unique=true, TC-LOGIN-016 row: TC-LOGIN-016RQ-001Sign in with a valid email and passwordREQ-001HighPositiveFail12 Dec 202 | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-MIG-08 | Data migration | Workspace counters are set from existing data | seq after migration | LIB.seq["TC-LOGIN-"] ≥ highest number in use; migration flag set; finding counter ≥ 2 | gid=1, seq={"TC-LOGIN-":18}, max in use 18, fseq=2 | Pass | qa-evidence-phase9/results/R-A-migration.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-ID-01 | Test Case IDs | Reload after migration renames nothing again | Workspace from P9-MIG | IDs and history identical after a reload (migration runs once) | gid=1; 18 IDs unchanged | Pass | qa-evidence-phase9/results/R-B-ids.json | – | – | – |
| P9-ID-04 | Test Case IDs | Duplicate a test case | TC-PAY-001 → Duplicate | Copy gets the next free ID TC-PAY-003 and a new internal key | TC-PAY-001, TC-PAY-003, TC-PAY-002 | Pass | qa-evidence-phase9/results/R-B-ids.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-ID-05 | Test Case IDs | Add a test case by hand | Add case | Gets TC-PAY-004, unique in the workspace | TC-PAY-001, TC-PAY-003, TC-PAY-002, TC-PAY-004 | Pass | qa-evidence-phase9/results/R-B-ids.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-ID-06 | Test Case IDs | Invalid and duplicate IDs are rejected on rename | TC-LOGIN-001 renamed to: empty, spaces, "TC LOGIN 9", "<b>x</b>", "-ABC", 41 chars, TC-LOGIN-004 (other requirement), tc-login-002 (same requirement, other letter case),… | Each rejected with a message and aria-invalid; the ID stays TC-LOGIN-001 | empty / rejected / true / Enter a test case ID. It stays TC-LOGIN-001. \| spaces only / rejected / true / Enter a test case ID. It stays TC-LOGIN-001. \| contains spaces / rejected / true / Use letters, numbers, dots, dashes or u… | Pass | qa-evidence-phase9/results/R-B-ids.json | – | – | – |
| P9-ID-07 | Test Case IDs | Rename a test case ID: links, findings and history follow | TC-LOGIN-001 (RQ-002, 1 AI finding) → LOGIN-RESET-01 | Case keeps its key and requirement links; the finding now names LOGIN-RESET-01; history records the change; the AI review is not marked outdated | err="", key kept=true, reqs=REQ-001, findings moved 1/1, history=true | Pass | qa-evidence-phase9/results/R-B-ids.json | – | – | – |
| P9-ID-08 | Test Case IDs | Undo a rename | Toast Undo right after P9-ID-07 | ID is TC-LOGIN-001 again, finding follows back | now TC-LOGIN-001 | Pass | qa-evidence-phase9/results/R-B-ids.json | – | – | – |
| P9-ID-09 | Test Case IDs | Renamed ID survives a page reload | Reload after renaming TC-LOGIN-001 to LOGIN-RESET-01 | ID, key and requirement links unchanged after reload | LOGIN-RESET-01 key=kmxk0vh4 reqs=REQ-001 | Pass | qa-evidence-phase9/results/R-B2-ids.json | – | – | – |
| P9-ID-10 | Test Case IDs | Rename an ID that already has execution results | LOGIN-RESET-01 with result in RUN-002 → LOGIN-RESET-02 | Run row shows LOGIN-RESET-02 with its result; the stored result keeps the ID it was run under (LOGIN-RESET-01) | row=LOGIN-RESET-02RQ-002Web case 1: sign in with valid email variant 1REQ-001MediumN; stored cid=LOGIN-RESET-01 | Pass | qa-evidence-phase9/results/R-B2-ids.json | – | – | – |
| P9-ID-11 | Requirement IDs | Change a library Requirement ID | RQ-002 → RESET-REQ (has cases, findings, a test run and results) | Case links and AI findings unchanged; Execution rows, RTM export and Reports show RESET-REQ | ws=RESET-REQ; links same; findings 2/2; exec rows with RESET-REQ: 3; chain first col: RESET-REQ; report mentions RESET-REQ: true | Pass | qa-evidence-phase9/results/R-B2-ids.json | – | – | – |
| P9-ID-12 | Test Case IDs | Duplicate a requirement with its cases | RESET-REQ (LOGIN-RESET-02, TC-LOGIN-002, TC-LOGIN-003) → Duplicate with cases | Copy gets new workspace-unique case IDs and keys; original IDs, keys and run results unchanged; history lists the new IDs | RQ-006: LOGIN-RESET-001, TC-LOGIN-023, TC-LOGIN-024; status: Duplicated RESET-REQ as RQ-006 with its 3 cases, renumbered LOGIN-RESET-001 to TC-LOGIN-024. | Pass | qa-evidence-phase9/results/R-B2-ids.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-RTM-02 | RTM | Confirm one link | Confirm TC-CPN-001 → REQ-001 | REQ-001 becomes Partly covered (confirmed Positive only); Confirmed coverage 25%; mapping reason says confirmed | Partly covered; 25% | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-02 | Pass (fresh-origin regression) |
| P9-RTM-03 | RTM | Incorrect mapping is flagged low confidence and not counted | Case "User uploads an avatar picture" linked to REQ-004 (discount amount) | Row shows "Low confidence" and a "shares no key terms" flag; it is not counted | TC-CPN-005User uploads an avatar pictureNegativeHighWebAI · ClaudeLow confidence: check itReason: Claude linked it when it wrote the caseShares no key terms with this requirement: check that it really | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-02 | Pass (fresh-origin regression) |
| P9-RTM-04 | RTM | Confirm all unconfirmed links of a requirement | REQ-004: 1 medium link + 1 low link | Only the medium link is confirmed; the low one still needs a separate check; REQ-004 counts as covered | TC-CPN-004 confirmed=true, TC-CPN-005 confirmed=false; REQ-004: Partly covered | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-02 | Pass (fresh-origin regression) |
| P9-RTM-05 | RTM | One test case maps to several requirements | Case 4 linked to REQ-001 and REQ-004 | Listed under both requirement rows | REQ-001: TC-CPN-001,TC-CPN-004 · REQ-004: TC-CPN-004,TC-CPN-005 | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-06 | RTM | One requirement maps to several test cases | REQ-001 | Two cases listed | TC-CPN-001, TC-CPN-004 | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-07 | RTM | Manual link from the test case | Link TC-CPN-002 to REQ-003 with the requirement buttons | Source Manual, confidence High (confirmed), reason "Linked by hand on the test case" | {"map":{"REQ-002":"ai","REQ-003":"manual"},"mr":{"REQ-003":{"why":"Linked by hand on the test case","at":1797056233742}}} | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-08 | RTM | Unlink and undo | Unlink TC-CPN-002 from REQ-003, then Undo | Link removed, then restored with its source and reason | after unlink: REQ-002; after undo: REQ-002,REQ-003 | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-09 | RTM | Reassign a case to another requirement line | Reassign TC-CPN-003 from REQ-003 to REQ-002 | Link moves to REQ-002 as a manual, confirmed link with reason "Reassigned by hand from REQ-003" | {"reqs":["REQ-002"],"map":{"REQ-002":"manual"},"mr":{"why":"Reassigned by hand from REQ-003","at":1797056234190}} | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-10 | RTM | Undo a reassignment | Toast Undo after P9-RTM-09 | Back to REQ-003 with the original source | {"reqs":["REQ-003"],"map":{"REQ-003":"ai"}} | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-11 | RTM | Suggest links for an orphan case | Orphan "Coupon field accepts a lowercase coupon code" | A suggestion to REQ-001 showing the shared terms; nothing linked yet | Suggested links to review (1)Auto-link matched these orphan cases to requirements by shared terms. A suggestion is not a link and does not count toward coverage until you accept it.TC-CPN-006Coupon fi | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-12 | RTM | Accept a suggestion | Accept the suggestion of P9-RTM-11 | Linked, confirmed, reason "Accepted suggestion: shares the terms …" | {"REQ-001":{"why":"Accepted suggestion: shares the terms apply, coupon, code, total","at":1797056234514}} | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-13 | RTM | Reject a suggestion | New orphan TC-CPN-007 suggested to REQ-002 → Reject → Suggest again | The rejected link (to REQ-002) is not suggested again; nothing is linked | suggested first=true; REQ-002 suggested again=false; now suggested: ["REQ-001"] | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-10 | Pass (fresh-origin regression) |
| P9-RTM-14 | RTM | Orphan cases | Case view, mapping filter "Orphan cases" | Only TC-CPN-007 listed, also in the orphan box | TC-CPN-007Coupon code validation message for an expired coup | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-15 | RTM | Uncovered requirement | Add line "Log every coupon use for audit." (REQ-005), filter Not covered | REQ-005 listed as Not covered | filter rows: REQ-005; status Not covered | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-02 | Pass (fresh-origin regression) |
| P9-RTM-16 | RTM | Filter "Not confirmed" | Status filter Not confirmed | Lists REQ-002 only: REQ-003 has a manual link from P9-RTM-07, which counts as confirmed | REQ-002 | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-02 | Pass (fresh-origin regression) |
| P9-RTM-17 | RTM | Requirement line IDs shift after an edit | Insert a new first line: REQ-001..005 become REQ-002..006 | Links follow their text (REQ-001→REQ-002 etc.); confirmation and mapping reason move with the link | TC-CPN-001: REQ-002 cf=true; TC-CPN-004: REQ-001,REQ-004 → REQ-002,REQ-005 | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-18 | RTM | Test Case ID rename shows in the RTM | Rename TC-CPN-001 → CPN-APPLY-5550 | REQ-002 row lists the new ID, link stays confirmed | CPN-APPLY-5550, TC-CPN-004, TC-CPN-006 | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-19 | RTM | RTM mapping export has the full chain | Copy mapping chain | 17 columns: Requirement ID, Requirement name, Version, line ID, line text, Test case ID, title, type, priority, platform, source, reason, confidence, confirmed, mapping … | header: Requirement ID \| Requirement name \| Version \| Requirement line ID \| Requirement line \| Test case ID \| Test case title \| Type \| Priority \| Platform \| Mapping source \| Mapping reason \| Confidence \| Confirmed \|… | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-20 | Security | Spreadsheet formula injection in exports | Case title =HYPERLINK("http://evil.example","click") | Exported cell starts with an apostrophe so Excel shows text, not a formula | "'=HYPERLINK(""http://evil.example"",""click"")" | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-05 | Pass (fresh-origin regression) |
| P9-RTM-21 | RTM | RTM summary export adds confirmation columns | Copy RTM | Header ends with Confirmed links, Links not confirmed, Mapping reasons, Requirement name | Req ID \| Requirement \| Test case IDs \| Cases \| Positive \| Negative \| Boundary \| Other \| Status \| Test case titles \| Types \| Priorities \| Platforms \| Mapping \| Mapping checks \| Confidence \| Cases to review \| Sourc… | Pass | qa-evidence-phase9/results/R-C-rtm.json | – | – | – |
| P9-RTM-22 | RTM | Rejected suggestions follow renumbered lines | TC-CPN rejected for the expired-coupon line (REQ-002), then a line is inserted above it (it becomes REQ-003) | The rejection now refers to REQ-003, the same text; REQ-002 (now the coupon-code line) is not blocked | ["TC-CPN-007\|REQ-003"] | Pass | qa-evidence-phase9/results/R-C-rtm.json | Major | P9-BUG-10 | Pass (fresh-origin regression) |
| P9-RTM-23 | RTM | Mapping reasons move with renumbered lines | Manual link TC-XTR-002 → REQ-001 (Alpha), then a new first line is inserted | Link now REQ-002 (Alpha) with reason "Linked by hand on the test case"; nothing left under the old ID | reqs REQ-002,REQ-003; mr {"REQ-002":{"why":"Linked by hand on the test case","at":1797056276339}} | Pass | qa-evidence-phase9/results/R-X-extra.json | Minor | P9-BUG-09 | Pass (fresh-origin regression) |
| P9-AIR-02 | AI review | Finding IDs are unique across the workspace | All findings in every requirement and in review history | No finding ID appears twice | 5 findings, 5 distinct: FND-00001, FND-00002, FND-00003, FND-00004, FND-00005 | Pass | qa-evidence-phase9/results/R-D-ai-review.json | Major | P9-BUG-03 | Pass (fresh-origin regression) |
| P9-AIR-10 | AI review | No Claude available | Run review in a page without Claude | Clear message; current findings unchanged | No AI review was run: it needs this page open in Claude. | Pass | qa-evidence-phase9/results/R-D-ai-review.json | – | – | – |
| P9-AIR-11 | AI review | Finding IDs stay the same after a reload | All finding IDs before and after reload | Identical list | 7 IDs before, 7 after, identical=true | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-03 | Pass (fresh-origin regression) |
| P9-LC-01 | Requirement lifecycle | New Requirement twice does not create records | Click New requirement twice | Library count unchanged; a temporary draft only; no storage key until text is typed | items 7 → 7; header Draft Not in the library yet; This is already a new, empty draft. Type or paste the requirement. | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | – | – | – |
| P9-LC-02 | Requirement lifecycle | Saving an empty draft is refused | Save with an empty requirement box | Message; no record | Nothing to save yet: type or paste a requirement first. Empty requirements are not saved to the library. | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | – | – | – |
| P9-LC-03 | Requirement lifecycle | Switching requirements never overwrites another one | Edit RQ-008, open RQ-009, edit it, open RQ-008 again | Each requirement keeps only its own edits | RQ-008: 3 lines, has its edit=true; RQ-009: has its edit=true, has A's edit=false | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | – | – | – |
| P9-LC-05 | Requirement lifecycle | Archive asks first and explains the impact | Archive RQ-008 (3 cases, 2 results in RUN-003) | Dialog names the case count, recorded results and AI review history, says nothing is deleted, and offers Move cases first… | Archive RQ-008? — Archiving hides RQ-008 "Switch test A: the user can export orders to CSV." from the library list, new test runs and the library-wide report. Nothing is deleted: its 3 test cases stay with it, 2 recorded results … | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-06 | Requirement lifecycle | Cancel keeps the requirement | Cancel in P9-LC-05 | Not archived | archived=false | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-07 | Requirement lifecycle | Move one case to another requirement, then archive | Archive RQ-008 → Move cases first… → choose only TC-SWA-001 → move to RQ-009 | Modal lists target requirements and the 3 cases; Move is disabled with none selected; the case moves with the same ID and key, without old links, marked Needs review; RQ… | modal n=3, targets=8, disabled when none=true; moved=TC-SWA-001 reqs=[] rv=true; RQ-008 cases=2, archived=true; Moved 1 test case from RQ-008 to RQ-009. They keep their IDs and execution history and are marked Needs review in RQ-… | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-08 | Requirement lifecycle | Execution history follows a moved case | After P9-LC-07, open RUN-003 | Row for TC-SWA-001 shows RQ-009, latest Fail with BUG-501, and "Moved from RQ-008"; stored results unchanged | TC-SWA-001RQ-009Web case 4: sign in with valid email variant 4Moved from RQ-008. Its results stay with this run.–MediumNegativeFail12 Dec 2026 · QA Tester · BUG-501Record resultRetestHistory (1) | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-09 | Requirement lifecycle | History records both sides of the move | History of RQ-008 and RQ-009 | "moveout" in RQ-008, "movein" in RQ-009 with the case ID | [{"at":1797056246111,"v":2,"kind":"moveout","to":"RQ-009","ids":["TC-SWA-001"],"why":"requirement archived"},{"at":1797056246111,"v":2,"kind":"movein","from":"RQ-008","ids":["TC-SWA-001"],"why":"requirement archived"}] | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-10 | Requirement lifecycle | Restore an archived requirement | Restore RQ-008 | Back in the library with its 2 cases | archived=false, cases=2 | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-11 | Requirement lifecycle | Delete explains the impact on cases, runs, reports and AI history | Delete RQ-008 | Dialog names test cases, versions, AI review data, run items and results kept, and that it leaves Traceability and reports; offers Move cases first…, Archive instead, De… | This permanently deletes RQ-008 "Switch test A: the user can export orders to CSV." from this browser: 2 test cases, 2 saved versions and its AI review data (0 findings). Execution keeps 2 run items in 1 test run and 1 recorded r… | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-12 | Requirement lifecycle | Move all cases, then delete | Delete RQ-008 → Move cases first… → all 2 cases to RQ-009 → confirm Delete | A final confirmation names the move; RQ-008 is deleted; all 3 of its former cases live in RQ-009 with their IDs; stored results unchanged | final dialog: Delete RQ-008 now? Moved 2 test cases from RQ-008 to RQ-009. They keep their IDs and execution history and are marked Needs review in RQ-00; RQ-008 exists=false; RQ-009 cases: TC-SWA-001, TC-SWA-002, TC-SWA-003 | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-13 | Requirement lifecycle | Execution still resolves cases after their requirement is deleted | Open RUN-003 after P9-LC-12 | All 3 cases resolve to RQ-009 (not "No longer in its requirement") | TC-SWA-001RQ-009Web case 4: sign in with valid email variant 4Moved fr \| TC-SWA-002RQ-009Web case 5: sign in with valid email variant 5Moved fr \| TC-SWA-003RQ-009Web case 6: sign in with valid email variant 6Moved fr | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-14 | Requirement lifecycle | Deleting a case with run results asks first | Delete TC-SWA-001 (in RUN-003 with 1 result) | Dialog explains runs keep the results; Cancel keeps the case | TC-SWA-001 is in 1 test run with 1 recorded result. The test runs keep those results as history, shown with the ID and title recorded when it was run. You can undo right after. | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-15 | Requirement lifecycle | Clear all cases asks first | Clear all in RQ-009 | Dialog with the count and impact; Cancel keeps all cases | Delete all 3 test cases? This removes every test case of RQ-009. The requirement text, its versions and the AI review history stay. Test runs keep 2 recorded results for these cases as history. You can undo right after. | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-16 | Requirement lifecycle | Move a single case from its detail panel | Move TC-SWA-002 to RQ-001 | Only that case is preselected and moved; it keeps its ID | preselected 1; status: Moved 1 test case from RQ-009 to RQ-001. They keep their IDs and execution history and are marked Needs review in RQ-001. | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-LC-17 | Accessibility | Move dialog closes with Escape | Escape in the move dialog | Dialog closes, nothing moved | hidden=true | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | Major | P9-BUG-07 | Pass (fresh-origin regression) |
| P9-GEN-05 | Generation | Invalid counts are refused | 0, 101, -5, 2.5, abc, empty, 1e3 | Each one is marked invalid with a message | "0": invalid=true "The smallest count is 1."; "101": invalid=true "The largest count is 100 per run. Use Add more cases after that."; "-5": invalid=true "The smallest count is 1."; "2.5": invalid=true "Enter a whole number from 1… | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-EX-01 | Execution | New run for one platform takes only that platform | Run for Android from RQ-011 (2 Web, 2 Android, 2 iOS cases), Select all | Run holds the 2 Android cases only | RUN-004: 2 items; from RQ-011: TC-G8267M-012,TC-G8267M-013; "Created RUN-004 with 2 cases." | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-02 | Execution | Fail needs an actual result | Record Fail with no actual result | Error message; nothing saved | "Describe the actual result: what happened when the case failed."; results 5→5 | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-03 | Execution | Blocked needs an actual result | Record Blocked with no actual result | Error; nothing saved | "Describe the actual result: what happened when the case was blocked." | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-04 | Execution | Tester name is required | Pass with tester " " | Error; nothing saved | "Enter the tester's name." | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-05 | Execution | Execution date cannot be in the future | Date 2026-12-15 | Error; nothing saved | "The execution date is in the future. Enter the date the case was run." | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-06 | Execution | Record a failed result with defect and evidence | Fail, actual result, BUG-900, evidence file name | Saved with all fields; row shows Fail and BUG-900 | "Saved result #6: Fail for TC-G8267M-012."; stored {"n":6,"cid":"TC-G8267M-012","status":"Fail","defect":"BUG-900","evidence":"logout-android14.png"} | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-07 | Execution | Retest adds a new result and keeps the old one | Retest TC-G8267M-012 → Pass | New result marked retest, pointing to the failed one; the failed result is byte-identical; latest status Pass | "Saved result #7: Pass for TC-G8267M-012."; new #7 retest=true prev=6; old unchanged=true | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-08 | Execution | Execution history lists every result | History of TC-G8267M-012 | Expands inline (aria-expanded=true) with both results, newest first, retest marker and BUG-900 | expanded=true; Result #7PassRetestExecuted 12 Dec 2026 · recorded 12 Dec 2026, 11:47TesterQA TesterDefectBUG-900Case at the timeTC-G8267M-012 · Web case 902: sign in with valid email variant 902Result #6FailExecuted 12 Dec 2026 ·… | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-09 | Execution | Run statistics | After: TC-G8267M-012 Fail → Pass (retest), TC-G8267M-013 Not applicable | Passed 1, Failed 0, Not applicable 1; Pass rate 100% (N/A left out); progress counts cases with any result | {"Cases":"2","Passed":"1","Failed":"0","Blocked":"0","Not run":"0","Not applicable":"1","Pass rate":"100%","Progress":"100%"} | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-10 | Execution | Editing a case later does not rewrite recorded results | Edit the title of TC-G8267M-012 after its results | Stored results keep the old title; the run row shows the current title | stored title "Web case 902: sign in with valid email variant 902" | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-11 | Execution | Copy run results for Excel | Copy for Excel on RUN-004 | Header plus one row per case with ID, status, defect | header: Run ID \| Run name \| Platform \| Environment \| Build version \| Requirement ID \| Test case ID \| Title \| Requirement lines \| Priority \| Type \| Latest status \| Results recorded \| Executed on \| Tester \| Defect \|… | Pass | qa-evidence-phase9/results/R-G-execution.json | – | – | – |
| P9-EX-12 | Execution | Results survive a page reload | Results from stage G, page reloaded | Same stored results (byte-identical) | 8 results before reload; identical after=true | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-REP-01 | Reports | All-requirements report sections | Scope: All requirements | 8 sections; coverage table has Not confirmed, Confirmed coverage and Linked incl. not confirmed | Requirement coverage \| Test case distribution \| Platform-wise coverage \| Execution summary \| Failed and blocked cases \| Defect references \| AI review findings \| Quality score trend // Requirement ID, Name, Version, Require… | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-REP-02 | Reports | Coverage rows match the library | All requirements scope | One row per requirement that is not archived | 10 rows, 10 active requirements (10 total) | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-REP-03 | Reports | Copy report for Excel | Copy for Excel | Every section title appears in the copied text | 3224 characters; 69 lines | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-REP-04 | Reports | This-requirement report | Scope: This requirement | Report names the current requirement only | Scope: RQ-011. Generated 12 Dec 2026, 11:47 from this browser's data. | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-BK-01 | Backup | Export a JSON backup (copy path) | Export JSON backup with no download permission available (local test page) | Valid JSON with every library requirement, every run and every result | 10 requirements, 4 runs, 8 results; 166381 characters; status "Backup of 10 requirements and 4 test runs ready." | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-BK-02 | Backup | Import rejects text that is not JSON | "{this is not json" | Error; nothing changed | Nothing to import: this text is not valid JSON. | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-BK-03 | Backup | Import rejects JSON that is not a backup | {"hello":"world"} | Error; nothing changed | Nothing to import: this is not a backup from this tool. A backup has an "items" list. | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-BK-04 | Backup | Import preview before anything is added | The backup from P9-BK-01 (every ID already in use) | Preview lists the requirements, says clashing test case IDs get new IDs; nothing stored yet | button "Import 10 requirements and 4 runs"; preview: What will be addedRQ-012 Login sign-in (sample) · 13 cases · Saved (was RQ-001: that ID is already used here, so it gets a new one) 13 test case IDs are already used here and g… | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | Major | P9-BUG-08 | Pass (fresh-origin regression) |
| P9-BK-05 | Backup | Import adds and never overwrites | Import the full backup into the same workspace | All 10 requirements added with new requirement IDs; every existing record byte-identical; existing runs and results unchanged | "Imported 10 requirements: RQ-012, RQ-013, RQ-014, RQ-015, RQ-016, RQ-017, RQ-018, RQ-019, RQ-020, RQ-021 and 4 test runs with 8 results."; items 10→20; originals identical=true | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | Major | P9-BUG-08 | Pass (fresh-origin regression) |
| P9-BK-06 | Backup | Imported case IDs are unique in the workspace | All case IDs after import | No duplicate test case ID (case-insensitive) | 310 case IDs, 310 distinct | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-BK-07 | Backup | Imported finding IDs are unique | All finding IDs after import | No duplicate FND ID | 14 findings, 14 distinct | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | Major | P9-BUG-03 | Pass (fresh-origin regression) |
| P9-BK-08 | Backup | Imported runs point to the imported cases | Every item of every imported run | Each item points to an imported record and finds its case by its new internal key | 4 runs, 85 items; all point to imported records=true; unresolved: none | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | Major | P9-BUG-08 | Pass (fresh-origin regression) |
| P9-BK-09 | Backup | Imported retest results keep their link to the earlier result | Retest results in the imported runs | prev points to the imported copy of the earlier result | 8 imported results, 1 retests, links ok=true | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | Major | P9-BUG-12 | Pass (fresh-origin regression) |
| P9-BK-10 | Backup | Imported run renders with its results | Open the last imported run | No "No longer in its requirement" rows; result counts shown | RUN-008 · Test run 4 · 12 Dec 2026Add casesCopy for ExcelDelete run PlatformAndroidEnvironment–Build version–TesterQA TesterCreated12 Dec 2026, 11:47 2Cases1Passed0Failed0Blocked0Not run1Not applicabl | Pass | qa-evidence-phase9/results/R-H-reports-backup.json | – | – | – |
| P9-SEC-03 | Security | Poisoned backup: preview | Hand-made backup with HTML in every field, __proto__/constructor keys, invalid IDs, wrong types, a non-object entry and a case list of numbers | Preview renders as text, names the invalid test case IDs and the skipped entries and run, and nothing runs | button "Import 1 requirement and 1 run"; What will be addedRQ-023 <img src=x onerror=window.__xss=2> · 2 cases · Saved (was <img src=x onerror=windo: that ID is already used here, so it gets a new one) 2 test case IDs have charac… | Pass | qa-evidence-phase9/results/R-I-security.json | Major | P9-BUG-04 | Pass (fresh-origin regression) |
| P9-SEC-04 | Security | Poisoned backup: nothing runs after import | Import P9-SEC-03 and open every view of the imported requirement and run | No payload runs; no inline handlers; no new scripts | "Imported 1 requirement: RQ-023 and 1 test run with 1 result. Skipped 2 without valid data."; __xss=undefined; handlers=0; scripts=0 | Pass | qa-evidence-phase9/results/R-I-security.json | Major | P9-BUG-04 | Pass (fresh-origin regression) |
| P9-SEC-05 | Security | Prototype pollution blocked | __proto__ and constructor.prototype keys at top level and inside data | Object.prototype unchanged; keys not stored | ({}).polluted=undefined; stored record mentions polluted=false | Pass | qa-evidence-phase9/results/R-I-security.json | Minor | P9-BUG-06 | Pass (fresh-origin regression) |
| P9-SEC-06 | Security | Invalid imported IDs and types are repaired | IDs "<img …>" and "TC 2 with spaces", steps with an object and null, priority "<i>High</i>", type "Weird", reqs as a string | IDs replaced by valid workspace-unique IDs with a history entry naming the old ID; steps are text; priority and type allowed values; findings follow the new IDs | ids TC-P-X-001,TC-P-X-002; history: TC 2 with spaces → TC-P-X-002, <img src=x onerror=w → TC-P-X-001; steps ["{\"a\":1}","<img src=x onerror=window.__xss=6>",""]; priority Medium,High; type Positive,Positive; findings 1:FND-00017… | Pass | qa-evidence-phase9/results/R-I-security.json | Major | P9-BUG-13 | Pass (fresh-origin regression) |
| P9-SEC-07 | Security | Poisoned runs are cleaned on import | Run with HTML ID and platform, result with HTML fields, a result with status "<b>Pass</b>", a run whose key is a number | Run ID becomes RUN-nnn and platform Web; invalid status and invalid run skipped; result numbers are numbers; items resolve to the imported cases | run RUN-010 Web, 2 items; results 18:Fail | Pass | qa-evidence-phase9/results/R-I-security.json | – | – | – |
| P9-SEC-08 | Security | Very large requirement text | 288,000 characters typed into the requirement box, then Save | Saved or a clear message; page stays responsive | 288000 characters; 249 ms to set and save; header RQ-024 Saved; status "New requirement started as a draft. It is added to the library when you save it or generate test cases." | Pass | qa-evidence-phase9/results/R-I-security.json | – | – | – |
| P9-SEC-09 | Security | Imported steps that are objects stay readable | Step {"action":"Click","target":"Save"} | Stored as JSON text, not "[object Object]" | ["{\"action\":\"Click\",\"target\":\"Save\"}","Plain step"] | Pass | qa-evidence-phase9/results/R-X-extra.json | Minor | P9-BUG-14 | Pass (fresh-origin regression) |
| P9-STO-01 | Storage | Browser storage full while editing | Storage filled to the quota (76 filler keys), then a case edit that adds 30,000 characters | No crash; a clear "storage is full" message; the edit stays on the page; the stored copy is not corrupted (still the old text) | full=true; error=null; message "Opened RQ-011. \| Not saved: browser storage is full. Export a backup, then delete requirements you no longer need."; stored text unchanged=true; page keeps the edit=true | Pass | qa-evidence-phase9/results/R-S-storage.json | – | – | – |
| P9-STO-02 | Storage | Recording a result while storage is full | Record Pass with storage full | Message says the result is kept on this page only and to export a backup; stored runs unchanged | Result #19 (Pass for TC-P-X-001) is kept on this page only: it could not be saved in this browser because storage is full. Export a backup before you close the page. | Pass | qa-evidence-phase9/results/R-S-storage.json | – | – | – |
| P9-STO-03 | Storage | Saving resumes after space is freed | Remove the filler keys, edit again | Both edits saved; message cleared | stored: grown text saved=true, title "Web case 901: sign in with valid email variant 901 (after space freed)"; header "Saved in this browser · 11:47" | Pass | qa-evidence-phase9/results/R-S-storage.json | – | – | – |
| P9-STO-04 | Storage | Browser blocks storage | Page where reading localStorage throws SecurityError | Page loads with the sample; a message says nothing is saved and to export a backup | \| Not saved: this browser blocks local storage here. Export a backup before you close the page. | Pass | qa-evidence-phase9/results/S2-nostore.json | – | – | – |
| P9-STO-06 | Storage | Recording a result when storage is blocked | New run, Pass for the first case | Saved on the page with a message that it is not stored and to export a backup | Result #1 (Pass for TC-LOGIN-001) is kept on this page only: it could not be saved in this browser because storage is blocked. Export a backup before you close the page. | Pass | qa-evidence-phase9/results/S2-nostore.json | – | – | – |
| P9-STO-07 | Storage | Backup still works when storage is blocked | Export JSON backup | Backup holds the in-memory requirement, its 3 cases, the run and the result | 2 requirement(s), 1 run(s), 1 result(s) | Pass | qa-evidence-phase9/results/S2-nostore.json | – | – | – |
| P9-TAB-01 | Storage | Two tabs: the other tab changed the workspace | Tab 1 and tab 2 open on the same requirement; tab 2 renames case TC-GEN-063 | Tab 1 shows "changed in another tab… reload" | This workspace was changed in another tab or window. To avoid overwriting those changes, nothing more is saved here. Reload the page to continue with the latest data. \| Not saved: this workspace was changed in another tab or win… | Pass | qa-evidence-phase9/results/T-tabs.json | – | – | – |
| P9-TAB-02 | Storage | Two tabs: the stale tab cannot overwrite | After P9-TAB-01, tab 1 changes the priority of the same case | Stored record keeps tab 2's title and is not overwritten by tab 1 | stored title "Changed in tab 2", priority High; tab 1 header "Not saved: this workspace was changed in another tab or window. To avoid overwriting those changes, nothing more is saved here. Reload the page to continue with the la… | Pass | qa-evidence-phase9/results/T-tabs.json | – | – | – |
| P9-TAB-03 | Storage | Reload after the other tab changed data | Reload tab 1, then edit | Tab 1 shows tab 2's title; the lock is gone; the new edit is saved | title after reload "Changed in tab 2"; stored priority Medium; header "Saved in this browser · 11:46" | Pass | qa-evidence-phase9/results/T2-tabs.json | – | – | – |
| P9-UI-01@1024 | Accessibility | Every visible control has an accessible name | Case detail (with the new Test case ID field and Move button), RTM row with reassign, AI review, Execution, Reports, Library at width 1024px | No unnamed input, select, textarea or button | 0 unnamed controls | Pass | qa-evidence-phase9/results/R-J-ui-1024.json | – | – | – |
| P9-UI-01@768 | Accessibility | Every visible control has an accessible name | Case detail (with the new Test case ID field and Move button), RTM row with reassign, AI review, Execution, Reports, Library at width 768px | No unnamed input, select, textarea or button | 0 unnamed controls | Pass | qa-evidence-phase9/results/R-J-ui-768.json | – | – | – |
| P9-UI-01@375 | Accessibility | Every visible control has an accessible name | Case detail (with the new Test case ID field and Move button), RTM row with reassign, AI review, Execution, Reports, Library at width 375px | No unnamed input, select, textarea or button | 0 unnamed controls | Pass | qa-evidence-phase9/results/R-J-ui-375.json | – | – | – |
| P9-UI-02@1024 | Accessibility | Dialogs are announced as dialogs | All 8 dialogs incl. the new Move dialog | role=dialog or alertdialog, aria-modal=true, a label | #cfm:alertdialog:true:true #mvm:dialog:true:true #exm:dialog:true:true #runm:dialog:true:true #fixm:dialog:true:true #hism:dialog:true:true #impm:dialog:true:true #modal:dialog:true:true | Pass | qa-evidence-phase9/results/R-J-ui-1024.json | – | – | – |
| P9-UI-02@768 | Accessibility | Dialogs are announced as dialogs | All 8 dialogs incl. the new Move dialog | role=dialog or alertdialog, aria-modal=true, a label | #cfm:alertdialog:true:true #mvm:dialog:true:true #exm:dialog:true:true #runm:dialog:true:true #fixm:dialog:true:true #hism:dialog:true:true #impm:dialog:true:true #modal:dialog:true:true | Pass | qa-evidence-phase9/results/R-J-ui-768.json | – | – | – |
| P9-UI-02@375 | Accessibility | Dialogs are announced as dialogs | All 8 dialogs incl. the new Move dialog | role=dialog or alertdialog, aria-modal=true, a label | #cfm:alertdialog:true:true #mvm:dialog:true:true #exm:dialog:true:true #runm:dialog:true:true #fixm:dialog:true:true #hism:dialog:true:true #impm:dialog:true:true #modal:dialog:true:true | Pass | qa-evidence-phase9/results/R-J-ui-375.json | – | – | – |
| P9-UI-03@1024 | Accessibility | Move dialog focus handling | Open Move… from a case, then Escape | Focus moves into the dialog; Escape closes it and returns focus to the Move button | focus in dialog=true (mv-to); returned=true | Pass | qa-evidence-phase9/results/R-J-ui-1024.json | – | – | – |
| P9-UI-03@768 | Accessibility | Move dialog focus handling | Open Move… from a case, then Escape | Focus moves into the dialog; Escape closes it and returns focus to the Move button | focus in dialog=true (mv-to); returned=true | Pass | qa-evidence-phase9/results/R-J-ui-768.json | – | – | – |
| P9-UI-03@375 | Accessibility | Move dialog focus handling | Open Move… from a case, then Escape | Focus moves into the dialog; Escape closes it and returns focus to the Move button | focus in dialog=true (mv-to); returned=true | Pass | qa-evidence-phase9/results/R-J-ui-375.json | – | – | – |
| P9-UI-04@1024 | Accessibility | Invalid Test case ID is announced | Type "bad id" in the ID field | aria-invalid=true, error has role=alert and is linked with aria-describedby; stored ID unchanged | aria-invalid=true; error "Use letters, numbers, dots, dashes or underscores (up to 40), starting with a letter or number. It stays CPN-APPLY-5550." role=alert; describedby="cide-kmxk0vrtnusotln" | Pass | qa-evidence-phase9/results/R-J-ui-1024.json | – | – | – |
| P9-UI-04@768 | Accessibility | Invalid Test case ID is announced | Type "bad id" in the ID field | aria-invalid=true, error has role=alert and is linked with aria-describedby; stored ID unchanged | aria-invalid=true; error "Use letters, numbers, dots, dashes or underscores (up to 40), starting with a letter or number. It stays CPN-APPLY-5550." role=alert; describedby="cide-kmxk0vrtnusotln" | Pass | qa-evidence-phase9/results/R-J-ui-768.json | – | – | – |
| P9-UI-04@375 | Accessibility | Invalid Test case ID is announced | Type "bad id" in the ID field | aria-invalid=true, error has role=alert and is linked with aria-describedby; stored ID unchanged | aria-invalid=true; error "Use letters, numbers, dots, dashes or underscores (up to 40), starting with a letter or number. It stays CPN-APPLY-5550." role=alert; describedby="cide-kmxk0vrtnusotln" | Pass | qa-evidence-phase9/results/R-J-ui-375.json | – | – | – |

### Mocked AI (window.claude replaced by a test double) — 24 tests

| Test ID | Module | Scenario | Test data | Expected | Actual | Result | Evidence | Bug severity | Fix applied | Retest result |
|---|---|---|---|---|---|---|---|---|---|---|
| P9-ID-02 | Test Case IDs | Generate cases in a new requirement whose module prefix is already used | RQ-004, module LOGIN, 4 cases (mocked Claude) | New IDs continue after the highest TC-LOGIN number and clash with no other requirement | RQ-004: TC-LOGIN-019, TC-LOGIN-020, TC-LOGIN-021, TC-LOGIN-022; workspace unique=true | Pass | qa-evidence-phase9/results/R-B-ids.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-ID-03 | Test Case IDs | New module prefix starts its own sequence | Module PAY, 2 cases (mocked Claude) | TC-PAY-001, TC-PAY-002 | TC-PAY-001, TC-PAY-002 | Pass | qa-evidence-phase9/results/R-B-ids.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-RTM-01 | RTM | Links Claude added are not confirmed coverage | 4 requirement lines, 6 generated cases, all links from Claude (mocked) | Every line "Not confirmed"; Confirmed coverage 0%; Linked 100%; tab badge 0% | statuses: Not confirmed \| Not confirmed \| Not confirmed \| Not confirmed; KPIs: {"Confirmed coverage":"0%","Linked, incl. not confirmed":"100%","Scenario coverage":"29%","Requirements":"4","Fully covered":"0","Partly covered":"… | Pass | qa-evidence-phase9/results/R-C-rtm.json; screenshots/phase9/01-rtm-confirmed-coverage-desktop.jpg | Major | P9-BUG-02 | Pass (fresh-origin regression) |
| P9-AIR-01 | AI review | Every finding has a permanent finding ID and all details | Mocked Claude answer with 3 findings (case, case, requirement-level) | 3 findings, each FND-nnnnn unique; card shows ID, severity, category, test case, requirement, issue, reason, suggested correction | AI review done: 3 findings.; FND-00003 Major TC-CPN-002 REQ-003 Expected result \| FND-00004 Minor TC-CPN-003 REQ-004 Steps \| FND-00005 Critical (requirement) REQ-005 Coverage | Pass | qa-evidence-phase9/results/R-D-ai-review.json | Major | P9-BUG-03 | Pass (fresh-origin regression) |
| P9-AIR-03 | AI review | Apply a suggested fix only after a before/after preview | Finding FND-00003 with a replacement for Expected result | Preview shows current and new text with the finding ID; Cancel changes nothing; Apply changes the case and marks the finding resolved | preview: "FND-00003. Expected result will be replaced as shown below. You can undo it right after." old="Message: This coupon has expired" new="Message "This coupon has expired" is shown and the"; after cancel unchanged=true; aft… | Pass | qa-evidence-phase9/results/R-D-ai-review.json | – | – | – |
| P9-AIR-04 | AI review | Undo an applied fix | Toast Undo after P9-AIR-03 | Case text restored and the finding is open again | expected restored=true; status=open | Pass | qa-evidence-phase9/results/R-D-ai-review.json | – | – | – |
| P9-AIR-05 | AI review | Ignore, reopen, resolve, reopen | Finding FND-00004 | Status goes ignored → open → resolved → open; case text untouched | ignored → open → resolved → open | Pass | qa-evidence-phase9/results/R-D-ai-review.json | – | – | – |
| P9-AIR-06 | AI review | Editing a reviewed case makes its findings stale | Edit the title of TC-CPN-003 | Its finding says "Case changed after review"; meta counts it; a "Re-review 1 changed case" button appears | label="Case changed after review"; meta="Review #1: full review 12 Dec 2026, 11:47. Cases reviewed in their current form: 6 of 7. Added or changed since: 1."; button="Re-review 1 changed case" | Pass | qa-evidence-phase9/results/R-D-ai-review.json | – | – | – |
| P9-AIR-07 | AI review | Re-review only the changed case | Re-review with mocked Claude returning 1 finding for TC-CPN-003 | Prompt sends only that case; new finding gets a new FND ID; the old one is marked superseded and keeps its status; history lists Re-review #2 | new FND-00006 for TC-CPN-003; old FND-00004 sup=2 status=open; history has Re-review #2=true | Pass | qa-evidence-phase9/results/R-D-ai-review.json | Major | P9-BUG-03 | Pass (fresh-origin regression) |
| P9-AIR-08 | AI review | A full re-review keeps the previous review in history | Full review again (mocked) | Review #3 is current; the earlier review with its 4 findings and their IDs is in history; new finding ID differs from all earlier ones | current review #3: FND-00007; history review findings: FND-00003,FND-00004,FND-00005,FND-00006 | Pass | qa-evidence-phase9/results/R-D-ai-review.json | Major | P9-BUG-03 | Pass (fresh-origin regression) |
| P9-AIR-09 | AI review | Copied review text names the finding IDs | Copy findings | Each line starts with its FND ID | AI review by Claude, 12/12/2026, 11:47:17 / - FND-00007 [Minor] [Open] Test case: CPN-APPLY-5550; Requirement: REQ-002; Priority / Issue: Priority looks low for a payment path. | Pass | qa-evidence-phase9/results/R-D-ai-review.json | – | – | – |
| P9-LC-04 | Requirement lifecycle | Cannot switch while Claude is writing | Open RQ-009 from the library while generation runs (mocked, slow) | Stays on RQ-008 with a message | header RQ-008; message "Wait until Claude finishes, or press Stop first." | Pass | qa-evidence-phase9/results/R-E-lifecycle.json | – | – | – |
| P9-LC-18 | Requirement lifecycle | Requirement box is locked while Claude writes | Generate (mocked, slow), then Stop | While writing: requirement text and module read-only, platform boxes disabled; after Stop: editable again | while writing {"req":true,"prefix":true,"pfs":true}; after Stop {"req":false,"prefix":false,"pfs":false} | Pass | qa-evidence-phase9/results/T0-lock.json | Major | P9-BUG-15 | Pass (after fix) |
| P9-GEN-01 | Generation | Exactly 1 case | Count 1, Web, mocked Claude returns what is asked | 1 case, ID TC-G8267-001 (new module), one request | 1 case(s) TC-G8267-001; 1 request; "Wrote 1 case." | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-GEN-02 | Generation | Exactly 10 cases, replacing the old ones | Count 10 → Replace | 10 cases, one request, IDs unique in the workspace | 10 cases, 1 request, unique=true; "Wrote 10 cases." | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-GEN-03 | Generation | Exactly 50 cases in batches | Count 50 → Replace | 50 cases in 2 requests of 25 (second says "part 2 of 2"), IDs unique | 50 cases, 2 requests, unique=true | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-GEN-04 | Generation | Exactly 100 cases (maximum) | Count 100 → Replace | 100 cases in 4 requests; IDs unique in the whole workspace | 100 cases, 4 requests, first TC-G8267-062, last TC-G8267-161, workspace unique=true | Pass | qa-evidence-phase9/results/R-F-generation.json | Critical | P9-BUG-01 | Pass (fresh-origin regression) |
| P9-GEN-06 | Generation | Generate is blocked with an invalid count | Count 0 → Generate | No request to Claude; message asks for 1 to 100; cases unchanged | requests 0→0; "Enter a number of cases from 1 to 100 first." | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-GEN-07 | Generation | Add more cases keeps existing ones | 100 cases, count 10, Add more cases | 110 cases; the 100 originals unchanged; the prompt lists existing titles so they are not repeated; new IDs continue | 110 cases; originals kept=true; last TC-G8267-171; status "Added 10 cases." | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-GEN-08 | Generation | Multi-platform generation | Web + Android + iOS, count 3 | 3 cases per platform (9), each tagged with its platform, one request per platform naming it, IDs unique | [["Web",3],["Android",3],["iOS",3]]; 3 requests | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-GEN-09 | Generation | Claude returns fewer, duplicate or malformed cases | Count 5 per platform; mocked answer per platform: 2 copies of the same case, a non-JSON line, an array, 1 more case | Duplicate and malformed lines skipped; 2 cases kept per platform; message says fewer cases came back than asked | Web cases 2; status "Wrote 6 cases of the 15 asked (Web 2 of 5, Android 2 of 5, iOS 2 of 5). Skipped 3 that repeated an existing case." | Pass | qa-evidence-phase9/results/R-F-generation.json | – | – | – |
| P9-SEC-01 | Security | Stored XSS through every text field | img onerror, svg onload and </textarea><script> payloads in the requirement, module-generated case fields (title, type, priority, preconditions, steps, data, expected, G… | No payload runs; no element with an inline event handler; no new script element | __xss=undefined; inline-handler elements=0; new scripts=0; javascript: links=0; fix preview shows text=true | Pass | qa-evidence-phase9/results/R-I-security.json | – | – | – |
| P9-SEC-02 | Security | Invalid values from Claude are normalised | Type "Positive<img…>", priority "<b>High</b><img…>", link "<img…>" from mocked Claude | Type and priority fall back to allowed values; the bad link is dropped | TC-XSS-001: Positive/Medium/REQ-001; TC-XSS-002: Positive/High/REQ-001; TC-XSS-003: Positive/High/REQ-001 | Pass | qa-evidence-phase9/results/R-I-security.json | – | – | – |
| P9-STO-05 | Storage | Work continues in memory when storage is blocked | New requirement, generate 3 (mocked Claude) | 3 cases on the page; header says they are not saved; no script errors | rows=3; header "RQ-002 Not saved: this browser blocks local storage here. Export a backup before you close the page."; status "Wrote 3 cases."; errors [] | Pass | qa-evidence-phase9/results/S2-nostore.json | – | – | – |

### Visual and layout (measured in the browser, plus screenshots) — 6 tests

| Test ID | Module | Scenario | Test data | Expected | Actual | Result | Evidence | Bug severity | Fix applied | Retest result |
|---|---|---|---|---|---|---|---|---|---|---|
| P9-UI-05@1024 | Compatibility | No sideways scrolling at this width | All 6 tabs at 1024px | Page width never exceeds the window | no overflow on any tab | Pass | qa-evidence-phase9/results/R-J-ui-1024.json | Minor | P9-BUG-16 | Pass (fresh-origin regression) |
| P9-UI-05@768 | Compatibility | No sideways scrolling at this width | All 6 tabs at 768px | Page width never exceeds the window | no overflow on any tab | Pass | qa-evidence-phase9/results/R-J-ui-768.json | Minor | P9-BUG-16 | Pass (fresh-origin regression) |
| P9-UI-05@375 | Compatibility | No sideways scrolling at this width | All 6 tabs at 375px | Page width never exceeds the window | no overflow on any tab | Pass | qa-evidence-phase9/results/R-J-ui-375.json; screenshots/phase9/03…, 04 (before), 05 (after) | Minor | P9-BUG-16, P9-BUG-17 | Pass (fresh-origin regression) |
| P9-UI-06@1024 | Compatibility | RTM KPI tiles fit | RTM KPIs at 1024px | All 13 tiles visible without clipped text | 13 tiles; clipped: none | Pass | qa-evidence-phase9/results/R-J-ui-1024.json; screenshots/phase9/06-rtm-light-mode.jpg | – | – | – |
| P9-UI-06@768 | Compatibility | RTM KPI tiles fit | RTM KPIs at 768px | All 13 tiles visible without clipped text | 13 tiles; clipped: none | Pass | qa-evidence-phase9/results/R-J-ui-768.json; screenshots/phase9/02-rtm-tablet-768.jpg | – | – | – |
| P9-UI-06@375 | Compatibility | RTM KPI tiles fit | RTM KPIs at 375px | All 13 tiles visible without clipped text | 13 tiles; clipped: none | Pass | qa-evidence-phase9/results/R-J-ui-375.json | – | – | – |