# AMMR AI Tooling

Maintainer notes on the AI tooling in `.github/`: how it is organised, what each file is for, and its status.

## Layers

| Layer | Location | Loaded | Use for |
| --- | --- | --- | --- |
| Repo overview | `copilot-instructions.md` | Every request | Short facts every task needs: layout, file types, commands, index. Keep it short. |
| Conventions | `instructions/**/*.instructions.md` with `applyTo` | When files matching `applyTo` are in context | How code and docs must look. Declarative, short. |
| Workflows | `skills/<name>/SKILL.md` (+ assets/scripts) | On demand (by description match or `/name`) | Step-by-step tasks with verification. Bundle templates/scripts in the skill folder. |
| Personas | `agents/*.agent.md` | When the user selects the agent | Only when a pinned model, tool restrictions, or a dedicated role is needed. |

Rules:

- Do not duplicate content across layers; link instead.
- Every `*.instructions.md` must have an `applyTo`. A file without one may be loaded into *every* request by some
  clients – commenting out `applyTo` does not disable a file.
- Unfinished instructions are named `*.instructions.draft.md` so they are not loaded.
- Task-specific rules (e.g. proofreading) live in the skill folder, not in `instructions/`.
- Skills stay self-contained (assets inside the skill folder) so they can be published later.

## Inventory

Audience: **U** = useful for AMMR users (publishable), **M** = AMMR maintainers only.

### Instructions

| File | applyTo | Audience | Status |
| --- | --- | --- | --- |
| `anyscript/comments.instructions.md` | `**/*.any` | U | Ready |
| `anyscript/style.instructions.md` | `**/*.any` | U | First version – review |
| `anyscript/classtemplates.instructions.md` | `Tools/**/*.any, Body/**/*.any` | U | First version – review |
| `application/application.instructions.md` | `Application/**/*.any, Tools/Templates/**/*.any` | U | Ready |
| `application/docs-applications.instructions.md` | `Docs/Applications/**/*.md` | M | Ready |
| `body/bodymodel.instructions.md` | `Body/**` | M | First version – modelling focus areas (segments, joints, muscles, scaling) to be extended |
| `tools/tools.instructions.md` | `Tools/**` | U/M | Ready |
| `tests/tests.instructions.md` | `Tests/**, **/test_*.any` | M | First version – review |
| `docs/docs.instructions.md` | `Docs/**/*.md` | M | First version – review |
| `validation/` | – | M | Placeholder for validation-model instructions |

### Skills

| Skill | Audience | Status |
| --- | --- | --- |
| `create-application-model` | U | First version (assets: application templates, load-tested by `Tests/.github-instructions/`) |
| `load-and-test-model` | U/M | Ready (`scripts/load_model.py`) |
| `restructure-application-model` | M | Temporary – one-time migration; progress in `progress.md` |
| `update-ammr-model-documentation` | M | Ready |
| `proofread-ammr-model-documentation` | M | Ready |
| `prepare-release` | M | Ready (manual only) |

### Agents

| Agent | Audience | Status |
| --- | --- | --- |
| `restructure-model.agent.md` | M | Temporary – delete together with the restructure skill when the migration is complete |

## Publishing (not decided yet)

Candidate channels: an AnyBody VS Code extension that contributes skills/instructions, or a plugin/skills
repository. Before publishing a **U** item, make sure it does not depend on files that only exist in the Git
version of the AMMR (e.g. `Tests/`, `Docs/`, pixi), or make that dependency optional.

## Ideas / backlog

- Skill to create a class-template module with test and docs header (`Tools/`).
- Review agent for AnyScript changes (conventions + load test).
