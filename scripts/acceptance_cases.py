"""Link catalogue cases to measured local checks and the remaining acceptance work."""

SPEC = "sdk:tests.contracts.test_spec_contracts"
POLICY = "sdk:tests.contracts.test_acceptance_policy"
EDITOR = "sdk:tests.contracts.test_acceptance_editor"
CLAUDE = "sdk:tests.contracts.test_acceptance_claude_results"
ENGINE = "sdk:tests.test_engine"
REVIEW = "sdk:tests.test_detection_review_fixes"
READINESS = "sdk:tests.test_readiness_v2"
GATE = "platform:tests.platform.test_scripts"
ACCEPTANCE_GATES = "platform:tests.platform.test_acceptance_gates"
INSTALL_TIME = f"{ACCEPTANCE_GATES}::test_d03_d12_release_requires_each_install_under_five_minutes"

# Select functions within mixed-purpose modules. A selector includes every
# parameter of the named function. The runner reports skipped and xfailed
# variants, including placeholders for the future hook command.
COVERAGE: dict[str, tuple[str, ...]] = {
    "A01": (
        f"{SPEC}::test_fixture_matches_its_host_schema",
        f"{SPEC}::test_every_host_event_has_a_fixture",
    ),
    "A02": (
        f"{SPEC}::test_engine_resolves_every_decision_table_case",
        f"{ENGINE}::test_no_findings_allow_and_the_most_severe_action_wins",
        f"{ENGINE}::test_unresolvable_calls_raise",
        f"{SPEC}::test_hook_command_blocks_a_secret_in_each_host_deny_shape_without_echoing_it",
    ),
    "A03": (f"{POLICY}::test_a03_email_prompt_delivery",),
    "A04": (
        "step:install",
        "sdk:tests.test_cli::test_file_and_stdin_preserve_exact_binary_utf8",
        "sdk:tests.test_detector_profiles",
        "sdk:tests.test_protocol::test_editor_requests_get_the_engines_decisions",
    ),
    "A05": (
        "sdk:tests.test_policies",
        "sdk:tests.test_detector_profiles::test_unknown_profiles_are_rejected",
        "sdk:tests.test_protocol::test_editor_requests_get_the_engines_decisions",
        "sdk:tests.test_json_tools::test_tool_exact_allowlist_and_schema",
        "sdk:tests.test_json_tools::test_tool_rejects_invalid_arguments",
    ),
    "A06": (
        f"{READINESS}::test_every_expectation_holds_without_the_real_file_corpus",
        f"{READINESS}::test_default_metrics_count_default_profile_detection_only",
        "sdk:tests.test_detector_catalogue::test_every_code_the_sdk_can_emit_is_catalogued_and_nothing_else_is",
        "sdk:tests.test_documented_examples",
    ),
    "A07": (
        f"{REVIEW}::test_weak_formats_warn_by_default_and_follow_weak_action",
        f"{REVIEW}::test_twilio_shape_needs_the_vendor_word_nearby",
        f"{REVIEW}::test_bare_sixteen_digit_ids_are_not_cards_without_context",
        f"{REVIEW}::test_bare_card_numbers_with_a_payment_word_are_found",
        "sdk:tests.test_documented_examples::test_documented_secret_is_exact",
        f"{SPEC}::test_engine_resolves_every_decision_table_case",
    ),
    "A08": (
        f"{READINESS}::test_every_expectation_holds_without_the_real_file_corpus",
        f"{READINESS}::test_known_misses_page_lists_exactly_the_known_miss_cases",
        f"{REVIEW}::test_view_spans_map_back_to_original_offsets",
        f"{REVIEW}::test_pii_is_found_through_the_normalised_view",
        f"{ENGINE}::test_disguised_tokens_are_found_with_original_spans",
        f"{POLICY}::test_a10_mixed_footer_spelling_preserves_each_completed_envelope",
    ),
    "A09": (
        f"{REVIEW}::test_encoded_pass_reports_coverage_partial_when_decoys_exhaust_its_budget",
        f"{POLICY}::test_a09_a12_partial_coverage_remains_visible_in_a_capped_report",
        f"{READINESS}::test_a_failed_run_removes_stale_evidence",
        f"{EDITOR}::test_b16_partial_scan_warning_withholds_draft_at_server",
    ),
    "A10": (
        "sdk:tests.test_engine_properties",
        f"{POLICY}::test_a10_chunked_result_preserves_the_text_after_a_complete_key",
        f"{POLICY}::test_a10_mixed_footer_spelling_preserves_each_completed_envelope",
        "sdk:tests.test_detector_catalogue::test_engine_chunk_limit_matches_the_size_limited_detectors",
    ),
    "A11": (
        f"{ENGINE}::test_a_token_past_the_budget_fails_closed_on_every_host_event",
        f"{ENGINE}::test_a_view_that_outgrows_the_budget_fails_closed_on_every_host_event",
        f"{ENGINE}::test_within_the_budget_nothing_is_unread",
        f"{ENGINE}::test_a_view_ending_at_the_budget_never_hides_what_follows",
    ),
    # This catalogue row exercises the three programmatic boundaries. B16
    # separately requires a person to inspect the installed editor and clipboard.
    "A12": (
        f"{POLICY}::test_a12_findings_at_the_cap_across_sdk_entry_points",
        f"{POLICY}::test_a09_a12_partial_coverage_remains_visible_in_a_capped_report",
        f"{EDITOR}::test_a12_finding_limit_withholds_only_the_overflowing_draft",
        f"{EDITOR}::test_a12_even_a_capped_warning_cannot_supply_a_draft",
    ),
    "A13": (
        f"{EDITOR}::test_a13_editor_text_boundaries",
        f"{EDITOR}::test_a13_oversized_wire_packet_has_a_safe_explanation",
        f"{EDITOR}::test_a13_editor_offsets_and_b16_delivered_draft",
    ),
    "A14": (
        "step:corpus",
        f"{READINESS}::test_real_file_evaluation_reports_slices_configs_and_the_controls_off_rate",
        f"{ENGINE}::test_uri_candidates_spread_over_a_large_output_do_not_exhaust_the_budget",
    ),
    "A15": (f"{SPEC}::test_hook_command_answers_every_fixture_with_one_json_object",),
    "A19": (
        f"{ENGINE}::test_a_secret_blocks_a_prompt_without_echoing_it_in_metadata",
        "sdk:tests.test_protocol::test_protocol_objects_and_errors_never_print_the_text",
    ),
    "A22": (
        f"{GATE}::test_protected_change_needs_owner_approval_on_head",
        f"{GATE}::test_repo_codeowners_protects_what_grades_the_work",
        f"{GATE}::test_version_mismatch_is_reported",
    ),
    "B01": (f"{ENGINE}::test_a_secret_blocks_a_prompt_without_echoing_it_in_metadata",),
    "B02": (f"{ENGINE}::test_path_rules_before_a_read_are_refused_rather_than_allowed",),
    "B03": (f"{CLAUDE}::test_b03_successful_tool_output_masks_every_marker_and_preserves_context",),
    "B04": (f"{CLAUDE}::test_b04_failed_tool_error_warns_and_preserves_original_error",),
    "B07": (f"{ENGINE}::test_tool_output_is_redacted_and_codex_carries_the_redaction_as_a_block",),
    "B16": (
        f"{EDITOR}::test_a13_editor_offsets_and_b16_delivered_draft",
        f"{EDITOR}::test_b16_partial_scan_warning_withholds_draft_at_server",
        f"{EDITOR}::test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks",
        f"{EDITOR}::test_b16_schema_and_reader_agree_on_invalid_draft_fields",
    ),
    "C03": (
        "sdk:tests.test_concurrency_evaluation",
        "sdk:tests.test_protocol::test_malformed_requests_get_no_response",
        f"{EDITOR}::test_a13_oversized_wire_packet_has_a_safe_explanation",
    ),
    "C06": (
        "platform:tests.platform.test_acceptance_catalogue::test_all_approved_cases_and_review_findings_are_traceable",
        f"{POLICY}::test_a09_a12_partial_coverage_remains_visible_in_a_capped_report",
        f"{POLICY}::test_a10_chunked_result_preserves_the_text_after_a_complete_key",
    ),
    "C07": (
        f"{ACCEPTANCE_GATES}::test_c07_verified_host_evidence_expires_on_day_30",
        f"{ACCEPTANCE_GATES}::test_c07_contract_evidence_keeps_its_existing_window_at_the_boundary",
        f"{GATE}::test_enforcement_counts_every_supported_host",
    ),
    "D01": ("step:build", f"{GATE}::test_repo_versions_agree", f"{GATE}::test_version_mismatch_is_reported"),
    "D02": ("sdk:tests.test_release_artifacts::test_downloaded_bytes_must_match_the_index_and_manifest",),
    "D03": (INSTALL_TIME,),
    "D04": ("sdk:tests.test_release_artifacts::test_index_mismatches_fail_without_installation",),
    "D09": (f"{GATE}::test_protected_change_needs_owner_approval_on_head",),
    "D12": (INSTALL_TIME,),
}

