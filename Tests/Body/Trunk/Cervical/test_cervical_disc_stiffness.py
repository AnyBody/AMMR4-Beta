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
    joint_names = ("C7T1", "C6C7", "C5C6", "C4C5", "C3C4", "C2C3")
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
    for joint in ("C1C2", "C0C1"):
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
        assert angle * neck_extension > 0
        curve = "Flexfun" if angle < 0 else "Extfun"
        coefficient = result[stiffness + curve + ".PolyCoef"][0][1]
        assert force == pytest.approx(coefficient * angle * 180 / math.pi)

    for joint in ("C1C2", "C0C1"):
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
    posture = 12 if flexion else -12
    regions = (
        (lumbar, "L4L5Moment", "Lumbar.L4L5"),
        (cervical, "C6C7DiscMoment", "Cervical.C6C7"),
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
            "Main.HumanModel.Mannequin.Posture.PelvisThoraxFlexion",
            posture,
        ),
        mc.SetValue("Main.HumanModel.Mannequin.Posture.NeckFlexion", posture),
        mc.OperationRun("Main.Study.Kinematics"),
    ]
    for folder, moment, joint in regions:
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
    for folder, moment, joint in regions:
        angle = result[trunk + "Joints." + joint + ".rotAnatomical.Pos"][0]
        force = result[folder + moment + ".F"][0]
        assert angle * (-1 if flexion else 1) > 0
        flex_slope = result[folder + "Flexfun.PolyCoef"][0][1]
        ext_slope = result[folder + "Extfun.PolyCoef"][0][1]
        assert flex_slope != pytest.approx(ext_slope)
        coefficient = result[folder + curve + ".PolyCoef"][0][1]
        assert force == pytest.approx(coefficient * math.degrees(angle))
        assert force * angle < 0


def test_lumbar_disc_stiffness_switch_overrides_global_switch():
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    disc = "Main.HumanModel.BodyModel.Trunk.ElasticElements."
    lumbar = disc + "DiscStiffness.Flexfun.PolyCoef"
    cervical = disc + "CervicalDiscStiffness.Flexfun.PolyCoef"
    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([[
        mc.Load(model, defs={
            "TEST_NAME": '"test_regional_disc_switch"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": "0",
            "BM_TRUNK_CAVITY_MODEL": "0",
            "BM_TRUNK_DISC_STIFFNESS": "1",
            "BM_TRUNK_LUMBAR_DISC_STIFFNESS": "0",
            "BM_TRUNK_CERVICAL_DISC_STIFFNESS": "1",
        }),
        mc.Dump(lumbar),
        mc.Dump(cervical),
    ]])[0]
    assert "ERROR" not in result, result.get("ERROR")
    assert result[lumbar][0] == pytest.approx([0] * 5)
    assert result[cervical][0][1] != 0


@pytest.mark.parametrize("ligaments", [0, 1])
def test_lumbar_nonlinear_disc_curves_restore_neutral(ligaments):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    disc = "Main.HumanModel.BodyModel.Trunk.ElasticElements.DiscStiffness."
    # Model angles: flexion and left bending are negative.
    curves = (
        ("Flexfun", -1), ("Extfun", 1), ("ARfun", 1), ("ARfun", -1),
        ("LBfun_L", -1), ("LBfun_R", 1),
    )
    names = sorted({name for name, _ in curves})
    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([[
        mc.Load(model, defs={
            "TEST_NAME": '"test_lumbar_nonlinear_disc"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": "0",
            "BM_TRUNK_CAVITY_MODEL": "0",
            "BM_TRUNK_LUMBAR_DISC_STIFFNESS": "2",
            "BM_TRUNK_LUMBAR_LIGAMENTS": str(ligaments),
        }),
        *[mc.Dump(disc + name + ".PolyCoef") for name in names],
    ]])[0]
    assert "ERROR" not in result, result.get("ERROR")

    def moment(name, angle):
        coefficients = result[disc + name + ".PolyCoef"][0]
        return sum(c * angle**i for i, c in enumerate(coefficients))

    for name, side in curves:
        for magnitude in (1, 5, 10, 15):
            angle = side * magnitude
            assert moment(name, angle) * angle < 0, (name, angle)
    for magnitude in (5, 10, 15):
        flexion = abs(moment("Flexfun", -magnitude))
        extension = abs(moment("Extfun", magnitude))
        assert flexion < extension
        assert abs(moment("LBfun_L", -magnitude)) == pytest.approx(
            abs(moment("LBfun_R", magnitude))
        )


