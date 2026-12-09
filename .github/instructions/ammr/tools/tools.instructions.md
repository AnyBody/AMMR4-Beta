---
description: Instructions for making and maintainingAMMR tools
applyTo: "Tools/**"
---

# AMMR Tools Development Instructions


## Implementation Instructions

- Implement tools as modular scripts that can be easily reused and maintained, see the next sections for guidance on different types of modules.

Life-cycle / Maturity Levels considerations:
- **Stable**: A module is fully developed, tested, and considered reliable for general use.

- **Immature**: The module is in an incomplete stage of development. This can be 
  - `Alpha`, `Beta`, `Experimental`, `Prototype` stages of development. This can be allowed even in published repository, as long as it is clearly indicated that the module is immature.
  - Old or legacy modules that are no longer actively developed, typically coming from older versions of the project before these instructions were established. Hereunder also **Deprecated** modules retained only for backward compatibility and reference purposes.

<!-- 
TODO: Decide how versioning should be handled for different module maturity levels and to retain mature versions for backwards compatibility.
- Versioning: Modules should follow a clear versioning scheme to indicate their development stage and compatibility. This helps users understand the stability and maturity of the module and manage dependencies effectively. 
-->


## Libraries, Modules and Folder Structure

We shall call the building blocks of the AMMR tools for modules. A library module is a collection of related modules that provide functionality related to a shared concern or application area.

General guidelines when creating and maintaining modules:
- Name the module clearly to reflect its purpose.
- Keep the module focused on a single, well-defined, and cohesive responsibility.
- Document the module's public interface and usage examples.
- Write tests for the module to ensure its correctness.


### Library Modules

Library modules are collections of related modules that provide functionality related to a shared concern or application area. They are intended to be reusable across different parts of the project.

Guidelines for creating a new library module:
- Place the module in a dedicated folder under `Tools` named after the module.
- Include at least one `libdef.any` file that can be used to include the module. The file can be called `libdef.any` or `<module_name>.libdef.any`. Multiple files can be used in large libraries for convenient subselections, `<module_name>.<subsection>.libdef.any`.
- Tests are typically related to sub-modules.
- Large collections can be organized with subfolders that are essentially sub-library-modules. Sub-library-modules, must follow the same guidelines as for root-level library modules, ensuring clear organization and documentation.


### Include File Modules

This type of module is a single include file that contains reusable code or definitions that can be directly included in applications where needed.

- **Naming convention:** The filename is the module name with a `.any` extension.
- **Recommendation:** This type of module is not well-encapsulated and it is therefore less suitable for complex functionality or complex module interfaces, but rather for definition purposes.



### Class Template Modules

Class Template Modules are modules implemented as one or more class templates, allowing for flexible and reusable code with well-defined interfaces.

- When creating a new Class Template, follow these guidelines and the general guidelines for Class Templates in `.github\instructions\ammr\anyscript-coding\classtemplates.instructions.md`.
- Implement all necessary class templates in a single file. Keep assisting Class Templates in the same file as the main ones to maintain a clear interface and reduce fragmentation.
- **Naming convention:**
  - The filename is the module name with a `.any` extension and should reflect the main Class Template contained within the file. 
  - If multiple main Class Templates exist, choose a representative name for the file and for these key templates.


### Function Hook Modules

Function Hook Modules connect to functions in external executable code, typically Python scripts, but compiled C code can also be used.
The external executable code is connected with a function hook object, see the AnyScript class {ref}`AnyFunEx`.

- **Naming convention:** 
  - Similar to Class Template Modules regading the anyscript file naming and the function objects inside it.
  - Executable code should be called similarly by the module name or be placed in a folder named after the module.
  

<!-- 
### AnyBody Studio Extensions Modules
-->

## Documentation

Guidelines for documenting modules:
- Document the module script using code comments according to the instructions in `.github\instructions\ammr\anyscript-coding\comments.instructions.md`.

- Document the library modules' function with a `readme.md` file. It should contain
  - Introduction including its purpose and general usage
  - Overview of all key submodules including their specific purpose and usage. This should be aligned with the further details given in the script files.
  - The file should be formatted for inclusion in the repository's Sphinx document.


<!-- 
## Examples 
-->

## Testing

In principle, every key module should have corresponding tests to ensure their correctness and reliability. 

Types of tests:
- **Unit Tests**: Test individual modules (classes, functions, include files, if possible and meaningful) in isolation to ensure they work as expected.
- **Example/Demo Tests**: Test the modules in specific examples or scenarios. This type of test may not be part pf the regular unit tests, but rather part of application models (in `Application` folder) or specific testing in the `Tests` folder. These functions as *integration* and *regression* tests

Guidelines when writing tests:
- Write tests for all key sub-modules that are aimed at public use.
- Cover both typical and edge cases.
- Keep tests independent and isolated as `test_*.any` files placed alongside the modules or classes they are testing.
- Use descriptive names for test cases to clearly indicate their purpose, e.g. like `test_<moduleName>_<functionality>.any`, where `<moduleName>` can be `<fileName>_<className>` for Class Templates .


