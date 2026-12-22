# Investigation RC-01: Reports shows coverage 0 cases, distribution 1 case and 1 Passed result

Date: 13 Dec 2026, updated 14 Dec 2026 (live confirmation and fix proposal) · Build: live version 1797101432-1e9b (SHA-256 `5125ff60…ec78`). **No app code was changed**: `index.html` still has the same SHA-256 on 14 Dec.

## 1. What I could and could not check (13 Dec)

On 14 Dec you confirmed the cause on the live artifact. See section 2a.


- **Your live screenshot:** no image came with the message, and I found none in the working folder, on the Desktop or in Downloads.
- **The live artifact:** I opened it in the built-in browser, but it asks for a claude.ai sign-in, and I don't sign in. Your live data is in your browser's storage, which I cannot read.
- **What I did instead:**
  - Traced the code. The live file is the same file as my local copy (SHA checked).
  - Reproduced the picture you described through the real UI, in the built-in browser, on local copies of the live file. No AI was involved.
- **Reports loads:** yes. In every run below Reports opened with no script errors, including a start on `#rep` (RC-05).

## 2. Result: reproduced, cause found

| ID | Scenario (real UI steps, sample workspace RQ-001) | What Reports showed | Result |
|---|---|---|---|
| RC-01 | Delete all cases → **Add a case** (title, steps and expected filled; no requirement button clicked) → New test run with all cases → record **Pass** → Reports, This requirement | Requirement coverage: REQ-001…REQ-005 all **0 cases**, "Not covered". Test case distribution: **1 case in scope**. Execution summary: **RUN-001, 1 case, 1 passed**. The new case has `reqs: []`, and all 5 requirement buttons in its editor are off. Traceability: badge 0%, and the case is listed under **"Orphan cases: not traced to a requirement"**. | Reproduced |
| RC-02 | Same data, scope "All requirements in the library" | RQ-001 row: Requirement lines 5, Not covered 5, **Cases 1, Orphan cases 1** | Reproduced |
| RC-03 | Same data, click requirement button REQ-001 in the case editor | Coverage REQ-001 **1 case**, the others 0. Execution unchanged. | Control: coverage counts linked cases correctly |
| RC-04 | Case linked to REQ-001, then the first line removed from the requirement text box | App message: "REQ-001 left the requirement box, so TC-LOGIN-013 lost its link to it." Coverage back to 0 for every line. Distribution 1 case; execution still 1 passed. | Reproduced (a second way to get the same picture) |
| RC-05 | RC-01 data, app started on `#rep` (the PRE-01 path), then Reports opened by its tab | Same numbers on both paths | Not related to the PRE-01 fix |
| RC-06 | 20-requirement backup; open 3 other requirements from the Library while Reports is open; compare each with a fresh load | Same as a fresh load each time | No stale or mixed data |

Evidence is in `qa-evidence-phase12/rc01-investigation/`:
- `R-RC01-coverage-vs-distribution.json`: 7 results, each with the values the test recorded.
- `rc01.js`: the test.
- `reports-this-requirement-orphan-case.jpg`: Reports in the reproduced state.

Run numbers only count the runs created. Your RUN-003 against my RUN-001 does not matter.

## 2a. Live confirmation (14 Dec 2026, from you)

What you reported from the live artifact:
- **Before linking:** 1 orphan case, 0 linked cases, REQ-001 Not covered.
- **After linking TC-SMOKETEST-001 to REQ-001:** 1 linked case, 0 orphan cases, 100% confirmed coverage, REQ-001 Partly covered.
- Your conclusion: the linking and coverage calculations work correctly.

**Screenshots received:** one, the "after linking" Traceability view. The "before linking" screenshot was not attached, so it is not in the evidence folder; that part rests on your report.
- `qa-evidence-phase12/rc01-investigation/live-confirmation/live-after-linking-traceability-14dec.webp` is the original. SHA-256 `e963807f…4f77`.
- `live-after-linking-traceability-14dec.png` is a PNG copy made with `sips`, for viewing.
- *(Note added 14 Dec 2026, before commit: the screenshot above is a capture of the whole desktop. It also shows the account name, browser tabs and unrelated projects. So the repository has only a crop of the app panel: `live-after-linking-traceability-14dec-app-panel.png`.*
  - *Size 855 × 965 px, cut from the original `.webp` at x 1113, y 120.*
  - *SHA-256 `99420bf9…cb90`.*
  - *It was checked at full size: it shows no account name, browser tab or unrelated project.*
  - *The original `.webp` and its `.png` copy are kept outside the repository, unchanged, with the SHA-256 recorded above and in the evidence `checksums/`.*
  - *The table below was written from the original. Every item in it is inside the cropped area.)*

