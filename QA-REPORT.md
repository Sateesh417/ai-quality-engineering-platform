# QA Test Management Workspace: implementation and regression report

- **Artifact:** https://claude.ai/artifact/1TDpASDHf3ZyhWMTJAZaAp
- **Version:** 1797053480-7bf7. It replaces version 1797049637-88f2, which was backed up before any change.
- **Source:** `index.html` in this folder (243,967 bytes).
- **Test date:** 12 Dec 2026.
- **Test browser:** built-in Chromium pane. The page was served from 127.0.0.1:8791.

## How it was tested

- **Automated:** JavaScript test scripts drove the real page: clicks, typing, dialogs, reloads, storage checks and exports. Every result below comes from a run that actually happened.
- **Visual check:** screenshots reviewed by Claude for desktop (1280), tablet (768), mobile (375), and light and dark mode.
- **Claude responses were MOCKED.** The test browser is not inside Claude, so `claude.use('sample')` was replaced by a stub.
  - Every Generate and AI-review test checks how the app handles Claude's answers. None of them is a real Claude result.
  - Real Claude testing is **Blocked**.
- **Not executed by a human tester:** screen-reader testing and a full browser restart.

## Implementation summary

- **Library and drafts**
  - New requirement opens a temporary draft. A draft enters the library only through Save, Save as draft or Generate.
  - Empty requirements are never saved.
  - Discard asks for confirmation. Leaving with an unsaved draft triggers a warning.
  - Statuses: Draft, Saved, Archived.
  - The library table has 11 columns, plus search and filters for status, module and platform.
  - Library actions: rename, change ID, duplicate (with or without cases), archive, restore and delete. Delete is confirmed and offers "Archive instead".
- **Stable IDs and change management**
  - Each requirement has an internal key that never changes. The visible Requirement ID can be edited and is validated: it must be unique and use allowed characters.
  - Each case has an internal key.
  - Every description edit creates a new version and a change-history entry (old value, new value, affected cases).
  - Linked cases are flagged "Needs review" and are never changed silently.
- **RTM**
  - Coverage counts only links that are not low-confidence.
  - Each link shows a confidence level (High / Medium / Low) and its source (AI / Auto-link / Manual / Imported).
  - Links can be confirmed. Low-confidence and wrong mappings are flagged.
  - Two views: by requirement and by case. Filters for status, platform and mapping.
  - Suggested links must be accepted or rejected; nothing is linked automatically.
  - Exports: Excel copy, mapping chain, CSV.
- **Count and platform**
  - Count is a number box (1 to 100) plus a slider. AI recommended stays the default.
  - More than 100 cases come from Add more, in batches of 25, with duplicates removed.
  - A summary shows requested, generated and remaining counts, with a "Generate the remaining" button.
  - Platforms can be multi-selected. Each platform gets its own generation, and every case carries a platform tag.
- **AI review**
  - The panel shows the review number, time, and "Cases reviewed in their current form X of N".
  - Findings can be filtered by severity and status, including stale findings, and grouped by requirement or by case.
  - A fix shows a before/after preview and is applied only after confirmation; it can be undone.
  - Findings can be ignored, resolved or reopened.
  - Findings for changed cases are detected as stale. "Re-review changed cases" checks only those; earlier findings for them are marked superseded with their status kept.
  - The prompt includes all 11 checks.
- **Execution (new tab)**
  - Test runs have one platform each, with filters for requirement, module, priority, type and status.
  - Statuses: Pass, Fail, Blocked, Not Applicable, Not Run.
  - Each result records actual result, notes, tester, date, environment, build, defect and an evidence reference.
  - Retest is supported. Results are append-only: earlier results are kept and cannot be changed.
  - The run summary shows counts, pass rate and progress. Results export to Excel or CSV.
- **Reports (new tab)**
  - Eight sections: requirement coverage, case distribution, platform coverage, execution summary, failed and blocked cases, defect references, AI findings, quality trend.
  - Scope can be the current requirement or the whole library. Excel copy and CSV export.
