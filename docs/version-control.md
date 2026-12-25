# Version control and delivery

## Pull requests

Work on a feature branch and open a pull request for review. The verification
workflow runs on pushes and pull requests across Windows, macOS and Linux with
Python 3.11 and 3.12. It uses read-only repository access and pinned actions.
The normal CI job does not use model credentials or publish anything.

Configure branch protection or a ruleset for the default branch in GitHub.
Require the verification checks, independent approval and resolved review
conversations. Restrict force pushes and branch deletion. These repository
settings require an authorized administrator and are not changed by this code.

Use `VERSION` for the factory version and update `CHANGELOG.md` with
user-visible changes. The installer version is separate. Use semantic versions
such as `24.0.0-dev` during development and `24.0.0` for a stable release.
Run `python scripts/versioning.py check` and `python scripts/verify.py`.

## Release preparation

1. Review the changelog and set a stable `VERSION` in the release commit.
2. After review and approval, create and push the matching tag such as
   `v24.0.0`. The factory never creates or pushes tags automatically.
3. Run **Prepare factory release** in GitHub Actions with that tag. Leave
   publish unchecked to produce a downloadable archive and SHA-256 checksum.
4. To publish, obtain explicit release authorization and use the workflow with
   publish checked. Configure the `factory-release` environment with required
   reviewers and deployment restrictions before enabling publishing.

The release job requires the tag to match the checked-out commit and stable
version. It runs local tests and packages tracked files from Git. Publication
uses a separate job with contents-write permission and verifies the checksum.
An existing release is never overwritten. The checksum detects transfer
corruption and does not provide an independent signature.

The protected environment and branch rules must be configured in GitHub.
Without required reviewers the environment does not provide human approval.
No workflow deploys a live OpenCode profile. Roll back by selecting a
previous reviewed release and following the [installation guide](installation.md).
