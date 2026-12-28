import math
from pathlib import Path

from anypytools import AnyPyProcess, macro_commands as mc
import numpy as np
import pytest


@pytest.mark.parametrize(
    "thoracic_model,cavity_model,custom_scaling",
    [(0, 0, "0"), (0, 1, "0"), (1, 0, "0"), (1, 1, "0"), (0, 0, "1")],
)
def test_cervical_joint_centers_and_derived_endplates(thoracic_model, cavity_model, custom_scaling):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    segments = "Main.HumanModel.BodyModel.Trunk.Segments."
    cervical_joints = "Main.HumanModel.BodyModel.Trunk.Joints.Cervical."
    joints = (
        ("C1", "C0C1", "C1C2", "C2"),
        ("C2", "C1C2", "C2C3", "C3"),
        ("C3", "C2C3", "C3C4", "C4"),
        ("C4", "C3C4", "C4C5", "C5"),
        ("C5", "C4C5", "C5C6", "C6"),
        ("C6", "C5C6", "C6C7", "C7"),
        ("C7", "C6C7", "C7T1", "T1"),
    )
    names = []
    for level, cranial, caudal, neighbor in joints:
        segment = segments + level + "Seg."
        names.extend([
            segment + "Superior.ICR.deZee.Postural.sRel",
            segment + "Inferior.ICR.deZee.Postural.sRel",
            segments + neighbor + "Seg.Superior.ICR.deZee.Postural.sRel",
            segment + "Superior.ICR.deZee.Anatomical.ARel",
            segment + "Superior.Endplate.AnatomicalFrame.ARel",
            cervical_joints + cranial + ".CaudalNode.sRel",
            cervical_joints + caudal + ".CranialNode.sRel",
            segment + "Superior.Endplate.AnteriorNode.sRel",
            segment + "Inferior.Endplate.AnteriorNode.sRel",
        ])
        for endpoint in ("PosteriorNode", "LeftNode", "RightNode"):
            names.extend([
                segment + "Superior.Endplate." + endpoint + ".sRel",
                segment + "Inferior.Endplate." + endpoint + ".sRel",
            ])
    names.extend([
        segments + "C1Seg.SuperiorArticularFacetAnteriorNodeR.sRel",
        segments + "C1Seg.SuperiorArticularFacetAnteriorNodeL.sRel",
        segments + "C1Seg.SuperiorArticularFacetPosteriorNodeR.sRel",
        segments + "C1Seg.SuperiorArticularFacetPosteriorNodeL.sRel",
        segments + "C1Seg.Superior.Endplate.RightNode.sRel",
        segments + "C1Seg.Superior.Endplate.LeftNode.sRel",
        segments + "C3Seg.SuperiorEndplateAnteriorNode.sRel",
        segments + "C7Seg.SuperiorEndplateNodeR.sRel",
        segments + "C7Seg.Superior.Endplate.RightNode.sRel",
    ])
    attachments = (("C1", "LongusColliC5C1Node"), ("C7", "LongusColliC7C3Node"))
    for level, node in attachments:
        for side in ("Right", "Left"):
            names.append(f"{segments}{level}Seg.Nodes.{side}.{node}.sRel")
    for level in ("C3", "C4", "C5", "C6"):
        for side in ("R", "L"):
            names.extend([
                segments + level + "Seg.UncinateProcessNode" + side + ".sRel",
                segments + level + "Seg.SuperiorEndplateNode" + side + ".sRel",
                segments + level + "Seg.Superior.Endplate."
                + ("RightNode" if side == "R" else "LeftNode") + ".sRel",
            ])
    commands = [
        mc.Load(model, defs={
            "TEST_NAME": '"test_cervical_segment_frames"',
            "TEST_CUSTOM_SCALING": custom_scaling,
            "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
            "BM_TRUNK_CAVITY_MODEL": str(cavity_model),
        }),
        mc.OperationRun("Main.Study.Kinematics"),
        *(mc.Dump(name) for name in names),
    ]
    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([commands])[0]
    assert "ERROR" not in result, result.get("ERROR")

    for level, node in attachments:
        path = f"{segments}{level}Seg.Nodes."
        right = result[f"{path}Right.{node}.sRel"]
        left = result[f"{path}Left.{node}.sRel"]
        assert right[2] > 0
        np.testing.assert_allclose(left, right * [1, 1, -1], atol=1e-8)

    for level, cranial, caudal, neighbor in joints:
        segment = segments + level + "Seg."
        np.testing.assert_allclose(
            result[segment + "Superior.ICR.deZee.Postural.sRel"],
            result[cervical_joints + cranial + ".CaudalNode.sRel"],
        )
        np.testing.assert_allclose(
            result[segment + "Inferior.ICR.deZee.Postural.sRel"],
            result[cervical_joints + caudal + ".CranialNode.sRel"],
        )
        np.testing.assert_allclose(
            result[segment + "Inferior.ICR.deZee.Postural.sRel"],
            result[segments + neighbor + "Seg.Superior.ICR.deZee.Postural.sRel"],
        )
        np.testing.assert_allclose(
            result[segment + "Superior.ICR.deZee.Anatomical.ARel"],
            result[segment + "Superior.Endplate.AnatomicalFrame.ARel"],
        )
        for endpoint in ("AnteriorNode", "PosteriorNode", "LeftNode", "RightNode"):
            np.testing.assert_allclose(
                result[segment + "Inferior.Endplate." + endpoint + ".sRel"]
                - result[segment + "Superior.Endplate." + endpoint + ".sRel"],
                result[segment + "Inferior.ICR.deZee.Postural.sRel"]
                - result[segment + "Superior.ICR.deZee.Postural.sRel"],
            )

    np.testing.assert_allclose(
        result[segments + "C1Seg.Superior.Endplate.AnteriorNode.sRel"],
        0.5 * (
            result[segments + "C1Seg.SuperiorArticularFacetAnteriorNodeR.sRel"]
            + result[segments + "C1Seg.SuperiorArticularFacetAnteriorNodeL.sRel"]
        ),
    )
    np.testing.assert_allclose(
        result[segments + "C3Seg.Superior.Endplate.AnteriorNode.sRel"],
        result[segments + "C3Seg.SuperiorEndplateAnteriorNode.sRel"],
    )
    for side, endpoint in (("R", "RightNode"), ("L", "LeftNode")):
        np.testing.assert_allclose(
            result[segments + "C1Seg.Superior.Endplate." + endpoint + ".sRel"],
            0.5 * (
                result[segments + "C1Seg.SuperiorArticularFacetAnteriorNode" + side + ".sRel"]
                + result[segments + "C1Seg.SuperiorArticularFacetPosteriorNode" + side + ".sRel"]
            ),
        )
    for level in ("C3", "C4", "C5", "C6"):
        for side, endpoint in (("R", "RightNode"), ("L", "LeftNode")):
            segment = segments + level + "Seg."
            np.testing.assert_allclose(
                result[segment + "SuperiorEndplateNode" + side + ".sRel"],
                result[segment + "UncinateProcessNode" + side + ".sRel"],
            )
            np.testing.assert_allclose(
                result[segment + "Superior.Endplate." + endpoint + ".sRel"],
                result[segment + "SuperiorEndplateNode" + side + ".sRel"],
            )
    np.testing.assert_allclose(
        result[segments + "C7Seg.Superior.Endplate.RightNode.sRel"],
        result[segments + "C7Seg.SuperiorEndplateNodeR.sRel"],
    )


