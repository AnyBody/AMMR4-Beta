---
description: Conventions for writing and documenting AnyScript class templates (#class_template) in the AMMR, including the comment format read by the class-template documentation generator
applyTo: "Tools/**/*.any, Body/**/*.any"
---

# Class Templates

These rules apply to files that define `#class_template`; ignore them for other files. They complement
[comments.instructions.md](./comments.instructions.md) and the class-template module rules in
[tools.instructions.md](../tools/tools.instructions.md).

## Structure

- Guard files that define class templates against double inclusion:

  ```anyscript
  #ifndef _<LIBRARY>_<FILE_NAME>_ANY_
  #define _<LIBRARY>_<FILE_NAME>_ANY_
  // ... class templates ...
  #endif
  ```

- Keep a main class template and its helper templates in the same file.
- Name class templates in PascalCase after what they create (`CreateMarkerDriver`, `LinkDesignVars`).
- Name arguments in UPPER_CASE when they are substituted textually (folders, references, types), and give
  optional arguments a default value. Use `__CLASS__ = <AnyClass>` when the template derives from a class other than `AnyFolder`.
- Expose members the user is expected to set with `#var` (`#var AnyFloat Value;`, `#var AnyVar Weight = 1;`).
  Prefer `#var` members over arguments for numerical inputs.
- Do not reference `Main.…` inside a template unless it is passed as an argument with a sensible default
  (for example `PARAMETER_OPT_STUDY = Main.Studies.ParameterIdentification`).

## Documentation read by the docs build

`Docs/tools/generate_class_template_docs.py` builds the class-template reference pages from comments in the source.
The format is strict; follow it exactly:

1. **File header** – a `/* … */` block near the top with YAML front matter (`group`, `topic`, `descr`) followed by
   usage text, including the `#include` line. Files without valid front matter are skipped by the generator.
2. **Template description** – a block of `//` lines directly above `#class_template` (no empty line in between).
   MyST markup is allowed (`:::{rubric} Example:`, `` ```{code-block} AnyScriptDoc ``).
3. **Arguments** – inside the template, one block per argument:

   ```anyscript
   // <TemplateName>#<ARGUMENT>
   //   Description of the argument.
   ```

4. **Members** – a `/// <TemplateName>` line followed by `///` documentation lines directly above the `#var`
   declaration. These also become AnyScript documentation comments on the instantiated object.

Write all documentation from the perspective of the user of the instantiated object.

## Tests

- Add a `test_<FileName>_<TemplateName>.any` next to the file (or in the module's test folder) that instantiates the
  template with typical and edge-case arguments and loads without errors.
