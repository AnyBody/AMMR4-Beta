---
description: Conventions for making comments in AnyScript code in the AnyBody Managed Model Repository (AMMR)
applyTo: "**/*.any"
---

# Comment Instructions

## Introduction
Ordinary code comments and Documentation Comments should be used appropriately to explain the purpose and functionality of the code.

Two types of comments are commonly used in AnyScript code: 
- Ordinary code comments
- Documentation Comments (used for generating structured documentation in AnyBody's GUI).

Note that ordinary code comments are typically used for brief explanations within the code related to the implementation details, while Documentation Comments are read by AnyScript processor and attached to the loaded model's objects, providing structured information for documentation purposes in AnyBody's graphical user interface.

Therefore, Documentation Comments should be used as much as possible to assist the user of the model in understanding its structure and functionality.

## Ordinary Code Comments

- Ordinary code comments should be concise and focus on explaining the implementation details of the code.
- Use ordinary code comments to clarify complex logic or important decisions within the code.
- Place ordinary code comments above the code they refer to, rather than at the end of the line, for better readability.
- Avoid redundant comments; ensure that each comment adds value and clarity to the code.
- Keep comments up-to-date with code changes to prevent misleading or outdated information.


## Documentation Comments

- Documentation Comments should provide structured information about the model's objects, their purpose, and how they interact within the model.

- Use Documentation Comments for all significant objects, classes, and functions to ensure that the generated documentation in AnyBody's GUI is comprehensive and helpful.

- The language should target the user of the model, providing clear and understandable explanations for the model's structure and functionality.

- Consider that different levels of the model's structure/hierarchy may target different audiences. High level are for Model Users, while lower levels may be for Model Developers.

- Avoid redundant comments; ensure that each comment adds value and clarity to the code or documentation.

- Consider comments in relation to the model's hierarchy and objects' naming so the comments are meaningful and contextually appropriate, and add additional context where necessary to aid understanding. Clear objects' names are preferred and comments is an often needed addition to complement them.

### Types of Documentation Comments

Note the three types of Documentation Comments related to whether they are pre-fixed, post-fixed, or scope-specific with respect to their code placement with respect to the object declaration or initialization they document:
- **Pre-fixed** are placed before the object without any empty lines in between, using a `///` pre-fix for each line of the comment block.
- **Post-fixed** are placed after the object using a `///<` pre-fix for each line of the comment block. They can start on the same line as the object declaration or initialization ends, or the line after.
- **Scope-specific** are placed within the scope of an object using a `///^` prefix for each line of the comment block. Scope-specific comments can be placed anywhere inside the scope of an object. They are particularly useful for explaining the internal workings, organization, and logic within the scope of a complex folder-object.

Note that: 
- The pre- and post-fixed comment blocks must be placed immediately above or below the code of the object it refers to. Empty lines between a Documentation Comment and the object it documents will cause an parsing error.

- The code location of the comment is stored with the comment and displayed to the user in AnyBody's GUI, so it can be used to navigate to the relevant part of the code.

- The same object can be documented several times
  - By using both pre-fixed, post-fixed and scope-specific comments for the same object.
  - By documenting both declaration and initialization. Folder can even be initialized multiple times.
  - By documentation coming from Class Template instantiations.

#### Multi-line Documentation Comments

Documentation Comment syntax also supports multi-line explanations with just block-start and block-end markers.
- Pre-fixed: `/** ... */`
- Post-fixed: `/**< ... */`
- Scope-specific: `/**^ ... */`

In AMMR, we prefer that even multi-line explanations use the single-line style with `///` for pre-fixed, `///<` for post-fixed, and `///^` for scope-specific comments, rather than the block-style markers.

<!-- TODO: Consider a template file with Documentation Comment examples. -->


### Variables

Variables have different levels of importance and complexity, which determines the type of Documentation Comment they require. Here are some typical use cases.

A Documentation Comment for a variable requiring a detailed explanation should be placed above the variable declaration:
```{code-block} AnyScriptDoc
/// A Documentation Comment for an important variable requiring a detailed multi-line explanation.
/// This variable defines the maximum force. It is used to set the upper limit for the force that can be applied by the model.
AnyVar MaxForce = 100;
```

A Documentation Comment for a variable requiring only a brief, one-line explanation should be placed after the variable declaration using the post-fixed style.
```{code-block} AnyScriptDoc
AnyVar CurrentForce = 100; ///< An ordinary comment for a variable needing just a brief explanation.
```

### Folders

Folders are more complex structures that can contain many code lines.
In the examples below, we will use ordinary code comment to indicate omitted implementation details.

A Documentation Comment for a folder requiring an explanation is typically placed above the folder declaration:
```{code-block} AnyScriptDoc
/// A Documentation Comment for a folder requiring a single- or multi-line explanation.
AnyFolder FolderName = {
//... folder implementation goes here
};
```
Post-fixed Documentation Comments for folders are less common for lack of readability as folders often contain multiple lines of code and complex structures, but could be used for empty folder declarations.

A Documentation Comment for a folder can also be set at each initialization of the folder object:
```{code-block} AnyScriptDoc
/// A Documentation Comment for a folder at initialization.
FolderName = {
//... extended folder implementation goes here
};

/// A Documentation Comment for an important folder at another initialization.
FolderName = {
//... extended folder implementation goes here
};
```

Finally, a scope-fixed Documentation Comment can be used to describe the folder within its implementation code.
```{code-block} AnyScriptDoc
FolderName = {

//... some folder implementation goes here

///^ A scope-fixed Documentation Comment for the folder within its implementation indicating that here starts a specific section or block..

//... some more folder implementation with a different context goes here
};
```

All these comments can exists simultaneously and will appear in the generated documentation for the folder object in the AnyBody GUI.


### Include Files

Include files typically introduce one or more objects in the scope they are included in. These objects should be documented as explained in the sections above. Note that a file included in multiple places will result in musltiple objects being created and also documented accordingly.

An Include File itself can also have a Documentation Comment placed at the top or to indicate special sections. Such Documentation Comments must be scope-fixed, which implies that they will be associated with the object of the scope in which the file is included.

Do not put a pre-fixed `///` comment immediately before an `#include`: an include is not an object and AnyScript rejects
the comment (`SCR.SCN6`). Use `//` to explain the include, or put a `///^` comment in the enclosing folder to describe
the section. Keep existing explanatory comments when reorganizing code; only convert a comment to `///` when it
documents an object for the model user.

An inlcude file can look like this:
```{code-block} AnyScriptDoc
///^ A scope-fixed Documentation Comment in the top explains the overall purpose for the included code.
///^ This comment should target the user when they read about the object that is initialized by the included file.

//... some folder implementation goes here

///^ Another scope-fixed Documentation Comment for a specific section within the included file.
///< Also this must target the user when they read about the specific object.

//... some folder implementation goes here
```


### Class Templates

Class Templates are templates for objects, i.e. almost like class definitions in other programming languages.
Instantiation of Class Templates follows is almost like include files when regarding Documentation Comments.

- Scope-fixed Documentation Comments can be used within the template code and will be attached to the instantiated objects when the template is used.
- Pre-fixed and post-fixed Documentation Comments can be used to describe the template itself but they will also be attached to the instantiated objects when the template is used. Therefore, the text should be written with the understanding that it will appear in the context of the instantiated objects.
- Post-fixed Documentation Comments for Class Templates is, as for folder objects in general, not recommended because of the lower code readability.


<!-- CONSIDER: Adding code examples for typical comments related to class templates. Explain the purpose and usage of different styles. -->


<!-- 
OLDER/SHORTER VERSION MADE IN STYLE INSTRUCTIONS, KEPT FOR REFERENCE AND INSPIRATION

## Code Commenting

- Use comments to explain why certain code is written in a specific way, not what the code does. ???

- Documentation-comments should be used for public objects and functions, and should follow the AnyScript documentation comment style.
  In this context a public object is one that is intended to be used by other scripts or directly by the user as interesting data or functionality.
  For example, a public object could be a folder that contains the main model, key components, or variables used by other scripts.
  Whereas clearly internal objects that are not intended to be used by other scripts or the user, do not require documentation comments.



```anyscript
/// Standard documentation comment for a public/key object.
AnyFolder KeyFolder = {
  /// Documentation comment for a public variable.
  AnyVar KeyVariable = 1;
  
  // Regular comment for an internal object or variable.
  AnyVar InternalVariable = 2;
};
```

```anyscript
  AnyVar KeyVariable = 1; ///< Documentation comment for a public variable in shorter form, line after the variable declaration (e.g. on the same line).
```


```anyscript
/// Standard documentation comment for a public/key object.
AnyFolder KeyFolder = {

  ///^ Documentation comment for the KeyFolder object, using the alternative documentation comment style with ^ symbol.
  ///^ here indicating the start of the key variables sections
  
  AnyVar KeyVariable1 = 1; ///< Key Variable no. 1.
  AnyVar KeyVariable2 = 1; ///< Key Variable no. 2.
  
  ///^ Documentation comment for the KeyFolder object for the internal variables section, using the alternative documentation comment style with ^ symbol.
  AnyVar InternalVariable = 2;   // Regular comment for an internal object or variable.

};
``` -->
