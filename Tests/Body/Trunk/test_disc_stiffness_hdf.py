from pathlib import Path

import h5py
from anypytools import AnyPyProcess, macro_commands as mc
import matplotlib
import numpy as np
import pytest

matplotlib.use("Agg")
import matplotlib.pyplot as plt


MODEL = Path(__file__).with_name("test_disc_stiffness.any")
OUTPUT_DIR = Path(__file__).parents[2] / "Output"
TEST_NAME = "disc_stiffness_hdf"

MODEL_CONFIGS = (
    ("linear_off", 1, 0, 0),
    ("linear_on", 1, 1, 0),
    ("nonlinear_off", 2, 0, 0),
    ("nonlinear_on", 2, 1, 0),
    ("cervical_on", 2, 0, 1),
)

PLOT_CASES = (
    ("Lumbar linear, ligaments OFF (default)", "linear_off", "Lumbar", "tab:blue", "-"),
    ("Lumbar linear, ligaments ON", "linear_on", "Lumbar", "tab:blue", "--"),
    ("Lumbar nonlinear, ligaments OFF (default)", "nonlinear_off", "Lumbar", "tab:red", "-"),
    ("Lumbar nonlinear, ligaments ON", "nonlinear_on", "Lumbar", "tab:red", "--"),
    ("Cervical linear*, ligaments OFF (default)", "linear_off", "Cervical", "tab:green", "-"),
    ("Cervical linear*, ligaments ON", "cervical_on", "Cervical", "tab:green", "--"),
)


def read_coefficients(test_name: str, region: str) -> dict[str, np.ndarray]:
    hdf_path = OUTPUT_DIR / f"{TEST_NAME}_{test_name}_Flexion.anydata.h5"
    with h5py.File(hdf_path, "r") as file:
        coefficients = {
            curve: np.asarray(file[f"Output/{region}{curve}PolyCoef/Val"])[0].ravel()
            for curve in ("Flex", "Ext", "AR", "LBRight", "LBLeft")
        }
    for coefficient in coefficients.values():
        assert np.isfinite(coefficient).all()
    return coefficients


def polynomial(coefficients: np.ndarray, angle: np.ndarray) -> np.ndarray:
    return sum(coefficient * angle**order
               for order, coefficient in enumerate(coefficients))


def curve_values(coefficients: dict[str, np.ndarray], angle: np.ndarray):
    sagittal = np.where(
        -angle > 0,
        polynomial(coefficients["Flex"], angle),
        polynomial(coefficients["Ext"], angle),
    )
    axial_rotation = polynomial(coefficients["AR"], angle)
    lateral_bending = np.where(
        angle < 0,
        polynomial(coefficients["LBLeft"], angle),
        polynomial(coefficients["LBRight"], angle),
    )
    return sagittal, axial_rotation, lateral_bending


def plot_disc_curves(plot_path: Path) -> None:
    figure, axes = plt.subplots(1, 3, figsize=(16, 5.2))
    angle = np.linspace(-10, 10, 401)
    titles = (
        "Sagittal: flexion (+) / extension (-)",
        "Axial rotation",
        "Lateral bending: right (+) / left (-)",
    )
    xlabels = (
        "Public flexion angle = -raw Pos[0] (deg)",
        "Raw Pos[1] (deg)",
        "Raw Pos[2] (deg)",
    )

    for label, configuration, region, color, linestyle in PLOT_CASES:
        curves = curve_values(read_coefficients(configuration, region), angle)
        axes[0].plot(-angle, curves[0], color=color, linestyle=linestyle, label=label)
        axes[1].plot(angle, curves[1], color=color, linestyle=linestyle)
        axes[2].plot(angle, curves[2], color=color, linestyle=linestyle)

    for axis, title, xlabel in zip(axes, titles, xlabels):
        axis.set_title(title)
        axis.set_xlabel(xlabel)
        axis.axhline(0, color="black", linewidth=0.6)
        axis.axvline(0, color="black", linewidth=0.6)
        axis.grid(alpha=0.3)

    axes[0].set_ylabel("Disc moment F (Nm), sign as in model (raw axis)")
    figure.legend(loc="lower center", ncol=3, fontsize=9)
    figure.suptitle(
        "AMMR disc stiffness per joint: lumbar (DiscStiffness.any) vs "
        "cervical (CervicalDiscStiffness.any)\n"
        "* Cervical NONLINEAR uses the linear curves. "
        "Global default is _DISC_STIFFNESS_NONE_.",
        fontsize=10,
    )
    figure.tight_layout(rect=(0, 0.1, 1, 0.98))
    figure.savefig(plot_path, dpi=130)
    plt.close(figure)


def test_disc_stiffness_hdf_plot():
    macros = []
    for name, stiffness, lumbar_ligaments, cervical_ligaments in MODEL_CONFIGS:
        macros.append([
            mc.Load(MODEL, defs={
                "TEST_NAME": f'"{TEST_NAME}_{name}"',
                "BM_TRUNK_LUMBAR_DISC_STIFFNESS": str(stiffness),
                "BM_TRUNK_LUMBAR_LIGAMENTS": str(lumbar_ligaments),
                "BM_TRUNK_CERVICAL_LIGAMENTS": str(cervical_ligaments),
            }),
            mc.OperationRun("Main.RunTest"),
        ])

    results = AnyPyProcess(
        num_processes=4, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    for result in results:
        assert "ERROR" not in result, result.get("ERROR")

    plot_path = OUTPUT_DIR / "disc_stiffness_current.png"
    plot_disc_curves(plot_path)

    assert plot_path.is_file()
    assert plot_path.stat().st_size > 0