- **Data safety**
  - JSON backup includes the library and test runs.
  - Import shows a preview first. Imported items get new IDs and never overwrite existing ones; invalid backups are rejected.
  - A one-time migration keeps all old data and turns old empty records into drafts without deleting them.
  - The app says clearly that data is stored per browser and per device, with no cloud sync.

## Bugs found during this QA and fixed before publishing

1. With several platforms selected, the missing-scenario list named the wrong platform ("No API case yet for Web"). Gaps are now worked out per platform.
2. Quality had no platform-mismatch check. A rule-based check was added for UI steps in API cases, phone gestures in Web or Desktop cases, and similar mismatches.
3. Generate asked "Replace existing cases?" before checking that Claude was available. It now checks Claude first.
4. Two tabs with the app open could overwrite each other's library index. When another tab changes the data, this tab now stops saving and asks you to reload.
5. With browser storage blocked, opening another requirement lost the previous one. Data is now kept in memory for the session, and the app warns that nothing is saved.
6. Layout problems:
   - At 1280 px the Reports tab was clipped and the case search box shrank to 26 px.
   - On tablet and mobile the Execution table was cut off; it now shows as cards.
7. Keyboard and accessibility problems:
   - The tab list had no Home/End keys or roving tabindex.
   - Jumping from RTM to a case did not clear the "Needs review" filter or move focus.
   - The copy textarea had no label.
   - The message for an unsaved test result contradicted itself.

## Phase 8 checklist results

### A. Requirement Library

| # | Test | Result | How |
|---|---|---|---|
| A1 | Create a new draft | Pass | Automated |
| A2 | Open New Requirement repeatedly | Pass: no extra records | Automated |
| A3 | Blank records stay out of the saved library | Pass | Automated |
| A4 | Save a valid requirement | Pass | Automated |
| A5 | Save as draft | Pass | Automated |
| A6 | Discard a draft (unsaved and library draft) | Pass: confirmation shown | Automated |
| A7 | Rename | Pass | Automated |
| A8 | Change Requirement ID | Pass: duplicate and invalid IDs rejected, mappings unchanged, exports use the new ID | Automated |
| A9 | Duplicate (with and without cases) | Pass: new ID, new keys, version 1 | Automated |
| A10 | Archive and restore (including the open requirement) | Pass | Automated |
| A11 | Delete with confirmation (cancel, archive instead, delete) | Pass | Automated |
| A12 | Search and filter (text, status, module, platform) | Pass | Automated |
| A13 | Refresh and persistence (draft, saved data, review flags) | Pass | Automated |
| A14 | Export and import | Pass using the clipboard path. JSON file download is **Blocked** outside Claude. | Automated |
| A15 | Old requirements and cases intact after migration from the previous live version | Pass: 4 of 4 records identical, 2 empty ones became drafts | Automated |

### B. Test Case Management (Claude MOCKED)

| # | Test | Result | How |
|---|---|---|---|
| B1 | Generate for a new requirement (multi-platform) | Pass | Automated |
| B2 | Exactly 1, 10, 50 and 100 cases | Pass: 50 cases came in 2 batches, 100 in 4 | Automated |
| B3 | Invalid counts: 0, -3, 2.5, empty, 101, abc | Pass: each shows an error and Generate is blocked | Automated |
| B4 | Add more | Pass: 3 duplicates skipped, remaining count shown, total reached 110 | Automated |
| B5 | Edit every important field | Pass: the case key is kept | Automated |
| B6 | Add and delete a case, with undo | Pass | Automated |
| B7 | Duplicate a case | Pass | Automated |
| B8 | Search and filter (text, type, platform, needs review) | Pass | Automated |
| B9 | Unique Test Case IDs | Pass within each requirement | Automated |
| B10 | Requirement links survive edits and refresh | Pass | Automated |
| B11 | Exports | Excel, Jira and Gherkin copies pass. CSV file download is **Blocked** outside Claude. | Automated |

### C. RTM

