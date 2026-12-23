import math
from pathlib import Path

from anypytools import AnyPyProcess, macro_commands as mc
import numpy as np
import pytest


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
    pearcy_bogduk = trunk + "Segments.T6Seg.Superior.ICR.PearcyBogduk.Postural.sRel"
    de_zee = trunk + "Segments.T6Seg.Superior.ICR.deZee.Postural.sRel"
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
    if thoracic_model != 0:
        assert np.allclose(default[interface_node], default[caudal_node])
    assert np.allclose(default[superior], aligned[superior])
    rotation = np.asarray(aligned[inferior]) @ np.asarray(default[inferior]).T
    assert math.acos(np.clip((np.trace(rotation) - 1) / 2, -1, 1)) == pytest.approx(
        abs(expected_correction), abs=1e-6
    )