What the attached screenshot shows (Traceability, view "By requirement", show "All requirements"):

| Item | Visible in the screenshot |
|---|---|
| Requirement line | REQ-001 "Verify requirement creation and persistence after page reload" |
| Cases on REQ-001 | 1 (Positive 0, Negative 0, Boundary 0, Other 1) |
| Status | **Partly covered**, with "Missing: Positive, Negative" |
| Linked case | TC-SMOKETEST-001 "Verify requirement remains available after refresh.", Functional · High · Web |
| Mapping | Manual, **Confirmed**, "Reason: Linked by hand on the test case", "No issues found" |
| Counters | 0 Links not confirmed · 0 Suggested links to review · 0 Cases to review after changes |
| Coverage bar | One segment, Partly covered |
| Orphan cases, confirmed coverage % | The "Orphan cases" column heading is visible, but its number is cut off at the top of the screenshot. The 100% is not in view. **I take both from your report.** |

**"100% confirmed coverage" and "Partly covered" are consistent** (code: `analyze()`, `rbadge()`):
- Confirmed coverage (`pctC`) is the share of requirement lines with at least one confirmed case. That is 1 of 1 = 100%.
- "Fully covered" also needs a confirmed case for each core type the requirement asks for (Positive, Negative, Boundary, when ticked). REQ-001 has only a Functional case, so it is "Partly covered", missing Positive and Negative.

**Clarification from you (14 Dec): case type and the "Other" column. Expected behaviour, not a defect.**
- TC-SMOKETEST-001 was created on purpose with Type = **Functional**.
- The coverage tables count Positive, Negative and Boundary in their own columns. Every other type goes in **Other**: the code computes it as cases − Positive − Negative − Boundary.
- So the case correctly shows as **Other = 1** and Positive / Negative / Boundary = 0.
- **"Partly covered"** follows the current coverage rules. REQ-001 has no confirmed Positive or Negative case, and the screenshot shows "Missing: Positive, Negative".
- This is the expected classification. **It is not an extra defect, and the coverage logic stays unchanged.** The fix proposed in section 8 does not touch it.

**Conclusion:** your live data matches the local reproduction (RC-01 → RC-03).
- The stored links and the coverage numbers are correct.
- The only problem left is that the single-requirement Reports view does not show orphan cases or explain the different counts.

## 3. Root cause

The three sections count different things, and each one is correct for what it counts:

| Section | What it counts | Code |
|---|---|---|
| Requirement coverage (This requirement) | For each requirement **line** (REQ-001, REQ-002, …), the cases whose `reqs` list contains that line ID | `repData()` reads `A.R` and `A.byReq` |
| Test case distribution | **Every** case of the requirement, linked or not | `repData()` reads `cases = units.flatMap(u => u.d.cases)` |
| Execution summary | Results of run items that belong to this requirement's **record**. Links are not checked. | `repData()` reads `runRows(X, r).filter(x => keys.has(x.i.rec))` |

1. A case only counts towards coverage when it is linked to a requirement line. `analyze()` builds `byReq` from `c.reqs` and the line IDs in the requirement text. A case with no valid link goes into `A.unlinked` (an orphan).
2. **"Add a case" creates the case with `reqs: []`**, which makes it an orphan. Two other ways to get an orphan:
   - its line is removed or renamed in the requirement text (`follow()`; the app shows a "lost its link" message);
   - it is linked only to IDs that are not lines of the requirement.
3. A run takes cases by requirement record, not by link. So the orphan can be run and passed, and its result counts in the Execution summary.
4. **The gap:** the "This requirement" report never mentions orphan cases.
   - The "All requirements" report has an "Orphan cases" column, and Traceability lists them.
   - The single-requirement report has no column, row or note for them.
   - So "0 cases" next to "1 case in scope" and "1 passed" looks like a contradiction, with nothing in the report to explain it.

**Two different IDs:** RQ-001 is the requirement (library) ID. REQ-001…REQ-005 are the line IDs inside it. In the "This requirement" view, RQ-001 appears only in the section note; the rows are lines.

## 4. Expected behaviour or a bug?

- **Calculation, IDs and mapping: expected, not a bug.**
  - The links are stored correctly (`reqs: []` is what the UI set).
  - Linking the case makes coverage count it (RC-03).
  - Nothing is stale (RC-06), and the PRE-01 fix is not involved (RC-05).
