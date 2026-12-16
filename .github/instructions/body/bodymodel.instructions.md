---
description: Instructions for developing the AMMR body models under Body/ (AAUHuman HumanModel, BM_* configuration, generated files)
applyTo: "Body/**"
---

# Body Model Development

The body model (`Body/AAUHuman/HumanModel.any`) is included by every application. Changes here affect all models
and tests, so keep them focused and backwards compatible.

## Rules

- Applications must never require edits under `Body/`. They configure the body model only through `BM_*` defines
  and folder-reference overrides. When a change is needed for an application, add a `BM_*` option or a hook instead.
- Keep backwards compatibility. When renaming or moving objects, provide a compatibility switch or reference and
  record the change in `CHANGELOG.md` and the relevant migration guide (`Docs/migration*.md`).
- Body parts are organised by region (`Arm`, `Leg`, `LegTLEM`, `FootGM`, `Hand`, `Trunk`, `Scaling`, `DrawSettings`, …).
  Put new content in the matching folder and follow the structure of its sibling body parts (left/right symmetry,
  segment, joint, muscle, and scaling files).

## BM configuration parameters

- `BM_*` parameters and constants are defined once in `Body/AAUHuman/bm-parameters.toml`.
- Several files are **generated** from that file by `pixi run bmconfig` (templates in `Body/AAUHuman/BuildTools/`),
  for example `BodyModels/GenericBodyModel/Ifdef_BM_param.any`, `BodyModel.constants.any`, `BodyModel.defaults.any`,
  `BodyModel.config_info.any`, `undef_BM_params.any`, and `Documentation/BodyModel.parameters.any`.
  Do not edit generated files by hand; edit the TOML file or template and rerun the task.

## Modelling objects

For segments, reference frames, joints, muscles, ligaments, and scaling:

- Use names that state anatomy and role, and keep naming consistent across the left and right sides.
- Document user-relevant objects with documentation comments (see the comments instructions); explain the
  anatomical meaning, data source, and units.
- Cite the data source (publication or dataset) for anatomical and muscle parameters in comments or docs.

## Verification

- Run the affected body tests (`Tests/Body/`, `Tests/Symmetry/`, `Tests/BM combinations/`) and at least one
  application that uses the changed body part.
- Check left/right symmetry tests when changing bilateral body parts.
