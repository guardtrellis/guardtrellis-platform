# Local acceptance run, 4 December 2026

Tested source commit `e3247978c1f8945aff95a0be4d22af9c33a09ad9` in the stack based on engine PR #17, before integrating detection PR #15. Environment: macOS 27.0.1 arm64, CPython 3.12.0, SDK source version 0.2.1. The installed-host, clipboard, model recorder and signed release channels were unobserved. The evidence below covers SDK/CLI contracts and synthetic gate inputs.

From `sdk/`, run `python -m pytest -q tests/contracts/test_acceptance_policy.py tests/contracts/test_acceptance_editor.py tests/contracts/test_acceptance_claude_results.py`. From the repository root, run `python -m pytest -q tests/platform/test_scripts.py -k 'test_c07 or test_d03'`. The two reports contained 47 and 16 passing test items, respectively, with no failed or skipped selected items. Each node below passed. The linked test specifies its input, control and expected outcome. Use `git show e3247978:<path>` for the exact measured revision. Some test items exercise multiple entry points, which have separate ledger rows.

### [sdk/tests/contracts/test_acceptance_policy.py](../../../sdk/tests/contracts/test_acceptance_policy.py)

- `test_a03_email_prompt_delivery[privacy-block-claude-code-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[privacy-block-codex-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[privacy-block-cursor-beforeSubmitPrompt-log-block]`
- `test_a03_email_prompt_delivery[privacy-block-copilot-userPromptSubmitted-log-log]`
- `test_a03_email_prompt_delivery[agent-default-warn-claude-code-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[agent-default-warn-codex-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[agent-default-warn-cursor-beforeSubmitPrompt-log-block]`
- `test_a03_email_prompt_delivery[agent-default-warn-copilot-userPromptSubmitted-log-log]`
- `test_a03_email_prompt_delivery[secrets-allow-claude-code-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[secrets-allow-codex-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[secrets-allow-cursor-beforeSubmitPrompt-log-block]`
- `test_a03_email_prompt_delivery[secrets-allow-copilot-userPromptSubmitted-log-log]`
- `test_a03_email_prompt_delivery[audit-warn-claude-code-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[audit-warn-codex-UserPromptSubmit-warn-block]`
- `test_a03_email_prompt_delivery[audit-warn-cursor-beforeSubmitPrompt-log-block]`
- `test_a03_email_prompt_delivery[audit-warn-copilot-userPromptSubmitted-log-log]`
- `test_a12_findings_at_the_cap_across_sdk_entry_points[255]`
- `test_a12_findings_at_the_cap_across_sdk_entry_points[256]`
- `test_a12_findings_at_the_cap_across_sdk_entry_points[257]`

### [sdk/tests/contracts/test_acceptance_editor.py](../../../sdk/tests/contracts/test_acceptance_editor.py)

- `test_a12_finding_limit_withholds_only_the_overflowing_draft[255]`
- `test_a12_finding_limit_withholds_only_the_overflowing_draft[256]`
- `test_a12_finding_limit_withholds_only_the_overflowing_draft[257]`
- `test_a13_editor_text_boundaries[a-99999--True]`
- `test_a13_editor_text_boundaries[a-100000--True]`
- `test_a13_editor_text_boundaries[a-100001--False]`
- `test_a13_editor_text_boundaries[\U0001f33f-99999-\u82d7-True]`
- `test_a13_editor_text_boundaries[\U0001f33f-100000--True]`
- `test_a13_editor_text_boundaries[\U0001f33f-100000-a-False]`
- `test_a13_oversized_wire_packet_has_a_safe_explanation`
- `test_a13_editor_offsets_and_b16_delivered_draft`
- `test_a12_even_a_capped_warning_cannot_supply_a_draft`
- `test_b16_partial_scan_warning_withholds_draft_at_server`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[coverage_partial_encoded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[over_cap]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[finding_limit_exceeded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[text_limit_exceeded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[packet_limit_exceeded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[output_limit_exceeded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[connection_string_limit_exceeded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[stripe_key_limit_exceeded]`
- `test_b16_schema_and_reader_withhold_drafts_for_incomplete_checks[json_schema_work_limit]`
- `test_b16_schema_and_reader_agree_on_invalid_draft_fields[missing]`
- `test_b16_schema_and_reader_agree_on_invalid_draft_fields[null]`
- `test_b16_schema_and_reader_agree_on_invalid_draft_fields[empty]`
- `test_b16_schema_and_reader_agree_on_invalid_draft_fields[oversize]`

### [sdk/tests/contracts/test_acceptance_claude_results.py](../../../sdk/tests/contracts/test_acceptance_claude_results.py)

- `test_b03_successful_tool_output_masks_every_marker_and_preserves_context`
- `test_b04_failed_tool_error_warns_and_preserves_original_error`

### [tests/platform/test_scripts.py](../../../tests/platform/test_scripts.py)

- `test_c07_verified_host_evidence_expires_on_day_30[29-True]`
- `test_c07_verified_host_evidence_expires_on_day_30[30-False]`
- `test_c07_verified_host_evidence_expires_on_day_30[31-False]`
- `test_c07_contract_evidence_keeps_its_existing_window_at_the_boundary`
- `test_d03_d12_release_requires_each_install_under_five_minutes[299.9-True-linux]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[299.9-True-macos]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[299.9-True-windows]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[300-False-linux]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[300-False-macos]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[300-False-windows]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[301-False-linux]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[301-False-macos]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[301-False-windows]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[None-False-linux]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[None-False-macos]`
- `test_d03_d12_release_requires_each_install_under_five_minutes[None-False-windows]`

### A04 installed Python distributions

Both artifacts were built from a clean checkout of `1f92f1e904980ee85c20b66cd580abd76ac020b6` on macOS 27.0.1 arm64 with CPython 3.12.0. The offline install smoke exited 0 for both. An earlier archive-only attempt stopped at the provenance check because it lacked Git metadata.

| Artifact | SHA-256 |
| --- | --- |
| guardtrellis-0.2.1-py3-none-any.whl | `6b29c0fccb130536cdf976f73f24fe98be2ef42ade1b33a559b918bbf10b44c3` |
| guardtrellis-0.2.1.tar.gz | `59d1d545d7c0863d629bcf72db505059e908495dc4518e16c945d8ea48f99a00` |

With the locked build requirements installed, run from `sdk/`:

```sh
uv build --offline --no-build-isolation --python .venv/bin/python --out-dir /tmp/gt-acceptance-dist
UV_OFFLINE=1 .venv/bin/python scripts/smoke_dist.py --dist-dir /tmp/gt-acceptance-dist
```

The [smoke assertions](../../../sdk/scripts/smoke_dist.py) check explicit editor protocol selection via console and module launchers, the deliverable harmless draft, withholding past the limit, and the installed engine's privacy prompt decision. Tool and model traffic were unobserved.
