---
description: Repository structure of the AnyBody Managed Model Repository (AMMR), its key file types, folders and sources
# applyTo: "**/*"
---

# Repository Content and Structure

## Sources
The repository can comes from different sources, including:
- **Git versions** comprising the full source code for models, examples, tests, and documentation.
- **Installed versions** comprising distributed files also models and examples, but not the full source code for tests and documentation. Instead, it contains a build version of the documentation.

## Folders
- AMMR folders
  - `Body` folder: Contains the main body models of the repository.
  - `Tools` folder: Contains utility scripts and tools for working with the repository.
  - `Docs` and `Documentation` folders: Docs contains the source files for the documentation, while Documentation contains the built version of the documentation.
  - `Application` folder: Contains application-specific models and scripts.
- `Tests` folder: Contains test scripts and models for validating the repository.
- `repo` folder: Contains repository-specific configuration and metadata.
- `.github` folder: Contains GitHub-specific configuration files, such as workflows and issue templates.


## Key Files
- `*.main.any`: Main AnyScript files which are the primary loadable model files.

- `*.libdef.any`: Library definition files for the repository. They are placed in folders containing multiple files that define a library or module that can be included and reused in other parts of the repository.

- `test_*.any`: Test files that are picked up by the testing framework for execution.

- `README.md`: Contains the main documentation for the key repository folder.

- `*.template.any`: Template files used for generating other files in the repository and to support instructions for repository structure and coding practices.


