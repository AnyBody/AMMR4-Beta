---
description: "Use when creating, editing, or reviewing AnyScript (.any) example and application models in the AMMR. Describes the standard main-file layout, the purpose of each section and top-level folder, and basic AnyScript conventions."
applyTo: "Application/**/*.any, Tools/Templates/**/*.any"
---

# Writing AMMR example models

These guidelines apply to AnyScript application/example models (typically under `Application/` and `Tools/Templates/`). The [application.template.any](../../skills/create-application-model/assets/application.template.any) file is the reference layout for new models. Do not restructure body model source code under `Body/` to follow this layout; it describes the models that *use* the body model.

- To create a new model, use the `create-application-model` skill.
- To convert a legacy model to this layout, use the `restructure-application-model` skill.

## Purpose of application models

Application models are the top-level models users load and run. They contain one or more operations that analyse a
specific task or scenario and are a starting point for users' own models. Each model should have a clear objective,
typically one of:

- **Data interfacing** – how to feed user data (motion capture, force plates, …) into the model.
- **Output analysis** – how to obtain and analyse relevant outputs; the focus is on the method, not specific results.
- **Implementation** – how to implement a method, e.g. environment modelling or human–environment connections.
- **Use case** – a complete scenario that shows how a user question can be addressed and the outcomes interpreted.

Design the model for readability by users: user-facing parts first, clear names, and documentation comments that
explain what to change and what to expect.

### Don'ts

- Do not use `AnyProject` and related classes in application models.
- Do not edit files under `Body/` to make an application work; use `BM_*` configuration and folder-reference overrides.
- Do not copy code from `Tools/` into the application; include the tool instead.

## Using the template

- [application.template.any](../../skills/create-application-model/assets/application.template.any) shows the section order, the top-level folders, and how each part is documented. Read it before creating or restructuring a model.
- Comments starting with `// Instructions:` in the template are guidance for the agent only. Follow them, but do not copy them into models.
- Copy the documentation (`///`, `///^`) and the section banners from the template, and adapt the text to the actual model.
- Many existing models predate the template. When editing them, keep their structure unless asked to restructure; the legacy variants are noted below.

## Model directory layout

A typical example model lives in its own folder:

```text
Application/Examples/<ModelName>/
├── <ModelName>.main.any        # Entry point (contains the Main folder)
├── libdef.any                  # Points to the AMMR (often just `#include "../libdef.any"`)
├── Input/Parameters.any        # Optional: user-modifiable parameters
└── Model/                      # Model parts split into included files
    ├── BodyModelConfiguration.any
    ├── Environment.any
    ├── JointsAndDrivers.any
    ├── Mannequin.any
    └── ...
```

- Name the entry point `<ModelName>.main.any` (or `.Main.any`). It is the file users load and the file tests include from `Tests/Applications/test_<ModelName>.any`.
- Keep the main file short and readable. Move larger blocks into files under `Model/` (or `Input/`) and `#include` them where they belong in the folder hierarchy.
- Use `/` as path separator in `#include` and `#path` statements for portability.

## Main file structure

Before `Main`, include the library definition: `#include "libdef.any"` (or `"../libdef.any"`) is the first statement. Through the root `libdef.any` (which includes `Body/AAUHuman/HumanModel.defs.any`) it defines the path variables (`<ANYBODY_PATH_AMMR>`, `<ANYBODY_PATH_BODY>`, `<ANYBODY_PATH_MODELUTILS>`, …) used by all later includes. Class templates from AMMR tools that must be defined outside `Main` are included right after it.

Inside `Main`, follow the section order of [application.template.any](../../skills/create-application-model/assets/application.template.any). The user-facing parts come first so users can adapt and run the model without reading the mechanics:

1. **Parameters** – user-modifiable inputs.
2. **Operations** – `RunApplication`, the operation the user runs.
3. **Output** – results and post-processing.
4. **Model**, split into subsections:
   1. **Body Model** – includes in this order: `Model/BodyModelConfiguration.any` (`BM_*` configuration), `Model/Mannequin.any` (if present), and `<ANYBODY_PATH_BODY>/HumanModel.any`.
   2. **Environment** – everything outside the human.
   3. **Model Assembly** – the `Model` folder that combines body model, environment, and their connections.
   4. **Study** – the `AnyBodyStudy` that analyses `Model`.

### Section banners

Separate the sections with comment banners and a `///^` Markdown heading, as in the template:

```anyscript
  // ******************************************************
  ///^ # Parameters Section
  // ******************************************************

  // --------------------------------
  ///^ ## Environment Section
  // --------------------------------
```

- Use `*` banners with a `#` heading for top-level sections and `-` banners with a `##` heading for subsections.
- The `///^` headings become part of the `Main` folder's documentation, so they form an outline of the model in the model tree.
- Add a short `///^` description of the model at the top of `Main`, and document each top-level folder with `///`
  immediately above its declaration. Use `//`, not `///`, before `#include` statements.

### Folder declarations and include files

Define each folder once, in whichever location makes the model easiest to read:

- When one file implements the whole folder, let that file declare it. For example, include
  `Model/Environment.any` directly in `Main` if it contains `AnyFolder Environment = { ... };`. Naming the file
  after the folder makes its purpose clear.
