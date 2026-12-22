# Rehearse a withdrawn Python package

[Acceptance case D06](../../docs/spec/acceptance.md#d06) covers the whole
release. This exercise covers one part of it. See [PyPI's guidance on
withdrawal](https://docs.pypi.org/project-management/yanking/) for the
difference between yanking a version and removing access to it.

Run from the repository root with Python 3.11 or later and `venv` with
`ensurepip` available.

```sh
python3 -I tools/recovery/rehearse.py
```

The script creates a temporary consumer environment and three **data-only
fixture wheels**. It uses pip's local links page with `--no-index`, no
dependencies and a `data-yanked` marker. It uses no GuardTrellis files,
account or registry. It removes the temporary directory on exit. Failures
produce a nonzero exit. The fixture version numbers are fictional.

| Phase | Check |
| --- | --- |
| Hold the candidate | Only the prior version is available to a fresh consumer. |
| Rehearse partial publication | One consumer upgrades to the version later withdrawn. |
| Withdraw | A fresh unpinned install gets the prior version. The existing installation remains affected. An exact pin can still install the withdrawn version. |
| Repair | A fresh patch replaces the affected installation on upgrade. A clean install and a repeat upgrade both select the patch. The withdrawn file keeps its original bytes. |

On 22 December 2026 all nine checks passed on macOS arm64 with Python
3.11.11 (pip 24.3.1) and 3.12.0 (pip 23.2.1).

## What remains for an owner rehearsal

Before publication, stop promotion on any mismatch and retain the candidate
identity and failure. After partial publication, record exactly which files
and channels reached users. Have the authorised publisher practise the
withdrawal and new patch through the approved test channel. Verify the
download, clean installation, existing installation, explicitly pinned users
and removal on every affected route. Confirm a retry cannot publish twice.

An exact pin or lock file may require an explicit change. The notice needs
affected versions, symptoms, a safe action for installed users, a replacement
version when available and a follow-up contact. Keep sensitive details in the
private reporting process. This drill cannot demonstrate registry permissions,
store rollback, a remote yank, propagation time or recovery of installed
agent integrations.