- **Report clarity: a separate reporting defect (proposed ID RC-01, severity Low, your call).**
  - The single-requirement Reports view hides that cases in scope are not linked to any requirement line.
  - The Execution summary and Platform-wise coverage count their results without saying they are untraced.
  - A reader cannot tell from the report why coverage is 0 while cases ran and passed.
  - The data is not wrong, and coverage correctly says "Not covered". That is why I propose Low.

**Confirmed on your live data on 14 Dec** (section 2a): once linked by hand, TC-SMOKETEST-001 counts on REQ-001.

## 5. Affected functions (`index.html`, line numbers of the live file)

- `repData()` (L1472). Single-requirement coverage uses only linked cases and has no orphan count. Distribution and Execution summary include orphans without marking them. **This is where a fix would go.**
- `analyze()` (L739). Sorts cases into `byReq` (linked) and `unlinked` (orphans). Correct; no change needed.
- `$('#add')` click handler (L1225). New case starts with `reqs: []`. Behaves as designed; the editor shows the link buttons.
- `follow()` (L698). Drops links to lines removed from the requirement text, with a message. Behaves as designed.
- `renderRep()` (L1488). Only draws what `repData()` returns.

## 6. Minimal reproduction

**Manual steps (about 1 minute):**
1. Fresh browser profile (or Library → New requirement with a few requirement lines).
2. Test cases → Delete all cases → confirm.
3. Add a case → fill Title, Steps and Expected result. **Do not click any requirement button.**
4. Execution → New test run → select all → Create run → Record → Pass → tester and today's date → Save.
5. Reports, scope "This requirement".

Observed: every requirement line shows 0 cases ("Not covered"); Test case distribution says "1 case in scope"; Execution summary shows the run with 1 case, 1 passed.

**Automated:** `qa-evidence-phase12/rc01-investigation/rc01.js`, RC-01 (with RC-03 as the control). It runs in the same harness as the other suites and needs no AI.

**Executed: 7 / 7 checks behaved as described** (13 Dec 2026, built-in browser, local copies of the live file).

The proposed fix is in section 8. **Not implemented; it waits for your approval.**

## 7. Not covered

- **Your live data:** I did not see it myself. On 14 Dec you confirmed it with live screenshots; one of them was attached (section 2a).
- **Generated cases that come back without links:** not tried. That needs AI (real or mocked), and this investigation used none.
- **Other browsers:** none; only the built-in browser (Chromium) was used.

## 8. Proposed UI-only fix (14 Dec 2026). Approved and implemented locally; see sections 9 and 10

**Goal:** the single-requirement Reports view should clearly show orphan cases, and explain why Test case distribution and Execution summary can count more cases than Requirement coverage.

**Scope:** 2 small edits in the Reports drawing code. No change to calculations (including the coverage rules, type classification and the Other column), links, IDs, storage keys or formats, Traceability, the "All requirements" report, or Copy for Excel / CSV.

### 8.1 Edit 1: `repData()`, "This requirement" coverage section only
1. **One fixed sentence in the section note, always shown.** It explains the counting:
   > RQ-001 · Title · Module: X. One row per requirement line. **A case counts here only when it is linked to the line. Test case distribution, the Cases column of Platform-wise coverage and Execution summary count every case of this requirement, linked or not.**
2. **A warning line, shown only when the requirement has orphan cases.** It uses `A.unlinked`, which `analyze()` already computes; nothing new is calculated. Example for your live data before linking:
   > **1 of 1 case in scope is not linked to any requirement line (orphan case): TC-SMOKETEST-001. It counts in Test case distribution and Execution summary, but not in this table. Link it in Traceability.**
   - The plural form reads "…are not linked… (orphan cases): …. They count…".
   - It lists at most 10 case IDs, then "and N more".

### 8.2 Edit 2: `renderRep()`
- Draws the new warning under the section note: `<p class="cwarn" role="note">…</p>`.
- `.cwarn` is the existing amber warning style; no new CSS.
- The text is escaped with the existing `esc()`.

