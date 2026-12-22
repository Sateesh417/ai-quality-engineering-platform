# Orphan-case note: Low findings L1–L4 implemented locally (14 Dec 2026)

**Not published. Not committed yet: waiting for your approval.** The project folder is a git repository (branch `main`). *(Corrected 14 Dec 2026: the first version of this README wrongly said the folder was not a git repository.)*
- Live artifact: still version 1797101432-1e9b (build `5125ff60…`), which has no orphan note.
- Local `index.html`: `3347277f…8519` (the previous approved note) → **`8074e625b57300f943b84d32842e0f090c2dea1082504804b370b752b3e75fff`**, 322,076 bytes.
- `QA-INVESTIGATION-RC01.md` was not changed while L1–L4 were implemented and tested. It was updated afterwards, in the documentation-correction step: section 10 was added and a false statement corrected. This README is the write-up of the L1–L4 step.

## 1. Exact changed lines in `index.html`
This step changed 2 places, checked against the saved copy of `3347277f`: `index-low-fixes.diff.txt`. The renderRep line from the approved change (line 1489, formerly 1488) is untouched.

| Line | Finding | Change |
|---|---|---|
| 70 (new line) | L1 | `#rp-body .cwarn{overflow-wrap:anywhere}`. Only the orphan note uses `.cwarn` inside the Reports body, so no other element is affected. |
| 1475 (was 1474) | L2 | Inside the `w` text only. Removed: `It is / They are counted in Test case distribution and Execution summary, but not in this table.` Inserted: `This case is / These cases are included in Test case distribution, but not in this requirement's coverage table.` |
| 1475 (was 1474) | L3 | The last sentence depends on the requirement lines (`u.a.R.length`). With lines: unchanged, `Review and link it/them in Traceability → Orphan cases.` With zero lines: `Add requirement lines first, then link this case/these cases in Traceability.` |

Because one CSS line was inserted at line 70, every later line moved down by one (for example 1474 → 1475 and 1488 → 1489). No other line changed. *(Corrected 14 Dec 2026: this sentence first said that only line 1474 moved.)*

**Compared with the live build `5125ff60`:** 3 places in total (`index-cumulative-vs-live.diff.txt`):
- the new CSS line 70;
- the `w` field on line 1475;
- the note paragraph on line 1489.

**Not changed:**
- coverage calculations, requirement mapping, classifications, execution results, data structures;
- report columns, section titles, the other report sections;
- Copy for Excel / CSV: ON-08 shows the output is identical to the live build in 4 data/scope combinations.

Patch script: `tests/on_fix2.py`. It refuses to run on any build except `3347277f`, and each old text must occur exactly once.

## 2. Wording now shown
- 1 orphan, lines exist: "1 of 13 cases in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."
- 3 of 15: "… (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015. These cases are included in Test case distribution, but not in this requirement's coverage table. Review and link them in Traceability → Orphan cases."
- Zero requirement lines: "2 of 2 cases in scope are not linked to any requirement line (orphan cases): TC-001, TC-002. These cases are included in Test case distribution, but not in this requirement's coverage table. Add requirement lines first, then link these cases in Traceability."

**Accuracy (L2).** Test case distribution counts every case in scope, whether or not it is in a run, so the sentence is true for every orphan case. ON-04 checks an orphan that is in no run: Test case distribution says "13 cases in scope.", Execution summary has 0 rows, and the note does not mention Execution summary.

## 3. Tests

### 3.1 New suite `rc02v2.js` (RC-02 v2, 17 tests, Automated, no AI): 17 / 17 Pass
- `rc02.js` is an existing test script, so it was not edited. `rc02v2.js` is a new file:
  - ON-00…ON-11 are the RC-02 tests, with the expected note updated to the L2 wording.
  - ON-04 also checks the L2 accuracy points above.
  - ON-12…ON-16 are new (L4).
  - One shared helper changed for every test: `load()` takes a frame width (default 1280 px, as before; ON-16 uses 375 px), and the test frame now has `border:0`. See `rc02-to-rc02v2.diff.txt`. *(Added 14 Dec 2026: the first version of this README did not mention it.)*