@pytest.mark.parametrize("thoracic_model", [0, 1])
def test_cervical_joint_nodes_position_segments(thoracic_model):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    trunk = "Main.HumanModel.BodyModel.Trunk."
    joints = (
        ("C0C1", "Skull", "C1"),
        ("C1C2", "C1", "C2"),
        ("C2C3", "C2", "C3"),
        ("C3C4", "C3", "C4"),
        ("C4C5", "C4", "C5"),
        ("C5C6", "C5", "C6"),
        ("C6C7", "C6", "C7"),
        ("C7T1", "C7", "T1"),
    )
    names = []
    for joint, cranial, caudal in joints:
        for segment in (cranial, caudal):
            names.extend([
                trunk + "Segments." + segment + "Seg.r0",
                trunk + "Segments." + segment + "Seg.Axes0",
            ])
        for end in ("CranialNode", "CaudalNode"):
            names.append(trunk + "Joints.Cervical." + joint + "." + end + ".sRel")
    for level in ("C1", "C6", "C7"):
        names.append(
            trunk + "Segments." + level + "Seg.InertiaObject.massCorrection.DensityTheoretical"
        )
    for level in ("C1", "C6", "C7"):
        names.append(trunk + "Data.unscaled.StandardParameters.Cervical." + level + "Mass")
    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([[
        mc.Load(model, defs={
            "TEST_NAME": '"test_cervical_joint_origins"',
            "TEST_CUSTOM_SCALING": "0",
            "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
            "BM_TRUNK_CAVITY_MODEL": "0",
        }),
        mc.OperationRun("Main.Study.Kinematics"),
        *(mc.Dump(name) for name in dict.fromkeys(names)),
    ]])[0]
    assert "ERROR" not in result, result.get("ERROR")

    for joint, cranial, caudal in joints:
        cranial_segment = trunk + "Segments." + cranial + "Seg."
        caudal_segment = trunk + "Segments." + caudal + "Seg."
        joint_path = trunk + "Joints.Cervical." + joint + "."
        np.testing.assert_allclose(
            result[cranial_segment + "r0"]
            + result[joint_path + "CranialNode.sRel"]
            @ result[cranial_segment + "Axes0"].T,
            result[caudal_segment + "r0"]
            + result[joint_path + "CaudalNode.sRel"]
            @ result[caudal_segment + "Axes0"].T,
            atol=1e-8,
        )
    for level in ("C1", "C6", "C7"):
        np.testing.assert_allclose(
            result[trunk + "Segments." + level + "Seg.InertiaObject.massCorrection.DensityTheoretical"],
            result[trunk + "Data.unscaled.StandardParameters.Cervical." + level + "Mass"],
        )
    assert result[trunk + "Data.unscaled.StandardParameters.Cervical.C6Mass"] != pytest.approx(
        result[trunk + "Data.unscaled.StandardParameters.Cervical.C1Mass"]
    )


