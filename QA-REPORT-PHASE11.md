# QA Report: Phase 11, Fix Group 1: Critical Data Integrity

**Product:** Test case generator, a Claude artifact
**Artifact:** https://claude.ai/artifact/1TDpASDHf3ZyhWMTJAZaAp (private to its owner)
**Versions:**
- Before: Phase 10, `1797063768-d60c`. SHA-256 `1928c12f…bec92`, 296,415 bytes. This is the build the QA audit tested.
- After: Phase 11, published as **`1797073957-7a90`** on 12 Dec 2026. SHA-256 `47a33092bc620f2a9139bbfa059a7f0693bcdd8b83fb41204118358ac70b19b9`, 307,375 bytes. The published file's SHA-256 matches the local `index.html`.

**Scope:** BUG-02, BUG-03 and BUG-05 from `QA-AUDIT-REPORT.md`. BUG-01, BUG-04 and BUG-06 were not touched. No other feature or UI was changed.

## 1. Read this first

| Kind of test | Count | Result | How it was run |
|---|---|---|---|
| New Phase 11 tests (automated, no AI) | 20 | **20 pass** | `p11.js` runs in `harness.html`, a page with no app code. It loads the real app in iframes, writes damaged or missing data into browser storage, loads the app, clicks through the recovery options and compares storage key by key. |
| Existing regression, Phase 9 + Phase 10 suites | 217 | **217 pass** | Same scripts and run order as the audit: 167 automated, 44 mocked AI, 6 visual layout. |
| QA audit tests | 91 | **81 pass, 10 fail** | Was 78 / 13 in the audit. The 3 tests for these bugs now pass. The 10 that still fail are the bugs and limits outside this group; section 5.3 lists them. |
| Screenshots of the new messages | 3 | Checked by eye | Load dialog, Execution banner and Library notice, at 1024 px. They are not counted above. |
| **Real Claude, real artifact storage** | 0 | **Not tested** | No sign-in took place, so the published artifact was only checked by file hash. |

- "Pass" means the test was **executed** and its check succeeded. Nothing is marked Pass from reading the code.
- The final runs of all three groups happened **after the last code change**, on the same file that was published.
- The P11 suite had 4 earlier runs with failures. Section 5.4 lists them and what each one changed. Those runs are kept in `qa-evidence-phase11/results-earlier-runs/`.
- Evidence is in `qa-evidence-phase11/`:
  - `results/`: the final run, one JSON file per stage.
  - `results-earlier-runs/`: P11 runs 1–4.
  - `tests/`: `p11.js`, the test pages, the server and the later patch scripts.
  - `screenshots/`
  - `index-phase10-to-phase11.diff.txt`: every change to the app, 28 change blocks.

## 2. Root cause of each bug

All three bugs had the same cause: when stored data **could not be read**, the app treated it the same way as data that **did not exist**, and the next save overwrote it.

### BUG-02: an unreadable library index

1. `libRead()` returned `null` both when `tcg.lib.v1` was missing and when it held text that could not be parsed.
2. `start()` read `null` as "first visit". It created a new library holding only the sample, with ID `RQ-001`, and saved it with `libWrite()`, over the damaged index.
3. In the same first-visit path, `save()` wrote the sample over the record `tcg.rec.RQ-001`.
4. Every other requirement record stayed in storage, but nothing listed it any more. The app said "Saved" and gave no warning.

### BUG-03: an unreadable test-run store

1. `runsGet()` turned unreadable text, or JSON whose `runs` or `ex` was not a list, into an empty store `{runs:[],ex:[]}`. It set no flag and showed no message.
2. Execution then showed "No test runs yet".
3. The next `saveRuns()`, for example after creating a run, wrote that empty store plus the new run over `tcg.runs.v1`. Every earlier run and result was lost.

### BUG-05: an unreadable record of the open requirement

1. When `recRead(id)` returned `null` for the requirement that was open last time, `start()` opened it as an empty requirement (`blank()`).
2. `lastJson` was taken before `save()` added `S.meta0`. The JSON therefore looked changed, and the empty requirement was written over the damaged record during load, before the user did anything.
3. **Already correct, so left unchanged:**
   - Every other path that writes a record already refuses when `recRead` returns `null`: `metaApply`, `moveCases`, `logRec`, `recData`, `migLib`, `migGid` and `openRec`.
   - Opening a damaged requirement from the library was already refused: "Couldn't open X: its saved data is missing or damaged."

