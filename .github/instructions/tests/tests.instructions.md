---
description: Conventions for AMMR tests (test_*.any files run by pytest and AnyPyTools) and the Tests folder
applyTo: "Tests/**, **/test_*.any"
---

# Tests

The test suite uses `pytest` with the AnyPyTools plugin. Every `test_*.any` file is a test model: it is loaded with
AnyBodyCon and, if it defines `Main.RunTest`, that operation is run. The test fails on any AnyBody error.

## Running

- One file or folder: `pixi run -e test pytest Tests/<path>/test_<name>.any`
- Everything: `pixi run -e test testall` (adds `--runslow`; takes long)
- Configuration is in `Tests/pytest.ini` and `Tests/conftest.py`.

## Kinds of tests

| Kind | Location | Pattern |
| --- | --- | --- |
| Unit test | Next to the tested module in `Tools/` or `Body/`, or in the matching `Tests/` subfolder | `test_<module>[_<feature>].any` |
| Application test | `Tests/Applications/test_<ModelName>.any` | Includes the application main file and runs `Main.RunApplication` |
| Body model tests | `Tests/Body/`, `Tests/Symmetry/`, `Tests/BM combinations/`, … | Load or run body-model configurations |

## Writing a test file

```anyscript
#include "../libdef.any"                      // Tests/libdef.any – sets <AMMR_ROOT> and test helpers
#include "../../Application/Examples/<Name>/<Name>.main.any"

Main = {
  AnyOperation &RunTest = Main.RunApplication; // omit RunTest for a load-only test
};
```

- Omit `RunTest` (or use `AnyOperationDummy RunTest = {};`) for load-only tests.
- Use assertion templates (`ASSERT_EQ`, `EXPECT_TRUE`, …, see `Tests/AnyTest_Templates_readme.md`) to check values.
- Test directives are special comments at the top of the file, e.g. `//save_study=["Main.Study"]` and
  `//# path = {…}` to mock `ANYBODY_PATH_MAINFILEDIR` when a test includes another model's main file.
- Keep tests independent: no reliance on output files of other tests.
- Disable unused body parts with `BM_*` switches to keep unit tests fast.
- Mark slow tests with the directive `//pytest_markers=["slow"]`; they then only run with `--runslow`.
- Known failures are listed in `Tests/known-failing-tests.txt`; add an entry only with a reason.

## Application tests

- New applications under `Application/Examples/` or `Application/Validation/` need a matching
  `Tests/Applications/test_<ModelName>.any`. `Tests/Applications/create_test_files.xsh` shows the standard template.
- Application tests rely on `Main.RunApplication` and the study path (usually `Main.Study`). Update the test when
  these objects are renamed or moved.
