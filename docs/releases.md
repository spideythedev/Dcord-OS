# Release Process

This document describes how to prepare and publish a DCord OS release.

## Release checklist

1. Make sure the working tree is clean and the intended changes are merged into `main`.
2. Move shipped entries from `[Unreleased]` into a new version section in `CHANGELOG.md`.
3. Use Semantic Versioning:
   - **PATCH** for backwards-compatible fixes.
   - **MINOR** for backwards-compatible functionality.
   - **MAJOR** for incompatible public changes.
4. Update the version in both `pyproject.toml` and `dcord_os/__init__.py`.
5. Update the README's current-release text and version badge.
6. Run the full test suite locally: `python -m unittest discover -s tests -v`.
7. Commit the release preparation and merge it into `main`.

## Publish

Create and push an annotated version tag that exactly matches the project version:

```bash
git tag -a v0.3.0 -m "DCord OS v0.3.0"
git push origin v0.3.0
```

The GitHub Actions workflow at `.github/workflows/release.yml` verifies that the tag matches the versions in the project files, runs the test suite, extracts the matching changelog section, and creates a GitHub Release.

The workflow does not publish a release for ordinary branch pushes. A release is created only when a version tag is pushed and all checks pass.

## Changelog rules

- Add user-visible changes under `[Unreleased]) as work is merged.
- Use the categories **Added**, **Changed**, **Deprecated**, **Removed**, **Fixed**, and **Security** where applicable.
- Keep entries concise and describe the impact to users.
- Do not list internal refactors unless they materially affect contributors or users.
- Before release, move the relevant entries into a dated version section and leave a fresh `[Unreleased]` section.
- Never claim a feature is released before it is available in the tagged source.

## Recovery

If a release workflow fails, fix the cause and rerun the failed workflow. Do not create a second version tag for the same release. If a published release must be corrected, publish a clearly documented follow-up patch release.
