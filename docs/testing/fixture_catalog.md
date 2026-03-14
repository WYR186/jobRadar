# Fixture Catalog

## Sponsor Regression Fixtures

Path: `fixtures/sponsor_cases/jd_regression_cases.json`

Coverage categories:

- `explicit_no_sponsorship`
- `sponsor_unclear`
- `citizens_or_permanent_only`
- `clearance_defense_export_control`
- `international_friendly_ambiguous_positive`
- `no_sponsor_mention_high_quality_role`
- `low_quality_recruiter_style_jd`
- `intern_like_with_unrealistic_requirements`
- `high_quality_swe_ml_intern`

Primary fields per case:

- `fixture_id`
- `title`
- `category`
- `raw_text`
- `expected_sponsor_status`
- `expected_signal_types`
- `expected_risk_flags`
- `notes`

## Sponsor Benchmark Fixtures

Path: `fixtures/sponsor_cases/sponsor_benchmark_cases.json`

Coverage categories:

- `explicit_no_sponsorship`
- `future_sponsorship_not_supported`
- `citizens_or_green_card_restriction`
- `security_clearance_export_control`
- `sponsor_unclear_with_authorization_language`
- `international_student_friendly_or_neutral`
- `no_sponsor_mention_high_quality_intern`
- `confusing_legal_language_false_positive_risk`
- `mixed_signal_ambiguous_outcome`

Primary fields per case:

- `fixture_id`
- `category`
- `raw_text`
- `expected_sponsor_status`
- `expected_signal_types`
- `expected_confidence_band`
- `expected_red_flags`
- `notes`

## Extraction Contract Fixtures

Path: `fixtures/extraction_cases/extraction_contract_cases.json`

Purpose:

- Validate `ExtractionResult` contract behavior via shared validator helpers.
- Keep a bounded placeholder while extraction explainability schema details are still evolving.

Cases:

- `EXT-001` (valid baseline)
- `EXT-002` (valid ambiguous-policy case with evidence spans)
- `EXT-003` (invalid malformed evidence span case)
- `EXT-PLACEHOLDER-001` (waiting on shared contract freeze)

## Extraction Regression Fixtures

Path: `fixtures/extraction_cases/extraction_regression_cases.json`

Coverage categories:

- `swe_intern`
- `ml_intern`
- `data_role`
- `systems_embedded_role`
- `high_bar_experienced_role`
- `vague_low_quality_recruiter_post`
- `role_family_hard_to_infer`
- `preferred_vs_required_distinction`
- `strong_red_flag_case`

Primary fields per case:

- `fixture_id`
- `category`
- `raw_text`
- `expected_job_family`
- `expected_level`
- `expected_required_skills_subset`
- `expected_preferred_skills_subset`
- `expected_red_flags`
- `notes`

## Scoring Contract Fixtures

Path: `fixtures/scoring_cases/scoring_contract_cases.json`

Purpose:

- Validate `ScoreResult` contract behavior via shared validator helpers.
- Keep a bounded placeholder for potential future priority taxonomy changes.

Cases:

- `SCR-001` (valid baseline)
- `SCR-002` (invalid: missing breakdown)
- `SCR-003` (invalid: unsupported priority)
- `SCR-004` (invalid: bad recommended resume id)
- `SCR-PLACEHOLDER-001` (waiting on shared contract freeze)

## Scoring Decision Contract Fixtures

Path: `fixtures/scoring_cases/scoring_decision_contract_cases.json`

Purpose:

- Validate QA-layer classification/routing payload contracts (`class_label`, `best_resume_id`, `route_scores`, `red_flags`).
- Keep shared-schema boundaries explicit while main contracts are not yet frozen.

Cases:

- `DEC-001` (valid qualified decision payload)
- `DEC-002` (valid low-chance decision payload)
- `DEC-003` (invalid class label)
- `DEC-004` (invalid route list structure)
- `DEC-005` (invalid low-chance payload without red flags)
- `DEC-PLACEHOLDER-001` (waiting on shared contract freeze)

## Scoring Regression Fixtures

Path: `fixtures/scoring_cases/scoring_regression_cases.json`

Coverage categories:

- `high_quality_qualified_job`
- `sponsor_unclear_stretch_job`
- `low_chance_no_sponsorship`
- `title_good_but_unrealistic_requirements`
- `high_tech_fit_high_sponsor_risk`
- `sponsor_ok_but_tech_mismatch`
- `systems_embedded_style_role`
- `ml_role_resume_swe_skew`
- `multiple_resumes_competing_best_route`
- `low_quality_recruiter_post`