@pytest.mark.parametrize("thoracic_model", [0, 1], ids=["rigid", "flexible"])
def test_cervical_transition_reactions(thoracic_model):
    model = Path(__file__).parents[1] / "Thoracic" / "test_thorax_cavity_load.any"
    trunk = "Main.HumanModel.BodyModel.Trunk."
    transitions = (("C0C1", "C1"), ("C7T1", "T1"))
    commands = [
        mc.Load(model, defs={
            "TEST_NAME": '"test_cervical_transition_reactions"',
            "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
            "BM_TRUNK_CAVITY_MODEL": "1",
            "BM_TRUNK_MUSCLES": "1",
            "BM_ARM_LEFT": "0",
            "BM_ARM_RIGHT": "0",
            "BM_LEG_MODEL": "0",
        }),
        mc.SetValue("Main.HumanModel.Mannequin.Posture.NeckFlexion", 12),
        mc.OperationRun("Main.Study.InverseDynamics"),
    ]
    for joint, caudal in transitions:
        path = trunk + "Joints.Cervical." + joint + "."
        commands.extend([
            mc.Dump(path + "CaudalNode.r"),
            mc.Dump(path + "CranialNode.r"),
            mc.Dump(path + "ReactionForceRotated.F"),
            mc.Dump(path + "ReactionForceRotated.Flocal"),
            mc.Dump(trunk + "Segments." + caudal + "Seg.Superior.Endplate.AnatomicalFrame.Axes"),
        ])

    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([commands])[0]
    assert "ERROR" not in result, result.get("ERROR")

    for joint, caudal in transitions:
        path = trunk + "Joints.Cervical." + joint + "."
        np.testing.assert_allclose(
            result[path + "CaudalNode.r"], result[path + "CranialNode.r"],
            atol=1e-8, rtol=0, err_msg=joint,
        )
        force = result[path + "ReactionForceRotated.F"]
        axes = result[trunk + "Segments." + caudal + "Seg.Superior.Endplate.AnatomicalFrame.Axes"]
        assert np.linalg.norm(force) > 0, joint
        np.testing.assert_allclose(
            result[path + "ReactionForceRotated.Flocal"], -force @ axes,
            atol=1e-6, err_msg=joint,
        )