## 3. Files and functions modified

**Only `index.html` was changed.** The full list of changes is in `qa-evidence-phase11/index-phase10-to-phase11.diff.txt`.

| Area | Name | Change |
|---|---|---|
| CSS | `.badn` | New: lays out a notice with its buttons. Used by the two new notices only. |
| Markup, Library panel | `#lib-bad`, `#lib-bad-t`, `#lib-bad-copy`, `#lib-bad-del` | New notice "Damaged data kept in this browser", with **Copy damaged data** and **Delete kept copies**. Hidden unless a kept copy exists. |
| Markup, Execution | `#ex-bad`, `#ex-bad-t`, `#ex-bad-copy`, `#ex-bad-keep` | New banner shown while the test runs are held, with **Copy damaged data** and **Keep a copy and start a new list**. |
| State | `runsHold`, `libHold`, `BAD` | New. They record whether the run store or the library index is held, and the messages to show at load. |
| Library index | `libRead` → `libFrom` + `libRead` | Split, so the rebuild can use the same field checks. Behaviour is unchanged for valid data. |
| Library index | `libWrite` | Writes nothing while `libHold` is set. |
| Recovery helpers (new) | `storeKeys`, `recIds`, `badKeys`, `keepBad`, `badInfo`, `badText` | Find saved records. Keep a copy of damaged text under `tcg.bad.<key>.<time>`; an identical copy is never stored twice. Describe the copies. Build the text that **Copy damaged data** copies. |
| Rebuild (new) | `libSalvage`, `libRebuild`, `libAttach`, `libItemOf`, `fseqMax`, `runRids`, `ridGuess` | Rebuild the index from the saved records. Keep every entry that can still be read from the damaged index. Choose requirement IDs. Keep the finding number counter above every finding already stored. Details in section 4. |
| Recovery UI (new) | `renderBad`, `badWarn` | The Library notice, and the dialog shown at load. |
| Test runs | `runsGet` | Unreadable or wrong-shaped data is **held**: it is not replaced, and it is reported. |
| Test runs | `saveRuns` | Refuses while the store is held, with a "not saved" reason. |
| Execution | `renderEx` | Shows or hides the banner, and shows the new "not saved" message. |
| Execution messages | `createRun`, `saveEx` | While the store is held, "could not be saved" now says why, and tells the user to choose an option. |
| Library | `renderLib` | Calls `renderBad()`. |
| Import | `impApply` | Requirements import as before. If the run store is held, the result message says the test runs are not saved yet. |
| Load | `start` | Detects a damaged or missing index, orphan records and a damaged open record, as described in section 4. Status line and dialog. |
| Listeners | four new buttons | Copy (in two places), Delete kept copies (asks for confirmation first), Keep a copy and start a new list. |

## 4. How the fix works

**Rule applied everywhere:** stored data that cannot be read is never overwritten unless one of these is true first:

- a copy of it is kept, or
- the user chose an option.

### BUG-02: the library index

**When the index is unreadable, or missing while requirement records exist:**

1. **Keep a copy of the damaged text** under `tcg.bad.tcg.lib.v1.<time>`. If browser storage is full and the copy cannot be written, the index is **held** (`libHold`): the damaged text stays as it is, and the dialog says the rebuilt index is not saved yet.
2. **Rebuild from the records.** Every `tcg.rec.*` record goes back into the library. No record is written.
3. **Salvage what is still readable.** Each complete entry left in the damaged text keeps its ID, title, status, archived state and dates. With 60% of the index left, 12 of 12 complete entries were salvaged (P11-04).
4. **Requirement ID for entries that could not be salvaged.** The most recent of these three pieces of evidence wins:
   - the record's own key, if it is not an internal `rk-` key;
   - the last ID change in the record's change log;
   - the ID last recorded for it in a test run or result.

   Evidence older than the record's last import is ignored, because import can renumber IDs. Without usable evidence, the requirement gets a new ID. New IDs are numbered after every `RQ-` number still visible in the damaged text, its `next` counter and the test runs. So an ID that execution history shows for one requirement is never given to another one (P11-04, P11-19).
