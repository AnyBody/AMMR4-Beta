from pathlib import Path

from anypytools import AnyPyProcess, macro_commands as mc
import pytest


@pytest.mark.parametrize("thoracic_model", [0, 1])
def test_xsens_t1_c7_markers_use_segment_nodes(thoracic_model):
    model = (
        Path(__file__).parents[4]
        / "Application"
        / "MocapExamples"
        / "BVH_Xsens"
        / "Subjects"
        / "S1"
        / "S01_Trial01"
        / "Main.any"
    )
    trunk = "Main.HumanModel.BodyModel.Trunk."
    caudal = trunk + "Joints.Cervical.C7T1.rotAnatomical.CaudalNode.sRel"
    cranial = trunk + "Joints.Cervical.C7T1.rotAnatomical.CranialNode.sRel"
    t1_node = trunk + "Segments.T1Seg.Superior.ICR.deZee.Postural.sRel"
    c7_node = trunk + "Segments.C7Seg.C7T1JntNode.sRel"
    result = AnyPyProcess(
        num_processes=1, anybodycon_path=pytest.anytest.ams_path
    ).start_macro([[
        mc.Load(model, defs={"BM_TRUNK_THORACIC_MODEL": str(thoracic_model)}),
        mc.Dump(caudal),
        mc.Dump(cranial),
        mc.Dump(t1_node),
        mc.Dump(c7_node),
        mc.Dump(trunk + "Segments.T1Seg.SPINE_Marker.sRel"),
        mc.Dump(trunk + "Segments.C7Seg.C7T1Jnt_Marker.sRel"),
    ]])[0]
    assert "ERROR" not in result, result.get("ERROR")
    assert result[t1_node] == pytest.approx(result[caudal])
    assert result[c7_node] == pytest.approx(result[cranial])
    assert result[trunk + "Segments.T1Seg.SPINE_Marker.sRel"] is not None
    assert result[trunk + "Segments.C7Seg.C7T1Jnt_Marker.sRel"] == pytest.approx(
        result[c7_node]
    )
