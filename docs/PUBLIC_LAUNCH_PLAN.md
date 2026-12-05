# Public Launch Plan (Draft)

## Scope

DRAGON-owned runtime, universal adapters, CLI, installers, original agents/skills and docs.
Exclude third-party frameworks, models, binaries, platform logos and unlicensed media until
reviewed.

## Distribution

Recommended: private beta through this repository, then a public repository with source and a
reproducible wheel built by contributors. Do not publish to PyPI/npm/Releases before approval.

## Prerequisites

Windows 11 + Python 3.10+ (primary); Linux CI validation; macOS excluded until tested. Users
bring their own coding-agent account and permissions.

## Launch sequence

1. Owner approves license/NOTICE and scope.
2. Merge green release PR, keep private.
3. Invite testers with the beta guide.
4. Resolve reported defects; re-run CI.
5. Only then change visibility/publish, with a rollback plan.

## Governance and security

Contribution guide, code of conduct, private security disclosure, no secrets in issues.
Maintainer owns release approval, license decisions and credential rotation.

## Rollback

Revert the release commit/tag, restore previous wheel, keep the repository private, and
notify testers. No force-push or history rewrite.
