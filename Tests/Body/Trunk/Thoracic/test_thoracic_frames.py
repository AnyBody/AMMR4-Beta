import math
from pathlib import Path

from anypytools import AnyPyProcess, macro_commands as mc
import numpy as np
import pytest


def test_spine_angle_components():
    model = Path(__file__).with_name("test_thorax_cavity_load.any")
    body = "Main.HumanModel.BodyModel."
    spherical = ("LateralBending", "Rotation", "Extension")
    joints = {
        "Lumbar.L4L5": spherical,
        "Thorax.T1T2": spherical,
        "Thorax.T6T7": spherical,
        "Cervical.C6C7": spherical,
        "Cervical.C1C2": ("Rotation",),
        "Cervical.C0C1": ("Extension",),
    }
    angles = body + "Interface.Trunk.IntervertebralAngles."
    commands = [
        mc.Load(model, defs={
            "TEST_NAME": '"test_spine_angle_components"',
            "BM_TRUNK_THORACIC_MODEL": "1",
            "BM_TRUNK_CAVITY_MODEL": "1",
            "BM_TRUNK_MUSCLES": "1",
            "BM_ARM_LEFT": "0",
            "BM_ARM_RIGHT": "0",
            "BM_LEG_MODEL": "0",
        }),
    ]
    for region in ("Neck", "PelvisThorax"):
        posture = "Main.HumanModel.Mannequin.Posture." + region
        commands.extend([
            mc.SetValue(posture + "Rotation", 7),
            mc.SetValue(posture + "LateralBending", -4),
        ])
    thorax = body + "Trunk.Joints.Thorax."
    rhythm_input = thorax + "FlexionRhythmDriver.Measures.Input.Pos"
    measurements = [
        mc.OperationRun("Main.Study.Kinematics"),
        mc.Dump(rhythm_input),
    ]
    for path, components in joints.items():
        joint = path.split(".")[1]
        measurements.append(mc.Dump(f"{body}Trunk.Joints.{path}.Pos"))
        for component in components:
            measurements.append(mc.Dump(f"{angles}{joint}.{component}.Pos"))
        if "Extension" in components:
            measurements.append(mc.Dump(f"{angles}{joint}.Flexion.Pos"))

    macros = [
        commands + [
            mc.SetValue("Main.HumanModel.Mannequin.Posture.NeckFlexion", angle),
            mc.SetValue("Main.HumanModel.Mannequin.Posture.PelvisThoraxFlexion", angle),
        ] + measurements
        for angle in (-12, 0, 12)
    ]
    results = AnyPyProcess(
        num_processes=2, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    for result in results:
        assert "ERROR" not in result, result.get("ERROR")
        np.testing.assert_allclose(
            result[rhythm_input][[5, 10]],
            [result[angles + joint + ".Flexion.Pos"][0] for joint in ("T6T7", "T1T2")],
        )
    for path, components in joints.items():
        joint = path.split(".")[1]
        prefix = f"{angles}{joint}."
        for result in results:
            actual = [result[prefix + component + ".Pos"][0] for component in components]
            expected = result[f"{body}Trunk.Joints.{path}.Pos"]
            np.testing.assert_allclose(actual, expected, err_msg=joint)
        if "Extension" in components:
            flexion = [r[prefix + "Flexion.Pos"][0] for r in results]
            extension = [r[prefix + "Extension.Pos"][0] for r in results]
            np.testing.assert_allclose(flexion, np.negative(extension), err_msg=joint)
            # The neutral posture can have a nonzero intervertebral angle.
            assert flexion[0] < flexion[1] < flexion[2], joint


def test_thoracic_postural_frames():
    model = Path(__file__).with_name("test_trunk_load_pos.any")
    trunk = "Main.HumanModel.BodyModel.Trunk.Segments."
    variables = [
        trunk + segment + "." + value
        for segment in ("T12Seg", "T1Seg")
        for value in ("PosturalFrame.sRel", "PosturalFrame.ARel", "Axes0")
    ]
    macros = []
    for thoracic_model in (0, 1):
        macros.append([
            mc.Load(model, defs={
                "TEST_NAME": f'"test_thoracic_postural_frames_{thoracic_model}"',
                "TEST_CUSTOM_SCALING": "0",
                "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
                "BM_TRUNK_CAVITY_MODEL": "0",
            }),
            *(mc.Dump(variable) for variable in variables),
        ])

    rigid, flexible = AnyPyProcess(
        num_processes=2, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    assert "ERROR" not in rigid, rigid.get("ERROR")
    assert "ERROR" not in flexible, flexible.get("ERROR")
    for variable in variables:
        assert np.allclose(rigid[variable], flexible[variable], atol=1e-12)


def test_thoracic_bone_opacity_settings():
    model = Path(__file__).with_name("test_trunk_load_pos.any")
    trunk = "Main.HumanModel.BodyModel.Trunk.Segments."
    opacity = "Main.DrawSettings.BonesOpacity."
    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([[
        mc.Load(model, defs={
            "TEST_NAME": '"test_thoracic_bone_opacity"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": "1",
            "BM_TRUNK_CAVITY_MODEL": "0",
        }),
        mc.Dump(opacity + "Thorax"),
        mc.Dump(opacity + "T1"),
        mc.Dump(opacity + "T12"),
        mc.Dump(trunk + "T1Seg.BoneDraw.Opacity"),
        mc.Dump(trunk + "T12Seg.BoneDraw.Opacity"),
    ]])[0]
    assert "ERROR" not in result, result.get("ERROR")
    for level in ("T1", "T12"):
        assert result[opacity + level] == pytest.approx(result[opacity + "Thorax"])
        assert result[trunk + level + "Seg.BoneDraw.Opacity"] == pytest.approx(
            result[opacity + level]
        )


@pytest.mark.parametrize("thoracic_model", [0, 1])
def test_thoracic_icr_and_kyphosis(thoracic_model):
    model = Path(__file__).with_name("test_trunk_load_pos.any")
    trunk = "Main.HumanModel.BodyModel.Trunk."
    alignment = trunk + "Data.AlignmentParameters.ThoracicKyphosis."
    inferior = trunk + "Segments.T12Seg.Inferior.ICR.deZee.Postural.ARel"
    superior = trunk + "Segments.T1Seg.Superior.Endplate.AnatomicalFrame.ARel"
    pearcy_bogduk = trunk + "Segments.L3Seg.Superior.ICR.PearcyBogduk.Postural.sRel"
    de_zee = trunk + "Segments.L3Seg.Superior.ICR.deZee.Postural.sRel"
    endplate = trunk + "Segments.L3Seg.Superior.Endplate."
    matching_icr = trunk + "Segments.L2Seg.Inferior.ICR."
    interface_node = trunk + "InterfaceFolder.AngularVelocityMeasures.T11T12JntMus.T12Node.sRel"
    caudal_node = trunk + "Joints.Thorax.T11T12.CaudalNode.sRel"
    definitions = {
        "TEST_NAME": '"test_thoracic_frames"',
        "TEST_CUSTOM_SCALING": "0",
        "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
        "BM_TRUNK_CAVITY_MODEL": "0",
    }

    default_commands = [
        mc.Load(model, defs=definitions), mc.Dump(alignment + "ScaledBeforeAlignment.Value"),
        mc.Dump(inferior), mc.Dump(superior), mc.Dump(pearcy_bogduk), mc.Dump(de_zee),
        mc.Dump(endplate + "AnteriorNode.sRel"), mc.Dump(endplate + "PosteriorNode.sRel"),
        mc.Dump(matching_icr + "PearcyBogduk.Postural.sRel"),
        mc.Dump(matching_icr + "deZee.Postural.sRel"),
    ]
    if thoracic_model != 0:
        default_commands.extend([mc.Dump(interface_node), mc.Dump(caudal_node)])
    macros = [
        default_commands,
        [mc.Load(model, defs=definitions), mc.SetValue(alignment + "userValue", -38),
         mc.UpdateValues(), mc.Dump(alignment + "deltaValueRadPerLevel"),
         mc.Dump(inferior), mc.Dump(superior)],
    ]
    results = AnyPyProcess(
        num_processes=2, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    for result in results:
        assert "ERROR" not in result, result.get("ERROR")

    default, aligned = results
    expected_correction = math.radians(-38 - default[alignment + "ScaledBeforeAlignment.Value"]) / 12
    assert aligned[alignment + "deltaValueRadPerLevel"] == pytest.approx(expected_correction)
    assert np.asarray(default[superior]).shape == (3, 3)
    assert np.asarray(default[inferior]).shape == (3, 3)
    assert np.asarray(default[pearcy_bogduk]).shape == (3,)
    assert not np.allclose(default[pearcy_bogduk], default[de_zee])
    anterior = default[endplate + "AnteriorNode.sRel"]
    posterior = default[endplate + "PosteriorNode.sRel"]
    np.testing.assert_allclose(default[pearcy_bogduk], anterior + 0.6 * (posterior - anterior))
    for study, center in (("PearcyBogduk", pearcy_bogduk), ("deZee", de_zee)):
        np.testing.assert_allclose(default[matching_icr + study + ".Postural.sRel"], default[center])
    if thoracic_model != 0:
        assert np.allclose(default[interface_node], default[caudal_node])
    assert np.allclose(default[superior], aligned[superior])
    rotation = np.asarray(aligned[inferior]) @ np.asarray(default[inferior]).T
    assert math.acos(np.clip((np.trace(rotation) - 1) / 2, -1, 1)) == pytest.approx(
        abs(expected_correction), abs=1e-6
    )