5. **Keep the counters safe.** The finding number counter is raised above every finding ID stored in any record, so new AI findings cannot reuse an old ID. The case ID counters are salvaged when they can be read. Case IDs were already checked for duplicates.
6. **Tell the user**, both in a dialog and in the status line. The dialog says:
   - how many requirements were found;
   - that nothing was deleted;
   - to check IDs, titles and archived requirements;
   - where the copy is kept;
   - that backups do not include damaged data.
7. **No records at all and the index damaged:** a new library with the sample is started. Its message says so, and the damaged index is kept as a copy (P11-06).

**When the index is readable** but some saved records are not in it: they are added back the same way, with a message (P11-14). Before the fix they were never listed again.

### BUG-03: the test-run store

1. **Unreadable or wrong-shaped data is held.** "Wrong shape" means `runs` or `ex` is not a list. The data is left exactly as it is, and `saveRuns()` saves nothing.
2. **The user is told in three places:**
   - the load dialog;
   - the Execution banner;
   - a specific message on every action that would have saved, for example "Created RUN-001 with 12 cases. It is not saved yet, because the saved test runs couldn't be read: choose an option above."
3. **Two options:**
   - **Copy damaged data:** copies the raw text, with a header, so it can be repaired elsewhere.
   - **Keep a copy and start a new list:** first stores the raw text under `tcg.bad.tcg.runs.v1.<time>`. Only after that copy succeeds is the new list saved, together with any run created while the store was held. If the copy cannot be stored because storage is full, nothing changes and the user is told (P11-17).
4. **Import** of a backup while the store is held: the requirements are imported, the test runs are not saved, and the result message says why (P11-10).

### BUG-05: the record of the open requirement

1. If that record exists but cannot be read, it is **not opened and not written**.
2. A copy is kept, and the next readable requirement that is not archived is opened. If there is none, a new draft is started.
3. The dialog and the status line name the requirement and say that it was left unchanged.
4. It stays in the library. Opening it from there is still refused, with the existing message.
5. A record that is **missing** (no data at all) keeps the old behaviour: it opens empty, with "Couldn't read the saved data for X, so it opened empty" (P11-13).

### Kept copies

- They are listed in the Library notice with what they are and when they were kept.
- **Copy damaged data** copies all of them.
- **Delete kept copies** asks first. It says the deletion is permanent and cannot be undone, and suggests copying first. Then it removes only the `tcg.bad.*` keys (P11-18).

### Backup and restore compatibility

- The backup format is unchanged.
- A backup made after a rebuild restored all 21 requirements, 3 runs and 9 results, with equal result statuses (P11-15).
- The old backup round trip test also passed (AUD-INT-11, P10-B1…B3, R-H).
- Kept damaged copies are **not** put into backups. The dialog and the notice both say so.

## 5. Before and after

### 5.1 Behaviour

| Situation | Before (Phase 10, audit evidence) | After (Phase 11, executed) |
|---|---|---|
| Library index unreadable, 18–21 requirements saved | Library showed 1 requirement (the sample). Index and `RQ-001` record overwritten. Status "Saved". 17 records not listed (AUD-INT-05). | All 21 listed. No record changed. Copy of the damaged index kept. Dialog and status "Couldn't read the library index: rebuilt it from 21 saved requirements. Nothing was deleted." (P11-02, AUD-INT-05) |
| Index cut part-way | Same as above. | Complete entries keep ID, title and archived state (12/12). New IDs are numbered after every ID left in the damaged text (P11-04). |
| Index missing, records present | Treated as a first visit, same loss. | Rebuilt with the message "The library index was missing…". No copy, because nothing was damaged (P11-05). |
| Record missing from a readable index | Never listed again. | Added back with a message, using the ID from its test run (P11-14). |
| Test-run store unreadable | "No test runs yet". The next run overwrote every run and result (AUD-INT-07). | Store unchanged after load, after creating a run and after recording a result. Banner and dialog shown. Copy gives the exact damaged text. "Keep a copy" stores it, then saves new runs. No warning after a reload (P11-07, AUD-INT-07). |
| Test-run store with the wrong shape | Same as unreadable. | Held the same way (P11-08). |
| Test-run store missing | Empty list. | Unchanged: empty list, no warning, new runs saved (P11-09). |
| Open requirement's record unreadable | Overwritten with an empty requirement during load (AUD-INT-06). | Record unchanged after load, after an open attempt and after a reload. Copy kept. Another requirement opened, or a new draft started (P11-11, P11-12, AUD-INT-06). |
| Storage full when a copy must be kept | Not applicable. | Index: the damaged text stays, the library is shown from the records, and the user is told (P11-16). Runs: "Couldn't keep a copy: browser storage is full…", and nothing changes (P11-17). |
| Valid storage | Normal. | Normal: no dialog, banner or notice. All 23 keys unchanged (P11-01). |

