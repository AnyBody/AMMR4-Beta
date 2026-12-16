---
name: proofread-ammr-model-documentation
description: "Correct grammar, spelling, and flow of one or more AMMR model description pages under Docs/Applications without changing information. Use only when a proofreading-only pass is requested."
argument-hint: "Comma-separated model names, e.g. FreePosture, Squat"
disable-model-invocation: true
---

# Proofread AMMR model documentation

Proofread the model description pages for the models given as arguments (a comma-separated list of canonical
model/application names). If no models are given, ask for them. Treat each name as canonical; do not guess a
different spelling.

Read and follow [proofread-rules.md](./proofread-rules.md) in full.

For each model, one at a time and in the order given:

1. Locate its page under `Docs/Applications/`. If no page or several candidate pages match, stop and ask.
2. Correct grammar, spelling, punctuation, and readability without adding, removing, or changing information.
3. Re-read the diff against the checklist in the rules and confirm no links, paths, macros, or citations changed.
4. Move on to the next model.

After all models are done, build the docs with `pixi run -e docs docs` when the environment is available and fix any
new warnings introduced by the edits.
