Earlier full runs of Phase 12 (kept for the record; the final results are in ../results).

run1-before-dialog-fix  Build 654069b6 minus the dialog-order fix (p12_fix3.py): P12 43 tests, regression 217, P11 20, audit 91.
                         The P12 file here is from the 43-test version of p12.js (before RS-35 and RS-36).
run2-before-id-fix      Build 654069b6… (published as version 1797097411-fb80): P12 44, regression 217, P11 20, audit 91.
                         This run's Phase 10 files come from a clean re-run: my first attempt sent dependent steps
                         together, so P10-M2/N were cut off by a reload and P10-N2 failed (P10-FLD-21). That was a test
                         procedure error, not an app failure; the whole Phase 10 chain was re-run from a cleared origin
                         and those files overwrote the broken attempt's files.
Earliest P12 attempts (33/38, 39/39, 40/40) were only read from the browser and overwritten; their failures are described
in QA-REPORT-PHASE12.md, section 6.2.
