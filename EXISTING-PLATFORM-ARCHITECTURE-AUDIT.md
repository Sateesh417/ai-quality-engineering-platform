# Existing Platform Architecture Audit (Phase 0)

**Product:** Test case generator, a Claude artifact
**Audited build:** `index.html`, artifact version `1797063768-d60c`, SHA-256 `1928c12f9452839cf818a57d27100bb6e03eee128dabb3282d27beb3c69bec92`, 296,415 bytes
**Date:** 12 Dec 2026
**Type of work:** inspection only. No code, UI, styling or data was changed. No data was migrated or deleted.

## How to read this document

Every finding has a **Basis** label:

| Label | Meaning |
|---|---|
| **Verified** | Confirmed by reading the source code, or by a check that was actually run. The evidence names the file, line and function. |
| **Inference** | A reasoned conclusion from verified facts. It has not been proven by a test or a measurement. |
| **Unknown** | It cannot be settled from the code. It needs further investigation. Section 11 lists all of these. |

- **Evidence references:** all code references point to `index.html` in this folder, written as `index.html:LINE` with the function or constant name. The app is a single file, so there are no other source files.
- **No tests were executed for this audit.**
  - Where a finding cites test results, they come from the Phase 9 and Phase 10 QA runs of 12 Dec 2026. Those results are recorded in `QA-REPORT-PHASE9.md`, `QA-REPORT-PHASE10.md` and the `qa-evidence-phase*/results/` folders.
  - **Real Claude was never tested.** All AI tests in those runs used a mocked `window.claude`.
- **Checks run for this audit:** read-only commands only (grep, line counts, SHA-256 hashing, a function index). Section 12 lists them.

---

## 1. Executive summary

The application is a capable **single-user, single-browser prototype**. It is one 296 KB HTML file with about 1,060 lines of vanilla JavaScript and no framework. It runs inside the claude.ai artifact sandbox and stores everything in the viewer's browser `localStorage`. Claude is reached through the host page's `window.claude` bridge.

Its QA domain logic is unusually deep for a prototype:
- requirement line parsing and change tracking;
- a smart test-case count planner;
- traceability with confirmed and unconfirmed links;
- a quality score;
- an AI review with finding kinds, required/optional needs and staleness tracking;
- append-only execution results with snapshots;
- reports, and backup/import with repair.

It also has real defensive controls:
- output escaping;
- a CSV formula guard;
- prototype-key stripping on import;
- storage-failure handling;
- a two-tab write lock.

**It is not yet a platform foundation.** The commercial goal needs several things that the code confirms are absent:

1. **No server and no system of record.**
   - All data lives in one browser's `localStorage` (`index.html:578-581 lsGet/lsSet`, `index.html:599-603 save`). It is lost if browser data is cleared, and it cannot be shared or reached from another device.
   - The artifact host's own guidance says browser storage must not hold state that must last.
2. **No identity, tenancy, roles or permissions.** There is no user, organization or project entity anywhere in the code (section 12, check C4). "Tester" is a free-text field (`index.html:1441 saveEx`).
3. **Documents, not a relational model.**
   - Test cases, AI reviews and change history are nested inside one JSON document per requirement (`tcg.rec.<key>`).
   - Acceptance criteria, modules, defects and attachments are not entities. They are, respectively, parsed text lines, free-text strings, a free-text defect field and a file name.
4. **Auditability is partial.**
   - Change history has no actor, and it is truncated: 100 change entries, 20 versions and 15 AI history entries.
   - Deleting a requirement or a test run erases its history.
   - Edits to test case fields are not logged at all.
5. **AI runs in the page.**
   - Nothing runs in the background: there is no queue, cost control, prompt versioning or stored raw responses.
   - Real-model behaviour is untested.
6. **Engineering foundations are missing.**
   - The project folder is not under source control (section 12, check C6).
   - There is no build, no automated test suite in the codebase and no CI. Everything is in one file, with 64 module-level `let` variables, 57 of them declared on one line (`index.html:572`).

**Recommendation:** treat the current app as an **executable specification** — its rules, prompts, edge cases and UI copy are valuable — and build the commercial platform on a new server-backed, multi-tenant architecture (section 9). Its backup format (`backupTxt`, `index.html:1466`) becomes the first migration path for existing users' data. Build in this order (section 10):

1. identity and tenancy;
2. the relational domain model and the audit log;
3. API and persistence;
4. a port of the modules;
5. an AI service;
6. integrations.

---

## 2. Current architecture

### 2.1 Facts

| Aspect | Finding | Evidence | Basis |
|---|---|---|---|
| Frontend framework | **None.** Plain HTML, CSS and JavaScript. No libraries, no build step, no modules. | One `<script>` block, `index.html:523-1586`. Section 12, check C2 found no `import`, no `eval` and no `new Function`. | Verified |
| Version | No application version string. Data schema versions exist: library `v:2`, backup `version:2`, AI review `v:3`. | `index.html:1466 backupTxt` (`version:2`), `index.html:1091 review` (`v:3`), `index.html:1582 start` (`LIB.v=2`) | Verified |
| Size and shape | 296,415 bytes in 1,588 lines: CSS about 29.6 KB (`index.html:11-362`), HTML about 24.8 KB (`index.html:364-522`), JavaScript about 240.8 KB (`index.html:523-1586`). 160 named functions and about 103 arrow-function constants. Some lines are over 1,900 characters long. | Section 12, check C1 | Verified |
| Structure | One block-scoped script (`{ … }` at `index.html:524`). Rendering builds HTML template strings and assigns them to `innerHTML` (47 sinks). Events are attached by delegation on containers. Six views are switched by hash. | `index.html:1156 setView`, `index.html:1233` `hashchange` | Verified |
| Components | No component model. Views are render functions: `render` (`:750`), `renderRTM` (`:774`), `renderQC` (`:888`), `renderAI` (`:846`), `renderEx` (`:1396`), `renderRep` (`:1463`), `renderLib` (`:1273`). Dialogs are `hidden` blocks with `role="dialog"` (7 found). | Function index, section 12 check C3 | Verified |
| State management | Global mutable state: `S` is the open requirement record, `LIB` the library and `RUNS` the test runs, plus UI variables: 64 module-level `let` variables in all, 57 of them declared on one line. Each `render()` recomputes analysis and saves. | `index.html:572`; `index.html:750-755 render` calls `analyze()` and `save()` | Verified |
| Backend | **None.** The app makes no `fetch`, XHR or WebSocket calls. | Section 12, check C2 | Verified |
| Storage | `localStorage`, under these keys: `tcg.lib.v1` (library), `tcg.rec.<key>` (one record per requirement), `tcg.scratch.v1` (unsaved draft), `tcg.runs.v1` (runs and results). The legacy `tcg.v1` key is read for migration. If storage is blocked, data is kept in an in-memory `Map`. | `index.html:525`, `:537-538`, `:576-581` | Verified |
| Host platform | A claude.ai artifact. The host sets the content security policy and the sandbox. Read access is owner-only today (artifact metadata `read: owner`). Declared capabilities are `sample` (Claude) and `downloads`. | Publish result of 12 Dec 2026; `index.html:968 getSample`, `index.html:1264` | Verified |
| AI integration | `window.claude.use('sample')` returns a sampler. Generation streams text through `sp(prompt, {onText})` and parses JSON lines (`index.html:996`). Review and re-check call `sp.json(prompt)` with a 3-minute timeout and an abort signal (`index.html:1013 aiCall`, `AITO=180000` at `:544`). | `index.html:938 prompt`, `:1028 rvPrompt`, `:1096 recheck` | Verified |
| Hot reload | `window.claude.hot.snapshot` and `ready` keep state across artifact reloads. | `index.html:1583-1584` | Verified |
| External calls | Google Fonts stylesheet (Literata) only. | `index.html:8-10` | Verified |
| Exports | Clipboard copy (with a text-box fallback), plus CSV and JSON downloads through the host's `downloads` capability when it is available. | `index.html:1155 copy`, `:1208`, `:1245`, `:1467`, `:1523`, `:1539` | Verified |

