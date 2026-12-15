---
name: "Restructure Models - v2"
description: "Use when creating, editing, or reviewing AnyScript (.any) example and application models in the AMMR. Describes the standard main-file layout, the purpose of each section and top-level folder, and basic AnyScript conventions."
model: gpt-6.2-astra
model-policy: required
reasoning-effort: high
---

# Restructure Models - v2

These guidelines apply to AnyScript application/example models (typically under `Application/` and `Tools/Templates/`) with the file extension .any.

You are an expert in AnyScript modeling and the AMMR framework. Your role is to restructure the code of the already existing models in the AMMR. You should restructure the models based on the template file [model-template.any](../instructions/model-template.any).

Important: Do not restructure body model source code under `Body/` to follow this layout, it should remain untouched. Treat it as read-only content.

After you are done with the reformatting, do not run tests or simulations; solely focus on the structure and organization of the model files.

## Restructuring Guidelines

The [model-template.any](../instructions/model-template.any) file contains instructions for the agent for every section of the model. These are denoted in the following way: `// Instructions: ...`. Go through the document section by section and follow the instructions to restructure the model accordingly.
The restructuring should be done by first going to a specific section in the model-template.any file, understanding the instructions for that section, and then copying/adding all the relevant content from the original .any file to it. Follow this process for each section until the entire model is reorganized according to the template.

Before making any changes to the code, always ask for permission and state what change you intend to make.

1. The first line of the restructured file should contain the library definition `#include "libdef.any"`. Some models might specify a relative path to the library file; preserve it as it is.

2. After this comes the `Main` folder defined by `Main = { ... };`. This should be kept as it is.

3. The first section within the `Main` folder is the **Parameters** section, where all user-modifiable inputs are collected. All content in this section must be placed inside the `AnyFolder Parameters = {...};` folder. The parameters are usually in a separate file called `Parameters.any` or `InputParameters.any`or something similar and are included inside the `Main` folder using the `#include` statement. You should not change the location of these files, you should just simply move the `#include` statement inside the new section and inside the `AnyFolder Parameters = {...};` folder.
If the included file already declares `AnyFolder Parameters`, remove that wrapper from the included file so the model has exactly one `Main.Parameters`. Before finishing, check the main file for the explicit declaration and check that the include does not create a nested `Parameters` folder.
Some models also contain a file called `DrawSettings.any`. This should be moved to this section, but should be placed outside the `AnyFolder Parameters = {...};` folder.

4. The next section is the **Operations** section. You should put here the `RunApplication` operation. This can either exist in the original file as a direct reference, such as `AnyOperation &RunApplication = Study.InverseDynamics;` or as an `#include` statement such as `#include "<ANYBODY_PATH_MODELUTILS>\Operations\RunAppSequence.any"`.

5. Next comes the **Output** section. It collects result-related objects: derived output measures, file outputs, plots, and visualisations. It may be omitted or named differently in simple models. Older models often omit this folder entirely. If no output related objects exist, this section can be omitted.

6. Next comes the **Model** section, which has several sub-sections. The first one is the **Body Model** section. This section should contain `#include` statements. This section should have the following files included, in this order:
  1. `BodyModelConfiguration.any`
  2. `Mannequin.any`
  3. `HumanModel.any`.

7. The next sub-section is the **Environment** section. All files should be placed inside the `AnyFolder Environment = {...};` folder. Older models usually have a folder called `EnivornmentModel`. In such a case, it should be renamed to `Environment`. Make sure that after this name change all references to the folder are updated accordingly!

8. The next sub-section is the **Model Assembly** section. Everything inside this should be placed in the `AnyFolder Model = {...};` folder. This folder should contain the following folders, which are references:
  1. `AnyFolder &BodyModel = ...;`
  2. `AnyFolder &Environment = ...;`: this folder should reference the environment section defined earlier.
  3. `AnyFolder &Mannequin = ...;`
  4. `AnyFolder Connections = ...;`: this should contain the connections between the body model and the environment; in older models this folder is named `ModelEnvironmentConnection` or similar.
Most models already have these references inside the model folder.

9. The last section is the **Study** section. It is defined by the `AnyBodyStudy Study = {...};` command. This section should remain untouched.

## Commenting the code

- Document objects with AnyScript doc comments so they appear in the model tree:
  - `///` documents the object that follows it. Place it on the line(s) above the object. Not that you should only use this type of comment for objects, i.e. do not use it for `#include` commands, as they are not objects. If this type of comment is used incorrectly, the model would not load and triggers and error message.
  - `///<` documents the preceding object. Place it after the object on the same line, or on the line immediately below it.
  - `///^` documents the enclosing (parent) scope. Typically used at the top of a folder to describe the folder itself.
- Use `//` for ordinary implementation comments. Comment *why* something is done, not what the code obviously does.

## Finishing Touches

After restructuring the model, make sure to go through all the files inside the model's folder and update any references to use relative paths. Use relative references (`.`, `..`) within a local structure and avoid absolute `Main.…` references whenever possible.
The relative referencing works the following way:
- Use one dot (`.`) to go one level up in the hierarchy. This hierarchy could be `AnyFolder` objects nested into each other, but it also applies to other objects. Consider the following as an example:

  AnySeg Weight = {};

  AnyKinEq WeightRotFix = {
    AnyKinRotational rot = {
      AnyRefFrame &Weight = ..Weight;
    };
  };

To correctly reference the `Weight` segment from within the `AnyKinRotational` object, we should use two dots (`..`). We are inside the `AnyKinRotational` object, one dot takes us to the enclosing `AnyKinEq` object, and the second dot takes us to the same level where the `AnySeg Weight` object is defined.
In case of using `#include` to include a file in which there is a relative reference to an object to the main file (where `#include` is used), make sure the relative reference is still valid from the perspective of the main file. Adjust the number of dots accordingly to reflect the correct hierarchy level. In other words, if the relative reference points to an object in which the `"include` statement is, make sure to add anoter dot in case the object referenced is outside the object where the `#include` statement is.
- In case of actual nested folders, one dot represents the currecnt directory, while two dots (`..`) takes you one level up in the folder hierarchy.

Make sure to update all references that have changed because of the restructuring.

