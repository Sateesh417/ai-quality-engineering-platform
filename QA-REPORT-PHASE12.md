# QA report: Phase 12, auto-save indicator and Import JSON backup (restore)

Date: 12 Dec 2026, updated 13 Dec 2026 (PRE-01 fix) · App: `test-case-generator/index.html` (single-file artifact)
Published: artifact version **1797101432-1e9b** (SHA-256 `5125ff60…ec78`, 321,387 bytes): the Phase 12 features plus the PRE-01 fix. The live file was checked with `list_files` after publishing and matches the local file.
Phase 12 features version (before the PRE-01 fix): 1797097946-ac1d (`cb5b7ab4…2720`, 321,369 bytes).
Previous version: 1797073957-7a90 (Phase 11, `47a33092…19b9`, 307,375 bytes). An in-between version, 1797097411-fb80, was published during this phase and replaced (see 6.2).

## 1. Read this first

### Update 13 Dec 2026: PRE-01 fixed (details in section 7)

| Suite | Result on the PRE-01 build (1797101432-1e9b) | How it was run |
|---|---|---|
| **PRE-01 (new, 13 tests)** | **13 / 13 Pass**. On the previous build: 7 / 13, and the 6 failures are the start-up-on-Reports tests | Executed in the built-in browser. No AI involved. |
| P12 | **45 / 45 Pass** | Executed |
| P11 | **20 / 20 Pass** | Executed |
| Regression | **217 / 217 Pass** (167 Automated, 44 Mocked AI, 6 Visual) | Executed. Same test IDs as before. |
| Audit | **81 / 91**: no change | Executed. The first audit run gave 80 / 91 because of a test date mistake (AUD-EXE-04 used UTC; the app uses local time). I fixed the test and re-ran: 81 / 91. See 7.5. |

- **Root cause:** `start()` opened the Reports view before the first `render()`, and `repData()` read the analysis `A` while it was still `null`. The error stopped `start()`, so the header, the case table and the rest of start-up never ran.
- **Fix:** 1 line, `if(!A)A=analyze();` at the start of `repData()`. Nothing else changed.

### Phase 12 features (12 Dec 2026, version 1797097946-ac1d)

| Suite | What it covers | Result on the final build | How it was run |
|---|---|---|---|
| **P12 (new)** | Auto-save indicator (7 tests) and Import JSON backup / restore (37 tests), plus 1 setup check | **45 / 45 Pass** | Executed in a browser against local test copies of the final file. No AI involved. |
| P11 | Storage recovery (Phase 11) | **20 / 20 Pass** | Executed |
| Regression | Phase 9 chain + Phase 10 suites | **217 / 217 Pass** (167 Automated, 44 Mocked AI, 6 Visual) | Executed. The test IDs are exactly the same as in Phase 11. |
| Audit | Full QA audit suites AUD-1…7 | **81 / 91**: no change from Phase 11 | Executed. The same 10 known open bugs fail; no test changed status. |
| Visual check | Indicator, Reports button, restore preview, confirmation, success + Undo notice, error message | 6 screenshots; 1 real mouse click on "Replace workspace" | Done by looking at the page, in the built-in browser |

- **No real Claude was used, and none was needed.** Neither feature calls AI. The 44 "Mocked AI" regression tests replace Claude with a mock, as in every earlier phase.
- **Not tested: the published artifact on claude.ai.** Everything ran on local copies of the same file, served from 127.0.0.1 / localhost. On claude.ai I have not checked the file chooser or the restore inside the artifact sandbox.
- **Bugs found and fixed in my own new code during this phase** (details in 6.2):
  1. The restore's rollback stopped at the first failed write.
  2. The "Replace your workspace?" confirmation was hidden behind the restore dialog, so a real user could not click it. My automated tests had missed this; the visual check found it.
- **Pre-existing bug PRE-01:** found during Phase 12: opening the app with `#rep` at the end of the URL stopped it from starting. The Phase 11 build did the same. **Fixed on 13 Dec 2026** (section 7).
- **Fix Group 2** (BUG-01, BUG-04, BUG-06) was **not** started.

## 2. Decisions taken (please check)

| Item | Decision | Why |
|---|---|---|
| Button label | **"Import JSON backup"** (sentence case), not "Import JSON Backup" | It matches the existing "Export JSON backup" and every other button in the app. One word to change if you want the capital B. |
| Indicator text | `Auto-save enabled` → `Auto-save enabled · Saving...` → `Auto-save enabled · All changes saved`. On a failure it shows the same error text as the header: storage full, storage blocked, or changed in another tab. | Your 4 states. "Auto-save enabled" stays visible in every normal state. |
| Save button | **Not added** | Auto-save worked in every test, including recovery after a failed write (AS-04). |
| Restore vs the existing Library → Import | Kept separate. Library import **adds** (merges, new IDs). Reports → Import JSON backup **replaces** everything and keeps every ID. | You asked for no silent merge. The Library import is unchanged (RS-30). |
| Backup kept before restoring | Stored in this browser under a new key `tcg.restore.v1`. Only the most recent one is kept. It can be undone ("Undo restore") or deleted ("Delete this backup") from Reports. | The automatic backup must not need a download. A download needs a click and permission in the artifact, and it could fail silently. |
| Versions accepted | `version: 2` only | Every build that has Export JSON backup writes version 2. I checked the export code in all older builds I have (pre_p9, pre_p10, pre_p11, pre_p12). |

## 3. What I inspected before coding

- **Export (`backupTxt`)** writes:
  `{app:'test-case-generator', kind:'qa-workspace', version:2, exported, note, items:[{key, id, name, status, archived, module, created, updated, data}], runs:{next, exn, runs, ex}}`.
  `key` is the internal record key, `id` is the requirement ID (RQ-…), and `data` is the full saved record: cases, requirement text, AI review, history, change log.
- **Storage:**
  - `tcg.lib.v1`: library index.
  - `tcg.rec.<key>`: one record per requirement.
  - `tcg.runs.v1`: test runs and results. Run items and results point to requirements by `rec` (= key) and to cases by `ck` (case key).
  - `tcg.scratch.v1`: unsaved draft.
  - `tcg.bad.*`: Phase 11 kept copies.
  - Legacy `tcg.v1`.
- **Existing Library import (`impCheck` / `impApply`)** does three things that matter here:
  - It merges and renumbers.
  - It does not check `app`, `kind` or `version`.
  - It stops at 500 requirements (BUG-04).

  So it could not be reused for a restore. I left it unchanged.
- **Auto-save (`save()`)** is synchronous. It runs after every render and on every keystroke in a case field, and it already sets `saveErr` ('full' / 'off'). `paintWs()` already writes the header status.

