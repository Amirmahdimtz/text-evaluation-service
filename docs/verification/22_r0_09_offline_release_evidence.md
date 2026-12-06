# R0-09 — Offline release evidence

2026-12-06 · **PASS / OFFLINE_SOURCE_CANDIDATE_ONLY**.

Tested immutable source commit: `04f050acd650de0c72b08549c91bcdefb5d6fd42`. All nine eligible workflows completed SUCCESS on this exact revision, not on different historical commits. The source candidate is pinned by Git SHA; this is not a production release, not a fully validated deployment artifact or a waiver of full R0.

| Workflow | Actual run | Conclusion |
|---|---|---|
| Stage05 isolated PostgreSQL validation | [47652307726](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307726) | SUCCESS |
| Stage06 isolated rubric versioning validation | [47652307712](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307712) | SUCCESS |
| Stage07 offline local LLM provider contract | [47652307683](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307683) | SUCCESS |
| Stage08 offline deterministic evaluation engine | [47652307674](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307674) | SUCCESS |
| Stage09 durable worker and isolated PostgreSQL recovery | [47652307707](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307707) | SUCCESS |
| Stage10 secure API and isolated PostgreSQL E2E | [47652307695](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307695) | SUCCESS |
| Stage11 bounded synthetic inference smoke tooling offline checks | [47652307696](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307696) | SUCCESS |
| Stage11 host-inventory script offline safety checks | [47652307748](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307748) | SUCCESS |
| Stage11 real-criterion-contract offline verification | [47652307665](https://github.com/Amirmahdimtz/text-evaluation-service/actions/runs/47652307665) | SUCCESS |

## Test evidence

- Stage10 run 47652307695, job 146090917375: full isolated PostgreSQL regression **868 passed, 1 skipped, 1 warning**. The sole skipped test was tests/test_stage11_process_e2e.py:203 (explicit process E2E opt-in required); its dedicated step passed (1 test), and unique Docker Compose test returned ISOLATED_PROCESS_E2E_PASS, zero GPU requests. Actual migration and schema check, scoped/concurrent DB, Worker recovery/fencing, identity/auth, rubric and signed API tests passed. Stage03 54 unittest and Stage02 12 unittest passed. OSV reported no known vulnerabilities in the scanned installed Python scope.
- Stage10 staging job 146090917598: 144 focused pytest passed, 1 warning; separate V1 and V2 real API/Worker/PostgreSQL process E2E each passed (one test each). Clean CPU restore job 146090917541: pinned 36-wheel installation with hash checks, pip check, 25 safety tests and actual new-DB synthetic Restore PASS. No real model or GPU used.
- Stage07 run 47652307683, job 146090917477: 66 provider tests, 25 campaign tests, 851 broad non-DB pytest passed (11 skips, 1 warning), 54 benchmark/12 Stage02 unittest and pip check PASS. The 11 skips were 5 Stage09 PostgreSQL, 5 Stage10 PostgreSQL and 1 opt-in process E2E; covered by dedicated successful Stage10/09 steps. Stage05/06 excluded from non-DB collection are covered by their own actual PostgreSQL workflows.
- Stage11 preflight run 47652307748: 59 safety and 322 focused offline tests passed; candidate image built; nonroot, networkless fail-closed import, actual loopback liveness and default Worker denial passed. Image is API-only engineering candidate; Docker base tag and wheel resolution in that image are not final production provenance; pinned CPU host-Python drill is separate.
- Release source review job 146090917486: 5 audit unit tests passed. Scan of baseline tree at 47f727f and 22 recovery commits counted 313 unique blob/path/mode versions; zero findings within configured patterns. Verified exact 56 unique original acceptance IDs, 40 product-primary/16 recipient-primary, all 56 original real gates PENDING_SERVER. This excludes earlier full history and untracked files; no claim of exhaustive secret detection or confidential data classification. No confidential text intentionally used.
- Protected Worker boundary rejects contradictory not_assessed with evidence and assessed novelty even if a future untrusted Engine returns them. Focused negative tests are included in the complete suite. No dependency, schema, public API or secret change. No skipped mandatory offline check identified in the recorded suite; test counts overlap and must not be added as unique tests.

## Disposition

R0-09 offline engineering PASS. R0-01/02/03/04-E/06/07/09 PASS in their scoped definitions. Original R0-04 remains BLOCKED (R0-04-Q independent expert labels and private holdout absent); R0-05 PARTIAL (numeric quality/SLO/approved resource envelope); R0-08 PARTIAL (actual GPU/host/rental, vetted serving image/runtime compatibility and immutable artifact inventory, tokenizer and approved budget). Full R0 **NOT PASS / SERVER_RENTAL_NO_GO**. Stage11 BLOCKED, Stage12 NOT_STARTED. All ten original blocker IDs remain open where actual evidence or destination obligations are missing. B11-06 software synthetic staging integration is covered; real protected model E2E and destination activation are not. No actual model execution, GPU request, organization deployment, keys, no-egress certification, expert accuracy, RPO/RTO or final model choice.

Next decision: if no independent experts are available, the owner can explicitly amend the sequence to permit **only a bounded synthetic feasibility campaign** after a separately approved resource ceiling, verified acquisition/serving runtime/host, isolation, operator scope and stop rules. That would not satisfy original quality acceptance or full Stage11; no such permission is inferred from this offline review. Do not book a server or run inference on this basis. Keep actual model/runtime results and product versus recipient obligations separate.

All evidence above is for the pinned source SHA. Subsequent documentation-only tracking commit must not be represented as a new full test run. Any further runtime, dependency, workflow or test change requires eligible CI revalidation.