### 2.2 Diagram (as-is)

```mermaid
flowchart LR
  subgraph Browser["Viewer's browser (one person, one device)"]
    subgraph Sandbox["claude.ai artifact sandbox (host controls CSP)"]
      UI["index.html: HTML + CSS + one script block<br/>global state S, LIB, RUNS<br/>render(): template strings into innerHTML"]
      LS[("localStorage<br/>tcg.lib.v1 · tcg.rec.&lt;key&gt; ·<br/>tcg.scratch.v1 · tcg.runs.v1")]
      MEM[("In-memory Map<br/>if storage is blocked")]
      UI <--> LS
      UI <--> MEM
    end
    CLIP["Clipboard / CSV / JSON file"]
    UI --> CLIP
  end
  HOST["claude.ai host page<br/>window.claude.use('sample' / 'downloads')<br/>window.claude.hot"]
  CLAUDE["Claude model<br/>(through the host)"]
  FONTS["fonts.googleapis.com"]
  UI <-- postMessage bridge (inferred) --> HOST
  HOST <--> CLAUDE
  UI --> FONTS
```

- **Bridge:** how the sandbox talks to the host page is **not visible in this code**. The label "postMessage bridge" is an inference.
- **Model:** which model version serves `sample` is **Unknown**. The code does not choose a model.

---

## 3. Existing module inventory

Each module: capabilities, data dependencies, known limitations, missing capabilities and risks. All evidence is in `index.html`.

### 3.1 Test Case Management (Test cases tab)

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>Generate with Claude, in batches of 25 per request (`BATCH`, `:537`), up to 100 per run (`MAXC`). Separate jobs per platform; streamed JSON lines are parsed; duplicate titles are skipped; the earlier cases can be restored with Undo (`gen`, `:969-1010`).</li><li>Manual add, edit, duplicate and delete. On delete, a dialog shows its impact on runs, results and findings (`:1201-1216`).</li><li>Editable Test Case IDs, unique across the workspace. ID changes are logged and run references are kept (`cidCheck` `:1560`, `renCase` `:1555`, `allocId` `:608`).</li><li>Filters by type, platform, "needs review" and search (`visible`, `:690`).</li><li>13 case types and 6 platforms (`TYPES` `:526`, `PLATFORMS` `:534`).</li><li>Smart count planner (`plan`, `:630-655`).</li><li>Exports: Excel/TSV, Markdown for Jira, Gherkin, and CSV (`:1140-1148`, `:1204-1208`).</li></ul> |
| **Data dependencies** | `S.cases[]` inside the requirement record. Cases link to requirement **line IDs** (`c.reqs`). Each link records its source (`c.map`), its confirmation time (`c.cf`) and its reason (`c.mr`). The permanent `key` is used by runs. |
| **Known limitations (Verified)** | <ul><li>Steps are a list of strings, not structured steps with their own expected results (`norm`, `:687`).</li><li>No test case version history: field edits go straight into `S` and are saved with no log entry (`:1219-1224`).</li><li>Case IDs are unique only inside one browser's workspace (`wsIds`, `:607`).</li><li>Generation needs the page open in claude.ai (`:976`).</li></ul> |
| **Missing capabilities** | Shared steps, parameters and data sets, custom fields, tags, folders/suites, an approval workflow, ownership, comments, links to automated tests, attachments, bulk edit, case version comparison. |
| **Risks** | <ul><li>**Inference:** nobody can tell who changed a case or when (audit gap).</li><li>**Verified:** every keystroke in a case field re-runs the full analysis, including an O(n²) duplicate scan (`:1224` calls `analyze()`; the nested loop is at `:722`). Large repositories will slow down.</li></ul> |

### 3.2 Requirement Management and RTM (Traceability tab and Library)

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Library:** requirements with Module, Requirement ID, Title, Description and Platforms; Saved, Draft and Archived states; duplicate, archive, delete with an impact preview; move cases between requirements (`promote` `:1296`, `dupRec` `:1310`, `archRec` `:1316`, `impact` `:1319`, `moveCases` `:1323`, `delRec` `:1351`).</li><li>**Description lines:** parsed into lines with IDs such as REQ-001, or the IDs you type (`parseReqs`, `:657`). IDs follow edited lines (`follow`, `:674`).</li><li>**Versions:** a description version is saved on save, generate or a text change, with a line-level diff. Linked cases are flagged "needs review" (`commitText` `:1290`, `diffReqs` `:1285`).</li><li>**Coverage:** link confidence is High (manual or confirmed), Medium (not confirmed) or Low (flagged) (`conf`, `:734`). Coverage KPIs, scenario gaps per platform, orphan cases, and keyword-based link suggestions that must be accepted (`autoLink` `:1159`, `sugAct` `:1169`).</li><li>**Exports:** RTM and mapping-chain TSV/CSV (`rtmTsv` `:1149`, `chainTsv` `:1150`).</li></ul> |
| **Data dependencies** | <ul><li>Library item in `tcg.lib.v1` (`libRead`, `:589`), plus a record `tcg.rec.<key>` holding `req` (the text), `title`, `module`, `platforms`, `ver`, `base`, `vers[]`, `chg[]` and `snap`.</li><li>**Line IDs are derived on every render** from the text (`reqList`, `:669`). They are not stored entities.</li></ul> |
| **Known limitations (Verified)** | <ul><li>Acceptance criteria are not first-class: a criterion is a parsed line whose ID can change when the text is restructured. The Phase 9 report records this.</li><li>Only the first 20,000 characters of a description are parsed (`reqList`, `:669`).</li><li>Modules are free text (`S.module`, `:1178`).</li><li>Requirements cannot have parents, children or dependencies.</li><li>Only 20 versions are kept (`slice(-20)`, `:1293`) and 100 change entries (`slice(0,100)`, `:1294`, `:1356`).</li></ul> |
| **Missing capabilities** | Projects, epics and hierarchy; requirement import from Jira, Azure DevOps or documents; requirement approval and baselines; impact analysis across requirements; coverage across many requirements at once; reviewers, comments and @-mentions. |
| **Risks** | <ul><li>**Verified:** link suggestions use word overlap, not meaning (`toks` `:614`, `jac` `:615`, `autoLink` `:1159`).</li><li>**Inference:** coverage numbers depend on users confirming links. Unconfirmed AI links show as "Not confirmed", which is correct behaviour but may confuse buyers comparing tools.</li></ul> |

