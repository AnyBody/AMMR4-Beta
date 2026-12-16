---
name: update-ammr-model-documentation
description: "Update one or more AMMR model description pages under Docs/Applications using the repository documentation rules and verified model sources."
argument-hint: "Comma-separated model names, e.g. LegPressMachine, Squat"
disable-model-invocation: true
---

# Update AMMR model documentation

Update the model description pages for the models given as arguments (a comma-separated list of canonical
model/application names). If no models are given, ask for them. Treat each name as canonical; do not guess a
different spelling.

Read and follow [docs-applications.instructions.md](../../instructions/application/docs-applications.instructions.md) in full.

For each model, one at a time and in the order given:

1. Locate its page under `Docs/Applications/` and its model sources under `Application/` (main file and included files).
2. Make the smallest necessary documentation change that brings the page in line with the rules and the verified model sources.
3. Audit the **entire** page, not only the first problem found:
   - every link form (Markdown, HTML, DOI URLs, Sphinx references, `{anylink-file}`, links in admonitions, figures,
     footnotes, and code-adjacent prose) uses the required syntax and opens in a new tab where required;
   - every named person has an adjacent, working public profile link when one is available;
   - the page passes the "Before finishing" checklist of the rules.
4. Only then move on to the next model.

After all models are done, build the docs with `pixi run -e docs docs` when the environment is available and fix
warnings and broken links.
