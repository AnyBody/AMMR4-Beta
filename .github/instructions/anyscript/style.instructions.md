---
description: Coding style conventions (formatting, naming, includes, references) for AnyScript code in the AMMR
applyTo: "**/*.any"
---

# AnyScript Style

## Scope

- New files and major refactors follow these conventions.
- Minor edits follow the existing style of the file; do not mix style-only changes with functional changes.
- A stricter local convention in a folder takes precedence.
- Comment conventions are in [comments.instructions.md](./comments.instructions.md).

## Formatting

- Indent with two spaces. Keep the existing indentation when editing a file.
- Put one space around binary operators and after commas. Spacing may be dropped inside long expressions where it improves readability of a block.
- One statement per line. Several short, closely related declarations may share a line.
- Keep short vectors and matrices on one line; split long expressions and matrices over several lines with one row or term per line.
- Align the closing brace of a block with the line that opened it; empty folders may be written `= {};`.

```anyscript
AnyVar a = 1;
AnyVar d = (a + b) * c;
AnyMat22 A = {{1, 2}, {3, 4}};

AnyFolder Outer = {
  AnyFolder Inner = {};
};

AnyVar e =
  (Main.a + Main.b)
  * (Main.b + Main.c)
  ;
```

## Naming

- Use descriptive PascalCase names for folders, objects, and variables (`Environment`, `GlobalRef`, `HeelPosition`).
- Do not repeat the parent name in a child name (avoid `Study.StudyNSteps`, `Drivers.HipDriverDriver`).
- Preprocessor macros, `BM_*` switches, and class template arguments are UPPER_CASE (`BM_LEG_LEFT`, `PELVIS_FRAME`).
- Keep established domain abbreviations consistent with nearby files (`GRF`, `COM`, `TLEM`, `GM`).
- Do not rename public or widely referenced objects unless the task requires it; update all references and tests when you do.

## Includes and paths

- The first statement of a main file is `#include "libdef.any"` (or a relative variant). Class templates that must be
  defined outside `Main` are included right after it.
- Use `/` as path separator in `#include` and `#path`.
- Refer to repository content through path variables (`<ANYBODY_PATH_BODY>`, `<ANYBODY_PATH_MODELUTILS>`,
  `<ANYBODY_PATH_AMMR>/Tools/…`) instead of long relative paths.
- `BM_*` defines must be set before `<ANYBODY_PATH_BODY>/HumanModel.any` is included.
- Do not include the same file twice in the same scope.

## References

- Reuse objects through references (`AnyFolder &BodyModel = .HumanModel.BodyModel;`) instead of copying them.
- Prefer relative references (`.`, `..`) within a local structure; use absolute `Main.…` references only when the
  relative path would be fragile or unreadable.
- Do not hard-code values that belong in a user-facing `Parameters` folder; reference the parameter instead.