Primary fields per case:

- `fixture_id`
- `category`
- `job_snapshot`
- `resume_setup_summary`
- `expected_label`
- `expected_best_resume_type_or_id`
- `expected_top_reasons`
- `expected_red_flags`
- `notes`

## Classification Boundary Fixtures

Path: `fixtures/scoring_cases/classification_boundary_cases.json`

Coverage categories:

- `qualified_vs_stretch_boundary`
- `stretch_vs_low_chance_boundary`
- `sponsor_unclear_boundary`
- `high_tech_fit_low_eligibility_boundary`
- `high_eligibility_weak_fit_boundary`

Primary fields per case:

- `fixture_id`
- `boundary_category`
- `scenario_summary`
- `raw_text`
- `expected_label`
- `adjacent_label_risk`
- `score_hint_band`
- `primary_boundary_signals`
- `notes`

## Resume Routing Validation Fixtures

Path: `fixtures/scoring_cases/resume_routing_validation_cases.json`

Coverage categories:

- `swe_vs_ml_resume`
- `ml_vs_data_resume`
- `systems_vs_swe_resume`
- `active_inactive_resume_behavior`
- `no_clearly_good_resume_case`
- `two_resumes_close_call`

Primary fields per case:

- `fixture_id`
- `category`
- `job_snapshot`
- `route_candidates`
- `expected_best_resume_id`
- `expected_rank_order`
- `notes`

## Resume Route Payload Contract Fixtures

Path: `fixtures/scoring_cases/resume_route_payload_contract_cases.json`

Purpose:

- Validate QA-layer resume route payload shape (`best_resume_id`, `route_scores`, rationale).
- Guard against route list drift before shared routing contract is fully frozen.

Cases:

- `ROUTE-C001` (valid route payload)
- `ROUTE-C002` (invalid payload with version/timestamp/enum/active-route issues)

## Notification Payload Contract Fixtures

Path: `fixtures/notification_cases/notification_payload_contract_cases.json`

Purpose:

- Validate shared `NotificationPayload` contract with stricter QA checks (channel/status/score/reasons/timestamps).

Cases:

- `NPAY-001` (valid payload)
- `NPAY-002` (invalid payload with enum/range/timestamp issues)

## Digest Payload Contract Fixtures

Path: `fixtures/notification_cases/digest_payload_contract_cases.json`

Purpose:

- Validate digest payload/item shape in QA layer while shared digest schema is pending.

Cases:

- `DGST-001` (valid digest payload)
- `DGST-002` (invalid digest payload)

## Notification History Contract Fixtures

Path: `fixtures/notification_cases/notification_history_contract_cases.json`

Purpose:

- Validate notification history entry shape and timestamp/mode/channel/status sanity.

Cases:

- `NHST-001` (valid sent history entry)
- `NHST-002` (invalid history entry)

## Dedup Metadata Contract Fixtures

Path: `fixtures/notification_cases/dedup_metadata_contract_cases.json`

Purpose:

- Validate dedup metadata shape for notification suppression/retry policy checks.

Cases:

- `DMET-001` (valid metadata)
- `DMET-002` (invalid metadata)

## Notification Regression Fixtures

Path: `fixtures/notification_cases/notification_regression_cases.json`

Coverage categories:

- `qualified_realtime`
- `stretch_digest`
- `low_chance_suppressed`
- `sponsor_unclear_boundary`
- `high_score_high_risk_boundary`
- `rescore_duplicate_suppression`
- `job_status_change_route_shift`
- `missing_required_fields_safe_fail`

Primary fields per case:

- `fixture_id`
- `category`
- `decision_snapshot`
- `preferences_snapshot`
- `expected_notification_mode`
- `expected_should_send`
- `expected_reason`
- `notes`

## Digest Regression Fixtures

Path: `fixtures/notification_cases/digest_regression_cases.json`

Coverage categories:

- `qualified_stretch_mixed_sort`
- `digest_truncation_logic`
- `sponsor_risk_display`
- `duplicate_item_suppression`
- `empty_digest_case`

Primary fields per case:

- `fixture_id`
- `category`
- `digest_input`
- `expected_item_order`
- `expected_item_count`
- `expected_contains_sponsor_risk`
- `expected_contains_best_resume`
- `expected_contains_top_reasons`
- `notes`