Code sketch (proposal only, not applied):
```js
// repData(), "This requirement" branch
const o=A.unlinked,k=o.length,ids=o.slice(0,10).map(c=>c.id).join(', ')+(k>10?` and ${k-10} more`:'');
secs.push({t:'Requirement coverage',
  n:`${rid(units[0])} · … One row per requirement line. A case counts here only when it is linked to the line. Test case distribution, the Cases column of Platform-wise coverage and Execution summary count every case of this requirement, linked or not.`,
  w:k?`${k} of ${S.cases.length} case${S.cases.length===1?'':'s'} in scope ${k===1?'is':'are'} not linked to any requirement line (orphan case${k===1?'':'s'}): ${ids}. ${k===1?'It counts':'They count'} in Test case distribution and Execution summary, but not in this table. Link ${k===1?'it':'them'} in Traceability.`:'',
  cols:[…unchanged…], rows:[…unchanged…]});
// renderRep(): after the hint
${s.w?`<p class="cwarn" role="note">${esc(s.w)}</p>`:''}
```

### 8.3 Why this is the smallest safe option
- **Same columns, rows and section titles.** Existing tests read only these, not the notes (checked: stages E and H, PRE01, RC01).
- **Exports unchanged.** `repDsv()` (Copy for Excel / CSV) writes section titles, columns and rows only, never notes, so Copy for Excel and CSV stay byte-for-byte the same.
- **Nothing new to compute.** `A.unlinked` already exists, and Traceability's "Orphan cases" list uses the same orphan definition.
- **Size:** about +450 bytes; 2 places in 2 functions.

### 8.4 Alternatives (not recommended now)
- **B: an extra "Not linked to a line" row in the coverage table.** The table total would then match the distribution. But it changes Copy for Excel / CSV and the "N rows" count, and it mixes a non-requirement row into a requirement table.
- **C: mark orphan results in the Execution summary** (for example, "1 of these results is for an orphan case"). Useful, but it is a second section to change. It could be a follow-up.

### 8.5 Tests I would add and run after approval
1. **RC-01 and RC-04:** the warning appears with the right count and case ID.
2. **RC-03:** the warning disappears once the case is linked. The fixed sentence is always present.
3. **Many orphans:** 12 orphans → 10 IDs plus "and 2 more"; plural wording.
4. **Unsaved draft scope:** the warning also shows there.
5. **"All requirements" scope:** unchanged.
6. **Exports:** Copy for Excel and CSV text identical between the old and new build on the same data.
7. **Escaping:** an orphan with an HTML-like case ID (from a restored backup) is shown as plain text.
8. **Full re-runs:** PRE01 (13), P12 (45), P11 (20), regression (217), audit (91), RC01 (7). Real results reported; nothing claimed that was not run.

## 9. Orphan-case note: implemented locally on 14 Dec 2026. **Not published, not committed: waiting for your review**

> **Superseded in part by section 10 (L1–L4, 14 Dec 2026).** The note's second and third sentences changed and long case IDs now wrap. Section 9 records what build `3347277f` showed and how it was tested; those results are unchanged.

- **Live artifact:** still version 1797101432-1e9b. Nothing was published.
- **Commits:** none. *(Corrected 14 Dec 2026: this line first said "This folder is not a git repository". That was wrong. The project folder is a git repository (branch `main`, last commit `070ffda` of 12 Dec); this work had not been committed yet. I had checked the parent folder, which is not a repository.)*
- **Local `index.html`:** SHA-256 `5125ff60…ec78` → `3347277f…8519`; 321,387 → 321,909 bytes (+522 bytes).

### 9.1 What changed in `index.html`
Two insertions in two functions. Nothing was removed or changed anywhere else.
- **Checked by character comparison:** `qa-evidence-phase12/rc01-orphan-note-fix/index-orphan-note.inserted-text.txt`.
- **Unified diff:** `index-orphan-note.diff.txt` (2 lines replaced).

1. **`repData()`, line 1474**, the "This requirement" coverage section. New field `w`:
   - It is built from `A.unlinked`, which `analyze()` already computes.
   - It is an empty string when there are no orphan cases.
2. **`renderRep()`, line 1488**: draws `w`, only when it is not empty, right after the section note, as `<p class="cwarn" role="note">`.
   - It uses the existing amber warning style and the existing `esc()` escaping.

**Difference from the proposal (section 8):** I dropped the always-on sentence. Your requirement 4 says no note when the orphan count is 0, so the explanation is now inside the orphan note.

Exact note text:
- **Singular:** "1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."
- **Plural:** "12 of 12 cases in scope are not linked to any requirement line (orphan cases): <10 IDs> and 2 more. They are counted in Test case distribution and Execution summary, but not in this table. Review and link them in Traceability → Orphan cases."

**Not changed** (each checked by the test in brackets):
- coverage calculations and mapping (ON-01, ON-03, ON-04);
- type classification (Other);
- execution results and data structures (checksums and the full suites);
- report columns, section titles and the existing section note (ON-01, ON-02, ON-07);
- the "All requirements" report (ON-07);
- Copy for Excel and CSV (ON-08: identical to the previous build).

