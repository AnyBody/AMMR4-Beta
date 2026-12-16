---
name: load-and-test-model
description: "Load an AnyScript model or run its operations/tests with AnyBodyCon to verify that AMMR .any changes work. Use after creating, restructuring, or editing an application, tool, or body-model file, or when asked to load-test or run-test a model."
argument-hint: "Path to a .main.any or test_*.any file"
---

# Load and test an AnyBody model

Use this skill to verify AnyScript changes. Never claim a model works without loading it.

## Prerequisites

- Commands run from the repository root through pixi. The `test` environment provides AnyBodyCon
  (conda package `anybodycon`), AnyPyTools, and pytest. The first run may take time to install the environment.
- AnyBodyCon needs a valid AnyBody license on the machine.

## 1. Load a model (fast structural check)

```powershell
pixi run -e test python .github/skills/load-and-test-model/scripts/load_model.py <path/to/Model.main.any>
```

Prints `OK` or the AnyBody errors (with file and line) and exits non-zero on failure. On failure it also prints the
temporary folder with the full AnyBody log.

## 2. Run operations

Append operations to run after loading, for example the model's main operation:

```powershell
pixi run -e test python .github/skills/load-and-test-model/scripts/load_model.py <path/to/Model.main.any> Main.RunApplication
```

Inverse dynamics on a full-body model can take minutes; run it in the background and wait for completion.

## 3. Run the test file

Application models have a test in `Tests/Applications/test_<ModelName>.any` (unit tests live next to tools):

```powershell
pixi run -e test pytest Tests/Applications/test_<ModelName>.any
```

Add `--runslow` for tests marked `//pytest_markers=["slow"]`. Run the whole suite with `pixi run -e test testall`
only when asked; it is slow.

## Interpreting errors

Verified examples (AnyBody 8.2):

| Error | Meaning / typical fix |
| --- | --- |
| `ERROR(SCR.PRS11) … 'AnyVar' unexpected` | Syntax error, usually a missing `;` on the line before or unbalanced braces. |
| `ERROR(SCR.PRS9) … Unresolved object` | A reference points to a moved or renamed object. Search for the old name and fix the (relative) reference. |
| `ERROR(SCR.SCN1) … Cannot open file` | Wrong `#include` path. Paths are relative to the including file; check path variables from `libdef.any`. |
| `ERROR(SCR.SCN6) … '#include' … Unexpected character(s)` | A `///` documentation comment placed directly above an `#include`. Use `//` there. |
| `ERROR(SCR.SCN5) … Documentation Comment error` | A `///` comment separated from its object by an empty line (or not followed by an object). |
| `ERROR(OBJ.MCH.KIN1/KIN3)` | Kinematics failed (indeterminate or position constraints not solved). The model loads, but joints/drivers do not define the motion. For a restructure, compare with the behaviour before the change. |

Report the exact command, the result, and, on failure, the first error with file and line.
When a model fails both before and after your change, say so; do not hide pre-existing failures.