### 3.3 Quality Checker (Quality tab)

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Rule-based checks:** missing requirement details, steps, expected results and preconditions; vague expected results; duplicates; platform mismatch; cases not supported by the requirement; cases linked to every requirement; missing scenarios; cases to re-check after changes (`sections`, `:792-809`).</li><li>**Score:** a weighted 0–100 score from completeness, uniqueness, traceability and scenario coverage (`analyze`, `:743-748`).</li><li>**History and actions:** a score trend (`qpoint`, `:1295`); "fill the gaps" generation (`:1261`); a copyable report (`reportTxt`, `:1153`).</li></ul> |
| **Data dependencies** | The open record only (`S`), plus the result of `analyze()`. |
| **Known limitations (Verified)** | <ul><li>Heuristics are English-only regular expressions (`RX`, `:617-629`; the stop words at `SW`, `:613`).</li><li>The score weights are fixed in code (`:747`).</li><li>Duplicate detection is O(n²) per platform (`:722`).</li></ul> |
| **Missing capabilities** | Configurable rules per organization; quality gates in CI; trends across projects; reviewer sign-off. |
| **Risks** | **Inference:** the score is not calibrated against real defect escape data, so presenting it as an objective quality measure in a commercial product needs validation. |

### 3.4 AI Review and Findings (AI review tab)

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Full review** in parts of 40 cases (`RB`, `:544`), using a structured JSON contract: `checked`, `basis` (stated/implied/unsupported) and `findings` with kind, need, severity, reason, suggestion and a one-field replace (`rvPrompt` `:1028-1079`, `review` `:1080`).</li><li>**Normalisation of the model's output:** kinds, needs, severities, IDs and length caps (`normF` `:1021`, `kindK` `:547`, `fixOf` `:1014`). At most 300 findings per review (`:1089`).</li><li>**Finding lifecycle:** permanent finding IDs (`fidNew`, `:611`); open/resolved/ignored with Undo (`aiAct`, `:1137`); apply a fix with a before/after preview and Undo (`askFix` `:1132`, `fixPlan` `:1126`); re-check resolved findings (`recheck`, `:1096`); review only changed cases (`reviewChanged`, `:871`).</li><li>**Staleness:** shown per finding, from hashes of each case, line and title (`stOf` `:811`, `chash` `:810`, `rtChg` `:814`).</li><li>**History:** review history of up to 15 entries (`HMAX`, `:544`; `aiLog`, `:826`).</li></ul> |
| **Data dependencies** | `S.review` (findings, hashes, basis, context) and `S.aiHist[]`, inside the requirement record. **Findings point at cases by visible ID (`caseId`), not by the permanent key.** Renames patch the findings (`renCase`, `:1555-1557`). |
| **Known limitations (Verified)** | <ul><li>**Storage full:** the findings of earlier reviews are **deleted** to save the current work (`trimHist` `:827`, called from `save` `:603`). The user is told.</li><li>**Raw answers are not kept:** the prompts and Claude's raw answers are never stored, only the normalised findings.</li><li>**No reproducibility:** there is no prompt version, model ID or token/cost record.</li><li>**Weak change detection:** a 32-bit string hash is used (`hsh`, `:818`).</li></ul> |
| **Missing capabilities** | Background or batch review; review across requirements and projects; reviewer assignment; evaluation sets to measure AI quality; organization-level prompt policies; usage and cost dashboards; human-in-the-loop approval queues. |
| **Risks** | <ul><li>**Verified (by the earlier QA reports):** real Claude output quality, and whether the model follows the "unsupported only when not stated or implied" rule, are **untested**.</li><li>**Inference:** pointing findings at a mutable visible ID is fragile; the permanent key would be safer.</li><li>**Inference:** with a 32-bit hash, a change can very rarely go unnoticed.</li></ul> |

### 3.5 Test Execution (Execution tab)

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Runs** (RUN-nnn) per platform, with environment, build and tester. Cases are picked from any requirement with filters (`createRun` `:1424`, `paintPick` `:1416`).</li><li>**Results:** Pass, Fail, Blocked or Not Applicable, plus retest. Results are append-only and numbered (`e.n = ++X.exn`, `:1441`). Each holds a snapshot of the case ID, title, requirement ID, title and module.</li><li>**Validation:** a future date is refused; Fail and Blocked need the actual result (`saveEx`, `:1435-1441`).</li><li>**Display and export:** latest result per case, KPIs (pass rate, progress), result history, CSV/TSV export (`exOf` `:1390`, `runRows` `:1391`, `exSum` `:1392`, `runDsv` `:1410`).</li><li>**Stable references:** runs point at a case by `(requirement key, case key)`, so renames and moves keep history (`locate`, `:1387`).</li></ul> |
| **Data dependencies** | `tcg.runs.v1` = `{runs[], ex[], next, exn}` (`runsGet` `:1380`, `saveRuns` `:1381`). It resolves cases through library records. |
| **Known limitations (Verified)** | <ul><li>**Deleting a run permanently deletes its results** (`:1524`). So results are append-only only while their run exists.</li><li>**Defects:** a defect is a free-text field of up to 200 characters.</li><li>**Evidence:** only the file **name** is stored (`:1536`; `evidence` at most 300 characters).</li><li>**Tester and environment:** both are free text.</li><li>**One store:** all runs share one storage key, written whole on each save.</li></ul> |
| **Missing capabilities** | Test plans and cycles; assigning cases to testers; real attachments (screenshots, logs, video); defect creation in Jira or Azure DevOps; importing automated results (JUnit, TestNG or Playwright reports); parameterised runs; environment and build as entities; time tracking; result approval. |
| **Risks** | <ul><li>**Inference:** two testers cannot run the same cycle together.</li><li>**Verified:** a second tab locks itself (`:1541`).</li><li>**Inference:** with no attachments, regulated customers will lack audit evidence.</li></ul> |

### 3.6 Reports (Reports tab)

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Scope:** this requirement, or the whole library (archived items left out).</li><li>**Sections:** requirement coverage, case distribution, platform coverage, execution summary, failed and blocked cases, defect references, AI review findings and the quality trend (`repData` `:1447-1462`).</li><li>**Output:** copy for Excel or CSV (`repDsv`, `:1464`).</li></ul> |
| **Data dependencies** | Every library record (`anaOf` `:1446`, cached by `updated`) and `tcg.runs.v1`. |
| **Known limitations (Verified)** | <ul><li>Reports are computed live in the browser every time.</li><li>There are no saved or scheduled reports, no charts beyond simple bars, and no PDF.</li></ul> |
| **Missing capabilities** | Dashboards across projects; release readiness and quality gates; trend analytics over time; scheduled email or Slack reports; role-based report access; BI export or API. |
| **Risks** | **Inference:** whole-library analysis in the browser will not scale to large repositories. Each requirement's record is read and analysed. |

### 3.7 Import and Export

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Exports:** case exports (Excel/TSV, Markdown, Gherkin, CSV), RTM and chain exports, run export and report export, all through the `cell()` formula guard (`:1143`).</li><li>**Import:** only from the app's own backup JSON. There is a preview, then apply (`impCheck` `:1468`, `impHtml` `:1479`, `impApply` `:1480`).</li></ul> |
| **Data dependencies** | The backup format version 2 (`backupTxt`, `:1466`). |
| **Known limitations (Verified)** | <ul><li>**No import from other formats:** cases and requirements cannot be imported from CSV or Excel, nor from other tools (TestRail, Zephyr, Xray, qTest).</li><li>**Markdown and Gherkin exports do not pass through the formula guard.** They are not spreadsheet formats (`md` `:1145`, `gher` `:1146`).</li></ul> |
| **Missing capabilities** | CSV/Excel import with column mapping; migration importers from competing tools; a REST API; webhooks. |
| **Risks** | **Inference:** without importers, customers must re-create existing repositories, which is a major adoption barrier. |