| # | Test | Result | How |
|---|---|---|---|
| C1 | Map one case to one requirement | Pass | Automated |
| C2 | Map cases to multiple requirements | Pass, and flagged "Linked to 3 requirements" | Automated |
| C3 | Unlink, with undo | Pass | Automated |
| C4 | Link suggestions: accept and reject; a rejected link is not suggested again | Pass. Suggestions are **keyword-based, not Claude**. | Automated |
| C5 | Incorrect and ambiguous mappings | Pass: flagged low confidence and not counted | Automated |
| C6 | Orphan cases | Pass | Automated |
| C7 | Uncovered requirements | Pass | Automated |
| C8 | Change Requirement ID and verify every mapping | Pass | Automated |
| C9 | Edit requirement text and check impact warnings | Pass: 3 cases flagged, version 2 history recorded | Automated |
| C10 | Excel export (RTM and mapping chain) | Pass | Automated |

### D. Quality and AI Review (AI = Claude MOCKED)

| # | Test | Result | How |
|---|---|---|---|
| D1–D5 | Missing steps, expected results and preconditions; vague results; duplicates | Pass | Automated |
| D6 | Unsupported cases | Pass | Automated |
| D7 | Incorrect mapping | Pass | Automated |
| D8 | Missing Positive, Negative and Boundary cases | Pass | Automated |
| D9 | Platform mismatch | Failed, fixed, then Pass | Automated |
| D10 | AI review with actual Claude responses | **Blocked**: this test browser cannot reach Claude | – |
| D11 | Apply fix (with preview), undo, ignore, resolve, reopen | Pass (mock) | Automated |
| D12 | Edit a reviewed case and check stale findings | Pass (mock) | Automated |
| D13 | Re-review changed cases, full re-review, and history | Pass (mock) | Automated |

### E. Test Execution

| # | Test | Result | How |
|---|---|---|---|
| E1 | Create a test run (filters, validation) | Pass | Automated |
| E2 | Record Pass, Fail, Blocked, Not Applicable; Not Run is the default | Pass | Automated |
| E3 | Actual results and notes; required-field validation | Pass | Automated |
| E4 | Attach evidence | Pass as a reference: the file name or link is saved, not the file itself | Automated |
| E5 | Defect reference | Pass | Automated |
| E6 | Re-execute a failed case | Pass: creates result #5 linked to #2 | Automated |
| E7 | Old execution history unchanged | Pass: the stored record is byte-identical | Automated |
| E8 | Statistics and exports | Pass. CSV download is **Blocked** outside Claude. | Automated |

### F. Regression and Compatibility

| Test | Result | How |
|---|---|---|
| Existing features (smoke run on a fresh browser) | Pass | Automated |
| Desktop, tablet and mobile layouts | Failed, fixed, then Pass | Visual check |
| Light and dark mode | Pass | Visual check |
| Keyboard: tabs, Escape, focus return | Failed, fixed, then Pass | Automated |
| Empty and error states (no Claude, rate limit, bad import) | Pass | Automated |
| Refresh | Pass | Automated |
| Full browser restart | **Not Tested** | – |
| Local storage unavailable | Failed, fixed, then Pass | Automated |
| Local storage full | Pass | Automated |
| Two tabs open at once | Failed, fixed, then Pass | Automated |
| Browser console errors | Pass: none from the app | Automated |
| Duplicate handlers and broken buttons | Pass | Automated |
| Accessibility labels and focus | Failed, fixed, then Pass in an automated scan | Automated |
| Screen reader | **Not Tested** | – |

## Known limitations

- Real Claude generation and review have not been tested yet. Run one Generate and one AI review inside Claude to confirm them.
- Delete offers "Archive instead". Moving a deleted requirement's cases to another requirement (reassign) is not built.
- Test Case IDs are unique within a requirement. A duplicated requirement keeps the same case IDs; runs and reports also show the Requirement ID next to each case.
- Evidence is stored as a file name or link only. The file itself is not saved.
- File downloads (CSV and JSON) work only inside Claude. In other browsers, use the Copy buttons.
- Data is stored in this browser on this device only, with no cloud sync. If another tab changes the data, reload the page.
- History keeps the last 20 description versions and 100 change entries. The quality trend is a table, not a chart.