# The action describes the remaining work after all matching local tests pass.
# A known limitation passes only its disclosure case, never enforcement.
FOLLOW_UP: dict[str, str] = {
    "A01": "Capture each claimed event on a named host/version/OS, including both Copilot formats and Cursor MCP. Check provenance and shareability.",
    "A02": "Replay clean, single and mixed findings through each hook entry point. Check the host response, masked content and actual warning recipient for each applicable combination.",
    "A03": "Send the benign and email prompts on each installed host under all four policies. Record who saw the notice and what reached the destination.",
    "A04": "Upgrade an existing caller, check the 0.3.0 compatibility note, and reproduce the frozen outputs under legacy-0.2.",
    "A05": "Exercise all policies and profiles through the advertised hook and editor entry points, including invalid selections, and inspect their feedback.",
    "A06": "Pair each catalogue family with its closest benign counterpart and compare exact delivered text, action and class under both default and opt-in profiles.",
    "A07": "Replay the weak examples on each relevant event and verify the warning or replacement and the delivered text.",
    "A08": "Compare both neighbours and the complete mask against independently expected text for every approved representation.",
    "A09": "Run the fixed budget fixture through warning and observation-only hooks. Inspect CLI output, display and audit. Interrupt a readiness run and verify its evidence.",
    "A11": "Check the large lockfile and all three exact boundaries for original and normalised lengths. Record delivery on blocking, warning and observation-only events.",
    "A13": "Inspect the installed editor's generic display for an unknown code and its limit explanation. Check UTF-16 positions and that no incomplete draft can be copied.",
    "A14": "Add and run the pinned application-repository slice and dense benign URI fixture from issues #20 and #19. Retain a denominator and triage every block.",
    "A15": "Replay a capture and the five malformed inputs per event. Cause a hook error, crash and timeout and record stderr, stdout, exit status and actual host action.",
    "A16": "On an installed host, compare config bytes through dry-run, install, reinstall, upgrade and uninstall. Count invocations with plugin already active and desktop PATH absent.",
    "A17": "Exercise conflicting project, user and managed policy, exclusions, inline suppression and adjacent fingerprints. Inspect effective decisions, config and audit.",
    "A18": "Run doctor across the named healthy and broken installs. Check read-only behavior, repairs and managed protected-file handling on disposable fixtures.",
    "A19": "Exercise all decisions, rotate the logs, repeat offline and inspect GuardTrellis records separately from the installed host transcript.",
    "A20": "Install the production binaries without Python on each target. Exercise offline and macOS installer routes, paths with spaces, a benign control and a block.",
    "A21": "Time 50 fresh packaged hook processes with a 10 KiB event per OS and the 100,000-character ASCII and non-ASCII scans. Retain raw samples and hardware.",
    "A22": "Repeat fresh imports three times and exercise the full CI matrix and remaining guard fixtures. Verify licences, quarantines and integrated evidence.",
    "B01": "In one Claude Code session send the benign, marked and corrected prompts. Inspect the recorder and user notice for each.",
    "B02": "Run clean and marked Bash, WebFetch and MCP arguments and a protected read path in Claude Code. Inspect notices and tool counts.",
    "B03": "In Claude Code run clean and marked Read, Grep, Bash, WebFetch and MCP successes. Inspect each tool count and compare the full model-visible result.",
    "B04": "Observe the original failed tool error, warning and model request in Claude Code. Verify the exposed route is disclosed in the gate, security model and listing.",
    "B05": "Crash and time out each supported Claude Code pre-event. Check the underlying action, then run doctor on a below-minimum host version.",
    "B06": "In Codex submit clean, marked and corrected prompts and Bash, apply_patch and MCP arguments. Check model delivery and tool counts.",
    "B07": "Run clean and marked successful Bash and MCP calls in Codex. Count executions and compare the complete replacement reason at the model.",
    "B08": "In Codex test shell, native and hosted reads, hook trust across upgrades, and continuation on crash and timeout. Check doctor and user guidance.",
    "B09": "In Copilot CLI and a fresh cloud agent separately, run clean and marked calls and results in each field convention. Record tool counts and replacements.",
    "B10": "In Copilot inspect prompt and failed-error exposure and actual pre-tool crash and timeout behavior. Verify the pre-install disclosure.",
    "B11": "Install from one developer home, open from another, then load the shared template in a fresh cloud job. Compare the user-only route and count invocations.",
    "B12": "In Cursor send benign and marked prompts, shell and MCP arguments, then trigger a configured hook failure. Record notices, continuation and tool counts.",
    "B13": "Try ordinary file reads, Tab reads and .cursorignore independently in Cursor. Check the coverage statement for the observed version.",
    "B14": "In Cursor return marked MCP, shell and failed outputs and run all four draft commands. Inspect delivered text and the disclosed limitations.",
    "B15": "Install the matching VSIX offline without Python on every supported OS. Check activation, diagnostics and repair for an unusable binary.",
    "B16": "In VS Code prepare, preview, copy and discard selected and full-file drafts, including expired and incomplete drafts. Inspect source and actual clipboard contents.",
    "B17": "In VS Code rapidly edit, save and switch files with PII on and off. Verify current Problems entries and oversized-file feedback.",
    "B18": "Use VS Code's Copilot setup twice, inspect the config and scope description, and conduct a separate agent-mode payload capture and trial.",
    "B19": "Run protected and unprotected demo paths with a local fake model using the same benign and marked inputs. Capture delivery, SDK version and CI replay.",
    "B20": "Exercise each arm against the packaged SDK and rehearse each candidate channel. Check commands, unknown codes, structure, versions and listing accuracy.",
    "C01": "Have an independent reviewer exercise installed builds with held-out inputs and rerun the integrated fixes. Link severity, scope and reproducible evidence.",
    "C02": "Run each required B-series host/version/OS trial with a working control and dated evidence. Record inconclusive outcomes when delivery cannot be observed.",
    "C03": "Run the remaining defensive configuration/path and parser fixtures under concurrency and interruption. Measure bounds and inspect each caller's failure result.",
    "C04": "Run mutation testing on the actual scanner, engine and hook targets. Record score, triage survivors and verify that the independent cases detect critical regressions.",
    "C05": "Repeat A20 and A21 on the candidate across the three OSes and retain the first failures and incomplete samples alongside retries.",
    "C06": "Review all 50 finding dispositions, reproduce the outstanding cases and link independent closure evidence for every critical or high finding.",
    "C07": "Change a host version and remove its evidence. Check the rendered security model, recalculated score and recapture workflow.",
    "C08": "Review current Windows signing approval, dependency on a public repo, verification route, owner and any approved fallback.",
    "D01": "Build every artifact and target from the same candidate tag. Compare embedded versions, source commit and target manifest across the complete set.",
    "D02": "Use a verifier without signing access on the candidate downloads. Check signatures, signed hashes, provenance, SBOMs, stapling, timestamps and a mismatched fixture.",
    "D03": "Follow the quickstart on clean Linux, macOS and Windows. Time each real first block and verify the preceding benign control.",
    "D04": "Rehearse every named channel. Record candidate stage, version and package identity from actual channel downloads after authorised publication.",
    "D05": "Hold a channel back and test old/new arm and SDK combinations, protocol failures, recovery messages, observed continuation and retry without duplicate publication.",
    "D06": "Rehearse stopping a bad candidate and recovering a partially published version through yank and patch. Check every affected user install route.",
    "D07": "Follow each quickstart in a clean environment and check the generated security model, release notes and listings against versioned evidence.",
    "D08": "Send representative test events through the six monitoring and release jobs in the rehearsal environment. Check destinations, content and compatibility reviews.",
    "D09": "Present the owner with the four approval scenarios. Verify the issue, authorised decision and 12-hour distinction for reversible actions.",
    "D10": "Review provenance, licence authority, history, private links, branch protection, publisher accounts and authorisations with the named owners.",
    "D11": "Follow the legacy repo, issue, listing, PyPI and upgrade links through the authorised migration and verify the successor routes.",
    "D12": "Rehearse both release candidates with all protected minima and real artifact and installation evidence. Verify the gate and obtain Sahil's release decision.",
}

# These follow-ups require direct use of the product surface. Clean-machine,
# signing, release-channel and governance work has its own operational queue.
APP_CASES = {
    "A01", "A02", "A03", "A05", "A09", "A11", "A13", "A15", "A16", "A18", "A19",
    *(f"B{i:02}" for i in range(1, 21)),
    "C01", "C02", "D03", "D05", "D07",
}