### 5.2 New Phase 11 tests: 20 of 20 pass (final run)

| ID | Covers | What was checked |
|---|---|---|
| P11-00 | Setup | Clean origin. The audit backup was imported through the UI (20 requirements, 3 runs, 9 results), and one more requirement was archived. |
| P11-01 | Valid storage | No dialog, banner or notice. 23 keys unchanged. No script error. |
| P11-02 | BUG-02 | Index `{not json`. All 21 records are listed with unique IDs. No record changed. One copy, equal to the damaged text. |
| P11-03 | BUG-02 reload | Load again after the rebuild. No dialog, no change, no second copy. |
| P11-04 | BUG-02 partial | Index cut to 60%. 12/12 surviving entries kept. New IDs RQ-017…RQ-025 are all above RQ-016, the highest ID left in the text. |
| P11-05 | Missing index | Rebuilt, 0 records changed, no copy. |
| P11-06 | Damaged index, no records | New library with a message, and a copy kept. |
| P11-19 | BUG-02 IDs | A requirement renamed to AUTH-77 comes back as AUTH-77. The one with a new run keeps RQ-014. The sample keeps RQ-001. The one with only evidence older than its import gets a new ID, and no new ID matches one shown in the test runs. |
| P11-14 | Orphan record | A record missing from a valid index is added back with its ID. |
| P11-07 | BUG-03 | Runs `{bad`: held through load, create run and record result. Copy works. Keep and start new keeps the copy, then saves 1 run and 1 result. Reload is clean. |
| P11-08 | BUG-03 shape | `{"runs":"x","ex":[]}` is held. |
| P11-09 | Missing runs | Old behaviour kept. |
| P11-10 | BUG-03 import | Requirements imported, runs not saved, and the reason is shown. |
| P11-11 | BUG-05 | Open record `{bad` stays `{bad` after load, open attempt and reload. Copy kept. RQ-015 opened instead. |
| P11-12 | BUG-05, only requirement | A record of the wrong shape: a new draft is started and the record is unchanged. |
| P11-13 | Missing record | Old behaviour kept. |
| P11-15 | Backup and restore | Backup after a rebuild: 21 requirements, 3 runs, 9 results, and no damaged copy inside. Restored into an empty workspace: all equal. |
| P11-16 | BUG-02, storage full | Damaged index not overwritten. Library shown. User told. |
| P11-17 | BUG-03, storage full | Store unchanged, banner stays, error shown. |
| P11-18 | Kept copies | Delete asks first. Only the `tcg.bad.*` key is removed and the notice disappears. |

Every P11 test also checked that no script error occurred.

### 5.3 Regression and audit

- **217 / 217 regression tests pass.**
  - The Phase 9 chain was seeded in the Phase 8 build on `127.0.0.1:8794`, as in the audit. Opening that Phase 8 data in the new build showed no recovery dialog (st_A, 8/8).
  - The Phase 10 suites were seeded in the Phase 9 build on `localhost:8794` (P10-M, 10/10).
  - All 29 result files are in `results/`.
- **Audit: 81 / 91 pass.**
  - Changed from Fail to Pass: **AUD-INT-05** (BUG-02), **AUD-INT-06** (BUG-05) and **AUD-INT-07** (BUG-03).
  - No test went from Pass to Fail.
  - These 10 still fail, as expected, because they belong to other bugs or limits that were not in scope:

| Test | Reason |
|---|---|
| AUD-VAL-07, AUD-GEN-01 | BUG-01 (20,000-character limit) |
| AUD-SEC-08, AUD-SEC-08b | BUG-04 (import stops at 500) |
| AUD-EXE-07 | BUG-06 (4,000-character cut) |
| AUD-REP-03, AUD-EXE-11 | DL-02 (archived or deleted requirements are left out of the report) |
| AUD-VER-02 | DL-01 (inserting a line renumbers the line IDs) |
| AUD-AI-12 | RISK-01 (prompt has no delimiters) |
| AUD-INT-03 | RISK-02 (a result edited directly in storage is not detected) |

