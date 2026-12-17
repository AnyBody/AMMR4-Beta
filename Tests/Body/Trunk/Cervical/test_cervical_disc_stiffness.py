import math
from pathlib import Path

from anypytools import AnyPyProcess, macro_commands as mc
import pytest


@pytest.mark.parametrize(
    "stiffness_mode,neck_extension,thoracic_model",
    [(0, 12, 0), (1, -12, 0), (1, 12, 0), (2, 12, 0), (1, 12, 1)],
)
def test_cervical_disc_moment_direction(
    stiffness_mode, neck_extension, thoracic_model
):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    stiffness = "Main.HumanModel.BodyModel.Trunk.ElasticElements.CervicalDiscStiffness."
    joints = "Main.HumanModel.BodyModel.Trunk.Joints.Cervical."
    joint_names = ("T1C7", "C7C6", "C6C5", "C5C4", "C4C3", "C3C2")
    commands = [
        mc.Load(model, defs={
            "TEST_NAME": '"test_cervical_disc_stiffness"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
            "BM_TRUNK_CAVITY_MODEL": "0",
            "BM_TRUNK_CERVICAL_DISC_STIFFNESS": str(stiffness_mode),
            "BM_TRUNK_CERVICAL_LIGAMENTS": "0",
        }),
        mc.SetValue("Main.HumanModel.Mannequin.Posture.NeckExtension", neck_extension),
        mc.OperationRun("Main.Study.Kinematics"),
        mc.Dump(stiffness + "Flexfun.PolyCoef"),
        mc.Dump(stiffness + "Extfun.PolyCoef"),
    ]
    for joint in joint_names:
        moment = joint + "DiscMoment"
        commands.extend([
            mc.Dump(joints + joint + ".rotAnatomical.Pos"),
            mc.Dump(stiffness + moment + ".rot.Pos"),
            mc.Dump(stiffness + moment + ".F"),
        ])
    for joint in ("C2C1", "C1C0"):
        commands.append(mc.Dump(joints + joint + ".rotAnatomical.Pos"))

    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([commands])[0]
    assert "ERROR" not in result, result.get("ERROR")

    for joint in joint_names:
        moment = joint + "DiscMoment"
        angle = result[stiffness + moment + ".rot.Pos"][0]
        assert result[stiffness + moment + ".rot.Pos"] == pytest.approx(
            result[joints + joint + ".rotAnatomical.Pos"]
        )
        force = result[stiffness + moment + ".F"][0]
        assert angle * neck_extension < 0
        curve = "Flexfun" if angle > 0 else "Extfun"
        coefficient = result[stiffness + curve + ".PolyCoef"][0][1]
        assert force == pytest.approx(coefficient * angle * 180 / math.pi)

    for joint in ("C2C1", "C1C0"):
        assert all(
            math.isfinite(angle)
            for angle in result[joints + joint + ".rotAnatomical.Pos"]
        )


@pytest.mark.parametrize("flexion", [True, False])
def test_lumbar_and_cervical_disc_curves_follow_physical_flexion(flexion):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    trunk = "Main.HumanModel.BodyModel.Trunk."
    elastic = trunk + "ElasticElements."
    lumbar = elastic + "DiscStiffness."
    cervical = elastic + "CervicalDiscStiffness."
    lumbar_posture = 12 if flexion else -12
    neck_posture = -12 if flexion else 12
    regions = (
        (lumbar, "L4L5Moment", "Lumbar.L4L5", 1),
        (cervical, "C7C6DiscMoment", "Cervical.C7C6", 1),
    )
    commands = [
        mc.Load(model, defs={
            "TEST_NAME": '"test_disc_flexion_directions"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": "0",
            "BM_TRUNK_CAVITY_MODEL": "0",
            "BM_TRUNK_DISC_STIFFNESS": "1",
            "BM_TRUNK_CERVICAL_DISC_STIFFNESS": "1",
            "BM_TRUNK_LUMBAR_LIGAMENTS": "0",
            "BM_TRUNK_CERVICAL_LIGAMENTS": "0",
        }),
        mc.SetValue(
            "Main.HumanModel.Mannequin.Posture.PelvisThoraxExtension",
            lumbar_posture,
        ),
        mc.SetValue("Main.HumanModel.Mannequin.Posture.NeckExtension", neck_posture),
        mc.OperationRun("Main.Study.Kinematics"),
    ]
    for folder, moment, joint, _ in regions:
        commands.extend([
            mc.Dump(trunk + "Joints." + joint + ".rotAnatomical.Pos"),
            mc.Dump(folder + moment + ".F"),
            mc.Dump(folder + "Flexfun.PolyCoef"),
            mc.Dump(folder + "Extfun.PolyCoef"),
        ])

    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([commands])[0]
    assert "ERROR" not in result, result.get("ERROR")

    curve = "Flexfun" if flexion else "Extfun"
    for folder, moment, joint, flexion_sign in regions:
        angle = result[trunk + "Joints." + joint + ".rotAnatomical.Pos"][0]
        force = result[folder + moment + ".F"][0]
        assert angle * flexion_sign * (1 if flexion else -1) > 0
        flex_slope = result[folder + "Flexfun.PolyCoef"][0][1]
        ext_slope = result[folder + "Extfun.PolyCoef"][0][1]
        assert flex_slope != pytest.approx(ext_slope)
        coefficient = result[folder + curve + ".PolyCoef"][0][1]
        assert force == pytest.approx(coefficient * math.degrees(angle))
        assert force * angle < 0


