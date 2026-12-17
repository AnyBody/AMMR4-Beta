---
name: ammr-prep-release
description: "Prepare a release of the AnyBody Managed Model Repository (AMMR): bump AMMR.version.any, update CHANGELOG.md, update the AnyBody version used in CI, tag, and draft the GitHub release. Maintainer-only."
argument-hint: "New AMMR version, e.g. 4.1.0, and the associated AnyBody (AMS) version"
disable-model-invocation: true
---

# Prepare an AMMR release

Ask for the new AMMR version, the AnyBody (AMS) version that ships it, the release date, and the Zenodo DOI if it is
already known. Show the planned changes and get confirmation before editing. Never push tags or publish a release
without explicit confirmation.

## 1. Update the version number

Edit `AMMR.version.any` following [Semantic Versioning](https://semver.org/). Update the string and the three
integer parts together; keep the `#ifndef AMMR_VERSION` guard and the file's existing syntax (no `=` in `#define`):

```anyscript
#ifndef AMMR_VERSION
#define AMMR_VERSION "1.3.0"
#define AMMR_VERSION_MAJOR 1
#define AMMR_VERSION_MINOR 3
#define AMMR_VERSION_PATCH 0
#endif
```

If the release needs a newer AnyBody version, also update the AnyBody version check further down in the file.

## 2. Update the changelog

In `CHANGELOG.md`, give the release a heading with the version and the release date (`YYYY-MM-DD`), following the
existing headings and labels (e.g. `(ammr-4.0-changelog)=`). Summarise the changes since the last release in four
sections: **Added**, **Changed**, **Removed**, **Fixed**.

Directly under the heading, add the Zenodo and AnyBody badges:

```markdown
[![Zenodo Link](https://zenodo.org/badge/DOI/10.5281/zenodo.<DOI_NUMBER>.svg)](https://doi.org/10.5281/zenodo.<DOI_NUMBER>)
[![AnyBody link](https://img.shields.io/badge/Included_with_AnyBody-<ANYBODY_VERSION>-yellowgreen)](https://www.anybodytech.com/resources/customer-downloads/)
```

Use `git log <last-release-tag>..HEAD` and merged PRs to collect the changes.

## 3. Update the AnyBody version used in CI

If the release requires a new AnyBody version, update the `anybodycon` dependency under
`[feature.anybodycon.target.win-64.dependencies]` in `pixi.toml` and run the test suite
(`pixi run -e test testall`).

## 4. Create the release tag

The tag name uses the AMS version associated with the release:

```powershell
git tag -a ams.<AMS_VERSION> -m "Release version <AMMR_VERSION>"
git push origin ams.<AMS_VERSION>
```

## 5. Draft the GitHub release

Draft a release for the tag, titled with the version and release date, using the changelog summary as description
(e.g. `gh release create ams.<AMS_VERSION> --draft --title "<AMMR_VERSION> (<YYYY-MM-DD>)" --notes-file <notes.md>`).
Leave it as a draft for a maintainer to publish.