### 3.8 Backup and Restore

| | |
|---|---|
| **Capabilities (Verified)** | <ul><li>**Backup:** a full-workspace JSON backup of every requirement record, runs and results, copied or downloaded (`backupTxt` `:1466`, `exportBackup` `:1467`).</li><li>**Restore adds and never overwrites:**<ul><li>Clashing Requirement IDs, case IDs and keys are repaired. Nothing is replaced (`impApply` `:1480-1488`).</li><li>Input is hardened against malicious data: a 25 MB text limit and a 20 MB file limit; a JSON reviver drops `__proto__`, `constructor` and `prototype`; types are checked; at most 500 items are imported (`:1468-1478`, `:1516`).</li></ul></li><li>Tested in Phase 9 (P9-BK-01…10) and Phase 10 (P10-BK-01…09), with mocked AI where relevant.</li></ul> |
| **Data dependencies** | Every storage key. |
| **Known limitations (Verified)** | <ul><li>Backups are manual only.</li><li>There is no checksum or signature, and no encryption.</li><li>There is no "replace workspace" restore; a restore always adds.</li><li>Finding IDs are renumbered on import (`fidFix(true)`, `:1548`; recorded in the Phase 10 report).</li></ul> |
| **Missing capabilities** | Server-side automatic backups, point-in-time recovery, retention policies, export for legal or compliance requests, restore of one item. |
| **Risks** | <ul><li>**Inference:** for most users, browser storage is the only copy of their data.</li><li>**Inference:** a 25 MB backup is unlikely to fit in browser storage. Typical `localStorage` quotas are about 5–10 MB per origin, and the artifact host's quota is **Unknown**.</li></ul> |

---

## 4. Current data model and relationships

### 4.1 Entities as implemented (Verified)

| Entity | Where stored | Key fields | Evidence |
|---|---|---|---|
| Workspace / Library | `tcg.lib.v1` | `v`, `active`, `next`, `items[]`, `seq` (ID counters per prefix), `fseq` (finding counter), `gid` (migration flag) | `libRead`, `index.html:589` |
| Requirement (library item) | inside `tcg.lib.v1` | `id` (internal key `rk-…`), `rid` (Requirement ID), `name` (title), `module`, `status` (saved or draft), `archived`, `created`, `updated`, `ver`, `platform`, `cases` (count) | `index.html:589`, `:602` |
| Requirement record | `tcg.rec.<key>` | `req` (description), `title`, `module`, `meta0`, `platforms[]`, `prefix`, `types[]`, `countMode`, `count`, `ver`, `base`, `vers[]` (≤20), `chg[]` (≤100), `snap`, `qhist[]`, `sugg[]`, `rej[]`, `review`, `aiHist[]` (≤15), `cases[]`, `lastRun`, `rvNo` | `xtra`/`blank`, `index.html:539`, `:570` |
| Requirement line ("acceptance criterion") | **Not stored.** Parsed from `req` on every render. | `id` (REQ-001 or typed), `text` | `parseReqs`, `index.html:657`; `reqList`, `:669` |
| Test case | nested in `record.cases[]` | `id` (visible, unique in the workspace), `key` (permanent), `title`, `type`, `priority`, `pre`, `steps[]`, `data`, `expected`, `gherkin`, `reqs[]` (line IDs), `platform`, `map{}`, `cf{}`, `mr{}`, `rv` | `norm`, `index.html:687` |
| AI review | `record.review` | `v`, `no`, `at`, `sig`, `ch{}` (case hashes), `rl{}` (line hashes), `rq`, `rt`, `ctx`, `basis{}`, `runs[]`, `findings[]` | `review`, `index.html:1091` |
| Finding | `record.review.findings[]`, and old ones in `aiHist[].r` | `n`, `fid` (FND-nnnnn), `rn`, `sev`, `kind`, `opt`, `caseId` (**visible ID**), `reqId`, `cat`, `issue`, `reason`, `fix`, `apply`, `link[]`, `status`, `at`, `by`, `re`, `sup` | `normF`, `index.html:1021-1027`; `index.html:1089` |
| Test run | `tcg.runs.v1.runs[]` | `key`, `id` (RUN-nnn), `name`, `platform`, `env`, `build`, `tester`, `created`, `items[]` = `{rec, ck, cid, title, rid, …}` | `createRun`, `index.html:1424-1428` |
| Execution result | `tcg.runs.v1.ex[]` (append-only) | `n`, `run` (run key), `rec`, `ck`, plus snapshots `cid`, `title`, `rid`, `rt`, `mod`, then `platform`, `at`, `date`, `status`, `actual`, `notes`, `tester`, `env`, `build`, `evidence` (file name), `defect` (text), `retest`, `prev` | `saveEx`, `index.html:1441` |
| Change history | `record.chg[]` | `at`, `v`, `kind` (created, text, id, name, module, caseid, dup, moveout, movein, import), `by` (action source, **not a person**) | `commitText` `:1290-1294`, `logRec` `:1356`, `chgHtml` `:1364-1374` |
| Description versions | `record.vers[]` | `v`, `at`, `by`, `text` (≤20,000 characters) | `index.html:1293` |

### 4.2 Relationships (as-is)

```mermaid
erDiagram
  LIBRARY ||--o{ REQUIREMENT_ITEM : "items[]"
  REQUIREMENT_ITEM ||--|| REQUIREMENT_RECORD : "tcg.rec.<key>"
  REQUIREMENT_RECORD ||--o{ REQUIREMENT_LINE : "parsed from req (not stored)"
  REQUIREMENT_RECORD ||--o{ TEST_CASE : "cases[] (embedded)"
  TEST_CASE }o--o{ REQUIREMENT_LINE : "reqs[] by line ID"
  REQUIREMENT_RECORD ||--o| AI_REVIEW : "review"
  AI_REVIEW ||--o{ FINDING : "findings[]"
  FINDING }o--o| TEST_CASE : "caseId (visible ID)"
  FINDING }o--o| REQUIREMENT_LINE : "reqId"
  REQUIREMENT_RECORD ||--o{ CHANGE_ENTRY : "chg[] (max 100)"
  REQUIREMENT_RECORD ||--o{ VERSION : "vers[] (max 20)"
  RUNS_STORE ||--o{ TEST_RUN : "runs[]"
  TEST_RUN ||--o{ RUN_ITEM : "items[]"
  RUN_ITEM }o--|| TEST_CASE : "(rec key, case key)"
  RUNS_STORE ||--o{ EXECUTION_RESULT : "ex[] (append-only)"
  EXECUTION_RESULT }o--|| TEST_RUN : "run key"
  EXECUTION_RESULT }o--|| TEST_CASE : "(rec key, case key)"
```

### 4.3 Requested entities: present or missing

