---
description: Coding style conventions for AnyScript code in the AnyBody Managed Model Repository (AMMR)
# applyTo: "**/*.any"
---

# AnyScript Syntax and Coding Style Instructions
Use these rules when creating or modifying AnyScript files in this repository.


## Scope
- Applies to all files matched by the frontmatter applyTo pattern.
- If a local folder has stricter conventions, follow the local convention.
- For new files and major refactoring of existing files, follow these conventions unless there is a compelling reason to deviate.
- For minor edits to existing files, follow the existing style of the file unless there is a compelling reason to change it.


<!-- 
## Introduction to AnyScript
- Resources: Reference Manual with examples
- Comparison to C++, Python and Matlab
 -->

## Formatting

<!-- TODO: Consider to make a loadable template with examples of good coding practices and style conventions. -->

- Use consistent indentation within each file, by default two spaces. Prefer existing file style when editing.
- Use consistent spacing around operators and after commas, by default one space. 


### Variables and expressions
- Keep one statement per line unless a short declaration is clearly more readable on one line.

```anyscript
AnyVar a = 1; // Good

AnyVar b = 2; AnyVar c = 3; // Generally bad, two statements in one line is less readable, but acceptable for short declarations of less important variables.

AnyVar d = (a + b) * c; // Good, keep expressions on one line if they are short and readable.
AnyVar d = (a+b)*c; // ok. Operator spacing can be omitted to save space in long expressions and support readability for blocks of the expessions.
AnyVar d = (Main.a + Main.b) * (Main.b + Main.c);

AnyVector v = {1, 2; 3, 4}; // Good, keep short vector and matrix definitions on one line.

// ok, but to consider splitting longer expressions and matrices into multiple lines for readability.
AnyMatrix A = {
  {1, 2; 3, 4},
  {5, 6; 7, 8},
  v  
}; 
AnyVar d = 
  (Main.a + Main.b) 
  * (Main.b + Main.c)
  * (Main.a + Main.c)
  ;

```


### Folders and blocks
- Keep block braces visually consistent with surrounding code.

```anyscript
AnyFolder FolderObjects = {
  AnyFolder SubFolder1 = {
    AnyFolder SubSubFolder1 = {};
  };
  AnyFolder SubFolder2 = {}; // Empty folder. Keep closing brace aligned with opening brace of the block
};
```



## Naming
- Use descriptive names for objects, folders, and variables.
- Avoid repetitions in complete names (for example, avoid "DriverDriver" or "StudyStudy"). ????????

<!-- - Prefer consistent PascalCase naming for major AnyScript object names when existing files use PascalCase.
- Keep abbreviations consistent with nearby files and established domain terms.
- Do not rename public or widely referenced symbols unless required by the task. -->

## Include Conventions
<!-- 
- Place include directives in a stable, readable order.
- Prefer repository-consistent include path style for the current folder.
- Keep root configuration includes near the top of entry files.
- Avoid introducing duplicate includes. 
-->



<!-- 
SOME STUFF ADDED BY COPILOT BUT NOT YET REVIEWED, I THINK
KEPT TO INSPIRE.

## Structure Patterns
- Keep Main model entry structure aligned with existing application patterns.
- Group related declarations into folders or sections for readability.
- Keep references and aliases close to the objects they configure.

## Safety and Compatibility
- Preserve existing behavior unless the task explicitly asks for a functional change.
- Avoid broad refactors that mix style-only edits with behavior changes.
- Minimize changes in shared definitions to reduce downstream breakage risk.

## Verification Checklist
- File parses without syntax errors in AnyBody.
- Include paths resolve correctly from the edited file.
- Naming and layout match neighboring files in the same subsystem.
- No unintended behavior changes were introduced.

## Project-Specific Decisions To Fill In
- Canonical indentation policy (tabs or spaces, and width).
- Preferred include ordering strategy.
- Explicit naming rules by object type (for example folders, drivers, studies).
- Any forbidden patterns specific to this repository.

## Notes
- This file is intentionally detailed but conservative.
- Add concrete examples later from representative files in Application, Body, and Tools. 

-->
