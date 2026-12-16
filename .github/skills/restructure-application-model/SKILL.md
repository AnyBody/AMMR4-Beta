---
name: restructure-application-model
description: "Restructure one existing (legacy) AMMR application model into the standard section layout (Parameters, Operations, Output, Body Model, Environment, Model Assembly, Study) without changing its behaviour. Use for the one-time migration of models under Application/ to the new template layout."
argument-hint: "Path to the model's .main.any file"
---

# Restructure a legacy application model

Converts **one** model per run to the layout in
[application.instructions.md](../../instructions/application/application.instructions.md) and
[application.template.any](../create-application-model/assets/application.template.any).
The goal is a pure structural refactoring: the model must load and give the same results as before.
Also follow the [comments](../../instructions/anyscript/comments.instructions.md) and
[style](../../instructions/anyscript/style.instructions.md) instructions for the lines you touch.

Never edit files under `Body/` or `Tools/`. Track progress in [progress.md](./progress.md).

## 1. Baseline

1. Read the main file and every file it includes from the model folder.
2. Use the `load-and-test-model` skill to load the model and run `Main.RunApplication`. Dump one or two key results,
   typically `Main.Study.Output.MaxMuscleActivity`. Record the result (or the pre-existing error).
   Long runs: run in the background and continue with step 2 meanwhile.
3. Find everything that refers to this model's objects from outside the model folder:
   `Tests/Applications/test_<ModelName>.any`, other tests, other applications that include this main file, and
   `Docs/` pages (search for the main file name and for `Main.Model.` paths you are going to move).

## 2. Propose the mapping (one approval per model)

Present a table *old location → new section/folder* for every top-level item of `Main`, plus the list of files and
references that need editing. Ask for one approval of the whole plan, then apply it without asking again per edit.

Mapping rules:

| Section | Rule |
| --- | --- |
| Before `Main` | `#include "../libdef.any"` (keep the existing relative path, but use `/`). Class-template includes from `Tools/` stay directly after it. |
| **Parameters** | `AnyFolder Parameters = { #include "Input/Parameters.any" };` (or `Model/InputParameters.any` etc. – do not move the file). If the included file itself declares `AnyFolder Parameters = {…};`, remove that wrapper so there is exactly one `Main.Parameters`. If the model has no parameters, create the folder anyway with the values a user is expected to change, only if that does not change behaviour; otherwise leave it empty. `DrawSettings.any` (if present) goes in this section, **outside** the `Parameters` folder. |
| **Operations** | `RunApplication` – either the existing `AnyOperation &RunApplication = …;` or the `#include "…/RunAppSequence.any"` (including model-local copies such as `Model/RunAppSequence.any`), moved from the end of `Main`. |
| **Output** | Output measures, output files, plots. Omit the section when the model has none. |
| **Body Model** | `#include` in this order: `Model/BodyModelConfiguration.any`, `Model/Mannequin.any`, `<ANYBODY_PATH_BODY>/HumanModel.any`. |
| **Environment** | `AnyFolder Environment = { #include "Model/Environment.any" };` at `Main` level. If `Environment.any` declares `AnyFolder Environment` (or `EnvironmentModel`) itself, remove the wrapper. Rename `EnvironmentModel` to `Environment` and update all references. |
| **Model Assembly** | `AnyFolder Model = { AnyFolder &BodyModel = .HumanModel.BodyModel; AnyFolder &Environment = .Environment; AnyFolder &Mannequin = .HumanModel.Mannequin; /* if used */ AnyFolder Connections = { … }; };`. Rename `ModelEnvironmentConnection` (or similar) to `Connections`. Keep other existing references (e.g. `&DefaultMannequinDrivers`) in `Model`. |
| **Study** | Leave `AnyBodyStudy Study = {…};` unchanged. |

Banners and documentation:

- Add the `*`/`-` banners with `///^ # …` / `///^ ## …` headings exactly as in the template.
- Add a one-line `///^` model description at the top of `Main` and a `///` comment above each top-level folder.
- Never put `///` above an `#include` (load error `SCR.SCN6`); use `//`.
- Keep existing explanatory comments; convert them to documentation comments only when they describe an object for the user.

## 3. Apply

- Move code; do not rewrite it. Keep file names and locations; only remove folder wrappers as described above.
- Fix **only references that break** because an object moved or was renamed. Prefer short relative references
  (`.`, `..`, `...`) within a section. References to a top-level section from deep inside another section may stay
  or become absolute (`Main.Parameters.X`, `Main.Environment.GlobalRef`); do not create long chains such as
  `.....Parameters.X`.
- Extensions of moved folders (e.g. `Environment.GlobalRef.RightFootPrint = {…};` inside `Model`) must target the
  folder's new location, not a reference to it.
- Update the files found in step 1.3 (test files, including models, docs) for renamed or moved objects.
  Tests rely on `Main.RunApplication` and `Main.Study`.

## 4. Verify

1. Load the model; fix all errors.
2. Run `Main.RunApplication` with the same dump as in the baseline and compare. Results must match the baseline
   (or fail the same way if the baseline failed).
3. Run the model's test file with pytest.
4. Review the diff: no functional changes, no edits outside the model folder except reference updates from step 1.3.

## 5. Report and track

- Update [progress.md](./progress.md) (status, date, notes about anything left unresolved).
- Report the mapping applied, files changed, verification commands, and baseline vs. after results.