- When a folder groups several files or has setup that belongs in the main file, declare the folder in `Main`
  and include the files inside it. For example:

  ```anyscript
  AnyFolder Environment = {
    #include "Model/Bike1.any"
    #include "Model/Bike2.any"
  };
  ```

  In this case the included files define the contents, not a second `Environment` folder. This also applies
  to `Parameters` and `Output`: a single `Parameters.any` may declare `AnyFolder Parameters` itself, or
  `Main` can declare the folder and include one or more files inside it.

Both approaches must produce the intended `Main.Environment` (or `Main.Parameters`/`Main.Output`) path;
do not nest a folder inside another folder of the same name. Put the include in the appropriate section,
regardless of where the folder is declared.

### Purpose of each section and folder

| Section / folder | Why it exists |
| ---------------- | ------------- |
| `Parameters` | Collects every input the user is expected to change (posture, loads, applied forces, …) in one place at the top of the model, so users do not have to search the model to adapt it. Inputs may be split into several folders by category. Declare one `Main.Parameters`, either here or in an included file. Include `DrawSettings.any`, when present, in the Parameters section but outside the `Parameters` folder. Other folders should reference these values instead of hard-coding numbers. Older models may call the folder `Input`. |
| `RunApplication` | The single operation users run to execute the model in its intended sequence. Placed near the top so it is easy to find. Either reference an operation directly (e.g. `AnyOperation &RunApplication = Study.InverseDynamics;`) or include an operation-sequence file such as `<ANYBODY_PATH_MODELUTILS>/Operations/RunAppSequence.any` or a model-local `Model/RunAppSequence.any`. Older models include the run sequence at the end of `Main`. |
| `Output` | Collects result-related objects: derived output measures, file outputs, plots, and visualisations. Keeping them separate from the mechanics makes it clear what is computed for post-processing. It may be omitted or named differently in simple models. Older models often omit this folder entirely. |
| `HumanModel` | Created by `HumanModel.any` from the AMMR source. It holds the body model (`HumanModel.BodyModel`), anthropometrics/scaling, and default mannequin drivers. `BM_*` `#define` statements (usually in `Model/BodyModelConfiguration.any`) must come *before* `HumanModel.any` is included, since they control what the body model builds. Modify it from the application only through `BM_*` configuration and folder-reference overrides, never by editing files under `Body/`. |
| `Environment` | Holds everything outside the human: global reference frame, ground, seats, tools, machines, and other external segments. Declare it at `Main` level, either directly or in an included `Environment.any` file; use a wrapper in `Main` when composing several include files. It may be omitted if not needed, or replaced by a descriptively named folder (e.g. `Bike`). Older models place it inside `Model` or call it `EnvironmentModel`. |
| `Model` | Composes the mechanical system that is analysed. It references the body model (`AnyFolder &BodyModel = .HumanModel.BodyModel;`) and the environment (`AnyFolder &Environment = .Environment;`) when present. Reference the mannequin (`AnyFolder &Mannequin = .HumanModel.Mannequin;`) when needed, and retain other required references such as `&DefaultMannequinDrivers`. Joints, drivers, contacts, supports, and ground reaction force prediction connecting them go in the `Connections` subfolder. Older models use a `ModelEnvironmentConnection` subfolder for these connections. |
| `Study` | The `AnyBodyStudy` (or other `AnyStudy`-derived object) that runs the simulation on `Model`, with `AnyFolder &Model = .Model;`, `Gravity`, `tEnd`, and `nStep`. Simple models place a single study named `Study` directly in `Main`. Models with several studies may group them in a `Studies` folder. |

### Tests

Test files in `Tests/Applications/` rely on `Main.RunApplication` and on the study path (usually `Main.Study`). If you rename or move these objects, update the corresponding test file.

## AnyScript conventions

- Use descriptive CamelCase names for folders and objects.
- Reference existing objects with folder references (`AnyFolder &BodyModel = .HumanModel.BodyModel;`) instead of duplicating them.
- Use relative references (`.`, `..`) within a local structure and avoid absolute `Main.…` references whenever possible.
- Use the `BM_*` defines and the documented AMMR tools (`<ANYBODY_PATH_MODELUTILS>`, `<ANYBODY_PATH_AMMR>/Tools/…`) rather than copying their code into the application.
- Document objects with AnyScript doc comments so they appear in the model tree:
  - `///` documents the object that follows it. Place it on the line(s) above the object.
  - `///<` documents the preceding object. Place it after the object on the same line, or on the line immediately below it.
  - `///^` documents the enclosing (parent) scope. Typically used at the top of a folder to describe the folder itself.
- Use `//` for ordinary implementation comments. Comment *why* something is done, not what the code obviously does.

## Minimal skeleton

For a shorter starting point, use [application.minimal.template.any](../../skills/create-application-model/assets/application.minimal.template.any). Both templates can be loaded from their folder using its `libdef.any`, which points to the repository root, and are load-tested by `Tests/.github-instructions/`. They are structural examples; to run inverse dynamics, add the necessary joints and drivers to the model.
