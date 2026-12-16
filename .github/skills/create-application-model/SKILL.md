---
name: create-application-model
description: "Create a new AMMR application/example model (.main.any with Parameters, Operations, Output, Body Model, Environment, Model Assembly and Study sections) from the standard template, including its test file and optional documentation page. Use when asked to create, scaffold, or start a new application, example, or demo model."
argument-hint: "Model name and a short description of what it should demonstrate"
---

# Create an AMMR application model

Creates a new application model that follows the standard layout described in
[application.instructions.md](../../instructions/application/application.instructions.md), using the bundled templates:

- [assets/application.template.any](./assets/application.template.any) – annotated reference layout
  (`// Instructions:` comments are guidance for you; never copy them into the model).
- [assets/application.minimal.template.any](./assets/application.minimal.template.any) – compact starting point.

Also follow the AnyScript [style](../../instructions/anyscript/style.instructions.md) and
[comments](../../instructions/anyscript/comments.instructions.md) instructions.

## 1. Gather requirements

Ask for anything not given (use a single structured question form when available):

| Input | Notes / default |
| --- | --- |
| Model name | PascalCase, used for folder and `<ModelName>.main.any`. Must not exist yet under `Application/`. |
| Category folder | `Application/Examples/` (default), `Application/Validation/`, `Application/MocapExamples/`, `Application/Beta/`. |
| Objective | Data interfacing, output analysis, implementation, or use case (see the application instructions). One sentence on what the model demonstrates. |
| Body model | Which body parts/muscles (`BM_*` switches), leg model, e.g. full body with TLEM legs. |
| Motion | Static posture or movement; how it is driven (mannequin joint angles, drivers, motion data). |
| Environment | Ground, seat, tool, machine, … and how the human connects to it (joints, contacts, GRF prediction). |
| User parameters | Inputs that belong in `Parameters` (loads, postures, durations, …). |
| Outputs | Measures, plots, or files the user should look at. |
| Documentation | Whether to add a page under `Docs/Applications/` now. |

Then show the planned file layout and the content of each section in a short summary and get one confirmation
before writing files.

## 2. Scaffold the files

```text
Application/<Category>/<ModelName>/
├── <ModelName>.main.any            # Entry point, sections as in the template
├── Input/Parameters.any            # Defines Main.Parameters, or its contents if wrapped in Main
└── Model/
    ├── BodyModelConfiguration.any  # BM_* defines
    ├── Mannequin.any               # Posture/initial guess (if needed)
    ├── Environment.any             # Defines Main.Environment, or its contents if wrapped in Main
    ├── JointsAndDrivers.any        # Included in Model.Connections
    └── ...                         # Further connection files (Supports.any, GRFPrediction.any, ...)
```

- First line of the main file: `#include "../libdef.any"` (the category folder's `libdef.any` points to the AMMR root;
  do not add a local `libdef.any`). Class-template includes from `Tools/` follow directly after it, before `Main`.
- Section order inside `Main`: Parameters → Operations → Output → Body Model → Environment → Model Assembly → Study,
  each with the `*`/`-` banner and `///^` heading from the template.
- `Parameters`: include `Input/Parameters.any` in this section. Declare `AnyFolder Parameters` in that file if it
  implements the whole folder, or wrap the include in `Main` if composing multiple input files. Every value a user
  is expected to change lives here and is referenced from the rest of the model.
- Operations: `AnyOperation &RunApplication = Study.InverseDynamics;` for simple models, or
  `#include "<ANYBODY_PATH_MODELUTILS>/Operations/RunAppSequence.any"` when muscle calibration is needed.
- Omit `Output` only if the model has no output objects.
- `Environment`: include `Model/Environment.any` directly in `Main` when that file declares and implements the
  folder. Otherwise declare `AnyFolder Environment` in `Main` and include the environment components inside it.
- Body Model: `Model/BodyModelConfiguration.any`, `Model/Mannequin.any` (if used), then
  `#include "<ANYBODY_PATH_BODY>/HumanModel.any"`. Start `BodyModelConfiguration.any` like existing examples
  (e.g. `Application/Examples/Squat/Model/BodyModelConfiguration.any`), including the `BM_CONFIG_PLUGIN` lines.
- `Model` folder: `&BodyModel`, `&Environment`, `&Mannequin` (if used) references and a `Connections` folder with
  the connection includes.
- `Study`: `AnyBodyStudy Study = { AnyFolder &Model = .Model; Gravity = {0.0, -9.81, 0.0}; … };` with `tEnd`/`nStep`
  taken from `Parameters`.
- Reuse AMMR tools (`<ANYBODY_PATH_MODELUTILS>/…`, `<ANYBODY_PATH_AMMR>/Tools/…`) instead of writing equivalent code.
  Look at a similar existing example (e.g. `Application/Examples/Squat/`) for connection and driver patterns.
- Document every user-facing object with `///` / `///<` / `///^`, written for the model user.

## 3. Add the test

Create `Tests/Applications/test_<ModelName>.any` using the standard template from
`Tests/Applications/create_test_files.xsh`:

```anyscript
#include "../libdef.any"

#include "../../Application/<Category>/<ModelName>/<ModelName>.main.any"

Main =
{
  AnyOperation& RunTest = Main.RunApplication;
};
```

## 4. Verify

Use the `load-and-test-model` skill:

1. Load the main file. Fix all errors.
2. Run `Main.RunApplication` (or the test file). If kinematics fail, fix joints/drivers before finishing; do not leave
   a model that cannot run unless the user agrees.

## 5. Documentation (optional)

If requested, create the page under `Docs/Applications/<category>/` and its `gallery.txt` entry following
[docs-applications.instructions.md](../../instructions/application/docs-applications.instructions.md).
Build with `pixi run -e docs docs`.

## 6. Report

List the created files, the verification commands and results, and any open points (for example parameters with
placeholder values, missing images for the docs page).
