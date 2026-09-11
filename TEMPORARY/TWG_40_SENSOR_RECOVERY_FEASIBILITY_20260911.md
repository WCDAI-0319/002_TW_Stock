status: FEASIBLE
task_id: JOB1-TWG-40-SENSOR-RECOVERY-CLOSURE-20260911-37
evaluated_main_commit: 09e2d86cd298ed92908b905f9dd29e7a1b48dc2e
dispatch_parent_commit: 7728ee2808fa5bf79a322ff4b49cdb9cc1948e9c

# Feasibility

The recovery job is executable from the preserved Job34 checkpoint. Local primary and second-copy raw caches exist with frozen resume hashes; 29 sensors are already materialized and 40 remain pending. The remaining non-TWSE source families have defined frozen contracts and can be acquired/materialized independently. TWSE publishes normal historical MI_INDEX and T86 query/CSV routes and OpenAPI endpoints, but prior automation hit an Anti-DDoS browser challenge; this task does not assume that blocker is gone and forbids challenge circumvention. The executor must complete all independently feasible source families first, then retry TWSE/TPEx only via normal official routes with respectful rate limiting, caching and resume behavior. If TWSE or another official family remains externally unavailable, the task remains feasible to execute to an evidence-backed terminal BLOCKED state after all other feasible families are completed.

No strategy research, formula, replacement, weight, threshold, cap or engine change is required.
