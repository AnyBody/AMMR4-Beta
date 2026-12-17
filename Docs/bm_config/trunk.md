(bm-trunk-config)=

# Trunk Parameters

```{csv-table}
:header: Name, Description
:widths: 2, 5
:quote: "'"
:file: TrunkTable.csv
```

## Thoracic vertebrae and alignment

The individual T1-T12 vertebrae in the flexible thorax and their reference
nodes in the rigid thorax share the trunk segment template. The rigid thorax
remains one mechanical segment. Each vertebral reference exposes
`Superior.Endplate` and `Inferior.Endplate` landmarks and anatomical frames,
as well as `Superior.ICR` and `Inferior.ICR` joint centers with `deZee` frames
(`PearcyBogduk` is available for lumbar segments only). Each ICR has `Postural` and `Anatomical` frames;
thoracic joints use `deZee.Postural`. For example, the T11/T12 joint uses
`Segments.T12Seg.Superior.ICR.deZee.Postural` and
`Segments.T11Seg.Inferior.ICR.deZee.Postural`.

The original thoracic joint and superior-endplate nodes at the root of each
vertebra have been replaced by these nested paths. Update references to
`TnSeg.TmTnJntNode` or `TnSeg.SuperiorEndplate*` accordingly. The T12/L1
joint also uses the T12 inferior ICR. In flexible models,
`Joints.Thorax.T12L1` refers to the same joint as `Joints.Lumbar.T12L1`.
C7/T1 uses the T1 superior ICR while retaining the existing cervical-side
node.

`Trunk.Data.AlignmentParameters.ThoracicKyphosis.userValue` specifies the
angle in degrees between the T1 superior and T12 inferior anatomical
endplates. It defaults to the scaled model's angle. A different value
distributes the sagittal postural-frame correction equally across the
twelve thoracic levels, analogous to `LumbarLordosis.userValue`.

`Trunk.Data.AlignmentParameters.CervicalLordosis.userValue` specifies the
angle in degrees between the C1 superior and T1 superior anatomical endplates.
It defaults to the scaled model's angle. A different value distributes the
sagittal postural-frame correction across the seven cervical levels, starting
from the T1 superior postural frame.