### 9.2 New regression tests: `rc02.js` (RC-02, 12 tests, Automated, no AI)
- **Orphan count > 0:** ON-02, ON-04, ON-05, ON-06, ON-09, ON-10, ON-11.
- **Orphan count = 0:** ON-01, ON-03.
- **Unchanged parts:** ON-07, ON-08.

The same file also ran against the previous build (`cap_pre_on.html`, an extra check):
- The 7 "orphans > 0" tests fail there, because the previous build shows no note.
- The other 5 pass.

So the tests detect the change.

| ID | Group | Scenario | Expected | Actual (recorded by the test, shortened) | New build | Previous build |
|---|---|---|---|---|---|---|
| ON-00 | Setup | Fresh sample workspace | Sample loaded | page under test: cap.html; sample cases 12, all linked true | **Pass** | Pass |
| ON-01 | Orphans = 0 | Sample workspace, every case linked | No orphan note anywhere in Reports; section title, note, columns and rows as before | notes []; Traceability orphans []; hint "RQ-001 · Login sign-in (sample) · Module: Authentication. One row per requirement line."; title "Requirement coverage 5 rows"; coverage ["REQ-001:5","REQ-002:3","REQ-003:2","REQ-004:1","REQ-005:1"]; errors [] | **Pass** | Pass |
| ON-02 | Orphans > 0 | One orphan case, with a run and a Pass result (the RC-01 picture) | One note in the coverage section, right after the section note, with the exact count, case ID and the Traceability → Orphan cases pointer; the case ID matches Traceability's orphan list; columns and rows unchanged (all lines 0) | note ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."]; exact text matches true; inside coverage section true, right afte … | **Pass** | Fail |
| ON-03 | Orphans → 0 | Link the orphan case, then Reports | The note disappears; REQ-001 shows 1 case | notes []; coverage ["REQ-001:1","REQ-002:0","REQ-003:0","REQ-004:0","REQ-005:0"]; errors [] | **Pass** | Pass |
| ON-04 | Orphans > 0 | One orphan among linked cases | Note "1 of 13 cases … is not linked"; the linked counts per line are the same as in ON-01 | note ["1 of 13 cases in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."]; exact text matches true; coverage ["REQ-001:5","REQ-002:3","REQ … | **Pass** | Fail |
| ON-05 | Orphans > 0 | Twelve orphan cases (plural, list capped at 10 IDs) | Note "12 of 12 cases in scope are not linked … (orphan cases): <10 IDs> and 2 more. They are counted … link them …" | note ["12 of 12 cases in scope are not linked to any requirement line (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015, TC-LOGIN-016, TC-LOGIN-017, TC-LOGIN-018, TC-LOGIN-019, TC-LOGIN-020, TC-LOGIN-021, TC-LOGIN-022 and 2 more. They are counted in Test case distribution and Execution summar … | **Pass** | Fail |
| ON-06 | Orphans > 0 | A case loses its link when its requirement line is removed | Note appears with the case ID | notes while linked 0; after removing the line ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."]; errors [] | **Pass** | Fail |
| ON-07 | Unchanged | Scope "All requirements in the library" with an orphan case | No orphan note (this view already has the Orphan cases column); its columns unchanged; RQ-001 row Orphan cases 1 | notes []; columns 15 ["Requirement ID","Requirement title","Module","Version","Requirement lines","Fully covered","Partly covered","Not confirmed","Not covered","Confirmed coverage","Linked, incl. not confirmed","Cases","Orphan cases","Cases to review","Quality score"]; Orphan cases 1; errors [] | **Pass** | Pass |
| ON-08 | Unchanged | Copy for Excel and CSV output identical to the previous build | The 8 outputs are identical between the builds, and none contains the note | ON-04 cur: Excel 1775/1775 chars, CSV 1789/1789 chars, identical true; ON-04 all: Excel 1437/1437 chars, CSV 1443/1443 chars, identical true; ON-02 cur: Excel 1570/1570 chars, CSV 1578/1578 chars, identical true; ON-02 all: Excel 1363/1363 chars, CSV 1369/1369 chars, identical true | **Pass** | Pass |
| ON-09 | Escaping | Orphan case whose stored ID contains HTML | No element is injected and no script runs; the note shows the ID the app gives the case on load, as text | case ID after load "TC-LOGIN-013"; note ["1 of 12 cases in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."]; img elements in Reports 0; w … | **Pass** | Fail |
| ON-10 | Orphans > 0 | Unsaved draft with an orphan case | Scope "Unsaved draft"; note "1 of 1 case …" | Scope: Unsaved draft · no title (Module: not set).; note ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-001. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."]; coverage ["REQ-001: … | **Pass** | Fail |
| ON-11 | Orphans > 0 | Start-up on #rep with an orphan case (PRE-01 path) | The note is shown right away and equals the note shown when Reports is opened by its tab | #rep start ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. It is counted in Test case distribution and Execution summary, but not in this table. Review and link it in Traceability → Orphan cases."]; by tab same true; errors [] | **Pass** | Fail |

**RC-02 first run: 11 / 12. ON-10 failed because of my test helper, not the app.**
- The helper read the new case ID from the saved requirement record, but an unsaved draft is stored elsewhere (`tcg.scratch.v1`).
- I changed the helper to read the ID shown in the case editor (`rc02-test-fix.diff.txt`) and re-ran RC-02: 12 / 12.
- The app was not changed between the two runs.
- The first run's file is in `results-rc02-first-run/`.

### 9.3 Complete suite: run once on the new build (14 Dec 2026, 10:33–10:41 IST, built-in browser)
| Suite | Script(s), reused as they are | Passed / total | Failed |
|---|---|---|---|
| PRE-01 | `pre01.js` | 13 / 13 | 0 |
| Phase 12 | `p12.js` | 45 / 45 | 0 |
| Phase 11 | `p11.js` | 20 / 20 | 0 |
| RC-01 | `rc01.js` | 7 / 7 | 0 |
| RC-02 (new) | `rc02.js` | 12 / 12 | 0 |
| Phase 9 chain | `seed_A.js`, `st_A` … `st_X`, `st_J` ×3 viewports, `st_T0/T1/T/T2`, `st_S2n` (19 result files) | 144 / 144 | 0 |
| Phase 10 | `seed10.js`, `s10_M` … `s10_B3` (10 result files) | 73 / 73 | 0 |
| Audit | `aud1` … `aud7` | 81 / 91 | 10 |
| **Total** | | **395 / 405** | **10** |

- **The 10 failures are the known open audit bugs, unchanged:** AUD-VAL-07, GEN-01, VER-02, AI-12, EXE-07, REP-03, EXE-11, SEC-08, SEC-08b, INT-03. They are the same IDs as in every run since Phase 11. None of them is new.
- **Phase 9 + Phase 10 test types:** 167 Automated, 44 Mocked AI (Claude replaced by a mock, as in every phase), 6 Visual. **No real Claude was used.**

**Skipped, and why:**
- **No test inside these suites was skipped.**
- Not repeated, because they are one-off checks of earlier fixes on special builds and that code did not change:
  - the PRE-01 "previous build" comparison;
  - `p12_mut.js` and `p12_mut4.js` (mutation checks of Phase 12 fixes);
  - the 6 manual Phase 12 screenshots.
- **Not tested:** the claude.ai artifact itself, because nothing is published and I am not signed in.

**Commands:** every command I ran, from your approval until the commands file was written, is in `commands-executed.md`. That is 79 commands (bash, browser JS, navigation and screenshots), in order, with times, taken from this session's own log. The 30 headings marked "test run" name the scripts each one ran.

### 9.4 Existing test files and evidence were not overwritten
SHA-256 checksums were taken before the change and again after all runs (`checksums/`):
- **Evidence:** all 521 existing files in `qa-evidence-*` are unchanged; none removed. The new evidence is only in the new folder `qa-evidence-phase12/rc01-orphan-note-fix/`.
- **Test scripts:** all 100 existing `*.js` / `*.py` test files are unchanged. Two were added: `rc02.js` and `on_fix.py` (the patch script).
- **Project files:** only `index.html` changed, plus this report, which got section 9 appended after the check. The other QA reports are unchanged.
- **Test pages:** `p11_sync.py` regenerated `cap.html`, `nostore.html`, `quota.html`, `quota2.html` and the site copy of `index.html` from the new `index.html`, as in every phase. They are copies of the app, not test scripts. The previous build's page was saved first as a new file, `cap_pre_on.html`.
- **Results:** the scratch results folder from the previous run was moved aside (`results-p12-run4-pre01-rc01`), not overwritten.
- *(Path note, added 14 Dec 2026: `p11_sync.py`, the test pages `cap.html`, `nostore.html`, `quota.html`, `quota2.html`, `cap_pre_on.html`, the site copy of `index.html`, `site/*.js`, `qa/*.py` and `results-p12-run4-pre01-rc01` are in the temporary scratch folder used for the test runs, outside the repository; a reboot can clear it. Repository paths are `index.html`, the `QA-*.md` reports and everything under `qa-evidence-*/`. Copies of the scripts used are in `qa-evidence-phase12/rc01-orphan-note-fix/tests/`.)*

### 9.5 Evidence (`qa-evidence-phase12/rc01-orphan-note-fix/`)
- `results/`: 44 JSON files. That is every suite above, plus the RC-02 run on the previous build and the 2 backups exported by AUD-6.
- `results-rc02-first-run/`: the 11 / 12 run.
- `tests/`: `rc02.js`, `on_fix.py` and `rc02_first_run_before_draft_fix.js`.
- `index-orphan-note.diff.txt`, `index-orphan-note.inserted-text.txt` and `rc02-test-fix.diff.txt`.
- `commands-executed.md` and `checksums/` (before and after).
  - *(Note added 14 Dec 2026, before commit: in `commands-executed.md`, the Claude session-log paths, the session ID and the session scratch-folder path were replaced with placeholders. The placeholders are explained at the top of the file. Every command is otherwise unchanged, and the unredacted original is kept outside the repository.)*
  - *(Note added 15 Dec 2026, before commit: `checksums/` also list `qa-evidence-phase12/tests/p11_sync.py`, `tests/serve_p12.py` and `pre01-fix/index-before-after-pre01.diff.txt` by their hashes from before the session scratch number in them was replaced with `<session-id>`. See the 15 Dec note at the end of `qa-evidence-phase12/TEST-PAGES.txt`.)*
- `screenshots/`:
  - `1-orphan-note-shown-1-orphan.jpg`: the amber note under the coverage section note.
  - `2-no-note-after-linking-0-orphans.jpg`: the same requirement after linking the case; no note.

## 10. Low findings L1–L4: final implementation (14 Dec 2026). **Not published, not committed: waiting for your approval**

- **Live artifact:** still version 1797101432-1e9b (build `5125ff60…ec78`), which has no orphan note.
- **Local `index.html`:** `3347277f…8519` → `8074e625…5fff`; 321,909 → 322,076 bytes.
- **Why:** a read-only code review of the section 9 change found no Critical, High or Medium issues and 4 Low ones (L1–L4). You approved fixing all four.
- **Full write-up and evidence:** `qa-evidence-phase12/rc01-orphan-note-low-fixes/README.md`.

### 10.1 What changed in `index.html` (compared with the section 9 build)
| Line | Finding | Change |
|---|---|---|
| 70 (new line) | L1: a long case ID with no break made the page wider than a 375 px screen | `#rp-body .cwarn{overflow-wrap:anywhere}`. Only the orphan note uses `.cwarn` inside the Reports body. |
| 1475 | L2: "counted in … Execution summary" was not true for a case that is in no test run | The second sentence now says the case is included in Test case distribution, but not in this requirement's coverage table. |
| 1475 | L3: with no requirement lines, "Review and link" could not be done | With zero requirement lines, the last sentence is "Add requirement lines first, then link this case / these cases in Traceability." With lines, it is unchanged. |

- Every line after line 69 moved down by one. The note paragraph from section 9 (now line 1489) is unchanged.
- Coverage calculations, mapping, classification, data structures, report columns, section titles and the Excel / CSV exports are unchanged.

### 10.2 Final note text
- **1 orphan, lines exist:** "1 of 13 cases in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."
- **3 of 15:** "3 of 15 cases in scope are not linked to any requirement line (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015. These cases are included in Test case distribution, but not in this requirement's coverage table. Review and link them in Traceability → Orphan cases."
- **Zero requirement lines:** "2 of 2 cases in scope are not linked to any requirement line (orphan cases): TC-001, TC-002. These cases are included in Test case distribution, but not in this requirement's coverage table. Add requirement lines first, then link these cases in Traceability."
- More than 10 orphans: the first 10 IDs, then "and N more", as before.

### 10.3 Tests (L4) and results
- **New file `rc02v2.js`** (RC-02 v2, 17 tests, Automated, no AI). `rc02.js` is kept unchanged.
  - ON-00…ON-11 are the RC-02 tests with the new wording.
  - New tests:
    - ON-12: 3 orphans of 15 cases.
    - ON-13: exactly 10 orphans, no "and N more".
    - ON-14: 11 orphans, "and 1 more".
    - ON-15: zero requirement lines, then one line added.
    - ON-16: 375 px frame, 40-character case ID, page width measured.
  - **Result: 17 / 17 Pass.**
- **Complete suite, run once on the new build:**
  | Suite | Passed / total |
  |---|---|
  | RC-02 v2 | 17 / 17 |
  | PRE-01 | 13 / 13 |
  | Phase 12 | 45 / 45 |
  | Phase 11 | 20 / 20 |
  | RC-01 | 7 / 7 |
  | Phase 9 | 144 / 144 |
  | Phase 10 | 73 / 73 |
  | Audit | 81 / 91 |
  | **Total** | **400 / 410** |

  - The 10 failures are the known open audit bugs: AUD-VAL-07, GEN-01, VER-02, AI-12, EXE-07, REP-03, EXE-11, SEC-08, SEC-08b, INT-03.
  - No real Claude was used. 44 of the Phase 9 / 10 tests use a mocked Claude.
- **Extra checks, not counted in the total:**
  - RC-02 v2 on the section 9 build: 5 / 17. The tests detect every change.
  - The old `rc02.js` on the new build: 5 / 12. The 7 failures differ only in the L2 sentence.
- **375 px in the browser itself:** the page is 375 px wide and has no horizontal overflow. The screenshot is in the evidence folder.
- **Known, not changed (out of scope):** after a case is renamed to a long ID, the status line still widens a 375 px page until the next message or a reload.

### 10.4 Paths
- **Repository:** `index.html`, the `QA-*.md` reports and everything under `qa-evidence-*/`.
- **Temporary scratch folder:** used for the test runs, outside the repository; a reboot can clear it.
  - `site/…`: the test pages (`cap.html`, `nostore.html`, `quota*.html`, `cap_pre_on.html`, `cap_pre_low.html`) and the test scripts as they were run.
  - `qa/…`: the patch scripts and the results folders, such as `results-p12-run4-pre01-rc01` and `results-p12-run5-orphan-note`.
  - Copies of the scripts used are in each evidence folder's `tests/`.
- **Kept outside the repository** (`../tcg-preserved-builds/originals-not-for-git/`): the original live screenshot (`.webp` and `.png`) and the unredacted `commands-executed.md` files, with `SHA256SUMS`.
  - *(15 Dec 2026)* Also kept there, in `before-scratch-id-redaction/`: `tests/p11_sync.py`, `tests/serve_p12.py` and `pre01-fix/index-before-after-pre01.diff.txt` as they were before the scratch number was replaced.
- **Build copies:** exact copies of each `index.html` build are kept outside the repository, in the folder next to it: `../tcg-preserved-builds/`, with `SHA256SUMS`. The builds are `47a33092` (Phase 11, git HEAD), `cb5b7ab4` (Phase 12), `5125ff60` (Phase 12 + PRE-01, live), `3347277f` (orphan note) and `8074e625` (L1–L4).

### 10.5 Documentation corrections (14 Dec 2026)
These are documentation-only changes. No test result was changed.
- **Section 9:** "This folder is not a git repository" was wrong. It is corrected in place, with a note.
- **Section 9.4:** a path note was added.
- **Section 8:** the heading now points to sections 9 and 10.
- **Section 9:** marked as superseded in part.
- **Section 10:** added.
- **Section 2a (before commit):** a note was added. The full-desktop live screenshot is replaced in the repository by a crop of the app panel, and the originals are kept outside the repository.
- **Section 9.5 and the L1–L4 folder (before commit):** session identifiers in both `commands-executed.md` files were replaced with placeholders.
- **Checksums:** the `checksums/` files in `rc01-orphan-note-fix/` and `rc01-orphan-note-low-fixes/` were not changed.
  - They still list the original screenshot and the unredacted `rc01-orphan-note-fix/commands-executed.md`.
  - Those originals, with exactly those hashes, are kept outside the repository.
- **Session scratch number (before commit, 15 Dec 2026):** in `tests/p11_sync.py`, `tests/serve_p12.py` and the first header line of `pre01-fix/index-before-after-pre01.diff.txt`, the session number in the scratch-folder path was replaced with `<session-id>`.
  - Nothing else in those files changed. The redacted diff still turns build `cb5b7ab4` into `5125ff60`.
  - The originals are kept outside the repository. The `checksums/` files still list these three by their original hashes.
- **Project paths (reviewed 15 Dec 2026, not changed):** the 30 lines with the local project path in 12 files are all inside scripts or recorded commands.
  - They are the paths those commands ran against, so they were kept as they are.
  - The same path is already in 7 files committed before Phase 12.