- Every new test reads the rendered DOM: the note's text and position, the table rows, the Traceability orphan list. ON-16 also measures the page width in a frame that is 375 px wide.

| ID | Group | Scenario | Actual (recorded by the test, shortened) | New build | Build before L1–L3 (extra) | Old rc02.js on new build (extra) |
|---|---|---|---|---|---|---|
| ON-00 | Setup | Fresh sample workspace | page under test: cap.html; sample cases 12, all linked true | **Pass** | Pass | Pass |
| ON-01 | Orphans = 0 | Sample workspace, every case linked | notes []; Traceability orphans []; hint "RQ-001 · Login sign-in (sample) · Module: Authentication. One row per requirement line."; title "Requirement coverage 5 rows"; coverage ["REQ-001:5","REQ-002:3","REQ-003:2","REQ-004:1","REQ-005:1"]; errors [] | **Pass** | Pass | Pass |
| ON-02 | Orphans > 0 | One orphan case, with a run and a Pass result (the RC-01 picture) | note ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."]; exact text matches true; inside coverage section true, right after the section note true; Traceability orphans ["TC-LOGIN-013"]; coverage ["REQ-001:0","REQ-002:0","REQ-003:0"," … | **Pass** | Fail | Fail |
| ON-03 | Orphans → 0 | Link the orphan case, then Reports | notes []; coverage ["REQ-001:1","REQ-002:0","REQ-003:0","REQ-004:0","REQ-005:0"]; errors [] | **Pass** | Pass | Pass |
| ON-04 | Orphans > 0 | One orphan among linked cases, not in any test run (L2 wording) | note ["1 of 13 cases in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."]; exact text matches true; mentions Execution summary false; Test case distribution "13 cases in scope."; Execution summary rows 0; coverage ["REQ-001:5","REQ-002:3","REQ-003:2 … | **Pass** | Fail | Fail |
| ON-05 | Orphans > 0 | Twelve orphan cases (plural, list capped at 10 IDs) | note ["12 of 12 cases in scope are not linked to any requirement line (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015, TC-LOGIN-016, TC-LOGIN-017, TC-LOGIN-018, TC-LOGIN-019, TC-LOGIN-020, TC-LOGIN-021, TC-LOGIN-022 and 2 more. These cases are included in Test case distribution, but not in this requirement's coverage table. Review and link them in Traceability → Orphan cases."]; exact text matches true; Trac … | **Pass** | Fail | Fail |
| ON-06 | Orphans > 0 | A case loses its link when its requirement line is removed | notes while linked 0; after removing the line ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."]; errors [] | **Pass** | Fail | Fail |
| ON-07 | Unchanged | Scope "All requirements in the library" with an orphan case | notes []; columns 15 ["Requirement ID","Requirement title","Module","Version","Requirement lines","Fully covered","Partly covered","Not confirmed","Not covered","Confirmed coverage","Linked, incl. not confirmed","Cases","Orphan cases","Cases to review","Quality score"]; Orphan cases 1; errors [] | **Pass** | Pass | Pass |
| ON-08 | Unchanged | Copy for Excel and CSV output identical to the previous build | ON-04 cur: Excel 1775/1775 chars, CSV 1789/1789 chars, identical true; ON-04 all: Excel 1437/1437 chars, CSV 1443/1443 chars, identical true; ON-02 cur: Excel 1570/1570 chars, CSV 1578/1578 chars, identical true; ON-02 all: Excel 1363/1363 chars, CSV 1369/1369 chars, identical true | **Pass** | Pass | Pass |
| ON-09 | Escaping | Orphan case whose stored ID contains HTML | case ID after load "TC-LOGIN-013"; note ["1 of 12 cases in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."]; img elements in Reports 0; window.__xss undefined; errors [] | **Pass** | Fail | Fail |
| ON-10 | Orphans > 0 | Unsaved draft with an orphan case | Scope: Unsaved draft · no title (Module: not set).; note ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-001. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."]; coverage ["REQ-001:0","REQ-002:0"]; errors [] | **Pass** | Fail | Fail |
| ON-11 | Orphans > 0 | Start-up on #rep with an orphan case (PRE-01 path) | #rep start ["1 of 1 case in scope is not linked to any requirement line (orphan case): TC-LOGIN-013. This case is included in Test case distribution, but not in this requirement's coverage table. Review and link it in Traceability → Orphan cases."]; by tab same true; errors [] | **Pass** | Fail | Fail |
| ON-12 | Orphans > 0 | 3 orphan cases among 15 (plural, no "more") | note ["3 of 15 cases in scope are not linked to any requirement line (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015. These cases are included in Test case distribution, but not in this requirement's coverage table. Review and link them in Traceability → Orphan cases."]; exact text matches true; Traceability orphans ["TC-LOGIN-013","TC-LOGIN-014","TC-LOGIN-015"]; Test case distribution "15 cases in scope.";  … | **Pass** | Fail | n/a (new test) |
| ON-13 | Orphans > 0 | Exactly 10 orphan cases (all IDs listed, no "and N more") | note ["10 of 10 cases in scope are not linked to any requirement line (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015, TC-LOGIN-016, TC-LOGIN-017, TC-LOGIN-018, TC-LOGIN-019, TC-LOGIN-020, TC-LOGIN-021, TC-LOGIN-022. These cases are included in Test case distribution, but not in this requirement's coverage table. Review and link them in Traceability → Orphan cases."]; exact text matches true; has "and N more … | **Pass** | Fail | n/a (new test) |
| ON-14 | Orphans > 0 | 11 orphan cases ("and 1 more") | note ["11 of 11 cases in scope are not linked to any requirement line (orphan cases): TC-LOGIN-013, TC-LOGIN-014, TC-LOGIN-015, TC-LOGIN-016, TC-LOGIN-017, TC-LOGIN-018, TC-LOGIN-019, TC-LOGIN-020, TC-LOGIN-021, TC-LOGIN-022 and 1 more. These cases are included in Test case distribution, but not in this requirement's coverage table. Review and link them in Traceability → Orphan cases."]; exact text matches true; "and … | **Pass** | Fail | n/a (new test) |
| ON-15 | Zero requirement lines (L3) | Orphan cases while the requirement has no lines, then a line is added | requirement box ""; Scope: Unsaved draft · no title (Module: not set).; no lines: note ["2 of 2 cases in scope are not linked to any requirement line (orphan cases): TC-001, TC-002. These cases are included in Test case distribution, but not in this requirement's coverage table. Add requirement lines first, then link these cases in Traceability."], exact true, coverage rows 0, "No data yet."; after 1 line: note ["2 o … | **Pass** | Fail | n/a (new test) |
| ON-16 | Layout (L1) | 375px wide page, orphan case with a 40-character ID without breaks | case ID after rename 40 chars; before reload (rename status shown "Changed TC-LOGIN-013 to WWWWWWWWWWWWWWWW…") page scroll width 653; after reload: frame width 375, page visible width 375, page scroll width 375, note box 338, note content 338, overflow-wrap anywhere, status ""; control (overflow-wrap normal) page scroll width 632, restored 375; note exact true; errors [] | **Pass** | Fail | n/a (new test) |

**Extra checks (not counted in the totals):**
- **RC-02 v2 on the build before L1–L3** (`cap_pre_low.html`, `3347277f`): 5 / 17. The 12 failures are every test that expects the new wording or guidance, plus ON-16. In ON-16 the old build's note made the page 632 px wide. So the new tests detect each change.
- **Old `rc02.js`, unchanged, on the new build:** 5 / 12. The 7 failures are exact-text checks. For each one I checked that the shown note equals the RC-02 v2 expected text, and that it differs from the old expected text only in sentence 2, the L2 wording. Nothing else changed. ON-01, 03, 07 and 08 still pass: no note at 0 orphans, the note disappears after linking, the All requirements view is unchanged, and exports are identical.

### 3.2 Complete suite: run once on the new build (12:04–12:14 IST, built-in browser, existing scripts reused unchanged)
| Suite | Scripts | Passed / total | Failed |
|---|---|---|---|
| RC-02 v2 (orphan note) | `rc02v2.js` | 17 / 17 | 0 |
| PRE-01 | `pre01.js` | 13 / 13 | 0 |
| Phase 12 | `p12.js` | 45 / 45 | 0 |
| Phase 11 | `p11.js` | 20 / 20 | 0 |
| RC-01 | `rc01.js` | 7 / 7 | 0 |
| Phase 9 chain | `seed_A`, `st_A` … `st_X`, `st_J` ×3 viewports (1024, 768, 375), `st_T0/T1/T/T2`, `st_S2n` (19 result files) | 144 / 144 | 0 |
| Phase 10 | `seed10`, `s10_M` … `s10_B3` (10 result files) | 73 / 73 | 0 |
| Audit | `aud1` … `aud7` | 81 / 91 | 10 |
| **Total** | | **400 / 410** | **10** |

- **Known failures, all in the audit, unchanged:** AUD-VAL-07, AUD-GEN-01, AUD-VER-02, AUD-AI-12, AUD-EXE-07, AUD-REP-03, AUD-EXE-11, AUD-SEC-08, AUD-SEC-08b, AUD-INT-03. These are the same 10 IDs as in every run since Phase 11. There are no new failures.
- **Test types in Phase 9 + 10:** 167 Automated, 44 Mocked AI (Claude replaced by a mock), 6 Visual. **No real Claude was used.**
- **Skipped:** no test inside these suites. Not repeated, as before, because they are one-off checks of earlier fixes on special builds: the PRE-01 previous-build comparison, `p12_mut.js`, `p12_mut4.js` and the 6 manual Phase 12 screenshots. The claude.ai artifact itself was not tested, because nothing is published.

## 4. 375 px check in the browser itself (not a frame)
- **Setup:** built-in browser in the mobile preset (375 × 812), sample data, all cases deleted, one case added, its ID changed to 40 × "W" in the case editor, page reloaded, Reports opened.
- **Measured:** window width 375, page visible width 375, page scroll width 375, note box 338, note content 338, `overflow-wrap: anywhere`. **No horizontal overflow.**
- **Screenshots:** `screenshots/1-375px-40-char-id-wraps-page-375.jpg`; the L3 note at desktop width is `screenshots/2-zero-requirement-lines-guidance.jpg`.

**Known, out of scope, not changed:** the status line after a rename ("Changed TC-LOGIN-013 to WWWW…") still widens the page to 653 px at 375 px until the next status message or a reload. ON-16 records this before the reload. It is the separate `#status` element, existed before this feature, and is not part of the orphan note, so it was left alone as instructed.

## 5. Files: nothing existing overwritten (SHA-256 before vs after, `checksums/`)
*Paths (note added 14 Dec 2026):*
- **Repository:** paths starting with `qa-evidence-`, `QA-…md` and `index.html`.
- **Temporary scratch folder:** `site/…`, `qa/…`, `cap_pre_on.html`, `cap_pre_low.html` and `results-p12-run5-orphan-note` are in the scratch folder used for the test runs. It is outside the repository, and a reboot can clear it.
- **Copies:** the scripts used are in `tests/` here and in the other evidence folders. Exact copies of every `index.html` build are kept outside the repository in `../tcg-preserved-builds/`.

- **Evidence:** all 581 existing files in `qa-evidence-*` are unchanged and none was removed. That count includes the previous `rc01-orphan-note-fix/` folder. The new evidence is only in this folder.
- **Test scripts:** all 102 existing `*.js` / `*.py` are unchanged; `rc02.js` is still `32f1b4c0…`. Two were added: `rc02v2.js` and `on_fix2.py`.
- **Test pages:**
  - `p11_sync.py` regenerated `cap.html`, `nostore.html`, `quota.html`, `quota2.html` and the site copy of `index.html` from the new `index.html`, as in every phase. They are app copies, not test scripts.
  - The build before this step was saved first as a new file, `cap_pre_low.html`.
  - `cap_pre_on.html` (the live build, used by ON-08) is unchanged.
- **Project:** only `index.html` changed. The `QA-*.md` reports are unchanged. This was true when the checksums were taken. `QA-INVESTIGATION-RC01.md` was corrected later, so its hash in `checksums/after-project.sha` is the hash from before the correction.
- **Results:** the previous scratch results folder was moved aside (`results-p12-run5-orphan-note`), not overwritten.

## 6. Folder contents
- `results/`: 45 JSON files. That is every suite above, the 2 extra RC-02 runs, and the 2 backups exported by AUD-6.
- `tests/`: `rc02v2.js` and `on_fix2.py`.
- `index-low-fixes.diff.txt`: this step.
- `index-cumulative-vs-live.diff.txt`: everything compared with the live build.
- `rc02-to-rc02v2.diff.txt`: how the new suite differs from `rc02.js`.
- `commands-executed.md`: every command, in order, with times. Session identifiers were replaced with placeholders before commit; see the note at the top of that file.
- `checksums/`.
- `screenshots/`.

## 7. Corrections log (14 Dec 2026, documentation only; no test result changed)
- **Line 3:** the README said the folder is not a git repository. It is one (branch `main`). Corrected.
- **Section 1:** "the only line that moved is 1474 → 1475" was wrong, because every line after line 69 moved down by one. Corrected.
- **Section 3.1:** added the change to the shared `load()` helper in `rc02v2.js`.
- **Section 5:** added which paths are in the repository and which are in the temporary scratch folder, and that `after-project.sha` predates the correction of `QA-INVESTIGATION-RC01.md`.
- **Line 6:** updated to say that `QA-INVESTIGATION-RC01.md` was changed in the correction step.
- **Section 6, `commands-executed.md` (before commit, approved):** the Claude session-log paths, the session ID and the session scratch-folder path were replaced with placeholders.
  - Every command is otherwise unchanged.
  - The unredacted original (SHA-256 `568cd7f3…`) is kept outside the repository.
- **Checksums (not changed):** `checksums/before-evidence.sha` and `after-evidence.sha` still list three files by their original hashes.
  - The files: `rc01-orphan-note-fix/commands-executed.md` (now redacted) and the original live screenshot, `.webp` and `.png`.
  - The screenshot's originals are not in the repository. The repository has a crop of the app panel instead: `rc01-investigation/live-confirmation/live-after-linking-traceability-14dec-app-panel.png`.
  - The originals, with exactly those hashes, are kept outside the repository.
  - Section 5's "581 existing files unchanged" was true when the checksums were taken.
- **Session scratch number (15 Dec 2026, before commit):** in three Phase 12 files (`tests/p11_sync.py`, `tests/serve_p12.py` and the header of `pre01-fix/index-before-after-pre01.diff.txt`), the session number in the scratch-folder path was replaced with `<session-id>`.
  - Nothing else in them changed. The originals are kept outside the repository.
  - `checksums/` here and in `rc01-orphan-note-fix/` still list these three by their original hashes.
- **Project paths (reviewed 15 Dec 2026, not changed):** the local project path in `tests/on_fix2.py` and in `commands-executed.md` is inside scripts and recorded commands, so it was kept as it is.
