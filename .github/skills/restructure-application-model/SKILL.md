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

Present a table *old location → new section/folder* for every top-level item of `Main`, following the layout in
[application.instructions.md](../../instructions/application/application.instructions.md) and the documentation rules in
[comments.instructions.md](../../instructions/anyscript/comments.instructions.md). Include the files and references
that need editing. Ask for one approval of the whole plan, then apply it without asking again per edit.

Migration-specific checks:

- Keep the existing `libdef.any` relative path (normalize separators to `/`) and leave class-template includes
  before `Main`.
- Move existing parameter definitions into `Main.Parameters` without changing values. Preserve a folder declared
  inside `Parameters.any` when it owns the whole folder; use a wrapper in `Main` when grouping multiple includes.
  For models with no parameters, add an empty folder rather than moving unrelated values just to fill it.
- Move the existing `RunApplication` declaration or include to Operations, even when it uses a model-local sequence.
- Move the existing environment folder to `Main`. Keep its declaration in `Environment.any` when that file owns the
  whole folder; declare it in `Main` when grouping multiple files such as `Bike1.any` and `Bike2.any`. Do not
  introduce a nested folder. When renaming `EnvironmentModel` to `Environment`, update its references.
- Move existing connections into `Model.Connections` (formerly `ModelEnvironmentConnection` or similar); keep
  other references in `Model`, including `&DefaultMannequinDrivers` when used.
- Keep the study's contents unchanged and omit the Output section when no output objects exist.

## 3. Apply

- Move code; do not rewrite it. Keep file names and locations, and preserve the existing folder declaration when
  it already yields the intended path under `Main`.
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