@pytest.mark.parametrize("thoracic_model", [0, 1])
def test_cervical_lordosis_distributes_postural_rotation(thoracic_model):
    model = Path(__file__).parents[1] / "Thoracic" / "test_trunk_load_pos.any"
    trunk = "Main.HumanModel.BodyModel.Trunk."
    alignment = trunk + "Data.AlignmentParameters.CervicalLordosis."
    t1 = trunk + "Segments.T1Seg.Superior.ICR.deZee.Postural.ARel"
    c7 = trunk + "Segments.C7Seg.Inferior.ICR.deZee.Postural.ARel"
    c1 = trunk + "Segments.C1Seg.Superior.ICR.deZee.Postural.ARel"
    c7_position = trunk + "Segments.C7Seg.Inferior.ICR.deZee.Postural.sRel"
    c1_position = trunk + "Segments.C1Seg.Superior.ICR.deZee.Postural.sRel"
    definitions = {
        "TEST_NAME": '"test_cervical_lordosis"',
        "TEST_CUSTOM_SCALING": "0",
        "BM_TRUNK_THORACIC_MODEL": str(thoracic_model),
        "BM_TRUNK_CAVITY_MODEL": "0",
    }
    macros = [
        [
            mc.Load(model, defs=definitions),
            mc.Dump(alignment + "ScaledBeforeAlignment.Value"),
            mc.Dump(t1), mc.Dump(c7), mc.Dump(c1),
            mc.Dump(c7_position), mc.Dump(c1_position),
        ],
        [
            mc.Load(model, defs=definitions),
            mc.SetValue(alignment + "userValue", 25),
            mc.UpdateValues(),
            mc.Dump(alignment + "deltaValueRadPerLevel"),
            mc.Dump(t1), mc.Dump(c7), mc.Dump(c1),
            mc.Dump(c7_position), mc.Dump(c1_position),
        ],
    ]
    default, aligned = AnyPyProcess(
        num_processes=2, anybodycon_path=pytest.anytest.ams_path
    ).start_macro(macros)
    for result in (default, aligned):
        assert "ERROR" not in result, result.get("ERROR")

    correction = math.radians(25 - default[alignment + "ScaledBeforeAlignment.Value"])
    assert aligned[alignment + "deltaValueRadPerLevel"] == pytest.approx(correction / 7)
    np.testing.assert_allclose(default[c7], default[t1])
    np.testing.assert_allclose(default[c1], default[t1])
    np.testing.assert_allclose(aligned[t1], default[t1])
    np.testing.assert_allclose(aligned[c7_position], default[c7_position])
    np.testing.assert_allclose(aligned[c1_position], default[c1_position])
    for frame, levels in ((c7, 1), (c1, 7)):
        angle = -levels * correction / 7
        expected = np.array([
            [math.cos(angle), -math.sin(angle), 0],
            [math.sin(angle), math.cos(angle), 0],
            [0, 0, 1],
        ])
        np.testing.assert_allclose(
            np.asarray(aligned[t1]).T @ np.asarray(aligned[frame]),
            expected,
            atol=1e-8,
        )