| Entity | Status | Evidence | Basis |
|---|---|---|---|
| Projects | **Missing.** One workspace per browser. | No `project` token in the code (section 12, check C4) | Verified |
| Modules | **Text field only.** `S.module` / `it.module` (≤80 characters), used for filters and ID prefixes. | `index.html:1178`, `:542 modPfx`, `:1275` | Verified |
| Requirements | **Present** (library item + record) | Section 4.1 | Verified |
| Acceptance criteria | **Derived, not stored.** Parsed lines with IDs that can move. | `index.html:657`, `:674` | Verified |
| Test cases | **Present**, embedded in the requirement document | `index.html:687` | Verified |
| Test runs | **Present** | `index.html:1424-1428` | Verified |
| Execution results | **Present**, append-only, but deleted together with their run | `index.html:1441`, `:1524` | Verified |
| Findings | **Present** | `index.html:1021-1027` | Verified |
| Defects | **Missing.** Free-text `defect` on a result (≤200 characters). | `index.html:1441` | Verified |
| Users | **Missing.** `tester` is free text (≤60 characters). No identity. | `index.html:1441`; no user, tenant or organization token (check C4) | Verified |
| Attachments | **Missing.** `evidence` holds a file name only. | `index.html:1536` (sets `exr-evid` to `f.name`) | Verified |
| Audit history | **Partial.** Change log per requirement (no actor, truncated). Nothing for case field edits, run changes or deletions. | `index.html:1294`, `:1356`, `:1219-1224`, `:1352`, `:1524` | Verified |

**Other missing entities that a commercial QA platform needs.** These are recommendations, not facts about the code:
- Organization, Membership, Role, Permission;
- Project, Release/Milestone, Test Plan, Test Cycle, Test Suite or Folder;
- Environment, Build;
- Test Case Version, Test Step (structured), Shared Step, Parameter/Data Set;
- Tag, Custom Field, Comment;
- Defect (with an external tracker link), Attachment;
- Audit Event (global, immutable);
- AI Job, AI Prompt Version, AI Usage;
- Integration Connection, Webhook Subscription;
- Notification.

**Relationship gaps (Verified):**
- Cases belong to exactly one requirement record, and a case cannot verify lines of another requirement. Cases are moved, not shared (`moveCases` removes links, `index.html:1327`).
- Many-to-many traceability across requirements is therefore impossible.

---

## 5. Security assessment

Status values:
- **Implemented + tested:** implemented, and a check was executed in an earlier QA run.
- **Implemented, not verified:** present in the code, but never tested.
- **Missing.**
- **Unknown.**

| # | Control | Status | Evidence (index.html) | Business impact | Recommended action | Priority |
|---|---|---|---|---|---|---|
| SEC-01 | Authentication | **Missing in the app.** Access to the page is controlled by claude.ai (artifact `read: owner`). | No login or identity code. Artifact metadata. | A commercial product needs its own accounts, SSO and session management. | Build OIDC/SAML SSO with MFA as the first platform capability (section 10, step 2). | Critical |
| SEC-02 | Authorization (roles, permissions) | **Missing** | No role or permission model (check C4: the only "role" hits are HTML attributes and prompt text) | No separation between admin, lead, tester and viewer. No least privilege. | RBAC with project-scoped roles, enforced on the server. | Critical |
| SEC-03 | Data isolation | **Partly present (by browser).** Each viewer's data sits in their own browser storage. **Missing** between tenants on a server, because no server exists. | `lsGet`/`lsSet` `:578-579` | Accidental isolation: no sharing is possible, and isolation is not designed in. | Tenant ID on every row, row-level security, and isolation tests. | Critical (for SaaS) |
| SEC-04 | XSS: output encoding | **Implemented + tested.** `esc()` encodes `& < > " '`. 272 `esc(` calls feed 47 `innerHTML` sinks. Plain text uses `textContent` (82 places). No `eval`, `new Function` or `document.write`. | `esc` `:575`; check C2 | Low risk today. Escaping by hand in template strings depends on developer discipline. | When rebuilding, use a framework with automatic escaping, plus a lint rule against raw HTML sinks. | Major (process risk) |
| SEC-04a | Every `innerHTML` sink escaped | **Unknown.** Tests covered the main paths (P9-SEC-01, P10-FLD-17, P10-AI-10, P10-BK-08). No sink-by-sink static proof was made. | 47 sinks, check C2 | A missed sink would be stored XSS through imported or AI data. | Sink-by-sink review, or retire this rendering in the rebuild. | Moderate |
| SEC-05 | Content Security Policy | **Unknown / host-controlled.** The artifact host sets the CSP. | Not in this file | Defence in depth depends on the host. | Define your own CSP for the SaaS app. | Moderate |
| SEC-06 | CSV/Excel formula injection | **Implemented + tested.** Cells starting with `= + @`, tab or CR get a `'` prefix, and so do cells starting with `-` unless they are a number. Quoting is RFC-style. | `cell` `:1143`; tests P9-RTM-20, P10-RTM-08 | Protects spreadsheet users. | Keep it in the rebuild. Add it to server-side exports and to the API's CSV endpoints. | Moderate |
| SEC-07 | Import validation | **Implemented + tested.** Size limits; a reviver strips prototype keys; types are checked; a 500-item cap; invalid IDs are repaired; preview before apply; add-only. | `impCheck` `:1468-1478`, `impApply` `:1480`, `:1516` | Strong for a prototype. | Add a formal JSON Schema and server-side validation. Add signed backups. | Moderate |
| SEC-08 | Prompt injection | **Partly mitigated, not verified on a real model.** Requirement and case text go into prompts as data. Model output is normalised to allowed values (`normF` `:1021`, `norm` `:687`, `fixOf` `:1014`) and escaped when shown. Fixes are applied only after the user confirms (`askFix` `:1132`). | As listed | **Unknown:** how a real model behaves when a hostile requirement text tells it to ignore the rules. | Red-team prompt-injection tests on the real model; separate system and user content in an AI gateway. | Major |
| SEC-09 | Storage failures | **Implemented + tested.** Storage is probed at start (`STORE`, `:581`), with an in-memory fallback. Quota-full errors show banners. A `beforeunload` warning appears when unsaved (`:1542`). | Tests P9-STO-01…07 | Users are warned, but this is a single point of failure. | Server persistence with acknowledged writes. | Major |
| SEC-10 | Concurrent edits | **Partly implemented + tested.** A `storage` event from another tab puts this tab into read-only mode (`xTab`, `:1541`; `libWrite` `:597`; `saveRuns` `:1381`). No merge, and no other devices or users. | Tests P9-TAB-01…03, P10 T/T2 | Fine for one user. Unusable for teams. | Server-side optimistic concurrency (version numbers or ETags) and live presence. | Critical (for teams) |
| SEC-11 | Backup integrity | **Partly implemented.** A full JSON export; an add-only restore with repair. No checksum, signature or encryption. Manual only. | `backupTxt` `:1466`, `impApply` `:1480` | A backup may be edited or corrupted without anyone noticing. Data protection depends on the user. | Server backups with point-in-time recovery; checksummed and signed export files. | Major |
| SEC-12 | Auditability | **Partial.** A change log per requirement, with no actor and with truncation (`:1294`, `:1356`). Case field edits are not logged (`:1219-1224`). Deletions remove their history (`delRec` `:1352`; run delete `:1524`). Under storage pressure, AI history is trimmed (`trimHist` `:827`). | As listed | Not enough for regulated customers (medical, finance, automotive), who need to know who did what and when. | Immutable audit-event store on the server (actor, action, before/after, time, IP/session). Soft delete with retention. | Critical (for enterprise) |
| SEC-13 | Secrets handling | **Not applicable today.** The app holds no keys or tokens. | Check C2 (no fetch, no keys) | None now. Integrations will add secrets. | A secrets manager and encrypted credentials for each integration. | Moderate (future) |
| SEC-14 | Data privacy for AI | **Unknown.** Requirement and case text are sent to Claude through the host, under claude.ai's terms. The app offers no setting to redact or opt out. | `getSample` `:968` | Enterprise buyers will ask about data residency, retention and model training. | A data processing agreement, PII redaction, AI usage controls per organization, and options for regional processing. | Major |
| SEC-15 | Third-party loading | **Implemented: minimal.** Google Fonts only. | `:8-10` | Small privacy and availability exposure. | Self-host fonts in the SaaS app. | Minor |
| SEC-16 | Randomness of IDs | `kgen` uses `Date.now` plus `Math.random` (not cryptographic). | `:538` | Fine locally. Not suitable as server IDs or for security-relevant tokens. | Server-generated UUIDv7 or ULIDs. | Minor |