@pytest.mark.parametrize("side", [1, -1])
def test_lateral_disc_curve_follows_bending_not_axial_rotation(side):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    trunk = "Main.HumanModel.BodyModel.Trunk."
    elastic = trunk + "ElasticElements."
    lumbar = elastic + "DiscStiffness."
    cervical = elastic + "CervicalDiscStiffness."
    regions = (
        (lumbar, "Lumbar.L4L5", "L4L5Moment", side > 0, 1),
        (cervical, "Cervical.C7C6", "C7C6DiscMoment", side < 0, -1),
    )
    commands = [
        mc.Load(model, defs={
            "TEST_NAME": '"test_lateral_disc_selection"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": "0",
            "BM_TRUNK_CAVITY_MODEL": "0",
            "BM_TRUNK_DISC_STIFFNESS": "2",
            "BM_TRUNK_CERVICAL_DISC_STIFFNESS": "1",
        }),
    ]
    for posture in ("PelvisThorax", "Neck"):
        commands.extend([
            mc.SetValue(
                "Main.HumanModel.Mannequin.Posture." + posture + "LateralBending",
                12 * side,
            ),
            mc.SetValue(
                "Main.HumanModel.Mannequin.Posture." + posture + "Rotation",
                -12 * side,
            ),
        ])
    commands.append(mc.OperationRun("Main.Study.Kinematics"))
    for folder, joint, moment, _, _ in regions:
        commands.extend([
            mc.Dump(trunk + "Joints." + joint + ".rotAnatomical.Pos"),
            mc.Dump(folder + moment + ".B"),
            mc.Dump(folder + moment + ".F"),
        ])
    commands.extend([
        mc.Dump(lumbar + "LBfun_L.PolyCoef"),
        mc.Dump(lumbar + "LBfun_R.PolyCoef"),
    ])

    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([commands])[0]
    assert "ERROR" not in result, result.get("ERROR")

    for folder, joint, moment, select_left, bend_sign in regions:
        rotation = result[trunk + "Joints." + joint + ".rotAnatomical.Pos"]
        assert rotation[2] * side * bend_sign > 0
        assert rotation[1] * side * bend_sign < 0
        assert result[folder + moment + ".B"] == int(select_left)

    lumbar_angle = math.degrees(
        result[trunk + "Joints.Lumbar.L4L5.rotAnatomical.Pos"][2]
    )
    curve = "LBfun_L" if side > 0 else "LBfun_R"
    coefficients = result[lumbar + curve + ".PolyCoef"][0]
    expected_force = sum(
        coefficient * lumbar_angle**order
        for order, coefficient in enumerate(coefficients)
    )
    assert result[lumbar + "L4L5Moment.F"][2] == pytest.approx(expected_force)


@pytest.mark.parametrize("flexion_angle", [12, -12])
def test_neck_flexion_and_legacy_extension_controls_agree(flexion_angle):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    posture = "Main.HumanModel.Mannequin.Posture."
    trunk = "Main.HumanModel.BodyModel.Trunk."
    flexion = "Main.HumanModel.BodyModel.Interface.Trunk.SkullThoraxFlexion.Pos"
    rotation = trunk + "Joints.Cervical.C7C6.rotAnatomical.Pos"
    macros = []
    for control, value in (
        ("NeckFlexion", flexion_angle),
        ("NeckExtension", -flexion_angle),
    ):
        macros.append([
            mc.Load(model, defs={
                "TEST_NAME": '"test_neck_flexion_alias"',
                "TEST_CUSTOM_SCALING": "0",
                "BM_TRUNK_THORACIC_MODEL": "0",
                "BM_TRUNK_CAVITY_MODEL": "0",
            }),
            mc.SetValue(posture + control, value),
            mc.OperationRun("Main.Study.Kinematics"),
            mc.Dump(flexion),
            mc.Dump(rotation),
        ])

    results = AnyPyProcess(
        num_processes=2, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    for result in results:
        assert "ERROR" not in result, result.get("ERROR")
        assert result[rotation][0] * flexion_angle > 0
        assert result[flexion][0] == (
            pytest.approx(math.radians(flexion_angle))
        )
    assert results[0][rotation] == pytest.approx(
        results[1][rotation]
    )
