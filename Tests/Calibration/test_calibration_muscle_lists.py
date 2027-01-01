"""Regression tests ensuring calibration ObjSearch muscle lists are non-empty.

Empty ObjSearch results fail silently in AnyScript (returning an empty
AnyObjectPtrArray). When a fallback study (such as ArmCal0 or ElbowCal) still
covers the affected muscles, union-count tests pass while individual calibration
studies quietly drop muscles.
"""

from pathlib import Path

import pytest
from anypytools import AnyPyProcess
from anypytools.macro_commands import Dump, Load
from anypytools.tools import ON_WINDOWS, winepath


REPO_ROOT = Path(__file__).resolve().parents[2]

MODEL_TEMPLATE = """
#include "{libdef}"
#define BM_CALIBRATION_TYPE {cal_type}
#define BM_ARM_MUSCLES_LEFT _MUSCLES_3E_HILL_
#define BM_ARM_MUSCLES_RIGHT _MUSCLES_3E_HILL_
#define BM_LEG_MUSCLES_LEFT _MUSCLES_3E_HILL_
#define BM_LEG_MUSCLES_RIGHT _MUSCLES_3E_HILL_
#define BM_TRUNK_MUSCLES _MUSCLES_3E_HILL_
#define BM_TRUNK_CERVICAL_MUSCLES _MUSCLES_3E_HILL_
#define BM_TRUNK_LUMBAR_LIGAMENTS OFF

Main = {{
  #include "<ANYBODY_PATH_BODY>/HumanModel.any"

  AnyObjectPtrArray AllMuscleArrs = ObjSearchRecursive(&Main.HumanModel.Calibration, "MuscleArr");
  AnyObjectPtrArray AllNamedMuscleArrays = ObjSearchRecursive(&Main.HumanModel.Calibration, "*Muscles", "AnyObjectPtrArray");
  AnyString MuscleArrNames = CompleteNameOf(AllMuscleArrs);
  AnyString NamedMuscleArrayNames = CompleteNameOf(AllNamedMuscleArrays);
}};
"""


def _array_len(value) -> int:
    if value is None:
        return 0
    if isinstance(value, str):
        return 1
    return len(value) if hasattr(value, "__len__") else 1


def _to_ams_path(path: Path) -> str:
    return str(path) if ON_WINDOWS else winepath(str(path), "-w")


def _inspect_all_calibration_types(cal_types: list[int], workdir: Path) -> dict[int, tuple[dict[str, int], dict[str, int]]]:
    libdef = _to_ams_path(REPO_ROOT / "libdef.any").replace("\\", "/")
    ams_path = getattr(getattr(pytest, "anytest", None), "ams_path", None)
    app = AnyPyProcess(
        num_processes=len(cal_types),
        anybodycon_path=ams_path,
        silent=True,
        keep_logfiles=False,
    )

    main_files: dict[int, str] = {}
    discovery_macros = []
    for cal_type in cal_types:
        main_file = workdir / f"check_cal_type_{cal_type}.main.any"
        main_file.write_text(MODEL_TEMPLATE.format(libdef=libdef, cal_type=cal_type), encoding="utf-8")
        main_ams = _to_ams_path(main_file)
        main_files[cal_type] = main_ams
        discovery_macros.append(
            [
                Load(main_ams),
                Dump("Main.MuscleArrNames"),
                Dump("Main.NamedMuscleArrayNames"),
            ]
        )

    discoveries = app.start_macro(discovery_macros, folderlist=[str(workdir)])

    dump_macros = []
    names_by_type: dict[int, tuple[list[str], list[str]]] = {}
    for cal_type, discovery in zip(cal_types, discoveries):
        if "ERROR" in discovery:
            pytest.fail(f"Failed loading model for BM_CALIBRATION_TYPE={cal_type}:\n{discovery['ERROR']}")
        muscle_arr_names = list(discovery.get("Main.MuscleArrNames", []))
        named_array_names = list(discovery.get("Main.NamedMuscleArrayNames", []))
        names_by_type[cal_type] = (muscle_arr_names, named_array_names)
        dump_macros.append(
            [Load(main_files[cal_type])] + [Dump(name) for name in muscle_arr_names + named_array_names]
        )

    dumped_results = app.start_macro(dump_macros, folderlist=[str(workdir)])

    counts_by_type: dict[int, tuple[dict[str, int], dict[str, int]]] = {}
    for cal_type, dumped in zip(cal_types, dumped_results):
        if "ERROR" in dumped:
            pytest.fail(f"Failed dumping calibration arrays for BM_CALIBRATION_TYPE={cal_type}:\n{dumped['ERROR']}")
        muscle_arr_names, named_array_names = names_by_type[cal_type]
        muscle_arr_counts = {name: _array_len(dumped.get(name)) for name in muscle_arr_names}
        named_array_counts = {name: _array_len(dumped.get(name)) for name in named_array_names}
        counts_by_type[cal_type] = (muscle_arr_counts, named_array_counts)
    return counts_by_type


@pytest.fixture(scope="module")
def calibration_array_counts(tmp_path_factory: pytest.TempPathFactory) -> dict[int, tuple[dict[str, int], dict[str, int]]]:
    workdir = tmp_path_factory.mktemp("calibration_muscle_lists")
    return _inspect_all_calibration_types([1, 2, 3], workdir)


@pytest.mark.parametrize("cal_type", [1, 2, 3])
def test_calibration_muscle_lists_non_empty(
    cal_type: int,
    calibration_array_counts: dict[int, tuple[dict[str, int], dict[str, int]]],
) -> None:
    muscle_arr_counts, named_array_counts = calibration_array_counts[cal_type]

    assert muscle_arr_counts, f"Expected at least one calibration study for BM_CALIBRATION_TYPE={cal_type}"

    empty_studies = [name for name, count in muscle_arr_counts.items() if count == 0]
    assert not empty_studies, (
        f"Empty calibration study MuscleArr(s) for BM_CALIBRATION_TYPE={cal_type}:\n"
        + "\n".join(f"  - {name}" for name in empty_studies)
    )

    empty_helpers = [name for name, count in named_array_counts.items() if count == 0]
    assert not empty_helpers, (
        f"Empty *Muscles ObjSearch array(s) for BM_CALIBRATION_TYPE={cal_type}:\n"
        + "\n".join(f"  - {name}" for name in empty_helpers)
    )

    mismatched_sides = []
    for name, right_count in muscle_arr_counts.items():
        if "Right" in name:
            left_name = name.replace("Right", "Left")
            if left_name in muscle_arr_counts and muscle_arr_counts[left_name] != right_count:
                mismatched_sides.append((name, right_count, left_name, muscle_arr_counts[left_name]))
    assert not mismatched_sides, (
        f"Left/Right MuscleArr size mismatch for BM_CALIBRATION_TYPE={cal_type}:\n"
        + "\n".join(f"  - {r} ({rc}) vs {l} ({lc})" for r, rc, l, lc in mismatched_sides)
    )