## Feedback Event Validation Fixtures

Path: `fixtures/notification_cases/feedback_event_validation_cases.json`

Coverage highlights:

- Shared actions: `applied`, `skipped`
- Extended QA actions: `bookmarked`, `OA_received`, `interview`, `rejected`, `offer`
- Invalid job-association and duplicate-like replay cases

Primary fields per case:

- `fixture_id`
- `event_type`
- `payload`
- `expected_shared_contract_valid`
- `expected_qa_contract_valid`
- `expected_job_association_valid`
- `expected_duplicate_policy`
- `notes`

## Dedup Boundary Fixtures

Path: `fixtures/notification_cases/dedup_boundary_cases.json`

Coverage categories:

- `same_job_same_mode_repeated`
- `same_job_realtime_then_digest`
- `same_job_reextract_rescore`
- `content_changed_identity_same`
- `cooldown_window_active`
- `cooldown_window_expired`

Primary fields per case:

- `fixture_id`
- `category`
- `dedup_snapshot`
- `expected_should_send`
- `expected_reason`
- `notes`

## Final Regression Freeze Pack Manifest

Path: `fixtures/qa/final_regression_freeze_pack.json`

Purpose:

- Provide acceptance-oriented freeze manifest across import, sponsor, extraction, scoring, routing, notification/digest, and feedback domains.
- Link each domain to representative fixtures, tests, and documentation.

## Boundary Cases Pack Manifest

Path: `fixtures/qa/boundary_cases_pack.json`

Purpose:

- Provide a stable index of decision-sensitive boundary references.
- Guard against label drift, sponsor false positives/negatives, and dedup regressions near edge conditions.

## Final Acceptance Matrix Fixture

Path: `fixtures/qa/final_acceptance_matrix.json`

Purpose:

- Provide acceptance-level domain status (`pass/partial/risky`) with demo-safe flags.
- Link each domain to representative fixtures/tests for final walkthrough.

## QA Sign-off Summary Fixture

Path: `fixtures/qa/qa_signoff_summary.json`

Purpose:

- Record sign-off decision and highlight stable areas, caveat areas, and top risk boundaries.

## Known Risks Catalog Fixture

Path: `fixtures/qa/known_risks_catalog.json`

Purpose:

- Track heuristic-heavy and boundary-sensitive risk areas with explicit regression guards.

## Demo-safe Scenario Pack Fixture

Path: `fixtures/qa/demo_safe_scenario_pack.json`

Purpose:

- Curate stable demo narratives with fixture references and explicit avoid-list scenarios.

## Final Contract Validation Pass Fixture

Path: `fixtures/qa/final_contract_validation_pass.json`

Purpose:

- Record final validation outcomes per key contract object, with critical/non-critical issue splits.

## Export / Archive Contract Fixtures

Path: `fixtures/export_cases/export_archive_contract_cases.json`

Purpose:

- Validate export/archive payload integrity for readiness-phase outputs.
- Cover required/optional fields, timestamp semantics, entity linkage, and placeholder honesty.

Coverage:

- job decision export
- digest export
- feedback history export
- summary export
- partial/sparse export
- placeholder-heavy export
- invalid historical semantics
- invalid ownership honesty

## Ownership Readiness Sanity Fixtures

Path: `fixtures/export_cases/ownership_readiness_sanity_cases.json`

Purpose:

- Validate owner/user-scope readiness assumptions without overstating completed multi-user functionality.

Coverage:

- owner scope placeholder presence
- user-scoped preference assumptions
- scope consistency across resume/feedback/export
- future boundary honesty
- readiness-not-complete framing
- misleading readiness claims (invalid guard)

## Config Boundary Validation Fixtures

Path: `fixtures/export_cases/config_boundary_validation_cases.json`

Purpose:

- Validate local-dev/demo mode assumptions, feature-flag honesty, env-driven value sanity, and export output mode consistency.

Coverage:

- valid local-dev baseline
- valid demo baseline
- invalid production-readiness overclaim
- invalid export-output-mode mismatch

## Rule Registry Asset

Path: `core/rules/sponsor_rules_registry.json`

Tiers:

- `strong_negative_signals`
- `strong_citizenship_signals`
- `strong_clearance_signals`
- `weak_authorization_signals`
- `ambiguous_signals`

Each rule includes:

- `pattern`
- `type`
- `strength`
- `notes`
- `example`
