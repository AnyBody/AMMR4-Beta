---
description: General conventions for the AMMR Sphinx/MyST documentation sources under Docs/
applyTo: "Docs/**/*.md"
---

# Documentation

The documentation is built with Sphinx and MyST Markdown (`Docs/conf.py`). Application description pages under
`Docs/Applications/` have additional rules in
[docs-applications.instructions.md](../application/docs-applications.instructions.md).

## Conventions

- Write pages in MyST Markdown; use MyST directive syntax (```` ```{note} ````, `:::{admonition}`), not raw RST.
- Give each page one H1 heading and a label (`(my-label)=`) above headings that are referenced elsewhere.
- Link to other documentation pages with `{ref}` labels or `{doc}`; link to repository files with `{anylink-file}`.
- Format AnyScript code blocks with ```` ```{code-block} AnyScriptDoc ````.
- Reuse the existing image folders (e.g. `Docs/Applications/images/`) and use the `figure` directive with a caption.
- Use the established names of models, folders, and `BM_*` switches, in backticks.

## Generated content

Do not edit generated files by hand:

- Class-template reference pages (`Docs/tools/class-templates/`, `Docs/tools/*-toc.md`) are generated from the source
  comments by `Docs/tools/generate_class_template_docs.py` during the build. Fix the source comments instead.
- Body-model parameter tables come from `Body/AAUHuman/bm-parameters.toml` via `pixi run bmconfig`.
- `Docs/_build/` is build output.

## Verification

- Build with `pixi run -e docs docs` (warnings are errors) and fix all new warnings and broken links.
