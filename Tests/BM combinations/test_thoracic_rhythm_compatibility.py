from pathlib import Path

from anypytools import AnyPyProcess, macro_commands as mc
import numpy as np
import pytest


@pytest.mark.parametrize("flexion", [-12, 12])
def test_custom_thoracic_rhythm_compatibility(flexion):
    model = Path(__file__).with_name("thoracic_rhythm_compatibility.any")
    thorax = "Main.HumanModel.BodyModel.Trunk.Joints.Thorax."
    joints = [f"{thorax}T{i}T{i + 1}.Pos" for i in range(1, 12)]
    macros = []
    for switch, driver in (("0", "Flexion"), ("1", "Extension")):
        macros.append([
            mc.Load(model, defs={"BM_COMPATIBILITY_BODYMODEL_STRUCTURE": switch}),
            mc.SetValue("Main.HumanModel.Mannequin.Posture.PelvisThoraxFlexion", flexion),
            mc.OperationRun("Main.Study.Kinematics"),
            mc.Dump(thorax + driver + "RhythmDriver.Measures.Input.Pos"),
            *(mc.Dump(joint) for joint in joints),
        ])
    current, legacy = AnyPyProcess(
        num_processes=2, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    for result in (current, legacy):
        assert "ERROR" not in result, result.get("ERROR")
    for joint in joints:
        np.testing.assert_allclose(current[joint], legacy[joint], atol=1e-8, err_msg=joint)
    np.testing.assert_allclose(
        current[thorax + "FlexionRhythmDriver.Measures.Input.Pos"],
        -legacy[thorax + "ExtensionRhythmDriver.Measures.Input.Pos"],
        atol=1e-8,
    )