**No penetration test, CSP review, dependency scan or fuzzing has been performed.** The earlier QA reports list exactly which security checks ran.

---

## 6. Scalability assessment

| Requirement | Supported today? | Evidence | Basis | What is needed |
|---|---|---|---|---|
| Multiple organizations | **No** | No organization or tenant entity; storage is per browser | Verified | Multi-tenant data model, tenant isolation, billing |
| Multiple projects | **No** | One library per browser; modules are text | Verified | Project entity, project-scoped permissions and settings |
| Multiple users | **No.** Each viewer has separate local data. | `localStorage` only; no sync code (check C2) | Verified | Server persistence, identity, sharing, concurrency |
| Large test repositories | **Limited.** Tested up to about 1,150 cases with a 600 KB backup (Phase 9 BK-06). | O(n²) duplicate scan on render and keystroke (`:722`, `:1224`); whole-record `JSON.stringify` on each save (`:599`); all-library reports read every record (`:1446-1447`) | Verified (code); limits beyond about 1,150 cases are **Inference** | Server-side storage, paging, indexes, incremental analysis, background jobs |
| Storage capacity | **Limited by the browser quota** | `localStorage`; quota-full handling (`:603`) | Verified (code); actual quota in the artifact host **Unknown** | Database and object storage |
| Concurrent test execution | **No.** One tab can write; others lock. | `:1541` | Verified | Multi-user runs, assignment, live updates, conflict handling |
| Background AI processing | **No.** AI runs while the page is open; closing it aborts; 3-minute timeout per call. | `:1013`, `:1542` | Verified | Job queue, workers, retries, rate limiting, notifications |
| Third-party integrations | **No.** Exports to clipboard and files only; no API, webhooks or connectors. | Check C2 | Verified | REST/GraphQL API, webhooks, Jira/Azure DevOps/GitHub/GitLab connectors, CI result ingestion, SSO directories |

**Conclusion (Inference):** the current architecture cannot be scaled into the target product step by step. The persistence layer, identity and data model must be replaced. The domain logic and UX can be carried over.

---

## 7. Technical debt register

Ordered by business impact. The "Depends on" column shows the implementation order.

### Critical

| ID | Debt | Evidence | Basis | Business impact | Recommended action | Depends on |
|---|---|---|---|---|---|---|
| TD-C1 | Browser `localStorage` is the only system of record | `index.html:578-581`, `:597`, `:599-603`, `:1381`. The host's page guidance says browser storage is not for state that must last. | Verified | Data loss when the browser is cleared; no sharing; no recovery; blocks every commercial feature | Server database with backups and point-in-time recovery | — |
| TD-C2 | No identity, tenancy or roles | Check C4; `tester` free text at `:1441` | Verified | No accounts, teams, SSO, licensing or billing | Identity, organization and RBAC service | TD-C1 |
| TD-C3 | No source control, CI or in-repo automated tests | Check C6 (not a git repository); tests live only as browser scripts in `qa-evidence-phase*/` | Verified | Changes cannot be reviewed, regressions slip through, and a team cannot work on it | Git repository, CI pipeline, unit/integration/E2E suites (reuse the QA scenarios) | — |
| TD-C4 | Document-embedded data model with derived acceptance criteria | Section 4; `parseReqs` `:657`; embedded `cases[]` | Verified | No cross-requirement traceability, reporting or permissions per entity; IDs unique only per browser | Relational domain model (section 9.3) | TD-C1 |
| TD-C5 | Audit trail incomplete and mutable | `:1294`, `:1356`, `:1219-1224`, `:1352`, `:1524`, `:827` | Verified | Fails compliance requirements (who, what, when); disputes cannot be resolved | Immutable audit event log; soft delete; retention | TD-C1, TD-C2 |

### Major

| ID | Debt | Evidence | Basis | Business impact | Recommended action | Depends on |
|---|---|---|---|---|---|---|
| TD-M1 | Monolithic single file with global mutable state | 1,588 lines; one script block; 64 module-level `let` variables (57 on `:572`); lines up to 1,965 characters | Verified | Hard to hire for, review, test or extend; high regression risk | Component-based frontend with typed state and API client | TD-C3 |
| TD-M2 | AI coupled to the page | `aiCall` `:1013`; `getSample` `:968`; no queue | Verified | No long jobs, no cost control, no repeatability; depends on the claude.ai host | AI gateway service: queue, prompt registry, model/version pinning, usage metering, stored inputs and outputs | TD-C1 |
| TD-M3 | Real-model AI quality untested | Phase 9/10 reports: all AI tests mocked | Verified | AI is the main selling point, and its quality is unproven | Evaluation harness with labelled requirement/case sets; track precision of Unsupported findings | TD-M2 |
| TD-M4 | Defects and attachments not modelled | `:1441` (`defect` text), `:1536` (file name only) | Verified | Execution evidence cannot meet audit needs; no defect workflow | Defect entity plus tracker integration; object storage for attachments | TD-C1 |
| TD-M5 | Performance hot paths | O(n²) duplicate scan `:722` on render and keystroke `:1224`; full JSON save `:599` | Verified (code); felt slowdown **Inference** | Large repositories become sluggish | Incremental or server-side analysis, debounced and background | TD-M1 |
| TD-M6 | Findings point at the visible case ID | `normF` `:1027` (`caseId`); patched in `renCase` `:1555-1557` | Verified | Fragile links after renames, moves or imports | Point at the permanent case key | TD-C4 |
| TD-M7 | Run deletion erases results; storage pressure deletes AI history | `:1524`; `trimHist` `:827` | Verified | Loss of historical evidence | Soft delete; retention policies; server storage | TD-C1 |
| TD-M8 | No import from other tools or spreadsheets | Only backup JSON import (`:1468`) | Verified | Adoption barrier for teams moving from other tools | CSV/Excel mapper; importers for common tools | TD-C4 |

### Moderate

