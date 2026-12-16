# AnyBody Managed Model Repository (AMMR)

The AMMR is a library of musculoskeletal body models, reusable tools, and example application models written in
AnyScript (`.any`) for the AnyBody Modeling System (AMS). It is distributed in two forms: the full Git source
(models, tests, documentation sources) and an installed version shipped with AMS (models and built documentation only).

## Repository layout

| Folder | Content |
| --- | --- |
| `Body/` | The body models (`Body/AAUHuman/HumanModel.any`). Applications treat this as read-only. |
| `Tools/` | Reusable AnyScript tools: class templates, include-file modules, function hooks (`AnyMocap`, `GRFPrediction`, `ModelUtilities`, …). |
| `Application/` | User-facing application and example models (`Examples/`, `MocapExamples/`, `Validation/`, …). |
| `Tests/` | `pytest` + AnyPyTools test suite. `Tests/Applications/test_<Name>.any` loads and runs each application. |
| `Docs/` | Sphinx/MyST documentation sources (built to `anyscript.org/ammr`). |
| `.github/` | CI workflows and the AI tooling (instructions, skills, agents – see `.github/AI-TOOLING.md`). |

## Key file types

- `*.main.any` – loadable entry point of a model; contains the `Main = { … };` folder.
- `libdef.any` / `*.libdef.any` – include chain that defines the AMMR path variables (`<ANYBODY_PATH_AMMR>`,
  `<ANYBODY_PATH_BODY>`, `<ANYBODY_PATH_MODELUTILS>`, …). Every model starts with `#include "libdef.any"` (or a relative variant).
- `test_*.any` – test models collected by the test framework.
- `AMMR.version.any` – the repository version. `CHANGELOG.md` – release notes.

## Commands (pixi)

- Run one test: `pixi run -e test pytest Tests/Applications/test_<Name>.any`
- Run all tests: `pixi run -e test testall` (slow)
- Build the docs: `pixi run -e docs docs`
- Regenerate body-model configuration files from `Body/AAUHuman/bm-parameters.toml`: `pixi run bmconfig`

## Where the detailed guidance lives

- Coding conventions load automatically from `.github/instructions/**` for matching paths
  (AnyScript comments and style, class templates, applications, body, tools, tests, docs).
- Task workflows are skills in `.github/skills/`: `create-application-model`, `restructure-application-model`,
  `load-and-test-model`, `update-ammr-model-documentation`, `proofread-ammr-model-documentation`, `prepare-release`.

## General rules

- Use `/` as path separator in `#include` and `#path` statements.
- Prefer the AMMR path variables over long relative paths when referring to `Body/` or `Tools/`.
- Verify AnyScript changes by loading the model (see the `load-and-test-model` skill); do not assume a model loads.