## 4. What changed (files and functions)

Only `index.html` changed. The diff is in `qa-evidence-phase12/index-phase11-to-phase12.diff.txt`. The patch scripts are in `qa-evidence-phase12/tests/p12_*.py`.

### 4.1 Auto-save indicator (`p12_autosave.py`)
- **Markup:** `<span id="asv" role="status" aria-live="polite">` in the Test cases toolbar, just before "Add more cases" / "Add a case".
- **CSS:** `.asv`.
- **JS:**
  - `asvSet(text, kind)` sets the indicator text.
  - `asvSaved(ok)` runs after each successful write. It shows "Saving..." and then, 0.5 s later, "All changes saved", unless an error or the other-tab lock appeared in the meantime.
  - It is called in both branches of `save()`, right after the existing `saveErr` is set.
  - `paintWs()` copies the header's error text into the indicator when there is an error. It goes back to "Auto-save enabled" when the error clears.
- **No change to what is saved, when, or where.**
- **Honest note:** saving is synchronous and takes milliseconds. "Saving..." is shown for about 0.5 s after the write has already finished, so the user can see that the save happened. It is not a progress bar.

### 4.2 Import JSON backup / restore (`p12_restore.py`, `p12_fix1.py` … `p12_fix4.py`)
- **Markup:**
  - Button `#rp-imp` right after "Export JSON backup" in Reports.
  - Dialog `#rsm`: file chooser, paste box, status line, preview, Close / Check backup.
  - Notice `#rp-undo` with "Undo restore" and "Delete this backup".
  - Escape closes the dialog.
- **`rsCheck(text)`** only reads; it never writes. Every refusal says "Nothing restored: … Your workspace was not changed." It checks:
  - size ≤ 25 MB; valid JSON. `__proto__`, `constructor` and `prototype` keys are dropped while reading.
  - `app === "test-case-generator"` and `kind === "qa-workspace"`.
  - `version === 2` (missing, 1 or 3 is refused, naming the version).
  - `items` is an array; `runs` is an object with `runs` and `ex` arrays.
  - Each requirement has:
    - a valid, unique internal key;
    - a valid requirement ID, unique ignoring case;
    - fields of the right type;
    - `data` with a `cases` array;
    - cases that are objects with an id and text fields, and `steps` / `reqs` as lists of text.
  - Each run has a unique key and items with `rec` and `ck`.
  - Each result has `run`, `rec`, `ck` and a known status.
  - **No 500 limit** (RS-32 restores 600).
- **Preview:**
  - What the backup holds: requirements (archived count), test cases, test runs, execution results, and the export date.
  - What it will replace: the current counts, plus the unsaved draft and unreadable runs data if present.
  - That a backup is kept first, and whether it replaces an earlier kept backup.
- **Confirmation:** "Replace your workspace with this backup?". It names both sides' counts and has the buttons Cancel / Replace workspace. It is refused while Claude is working, while another tab has changed the workspace, or when storage is blocked.
- **`rsApply`:**
  1. Saves pending edits.
  2. Copies every workspace key into `tcg.restore.v1`. If that write fails, nothing is restored (RS-23).
  3. Deletes the old workspace keys.
  4. Writes each record under its **original key**.
  5. Writes the runs and results exactly as in the backup.
  6. Writes the library index with the backup's requirement IDs, names, status, archived flag, module and dates.
  7. On any failed write: removes what was written, writes every old key back, and restores the previous kept backup. The user sees "Nothing restored: … put back exactly as it was" (RS-24, RS-25).
  8. If even that fails: says so and points to Undo restore. The kept backup is still there (RS-25b).
- **After a restore:** the app reloads its state from storage. This is the same start-up code as a page load, so the Phase 9 ID check and the Phase 11 damage checks run on the restored data.
- **Requirement-ID counter (fix4):** new requirements are numbered after the highest RQ number in the backup's requirements, runs and results (RS-36). See 6.2 for what this changes.
- **Not touched:** generation, AI review, execution, reports content, export format, Library import, the Phase 11 recovery code, the `tcg.bad.*` copies, and the legacy key. `tcg.restore.v1` is not part of Export JSON backup (RS-20).

## 5. Requirement → evidence

| Your requirement | Where it is checked |
|---|---|
| "Auto-save enabled" near Add a case | AS-01 (visible, in the same toolbar as Add a case), screenshot 1 |
| "Saving..." while saving | AS-02, AS-03, AS-05 |
| "All changes saved" after success | AS-02, AS-03, AS-04 (after recovery), AS-05 |
| Clear error if saving fails | AS-04 (storage full), AS-06 (other tab), AS-07 (storage blocked) |
| No Save button | AS-01: the toolbar buttons are identical to the previous build's markup, and no button named Save was added |
| Don't change test case functionality or storage | AS-02 / AS-03 check the stored data; regression 217/217; P11 20/20 |
| Import button next to Export | RS-01, screenshot 5 |
| Only valid backups from this app (app, kind, version, items, runs) | RS-02 … RS-16 |
| Preview of requirements, cases, runs, results | RS-17, RS-33, screenshot 2 |
| Explicit confirmation | RS-17 (Cancel), RS-35 (the confirmation is on top and clickable), screenshots 3–4 |
| Automatic backup before replacing | RS-18 (kept backup = storage just before the restore), RS-21 (Undo brings it back), RS-22, RS-23 |
| Restore everything without losing relationships or IDs | RS-18 (every key, ID, field, record, run and result equal to the backup; 0 broken links), RS-19 (reload), RS-20 (re-export equals the backup), RS-31, RS-32, RS-36 |
| Clear success and failure messages | RS-18 and RS-02…16, RS-23…25b, RS-29; screenshots 5–6 |
| Invalid or incompatible files change nothing | RS-02 … RS-16 (every key compared before and after) |
| No silent merge or overwrite | RS-17 (Cancel), RS-30 (Library import still adds; restore is a separate action) |
| Keep the storage schema and backward compatibility | No existing key changed; the new key `tcg.restore.v1` is only written by a restore. RS-19 (reload with the kept backup present: no recovery dialog, no change). Regression migration tests from Phase 8/9 builds pass. |
| Don't change generation, execution, reporting, storage recovery | Regression 217/217, P11 20/20, audit unchanged |
| Tests for valid import, invalid JSON, unsupported version, missing fields, failed import recovery | RS-18; RS-02; RS-05–07; RS-08–12; RS-23–26 |

## 6. Test results

Section 6 is the Phase 12 run on version 1797097946-ac1d. The re-run of every suite on the PRE-01 build is in section 7.5.

### 6.1 P12: final run on the published build (45 tests, all executed, no AI involved)