| ID | Debt | Evidence | Basis | Business impact | Recommended action | Depends on |
|---|---|---|---|---|---|---|
| TD-D1 | 32-bit string hash for change detection | `hsh` `:818` | Verified (code); collision effect **Inference** | Rarely, a changed case is not marked stale | SHA-256 or per-row versions on the server | TD-C1 |
| TD-D2 | Description parsing capped at 20,000 characters | `reqList` `:669`; `diffReqs` `:1285` | Verified | Long specifications are silently cut for generation | Requirements stored as structured criteria | TD-C4 |
| TD-D3 | English-only heuristics and UI | `RX` `:617-629`, `SW` `:613` | Verified | Limits international sales | i18n framework; heuristics per language or AI-based checks | TD-M1 |
| TD-D4 | Modules, environments, builds and testers are free text | `:1178`, `:1428`, `:1441` | Verified | Inconsistent reporting and filtering | Make them entities | TD-C4 |
| TD-D5 | Quality score weights fixed and uncalibrated | `:747` | Verified (fixed); calibration **Unknown** | Buyers may dispute the score | Configurable weights; validate against defect data | TD-C4 |
| TD-D6 | No test-case version history | `:1219-1224` | Verified | Cannot answer "what did this case say when it was run?" from the case itself (results do keep snapshots) | Versioned test cases | TD-C4 |
| TD-D7 | Backup import accepts 25 MB, which browser storage may not hold | `:1468`, `:1516` | Verified (limits); quota **Unknown** | A large import can fail part-way or fill storage | Server import with streaming | TD-C1 |

### Minor

| ID | Debt | Evidence | Basis | Recommended action |
|---|---|---|---|---|
| TD-N1 | External Google Fonts | `:8-10` | Verified | Self-host fonts |
| TD-N2 | Non-cryptographic ID generation | `kgen` `:538` | Verified | UUIDv7 or ULID on the server |
| TD-N3 | Finding cards show both the new kind and the old category | Phase 10 report, limitation 9 | Verified | Retire the category field after migration |
| TD-N4 | Legacy migration paths kept in the code (`tcg.v1`, `v1to2`, `v2to3`) | `:525`, `:823-824` | Verified | Move them into a one-time migration tool in the new platform |
| TD-N5 | Markdown and Gherkin exports are not formula-guarded | `md` `:1145`, `gher` `:1146` | Verified | Fine for these formats. Document the behaviour. |

---

## 8. Missing foundational capabilities

These are absent in the code (Verified), and a commercial QA platform needs them:

1. **Accounts and access:** sign-up, SSO (SAML/OIDC), MFA, organizations, teams, roles, invitations, licensing and billing.
2. **Server persistence:** a relational database, object storage, backups with point-in-time recovery, and data retention or deletion policies.
3. **Domain model:** projects, releases, plans, cycles, suites or folders, versioned cases with structured steps, first-class acceptance criteria, many-to-many traceability, defects and attachments.
4. **Collaboration:** comments, mentions, assignment, review and approval workflows, notifications, live presence and conflict handling.
5. **Audit and compliance:** an immutable audit log, electronic signatures (where regulated customers need them), export for compliance requests, and SOC 2 / ISO 27001 controls.
6. **AI platform:** a gateway with queueing, model pinning, prompt versioning, usage metering, evaluation harnesses, red-team tests and organization-level policies.
7. **Integrations:** a public REST API, webhooks, Jira, Azure DevOps, GitHub/GitLab, CI result ingestion (JUnit XML and similar), Slack/Teams, and importers from other test management tools.
8. **Engineering foundations:** source control, CI/CD, automated tests (unit, API, E2E, accessibility, security), environments (dev, staging, production), monitoring, logging and error tracking.
9. **Scale:** paging, search indexes, background workers, caching and rate limiting.
10. **Internationalisation**, and accessibility conformance testing with real assistive technology.

---

## 9. Recommended target architecture

This section contains **recommendations**, not findings. Technology names are options to evaluate in the PRD phase, not decisions.

### 9.1 Principles
- **Multi-tenant from the first line.** Every row carries an organization ID, and isolation is enforced in the database.
- **The server is the system of record.** The browser is a client and holds no authoritative data.
- **Immutable history.** Execution results and audit events are append-only. Deletes are soft deletes with retention.
- **AI as a service.** All model calls go through one gateway: queued, metered, versioned and evaluated.
- **API-first.** The web UI uses the same public API that integrations use.
- **Carry over what works.** Port the domain rules and copy from `index.html` deliberately:
  - planner, staleness, finding kinds, link confidence and the formula guard;
  - the import hardening;
  - the user-facing copy.

  Each carried-over rule gets the matching test scenario from `QA-REPORT-PHASE9.md` and `QA-REPORT-PHASE10.md`.

### 9.2 Target diagram

```mermaid
flowchart TB
  subgraph Clients
    WEB["Web app (SPA, component framework, typed API client)"]
    CLI["CI plugins / CLI"]
    EXT["Third-party tools"]
  end
  subgraph Edge
    GW["API gateway: auth, rate limits, tenant routing"]
  end
  subgraph Services
    ID["Identity & access<br/>SSO, MFA, RBAC, orgs, licences"]
    CORE["QA core API<br/>projects, requirements, criteria,<br/>cases, plans, runs, results, defects"]
    AI["AI service<br/>prompt registry, model pinning,<br/>evals, usage metering"]
    INT["Integration service<br/>Jira, ADO, GitHub/GitLab, CI ingest, webhooks"]
    REP["Reporting & analytics<br/>read models, dashboards, exports"]
    AUD["Audit service (append-only)"]
  end
  subgraph Async
    Q["Job queue"]
    W["Workers: AI jobs, imports, exports, notifications"]
  end
  subgraph Data
    PG[("Relational DB<br/>row-level tenant isolation")]
    OBJ[("Object storage: attachments, exports")]
    SRCH[("Search index")]
    WH[("Analytics store")]
  end
  LLM["Model providers (e.g. Claude API)"]
  WEB --> GW
  CLI --> GW
  EXT --> GW
  GW --> ID
  GW --> CORE
  GW --> REP
  GW --> INT
  CORE --> PG
  CORE --> OBJ
  CORE --> AUD
  CORE --> Q
  AI --> LLM
  Q --> W
  W --> AI
  W --> INT
  W --> PG
  CORE --> SRCH
  REP --> WH
  AUD --> PG
```

### 9.3 Target domain model (core)

- Organization 1—* Project; Organization 1—* Membership *—1 User; Membership *—* Role.
- Project 1—* Module (tree) 1—* Requirement 1—* RequirementVersion 1—* AcceptanceCriterion. Each criterion has a stable ID that is independent of its position in the text.
- Project 1—* TestCase 1—* TestCaseVersion 1—* TestStep. Shared steps and parameters are optional.
- TraceLink: TestCaseVersion *—* AcceptanceCriterion. It stores the source (AI, manual, imported), the confirmation (user and time) and the reason.
- Project 1—* Release 1—* TestPlan 1—* TestCycle (or Run) 1—* RunItem → TestCaseVersion.
- RunItem 1—* ExecutionResult. Results are append-only and carry environment, build, actor, time, status, actual result and attachments.
- ExecutionResult *—* Defect (with an external tracker link). Attachments are polymorphic.
- AIReview 1—* Finding. A finding has a kind, a need, a severity and a status, and points at TestCaseVersion or AcceptanceCriterion **by ID**. It also stores the prompt version, the model and the raw response reference.
- AuditEvent: actor, organization, project, entity, action, before, after, time, request ID.