- Two supplementary audit checks were **not** run again, because they only concern BUG-01 and BUG-04: AUD-7b, and the prompt content for a 400-line requirement.

### 5.4 Earlier P11 runs (kept as evidence)

| Run | Result | Cause | What changed |
|---|---|---|---|
| 1 | 17 / 19 | **P11-00:** test mistake. The imported backup already holds 2 archived requirements. **P11-07:** real gap. "Created RUN-001 … It could not be saved in this browser" did not say why. | Test expectation corrected. The app's messages in `createRun` and `saveEx` now give the reason while runs are held. The test now also records a result while runs are held. |
| 2 | 19 / 19 | (all passed) | I then noticed that a re-attached requirement lost its ID (RQ-015 came back as RQ-017). So I added ID recovery from the test runs. |
| 3 | 17 / 19 | Test-run IDs from before an import are not current IDs. Import renumbers IDs, so the expectation was wrong. | `ridGuess` added: the newest evidence wins, and evidence older than the import is ignored. P11-19 added for a controlled case. |
| 4 | 19 / 20 | P11-19 compared new IDs against the old index. That is wrong: every ID that cannot be recovered is given a new one. | The app now numbers new IDs after every ID seen in the damaged text, its counter and the test runs. The test checks against those. |
| 5 (final) | **20 / 20** | | |

## 6. Remaining known risks

1. **Some requirement IDs can change after the index is lost.**
   - An ID is recovered only when there is evidence for it: the record's own key, a later rename, or a test run after the last import.
   - In the audit workspace, where almost everything was imported and nothing was run again, 1 of 21 IDs came back the same after a full loss (P11-02). The rest got new IDs.
   - The dialog tells the user to check the IDs. Exports and links made before the loss still use the old IDs.
2. **Other details of entries that could not be salvaged are rebuilt:**
   - the created date becomes the time of the rebuild;
   - the archived state is lost, so those requirements show as active;
   - the title comes from the record.
3. **Damaged data is not in backups.** This also covers a damaged requirement record. The export leaves such requirements out, as it did before. The UI says backups do not include damaged data, but the export message does not list what was left out.
4. **Kept copies use extra browser storage**, as much again as the damaged data. Where there is no room, the data is held and the user is told (P11-16, P11-17). In that held state, changes to the library index are not saved until space is freed.
5. **The load dialog appears on every load while the test runs are held**, until the user chooses an option. This is on purpose, but it can feel repetitive.
6. **Only the top-level shape of the data is checked:**
   - the run store needs `runs` and `ex` to be lists;
   - a record must pass `recRead`.
   - A single damaged item inside an otherwise valid store is filtered out by the existing code, not reported (AUD-INT-09).
   - A value edited inside a valid store is not detected (AUD-INT-03, RISK-02).
7. **The salvage of a partly written index is heuristic.** It reads complete `{"id":…}` entries, up to 5,000 of them. An entry that is cut in the middle is rebuilt from its record instead.
8. **A page still running the old Phase 10 build**, for example a tab opened before the update, still has the old behaviour until it reloads.
9. **Not covered by testing:**
   - real Claude, and the real artifact storage on claude.ai (no sign-in);
   - the real system clipboard: in the tests the clipboard write was replaced by a stub, and the fallback copy window was not used;
   - a damaged draft (`tcg.scratch.v1`);
   - real storage-full conditions: storage full was simulated by `quota.html` for copy writes only;
   - the new banner and notice at 768 px, 375 px and in dark mode: they were only seen at 1024 px.

## 7. Side effects of testing

- The test data was only on local test origins: `127.0.0.1:8794`, `127.0.0.1:8795`, `localhost:8794` and `localhost:8795`. These origins still hold labelled test data. They are separate from the user's real data.
- The test server, `serve_p11.py`, was started for this run and then stopped.
- The only change outside the test origins is the new artifact version, **`1797073957-7a90`**. It is private to its owner and was not shared. The earlier version, `1797063768-d60c`, remains in the version history.
- Fix Group 2 was **not started**.