Test pages:
- `cap.html`: the app plus an error-capture line.
- `quota2.html`: the app plus a hook that makes chosen storage writes fail with a real `QuotaExceededError`.
- `nostore.html`: storage blocked.

Every test compares every `tcg.*` storage key before and after, and fails on any script error.

| ID | Area | Scenario | Test data | Expected | Actual (recorded by the test) | Type | Result |
|---|---|---|---|---|---|---|---|
| P12-00 | Setup | Workspace A | Clean origin; the sample requirement; a run with all its cases; one Pass result | 1 requirement, 1 run, 1 result | requirements 1 (RQ-001), cases 12, runs 1, results 1; backup B1 (audit backup): 20 requirements, 98 cases, 3 runs, 9 results | Automated | **Pass** |
| AS-01 | Auto-save | Indicator next to Add a case; no Save button added | Load the app; read the Test cases toolbar; compare its buttons with the previous build (pre_p12.html markup) | "Auto-save enabled" is shown in the toolbar with Add a case; the toolbar buttons are exactly the previous build's | text "Auto-save enabled"; visible true; in the toolbar with Add a case true; role status; toolbar buttons ["Add more cases","Add a case","Mark 0 reviewed","Copy for Excel","Download CSV","Copy for Jira","Copy Gherkin","Clear"]; same button markup as the previous build true (8 buttons); buttons named Save in Test cases 0; errors [] | Automated | **Pass** |
| AS-02 | Auto-save | Saving... then All changes saved after editing a case | Add a case; type a title | Right after the edit: "Saving..." and the title is already in storage; about 0.5 s later: "All changes saved" | right after the edit "Auto-save enabled · Saving..."; title in storage then true; 0.8 s later "Auto-save enabled · All changes saved"; errors [] | Automated | **Pass** |
| AS-03 | Auto-save | Fast typing | Type 12 characters into a case title, one every 60 ms | "Saving..." while typing, then "All changes saved"; storage has the final text | states seen while typing ["Auto-save enabled · Saving..."]; at the end of typing "Auto-save enabled · Saving..."; 0.8 s later "Auto-save enabled · All changes saved"; stored final text true; errors [] | Automated | **Pass** |
| AS-04 | Auto-save | Clear error when saving fails, then recovery | quota2.html: writes of requirement records fail; edit a case title; then allow writes and edit again | Error "Not saved: browser storage is full…" in the indicator (marked as an error); after writes work again: "All changes saved" and the edit is stored | while failing "Not saved: browser storage is full. Export a backup, then delete requirements you no longer need." (k=err), still after 0.7 s true; edit in storage false; after writes work "Auto-save enabled · All changes saved"; edit in storage true; errors [] | Automated | **Pass** |
| AS-05 | Auto-save | New draft | New requirement; type requirement text | "Saving..." then "All changes saved"; the draft text is in browser storage | "Auto-save enabled · Saving..." → "Auto-save enabled · All changes saved"; draft in storage true; errors [] | Automated | **Pass** |
| AS-06 | Auto-save | Changed in another tab | Fire a storage event for tcg.lib.v1 (as another tab would); then edit a case | The indicator shows the "changed in another tab" error and nothing more is saved | after the event "Not saved: this workspace was changed in another tab or window. To avoid overwriting those…" (k=err); after an edit unchanged true; edit stored false; errors [] | Automated | **Pass** |
| AS-07 | Auto-save | Browser storage blocked | nostore.html; add a case and type a title | The indicator shows "Not saved: this browser blocks local storage here…" | "Not saved: this browser blocks local storage here. Export a backup before you close the page." (k=err) | Automated | **Pass** |
| RS-01 | Restore | Import JSON backup button in Reports | Open Reports; read the toolbar | "Import JSON backup" is right after "Export JSON backup"; no kept-backup notice yet | Reports toolbar ["Copy for Excel","Download CSV","Export JSON backup","Import JSON backup"]; notice shown false; errors [] | Automated | **Pass** |
| RS-02 | Restore | Invalid JSON | Text "{ this is not json" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: this file is not valid JSON. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-03 | Restore | JSON that is not a backup of this tool | {"app":"other-tool","kind":"qa-workspace","version":2,"items":[],"runs":{"runs":[],"ex":[]}} | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: this is not a workspace backup from this tool. A backup made with Export JSON backup has "app": "test-case-generator" and "kind": "qa-workspace". Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-04 | Restore | Wrong kind | B1 with kind "case-list" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: this is not a workspace backup from this tool. A backup made with Export JSON backup has "app": "test-case-generator" and "kind": "qa-workspace". Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-05 | Restore | Unsupported version 3 | B1 with version 3 | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: this backup is version 3, and this tool can restore version 2 only. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-06 | Restore | Unsupported version 1 | B1 with version 1 | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: this backup is version 1, and this tool can restore version 2 only. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-07 | Restore | Version missing | B1 without "version" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: this backup has no version number, so it cannot be checked. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-08 | Restore | Missing items | B1 without "items" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: the backup has no "items" list of requirements. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-09 | Restore | Missing runs | B1 without "runs" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: the backup has no valid "runs" data: it needs "runs" and "ex" lists. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-10 | Restore | Runs without results list | B1 with runs.ex removed | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: the backup has no valid "runs" data: it needs "runs" and "ex" lists. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-11 | Restore | Requirement without internal key | B1, item 4 without "key" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: requirement 4 (RQ-009) has no valid internal key, or shares it with another requirement. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-12 | Restore | Requirement data damaged | B1, item 3 data.cases = "x" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: the saved data of requirement 3 (RQ-014) is missing or damaged. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-13 | Restore | Duplicate requirement IDs | B1, item 2 has the ID of item 1 | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: two requirements in the backup have the ID RQ-001. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-14 | Restore | Damaged test run | B1, run 1 item 1 = {"rec":5} | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: test run RUN-001 in the backup is damaged. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-15 | Restore | Damaged execution result | B1, result 1 status "Maybe" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: an execution result in the backup is damaged. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-16 | Restore | Damaged test case | B1, item 1 case 1 steps = "do it" | Error message; nothing changed in storage; no backup kept; the dialog stays open | message "Nothing restored: a test case of requirement 1 (RQ-001) is damaged. Your workspace was not changed."; button "Check backup"; keys changed []; errors [] | Automated | **Pass** |
| RS-17 | Restore | Preview, then cancel at the confirmation | Check B1; read the preview; press Restore this backup; Cancel in the confirmation | Preview shows 20 requirements, the case count, 3 runs and 9 results, and what is replaced; the confirmation names both sides; after Cancel nothing changed | preview "This backup contains 20 requirements (2 archived) 98 test cases 3 test runs 9 execution results Exported 12 Dec 2026, 15:57. Restoring replaces your current workspace: 1 requirement, 12 test cases, 1 test run and 1 execution result. A backup of it is kept in this browser first, so you can undo the restore in Reports."; button "Restore this backup"; confirmation "Replace your workspace wit … | Automated | **Pass** |
| RS-18 | Restore | Valid restore keeps every ID and relationship | Workspace A; check B1; Restore this backup; Replace workspace; then compare Reports with a fresh render of Reports | Library = exactly B1 (internal keys, requirement IDs, names, status, archived, dates); every record = B1 data; runs and results = B1; every run item and result points to an existing requirement and case; the previous workspace is kept; Undo notice shown; success message; Reports shows the restored data (same as after switching tabs) | library matches B1 true (20 items, active RQ-001 shown as RQ-001); records not equal to B1 []; records not in B1 []; runs and results equal true; run items/results not pointing to a requirement+case: after 0, in B1 0; kept backup = storage right before the restore true []; Reports after restore = fresh Reports render true (2100 chars: "Scope: RQ-001 · Login sign-in (sample) (Module: Authentication … | Automated | **Pass** |
| RS-19 | Restore | Reload after the restore | State after RS-18; load the app again; open Reports | Same data, no recovery dialog, no change in storage, the Undo notice is still shown | dialog false; notice true; keys changed []; errors [] | Automated | **Pass** |
| RS-20 | Restore | Backup → restore → backup round trip | State after RS-18; Export JSON backup; compare with B1 | Same requirements (all fields and data) and the same runs and results; the kept backup is not inside the export | export 191429 chars: 20 requirements; not equal to B1 []; runs equal true; results equal true; mentions the kept backup false; errors [] | Automated | **Pass** |
| RS-21 | Restore | Undo restore | State after RS-18; Reports → Undo restore → confirm | The confirmation names what comes back; the workspace keys equal workspace A again; the kept backup is removed; the notice disappears | confirmation "This puts back your workspace from before the restore on 12 Dec 2026, 23:16: 1 requirement, 12 test cases, 1 test run and 1 execution result. It replaces the current workspace, including changes made "; keys different from A []; kept backup left false; notice false; header RQ-001; message "Undo done: your workspace from before the restore is back."; errors [] | Automated | **Pass** |
| RS-22 | Restore | Delete the kept backup | State after RS-18; Reports → Delete this backup → confirm | Only tcg.restore.v1 is removed; the restored workspace is unchanged; the notice disappears | confirmation "This permanently deletes the backup of your workspace from before the restore, so the restore can no longer be undone. It can't be undone. Your curren"; removed ["tcg.restore.v1"]; other keys changed []; notice false; errors [] | Automated | **Pass** |
| RS-23 | Restore | No room to keep the backup of the current workspace | quota2.html: writing tcg.restore.v1 fails; check B1; restore; confirm | "Nothing restored: there isn't room…"; nothing changed | message "Nothing restored: there isn't room in browser storage to keep a backup of your current workspace first. Export a backup, delete requirements you no longer need, then try again. Your workspace was not changed."; keys changed []; errors [] | Automated | **Pass** |
| RS-24 | Restore | Storage fills up in the middle of the restore | quota2.html: the 6th requirement record write fails; check B1; restore; confirm; then reload | "Nothing restored: … put back exactly as it was"; every key equals workspace A; no kept backup left; the app still shows workspace A; reload is clean | message "Nothing restored: browser storage filled up during the restore, so your workspace was put back exactly as it was."; record writes attempted 7; keys different from A []; kept backup left false; header RQ-001; after reload dialog false, header RQ-001, keys different []; errors [] | Automated | **Pass** |
| RS-25 | Restore | Storage fills up at the last step (library index) | quota2.html: the first write of tcg.lib.v1 during the restore fails (after the records and runs are written); restore B1 | Same as RS-24: everything put back, nothing left over | message "Nothing restored: browser storage filled up during the restore, so your workspace was put back exactly as it was."; keys different from A []; kept backup left false; errors [] | Automated | **Pass** |
| RS-25b | Restore | Rollback itself fails (storage keeps failing) | quota2.html: every write of tcg.lib.v1 fails during the restore and its rollback; then writes work again; Reports → Undo restore → confirm | Message says the workspace could not be put back fully and to use Undo restore; the kept backup is still in storage; after Undo restore every workspace key equals the state before the restore; no script errors | message "The restore failed because browser storage filled up, and your workspace could not be put back fully. Don't close this page: use Undo restore in Reports to bring back the backup kept from before the restore."; kept backup in storage true; Undo restore shown true; confirmation "Undo the restore?"; after undo "Undo done: your workspace from before the restore is back."; keys different from  … | Automated | **Pass** |
| RS-26 | Restore | A failed restore keeps the backup of an earlier restore | State after RS-18 (kept backup = A); restore A's own backup with the first record write failing | The earlier kept backup is still there, unchanged; the restored workspace is unchanged | message "Nothing restored: browser storage filled up during the restore, so your workspace was put back exactly as it was."; keys different from before (kept backup included) []; errors [] | Automated | **Pass** |
| RS-27 | Restore | Restoring while a kept backup exists says it will be replaced | State after RS-18; check B1 again | The preview says the backup kept from the previous restore is replaced | preview "…orkspace: 20 requirements, 98 test cases, 3 test runs and 9 execution results. A backup of it is kept in this browser first, in place of the backup kept from your previous restore, so you can undo the restore in Reports."; errors [] | Automated | **Pass** |
| RS-28 | Restore | Script in a restored backup does not run | B1 with a requirement name, title and case title set to <img src=x onerror=…>; restore; open every tab and the library | No script runs; no img[src=x] element; the text is shown as text | window.__x undefined; img[src=x] 0; shown as text true; errors [] | Automated | **Pass** |
| RS-29 | Restore | Restore with storage blocked | nostore.html; check B1; restore; confirm | "Nothing restored: this browser blocks local storage here…" | message "Nothing restored: this browser blocks local storage here, so a restored workspace could not be kept. Your workspace was not changed." | Automated | **Pass** |
| RS-30 | Restore | Library import still adds instead of replacing | Workspace A; Library → Import (the existing import) with B1 | Library = A's requirement + 20 added; A's record unchanged; no kept restore backup | message "Imported 20 requirements: RQ-016, RQ-015, RQ-014, RQ-009, RQ-002, RQ-003, RQ-004, RQ-005, …"; library 21; A's record unchanged true; kept restore backup false; errors [] | Automated | **Pass** |
| RS-31 | Restore | Reports shows the restored data right after the restore | Workspace A with its requirement title changed to "Pre-restore title XYZ" and its requirement text to one line with "QQQ"; open Reports; restore B1 from Reports | Right after the restore Reports names the restored requirement, shows nothing from the old requirement text, and equals a fresh Reports render | before "Scope: RQ-001 · Pre-restore title XYZ (Module: Authentication). Generated 12 Dec 2026, 23:17 from this browser's data."; right after the restore "Scope: RQ-001 · Login sign-in (sample) (Module: Authentication). Generated 12 Dec 2026, 23:17 from this browser's data."; old requirement line still shown false; same as a fresh Reports render true; errors [] | Automated | **Pass** |
| RS-32 | Restore | Backup with 600 requirements (more than the library import limit of 500) | A valid backup made from B1's format with 600 requirements CAP-0…CAP-599, no cases, no runs; restore it | All 600 restored with their IDs; nothing cut off; reload is clean | preview counts "This backup contains 600 requirements 0 test cases 0 test runs 0 execution resul…"; library 600; every ID and record present true; message "Restored 600 requirements with 0 test cases, 0 test runs and 0 execution results from the backup exported 12 Dec 2026, 2…"; after reload dialog false; errors [] | Automated | **Pass** |
| RS-33 | Restore | Choose the backup with the file chooser | Workspace A; Import JSON backup; choose a file "qa-backup.json" holding B1 (set through the file input); Check backup | Status says the file was read; the text box holds the file; the preview shows B1's counts; nothing changed yet | status "Read qa-backup.json. Press Check backup to see what it contains. Nothing changes until you confirm."; text length 191429 (file 191429); preview "This backup contains 20 requirements (2 archived) 98 test cases 3 test runs 9 execution results Exported 12 Dec 2026, 15…"; keys changed []; errors [] | Automated | **Pass** |
| RS-34 | Restore | Escape and Close leave everything unchanged | Workspace A; check B1 (preview shown); press Escape; open again; press Close | The dialog closes both times; focus returns to Import JSON backup; nothing changed | closed by Escape true (focus rp-imp); closed by Close true; keys changed []; errors [] | Automated | **Pass** |
| RS-35 | Restore | The confirmation is on top of the restore dialog | Workspace A; check B1; press Restore this backup; find the element on top at the centre of "Replace workspace" and of "Cancel" | Both buttons are the top element (not covered by the restore dialog); pressing Cancel there closes the confirmation and changes nothing | top element at Replace workspace: #cfm-yes; at Cancel: #cfm-no; Cancel pressed true; confirmation still open false; message "Restore cancelled. Your workspace was not changed."; keys changed []; errors [] | Automated | **Pass** |
| RS-36 | Restore | New requirement IDs after a restore are not reused | B1 without RQ-010 (a deleted requirement) and with result 1 recorded against RQ-030; restore it; New requirement; Save requirement | The new requirement gets RQ-031 (after every RQ number in the backup, results included), not RQ-010 or RQ-030; no duplicate IDs | message "Restored 19 requirements with 86 test cases, 3 test runs and…"; stored counter next=31; new requirement RQ-031; library 20 IDs, duplicates false; errors [] | Automated | **Pass** |

### 6.2 How I got there: failures, fixes and earlier runs

Run history:
- **Run 1: 33/38.** Five failures:
  - **AS-01: test mistake.** It expected the button text "Mark all reviewed", but the button reads "Mark 0 reviewed". It is dynamic and was hidden. The test now compares the toolbar's markup with the previous build.
  - **AS-06: test mistake.** The expected text was wrong: the real text starts "Not saved: this workspace was changed in another tab".
  - **RS-18: test mistake.** The comparison included JSON key order. The app rewrites the library index on load with keys in a different order; the values were equal. The test now compares the kept backup with the storage taken just before the restore, as JSON values.
  - **RS-19: the pre-existing bug PRE-01** (section 7). The test loaded the page with `#rep`. It now loads without the hash; PRE-01 is reported separately.
  - **RS-25: real bug in my new code (fix1).** My test hook failed every write of the library index, including the write-back. The rollback used `every()`, so it **stopped at the first failed write-back** and skipped the remaining keys. Fixed: it now tries every key. RS-25 now uses a one-time failure, as in a real full storage where the rollback frees space first. The new RS-25b covers the case where the write-back keeps failing.
- **Run 2: 39/39.** I added a check that Reports shows the restored data right after a restore. I also added a precaution, fix2: re-render Reports and Execution after a restore, as the existing Library import does.
- **Run 3: 40/40.** Added RS-31.
  - **Mutation check:** RS-31 passes on a copy of the build without fix2 too, so fix2 is **a precaution only**, not a fix for an observed problem. It is kept because it copies the existing import's pattern and costs one extra render.
- **Run 4: 43/43.** Added RS-32 (600 requirements), RS-33 (file chooser) and RS-34 (Escape / Close).
- **Visual check after run 4 found a real bug (fix3).** The "Replace your workspace?" confirmation opened **behind** the restore dialog. Both dialogs have the same z-index and the restore dialog came later in the page. At the centre of "Replace workspace", the element on top was a list item of the preview, so a real user could not press it (screenshot 3).
  - My tests had missed it because they pressed the button with code.
  - Fixed by moving the restore dialog's markup before the confirmation dialog.
  - The tests now press confirmation buttons only through the element that is on top at the button's centre, as a mouse would.
  - RS-35 checks this directly.
  - After the fix I pressed "Replace workspace" with a real mouse click in the built-in browser. The restore completed (screenshots 4–5).
- **Full runs on build `654069b6…`** (published as 1797097411-fb80): P12 44/44, regression 217/217, P11 20/20, audit 81/91.
  - **My own test-procedure error:** during the Phase 10 part I sent dependent steps at the same time. A reload cut off P10-M2/N, so P10-N2 then failed (P10-FLD-21). That was not an app failure. I cleared the origin and re-ran the whole Phase 10 chain one step at a time: all passed.
- **Requirement-ID counter (fix4), after that run.** After a restore, the stored counter for new requirement IDs was reset to 1.
  - **What I first thought:** that a gap in the IDs (for example a deleted RQ-010) would be given out again.
  - **The mutation check (`p12_mut4.js`) showed this was wrong:** without fix4 the app already numbers after the highest ID in the library. Here it gave RQ-016.
  - **What fix4 actually adds:** it also counts IDs that appear only in test runs and results. In the test, a result is recorded against a deleted RQ-030, so the next ID is RQ-031, not RQ-016, which would later reach RQ-030 again. This is the same rule that Phase 11 recovery uses.
  - RS-36 covers it. On the build without fix4 the same steps give RQ-016.
- **Final runs on the published build `cb5b7ab4…`:** P12 45/45, P11 20/20, regression 217/217 (Phase 10 run one step at a time), audit 81/91. All 38 result files were written after fix4 (23:17–23:22).

Earlier runs' files are in `qa-evidence-phase12/results-earlier-runs/` (see its README). The first three P12 attempts were read from the browser and overwritten; their failures are described above.

### 6.3 Regression (final build): 217 / 217 Pass

| Part | Stages | Tests | Pass |
|---|---|---|---|
| Phase 9 chain (seeded in the Phase 8 build, then migrated) | A, B, B2, C, D, E, F, G, H, I, S, X, J×3 (1024 / 768 / 375 px), T0, T, T2, S2 (storage blocked): 19 files | 144 | 144 |
| Phase 10 suites (seeded in the Phase 9 build, then migrated) | M, M2, N, N2, A, R, E, B1, B2, B3: 10 files | 73 | 73 |
| **Total** | 29 result files, the same test IDs as Phase 11 | **217** | **217** |

By type: 167 Automated, 44 Mocked AI (Claude replaced by a mock, no real Claude call), 6 Visual.

### 6.4 P11 storage recovery: 20 / 20 Pass (final build)

### 6.5 Audit (final build): 81 / 91, unchanged from Phase 11

There is no status change in either direction. The same 10 known open bugs fail:
AUD-VAL-07, AUD-GEN-01, AUD-VER-02, AUD-AI-12, AUD-EXE-07, AUD-REP-03, AUD-EXE-11, AUD-SEC-08, AUD-SEC-08b, AUD-INT-03.

- **AUD-SEC-08b** (Library import stops at 500 requirements, BUG-04) still fails, because the Library import was not changed. The new restore has no such limit (RS-32).

### 6.6 Visual checks (screenshots in `qa-evidence-phase12/screenshots/`)

1. `1-autosave-indicator-all-changes-saved.jpg`: "Auto-save enabled · All changes saved" to the left of Add more cases / Add a case.
2. `2-restore-preview.jpg`: the preview (20 requirements, 2 archived; 98 test cases; 3 test runs; 9 execution results; export date; what is replaced).
3. `3-BEFORE-FIX-confirmation-hidden-behind-restore-dialog.jpg`: the bug fixed by fix3. The confirmation is open but cannot be seen.
4. `4-AFTER-FIX-confirmation-on-top.jpg`: the confirmation above the restore dialog.
5. `5-restored-message-and-undo-notice.jpg`: the success message, the kept-backup notice, Undo restore / Delete this backup, and Reports showing the restored data.
6. `6-unsupported-version-error.jpg`: "Nothing restored: this backup is version 3, and this tool can restore version 2 only. Your workspace was not changed."

## 7. PRE-01: the app did not start when the URL ended in `#rep`. **Fixed on 13 Dec 2026**

### 7.1 What happened
- Load the app with `#rep` at the end of the address. Start-up stops with `TypeError: Cannot read properties of null (reading 'R')`.
- What the user sees:
  - The requirement header, the saved status and the case table stay empty.
  - The Reports panel is shown, but with no report in it.
  - Clicking another tab afterwards throws another error (`reading 'pfs'`), and the view does not change (PRE01-08, previous build).
- It was already there in the Phase 11 build (1797073957-7a90) and in the Phase 12 build (1797097946-ac1d).
- No stored data was changed by it: on the previous build, reloading on `#rep` changed 0 storage keys (PRE01-07).

### 7.2 Root cause (confirmed before changing code)
Stack trace, executed on the previous build with error capture (`cap_olds.html#rep`):
```
TypeError: Cannot read properties of null (reading 'R')
  at repData   (line 1474)  rows:A.R.map(...)   <- "Requirement coverage" section for the current requirement
  at renderRep (line 1488)
  at setView   (line 1180)  if(view==='rep')renderRep()
  at start     (line 1663)  ...fill();setView(location.hash.slice(1));render();...
```
1. `A` holds the analysis of the current requirement (requirement lines, links, coverage, quality). It is `null` when the page loads. `render()` sets it for the first time (`A=analyze()`).
2. `start()` opens the view named in the URL **before** the first `render()`. `setView()` draws Execution and Reports straight away. For `#rep` that means `renderRep()` → `repData()` runs while `A` is still `null`.
3. `repData()` already guarded one use (`a:A||analyze()`), but not the others:
   - the current-requirement coverage section reads `A.R` and `A.byReq` directly;
   - `rstat(r)` uses `A` as its default parameter (`a=A`).
4. The error is thrown inside `start()`, so the rest of `start()` never runs: `render()`, the library index write and `paintWs()` (the header). That is why the whole app looked broken, not only Reports.
5. Why the other hashes were fine:
   - Traceability, Quality and AI review are drawn later by `render()`.
   - `side()` already computes `A` when it is missing (`if(!A)A=analyze()`).
   - `#exec` also starts normally (PRE01-09).

### 7.3 The fix: 1 line, in `repData()`
```diff
-function repData(){const all=$('#rp-scope').value==='all',X=runsGet(), …
+function repData(){if(!A)A=analyze();const all=$('#rp-scope').value==='all',X=runsGet(), …
```
Full diff: `qa-evidence-phase12/pre01-fix/index-before-after-pre01.diff.txt` (one changed line). Patch script: `pre01_fix.py`.

Why this is safe:
- **The pattern already exists.** `side()` uses the same guard.
- **Nothing changes when `A` exists.** That is every call except this start-up path, so Reports output is unchanged.
- **`analyze()` only reads.** It reads the current requirement and returns a new object. I checked the code: there are no storage writes and no screen updates in `analyze()` or `plan()`. PRE01-11 confirms it: storage after a `#rep` start equals storage after a normal start.
- **`render()` still runs right after `setView()`.** It sets `A` again and redraws Reports (`if(view==='rep')later(renderRep)`). Reports after a `#rep` start therefore shows the same content as Reports opened by its tab (PRE01-03, PRE01-04).

Not chosen: calling `setView()` after `render()` in `start()`. `render()` decides what to redraw from the current view, so that would change the start-up order for every view. More risk for the same result.

### 7.4 New regression tests (`pre01.js`, 13 tests, all Automated, no AI)
Your 4 scenarios:

| Scenario | Tests |
|---|---|
| Normal URL start-up | PRE01-01, PRE01-02 |
| URL ending with `#rep` | PRE01-03, PRE01-04, PRE01-05, and PRE01-12 (storage blocked) |
| Navigation to Reports after start-up | PRE01-06 |
| Refresh while on Reports | PRE01-07, PRE01-08 |

Extra tests that existing hash navigation is kept:
- PRE01-09: every other hash, an unknown hash and an empty hash at start-up.
- PRE01-10: tab clicks still set the hash.
- PRE01-11: storage after a `#rep` start is the same as after a normal start.

How they ran:
- A harness page loads the app in iframes with the URL ending in `#rep`.
- A refresh is `location.reload()` of that iframe.
- Data: the sample workspace, and the 20-requirement audit backup B1 (3 runs, 9 results), restored with the new Import JSON backup.
- The same file ran against the previous build (`cap_old.html`, `nostore_old.html`) to show the tests catch the bug.

| ID | Area | Scenario | Test data / steps | Expected | Actual on the fixed build (recorded by the test) | Fixed build | Previous build |
|---|---|---|---|---|---|---|---|
| PRE01-00 | Setup | Test data | Sample workspace (fresh origin) and the audit backup B1 restored (20 requirements, 3 runs, 9 results); kept-backup key removed | Both workspaces exist | page under test: cap.html; sample: 1 requirement; B1 workspace: 20 requirements, 3 runs, 9 results | **Pass** | Pass |
| PRE01-01 | Start-up | Normal URL (no hash), sample workspace | Load cap.html without a hash | The app starts: requirement header, saved status and case table filled; Test cases view shown and selected; no recovery dialog; no script errors | header RQ-001; status "Saved in this browser · 00:11"; case rows 12; views shown ["cases"]; tab selected ["cases"]; dialog ""; errors [] | **Pass** | Pass |
| PRE01-02 | Start-up | Normal URL (no hash), B1 workspace (20 requirements) | Load cap.html without a hash | The app starts: requirement header, saved status and case table filled; Test cases view shown and selected; no recovery dialog; no script errors | header RQ-001; status "Saved in this browser · 12 Dec 2026"; case rows 12; views shown ["cases"]; tab selected ["cases"]; dialog ""; errors [] | **Pass** | Pass |
| PRE01-03 | Start-up | URL ending with #rep, sample workspace | Load cap.html#rep | The app starts fully (header, status, case table); Reports shown and selected; Reports has the scope line and the coverage table; its content equals Reports opened again by tab; no script errors | header RQ-001; status "Saved in this browser · 00:11"; case rows 12; views shown ["rep"]; tab selected ["rep"]; Reports "Scope: RQ-001 · Login sign-in (sample) (Module: Authentication). Requirement coverage 5 rows RQ-001 · Login si…" (2100 chars); equals Reports opened by tab true; case rows after switching 12; errors [] | **Pass** | Fail |
| PRE01-04 | Start-up | URL ending with #rep, B1 workspace (20 requirements) | Load cap.html#rep | The app starts fully (header, status, case table); Reports shown and selected; Reports has the scope line and the coverage table; its content equals Reports opened again by tab; no script errors; scope "All requirements in the library" also renders: 18 rows (the 2 archived requirements are left out, as designed) | header RQ-001; status "Saved in this browser · 12 Dec 2026"; case rows 12; views shown ["rep"]; tab selected ["rep"]; Reports "Scope: RQ-001 · Login sign-in (sample) (Module: Authentication). Requirement coverage 5 rows RQ-001 · Login si…" (2100 chars); equals Reports opened by tab true; case rows after switching 12; all-requirements coverage rows 18; errors [] | **Pass** | Fail |
| PRE01-05 | Start-up | URL ending with #rep, with an unsaved draft open | Sample workspace; New requirement; type requirement text (kept as a draft); load cap.html#rep | Starts; Reports scope says "Unsaved draft"; no script errors | draft saved true; header "Draft"; views shown ["rep"]; Reports "Scope: Unsaved draft · no title (Module: not set). Requirement coverage 1 row Un…"; errors [] | **Pass** | Fail |
| PRE01-06 | Navigation | Open Reports by its tab after a normal start-up | B1 workspace; load without a hash; click the Reports tab | Reports shown and selected; the URL hash becomes #rep; Reports has the coverage table; no script errors | before: view ["cases"], hash ""; after the click: view ["rep"], selected ["rep"], hash "#rep"; Reports 2100 chars; errors [] | **Pass** | Pass |
| PRE01-07 | Navigation | Refresh while on Reports | B1 workspace; load without a hash; click Reports; reload the page (location.reload()) | After the reload: the app starts fully; Reports shown and selected; hash still #rep; same requirement and the same Reports content as before the reload; no recovery dialog; storage unchanged by the reload; no script errors | before RQ-001, Reports 2100 chars; after the reload: header RQ-001, status "Saved in this browser · 12 Dec 2026", view ["rep"], hash "#rep", same Reports true; keys changed by the reload []; errors [] | **Pass** | Fail |
| PRE01-08 | Navigation | Refresh twice while on Reports, then go back to Test cases | Sample workspace; open #rep; reload twice; click Test cases | Each reload starts fully on Reports; Test cases then shows the case table and hash #cases; no script errors | reloads started fully on Reports [true,true]; after Test cases: view ["cases"], hash "#cases", rows 12; errors [] | **Pass** | Fail |
| PRE01-09 | Navigation | Every other hash still opens its own view at start-up | B1 workspace; load with #cases, #rtm, #quality, #ai, #exec, an unknown hash #xyz and an empty hash # | Each known hash starts fully with only that view shown and selected; #xyz and # open Test cases; no script errors | {"#cases":"cases","#rtm":"rtm","#quality":"quality","#ai":"ai","#exec":"exec","#xyz":"cases","#":"cases"}; errors [] | **Pass** | Pass |
| PRE01-10 | Navigation | Tab clicks still set the URL hash | B1 workspace; load without a hash; click every tab in turn | After each click the hash is #<view> and only that view is shown; no script errors | rtm:ok, quality:ok, ai:ok, exec:ok, rep:ok, cases:ok; errors [] | **Pass** | Pass |
| PRE01-11 | Start-up | Start-up on #rep writes the same storage as a normal start-up | B1 workspace; load without a hash, keep the storage; restore the workspace; load with #rep | The two storage states are equal (every tcg.* key, as JSON values) | keys different [] (22 keys compared) | **Pass** | Pass |
| PRE01-12 | Start-up | URL ending with #rep while browser storage is blocked | Page nostore.html#rep (storage access throws) | The app starts with its sample in memory; Reports shown with the coverage table; header says it is not saved | header "RQ-001"; status "Not saved: this browser blocks local storage here. Export a backup bef…"; views shown ["rep"]; Reports 2100 chars (this page has no error capture) | **Pass** | Fail |

On the previous build, 7 / 13 pass:
- The 6 failures (PRE01-03, 04, 05, 07, 08, 12) are exactly the tests that start on Reports.
- PRE01-01, 02, 06, 09, 10 and 11 pass on both builds. They check that nothing else changed.
- PRE01-11 cannot detect PRE-01 by itself: on an existing workspace, a normal start-up writes nothing extra either.

Browser check of the real page (not in an iframe), in the built-in browser:
- **Before (previous build):** `http://localhost:8797/pre_pre01.html#rep` gives the console error above, and the header and report stay empty (screenshot 1).
- **After (fixed build):** `http://localhost:8797/index.html#rep` starts with RQ-001 in the header and "Saved in this browser". Reports is open, and there are no console errors (screenshot 2).

### 7.5 All suites re-run on the PRE-01 build (13 Dec 2026, 00:11–00:20 IST)
| Suite | Result | Notes |
|---|---|---|
| PRE-01 (new) | **13 / 13 Pass** | 7 / 13 on the previous build, as explained above |
| P12 | **45 / 45 Pass** | Same 45 tests as section 6.1 |
| P11 storage recovery | **20 / 20 Pass** | |
| Regression | **217 / 217 Pass** (167 Automated, 44 Mocked AI, 6 Visual) | Phase 9 chain: 144 tests in 19 files. Phase 10: 73 tests in 10 files. Each was run from a cleared origin, one step at a time. The test IDs are the same as in the Phase 12 run. |
| Audit | **81 / 91** | Same as Phase 11 and Phase 12: AUD-VAL-07, GEN-01, VER-02, AI-12, EXE-07, REP-03, EXE-11, SEC-08, SEC-08b, INT-03 still fail. See the next point for the first audit run. |

**Test mistake found in the audit, not an app failure: AUD-EXE-04, first run 80 / 91.**
- **The test:** it records a result dated "tomorrow" and expects it to be refused.
- **Why it failed:**
  - The test built "tomorrow" in UTC (`toISOString()`), but the app compares with the local date (`today()` uses `getFullYear/getMonth/getDate`).
  - The run was at 00:19 IST on 13 Dec, which is 18:49 UTC on 12 Dec. The test's "tomorrow" was therefore 2026-12-13, the local *today*, and the app correctly accepted it.
  - The last Phase 12 run was at 23:20 IST, so there the UTC and local dates gave the same "tomorrow", and it passed.
- **Not caused by the fix:** the diff touches only `repData()`, and the date check `if(date>today())` is unchanged.
- **What I did:**
  - Changed the test to build tomorrow from the local date (`aud4-test-date-fix.diff.txt`).
  - Cleared the origin and re-ran AUD-1…5.
  - Result: AUD-EXE-04 Pass, 2026-12-14 refused with "The execution date is in the future…".
- The first run's files are kept in `results-audit-first-run/`.
- Regression stage G uses +3 days, so this cannot happen there.

### 7.6 Not covered for PRE-01
- **Not run inside the claude.ai artifact**, because I am not signed in. There the page is normally loaded without a hash.
- **Back / Forward buttons (code inspection only, not tested):**
  - The app reads the hash only at start-up and writes it on tab clicks. It has no `hashchange` or `popstate` listener.
  - So Back changes the URL but not the view. That was already so before the fix and is unchanged.
- **Only the built-in browser (Chromium) was used.** Firefox and Safari were not tested.

## 8. What is not covered, and limits

- **Not run in the claude.ai artifact itself.** The file chooser, paste and restore were tested on local copies of the same file in the built-in browser. The browser is not signed in to claude.ai, and I don't enter passwords.
- **Real Claude:** not used. Neither feature calls AI.
- **Restore from another open tab of the app:** other tabs see the storage change and lock with "changed in another tab" (the existing lock, AS-06). Running a restore while a second tab is open was **not** tested separately.
- **Storage space:**
  - The restore needs room for the kept backup plus the restored data. If there is no room for the kept backup, nothing is restored (RS-23).
  - Only one kept backup exists. A new restore replaces it, and the preview says so (RS-27).
  - The kept backup uses storage until it is deleted.
- **Backups with duplicate case IDs across requirements** cannot be made by builds since Phase 9, which make case IDs workspace-unique. A hand-made backup like that is not refused. On load, the existing Phase 9 migration would rename the duplicates with a message, so IDs would not all stay the same. **Not tested in Phase 12.**
- **Field meaning is not checked.** Validation checks structure and types, not meaning. Example: a run item pointing to a case that is not in the backup is accepted as it is, the same as in the backup. B1 has none (RS-18: 0 broken links before and after).
- **Security:** checks done:
  - prototype keys stripped while reading;
  - script payloads in a restored backup shown as text, nothing executed (RS-28);
  - size limit.

  This is not a security certification.

## 9. Side effects and compatibility

- **Storage:**
  - No existing key or format changed.
  - New key `tcg.restore.v1`, written only by a restore, removed by Undo restore or Delete this backup.
  - Older builds ignore it: they read only `tcg.lib.v1`, `tcg.rec.*`, `tcg.runs.v1`, `tcg.scratch.v1`, `tcg.bad.*` and `tcg.v1`.
- **Export JSON backup:** unchanged; it does not include the kept backup (RS-20).
- **Library → Import:** unchanged; it still adds with new IDs (RS-30) and still stops at 500 (AUD-SEC-08b).
- **Test cases toolbar:** one status text added; the buttons are unchanged (AS-01). On narrow screens the toolbar wraps as before (regression J-ui-375 / 768 / 1024 pass).
- **File size:** 307,375 → 321,369 bytes (Phase 12) → 321,387 bytes (PRE-01 fix, +18).

## 10. Evidence

`qa-evidence-phase12/`:
- `results/`: the final run's 38 JSON files, plus 2 backups exported by AUD-6.
- `results-earlier-runs/`: run1 and run2, with a README.
- `tests/`: `p12.js`, the mutation scripts, `runner.js`, the patch scripts, the server and the sync script.
- `screenshots/`: 6 JPGs.
- `index-phase11-to-phase12.diff.txt`: the code diff.
- `TEST-PAGES.txt`: the test pages and origins used.
- `pre01-fix/` (13 Dec 2026):
  - `results/`: all 42 JSON files of the PRE-01 run, which covers the PRE-01 tests on both builds, P12, P11, the regression and the audit.
  - `results-audit-first-run/`: AUD-1…5 before the test date fix.
  - `tests/`: `pre01.js`, `pre01_fix.py`, `aud4.js`, `aud4_before_tzfix.js`.
  - `screenshots/`: before and after.
  - `index-before-after-pre01.diff.txt` and `aud4-test-date-fix.diff.txt`.

Test server: `serve_p12.py`, on 127.0.0.1 ports 8796 and 8797. It was started for the runs and stopped at the end. Port 8765 (your own server) was not touched.