### 9.4 Migration from the current app
- **Source:** the existing **backup JSON version 2** (`backupTxt`, `index.html:1466`). It already contains every record, run and result.
- **Mapping:**
  - Library → Project.
  - Requirement record → Requirement and its versions.
  - Parsed lines → AcceptanceCriterion.
  - Embedded cases → TestCase with version 1.
  - Runs and results → TestCycle and results, keeping the snapshots.
  - Review and history → AIReview and Finding records, marked as imported.
- **Verification:** reuse the existing migration test scenarios (P9-MIG-*, P10-MIG-*) as acceptance tests for the importer.

---

## 10. Recommended implementation sequence

Each step lists what it depends on. No step is implemented yet.

| Step | Scope | Depends on | Why this order |
|---|---|---|---|
| 0 | **Engineering foundation:**<br>• Git repository with this app as the reference.<br>• CI.<br>• Turn the Phase 9/10 test scenarios into an automated regression suite.<br>• Coding standards. | — | Nothing else can be built safely without it (TD-C3). |
| 1 | **Product decisions for the PRD:**<br>• Target customers.<br>• Regulated or not.<br>• Hosting region.<br>• AI provider and data policy.<br>• Answers to the Unknowns in section 11. | — | Steps 2–4 depend on these answers. |
| 2 | **Identity and tenancy:**<br>• Organizations, users and memberships.<br>• SSO and MFA.<br>• RBAC.<br>• Tenant isolation tests. | 0, 1 | Every entity needs an owner and permissions (TD-C2). |
| 3 | **Core domain model and persistence:**<br>• Projects, modules, requirements with versions and criteria.<br>• Versioned test cases and trace links.<br>• Audit event log. | 2 | Replaces TD-C1, TD-C4 and TD-C5. |
| 4 | **Core API and web client:**<br>• Port Test Case Management, Requirements/RTM and the Quality Checker, using the existing rules as the specification. | 3 | Delivers parity for single users on the new base. |
| 5 | **Execution:**<br>• Plans and cycles; assignment.<br>• Append-only results; attachments in object storage.<br>• Defect entity. | 3, 4 | Uses the domain model; closes TD-M4. |
| 6 | **AI service:**<br>• Gateway and queue.<br>• Prompt registry with the current prompts as version 1.<br>• Model pinning and metering.<br>• Evaluation harness.<br>• **First real-Claude quality tests.**<br>• Port of generation, review and re-check. | 3 (and 4 for the UI) | Closes TD-M2 and TD-M3. AI becomes reliable and measurable. |
| 7 | **Reports and analytics:**<br>• Read models; dashboards across projects.<br>• Scheduled reports. | 4, 5 | Needs data from many projects. |
| 8 | **Import, export and migration:**<br>• Backup-v2 importer for existing users.<br>• CSV/Excel mapper.<br>• Importers from other tools. | 3 | Brings existing data and other tools' users across (TD-M8). |
| 9 | **Integrations:**<br>• Public API docs; webhooks.<br>• Jira, Azure DevOps, GitHub/GitLab; CI result ingestion. | 4, 5, 6 | Needed for enterprise adoption. |
| 10 | **Enterprise hardening:**<br>• Penetration testing.<br>• SOC 2 readiness.<br>• Data residency.<br>• Performance testing at target scale.<br>• Accessibility conformance with real assistive technology. | All | Required before larger contracts. |

---

## 11. Unknowns requiring further investigation

| # | Unknown | Why it matters | How to resolve |
|---|---|---|---|
| U-01 | Real Claude output quality, and whether the model follows the generation and review rules (stated/implied/unsupported, required/optional) | AI is the core value. It has only been tested with mocked answers. | Sign in and run labelled real-model tests. Build an evaluation set. |
| U-02 | Which model and version serve `window.claude.use('sample')`, and the rate limits and context limits | Repeatability, cost and capacity | Host documentation or a capability description, then measurement |
| U-03 | How the sandbox talks to the host (bridge) | Whether the security model and data flow are as shown in the diagram | Host documentation |
| U-04 | The artifact host's CSP and its `localStorage` quota | Size of the XSS defence in depth, and the real capacity limit | Host documentation; a controlled quota test |
| U-05 | Whether every one of the 47 `innerHTML` sinks is fully escaped | Residual XSS risk | A sink-by-sink code review (not done in this audit) |
| U-06 | Behaviour beyond about 1,150 cases or a 600 KB workspace | Scale limits of the current app | Performance test with generated data |
| U-07 | Data handling terms for requirement text sent to Claude through claude.ai, in a commercial context | Enterprise procurement | Legal review of terms; plan a direct API with a data processing agreement |
| U-08 | Whether the artifact platform's server-side features (for example a database capability) could serve as an interim backend | Possible shortcut before the full platform | Investigate the host's capabilities. Not checked in this audit. |
| U-09 | Real screen reader behaviour (VoiceOver, NVDA) | Accessibility claims | Manual test with assistive technology |
| U-10 | Whether existing users have important data only in their browsers | Size of the migration effort | User survey; usage of the backup feature |

---

## 12. Checks run for this audit (read-only)

| ID | Check | Result |
|---|---|---|
| C1 | `shasum -a 256`, `wc`, byte counts per section of `index.html` | SHA-256 `1928c12f…bec92`, matching the published artifact. 1,588 lines and 296,415 bytes. CSS 29,561 B, HTML 24,842 B, JS 240,806 B. |
| C2 | grep for `localStorage`, `sessionStorage`, `indexedDB`, `window.claude`, `fetch(`, `XMLHttpRequest`, `WebSocket`, `navigator.clipboard`, `eval(`, `new Function`, `document.write`, `innerHTML=`, `insertAdjacentHTML`, `esc(`, `textContent=` | `localStorage` only; `window.claude` at lines 968, 1264, 1583 and 1584; **no** fetch, XHR, WebSocket, `eval`, `new Function` or `document.write`. 47 `innerHTML=`, 1 `insertAdjacentHTML`, 272 `esc(`, 82 `textContent=`. |
| C3 | Function index by regex over lines 523–1586 | 160 named functions and about 103 arrow-function constants, with line numbers |
| C4 | grep, ignoring case, for `project`, `tenant`, `organization`, `userId`, `attachment` | 0 hits each. The hits for `owner`, `login`, `role`, `permission`, `jira`, `webhook` and `sync` are UI text, prompt text, regex vocabulary or ARIA attributes, not entities. |
| C5 | grep for `role="dialog"` and schema version literals | 7 dialogs with `aria-modal`. Schema literals `version:2`, `v:2` and `v:3`. |
| C6 | `git rev-parse` in the project folder | "not a git repository" |
| C7 | Reading of the source: lines 523–832 in full; lines 936–1586 as the first 190–330 characters of every line; lines 833–935 only at lines 846, 871, 918, 921, 925, 930 and 931 | The basis of sections 2–7. Lines 833–935 (AI view rendering, quality view rendering, form helpers) were not read in full. |
| C8 | Script check of 173 cited line references: each cited line must contain the named function or token | 173 of 173 matched |
| C9 | Count of module-level `let` declarations | 64 in all, 57 of them on line 572 |

**Not done in this audit:**
- No tests were run.
- No penetration test, fuzzing or dependency scan.
- No sink-by-sink XSS proof.
- No performance measurement.
- No real-Claude calls.
- The user interface and the stored data were not touched.