@pytest.mark.parametrize("side", [1, -1])
def test_lateral_disc_curve_follows_bending_not_axial_rotation(side):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    trunk = "Main.HumanModel.BodyModel.Trunk."
    elastic = trunk + "ElasticElements."
    lumbar = elastic + "DiscStiffness."
    cervical = elastic + "CervicalDiscStiffness."
    regions = (
        (lumbar, "Lumbar.L4L5", "L4L5Moment"),
        (cervical, "Cervical.C6C7", "C6C7DiscMoment"),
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
    segments = trunk + "Segments."
    commands.extend([
        mc.Dump(segments + "SkullSeg.r"),
        mc.Dump(segments + "PelvisSeg.r"),
        mc.Dump(segments + "PelvisSeg.Axes"),
    ])
    for folder, joint, moment in regions:
        commands.extend([
            mc.Dump(trunk + "Joints." + joint + ".rotAnatomical.Pos"),
            mc.Dump(folder + moment + ".IsLeftLateralBending"),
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

    # Pelvis segment z points to the right (see HipJointRight in PelvisSeg.any).
    skull = result[segments + "SkullSeg.r"]
    pelvis = result[segments + "PelvisSeg.r"]
    pelvis_axes = result[segments + "PelvisSeg.Axes"]
    rightward = sum(
        (skull[i] - pelvis[i]) * pelvis_axes[i][2] for i in range(3)
    )
    assert rightward * side > 0

    for folder, joint, moment in regions:
        rotation = result[trunk + "Joints." + joint + ".rotAnatomical.Pos"]
        assert rotation[2] * side > 0
        assert rotation[1] * side < 0
        assert result[
            folder + moment + ".IsLeftLateralBending"
        ] == int(side < 0)

    lumbar_angle = math.degrees(
        result[trunk + "Joints.Lumbar.L4L5.rotAnatomical.Pos"][2]
    )
    curve = "LBfun_L" if side < 0 else "LBfun_R"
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
    rotation = trunk + "Joints.Cervical.C6C7.rotAnatomical.Pos"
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
        assert result[rotation][0] * flexion_angle < 0
        assert result[flexion][0] == (
            pytest.approx(math.radians(flexion_angle))
        )
    assert results[0][rotation] == pytest.approx(
        results[1][rotation]
    )


@pytest.mark.parametrize("flexion_angle", [12, -12])
def test_pelvis_thorax_flexion_and_legacy_extension_controls_agree(flexion_angle):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    posture = "Main.HumanModel.Mannequin.Posture."
    trunk = "Main.HumanModel.BodyModel.Trunk."
    flexion = "Main.HumanModel.BodyModel.Interface.Trunk.PelvisThoraxFlexion.Pos"
    rotation = trunk + "Joints.Lumbar.L4L5.rotAnatomical.Pos"
    macros = []
    for control, value in (
        ("PelvisThoraxFlexion", flexion_angle),
        ("PelvisThoraxExtension", -flexion_angle),
    ):
        macros.append([
            mc.Load(model, defs={
                "TEST_NAME": '"test_pelvis_thorax_flexion_alias"',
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
        assert result[rotation][0] * flexion_angle < 0
        assert result[flexion][0] == pytest.approx(math.radians(flexion_angle))
    assert results[0][rotation] == pytest.approx(results[1][rotation])
