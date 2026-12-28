# Updating from AMMR 3

Models created in earlier versions of AnyBody may need to be updated to work with
AnyBody 8.1 and the new model repository (AMMR 4.0).

This document outlines important changes which may break
older models or change results.

<!-- :::{tip} 

See the last part of this document for a list of concrete errors and deprecation
warnings and how to fix them. 

::: -->

## Model changes

### Default pelvis

The default pelvis morphology is now the one from the trunk model, as oposed to
the pelvis belonging to whatever leg model has been selected. This was done to
get a consistent trunk model and considering all the recent improvements to the
trunk. This option can be controlled with:

```AnyScriptDoc
#define BM_LEG_TRUNK_INTERFACE _MORPH_LEG_TO_TRUNK_
```

In practice, this means that the morphology of the leg pelvis is moprhed to
match the Trunk pelvis. Using `_MORPH_TRUNK_TO_LEG_` instead will revert to the
old behaviour.

### Trunk changes

The trunk model in AMMR 4.0 is completly new, and many parts of the model structure has changed.

For the flexible thorax, `BM_COMPATIBILITY_BODYMODEL_STRUCTURE` selects
one sagittal rhythm driver when the thoracic rhythm is on:

- `OFF` (default): Use `Trunk.Joints.Thorax.FlexionRhythmDriver`.
  To migrate custom extension-based coefficients, exchange the values of
  `RhythmCoefficients` and `RhythmCoefficientsNegative`. Keep the order of
  the joints in each vector.
- `ON`: Use `Trunk.Joints.Thorax.ExtensionRhythmDriver`. Keep the original
  coefficient sets. The input is positive for extension.

Use `Trunk.Joints.Thorax.SagittalRhythmDriver` to set weights or reactions
in both modes. This reference points to the active driver.

Muscle and ligament attachment and via nodes on trunk segments are grouped under
`Segments.<Segment>.Nodes`. Sided nodes are under `Nodes.Right` or `Nodes.Left`;
for example, `Segments.PelvisSeg.MultifidusLumborumtL1ICNodeR` is now
`Segments.PelvisSeg.Nodes.Right.MultifidusLumborumtL1ICNodeR`.
Most anatomical landmarks (including pelvis `Right.ASIS` and `Left.PSIS`), joint
nodes, and general-purpose reference frames remain at their original paths.
Muscle-specific nodes on abdominal helper segments (such as the buckle and
layer segments) follow the same `Nodes` convention.
Update references to these muscle and ligament nodes in application models.
There are no aliases for the old paths.

For L1 to L5, use `Nodes.Contacts.Buckle`, `Nodes.Contacts.Right`, and
`Nodes.Contacts.Left`. For example, change `L3Seg.L3RContactNode` to
`L3Seg.Nodes.Contacts.Right`.

For C3 to C7, replace `SuperiorEndplateAnteriorNode`, `SuperiorEndplatePosteriorNode`,
`SuperiorEndplateNodeR`, and `SuperiorEndplateNodeL` with `Superior.Endplate.AnteriorNode`,
`Superior.Endplate.PosteriorNode`, `Superior.Endplate.RightNode`, and
`Superior.Endplate.LeftNode`, respectively. The positions are unchanged.
The new nodes use the endplate axes instead of the segment axes.
The C3 to C6 uncinate process references also use the endplate axes.

Set `BM_COMPATIBILITY_BODYMODEL_STRUCTURE` to `ON` to restore the old lumbar
contact paths and the old cervical endplate nodes with segment axes.

::: {warning}
These postural changes will affect older applications. Especially, in models
where trunk joint angles are driven directly and in models where a driver is applied directly on the pelvis segmental reference frame.
:::

### Muscle groups in the model tree

Muscles elements are now grouped into folders representing the physiological muscles.

References to their old locations may there break. You can enable backwards compatibility by setting:

```AnyScriptDoc
#define BM_COMPATIBILITY_MUSCLE_STRUCTURE ON
```

This add the old strucuture in addition to the new one, and should make it easier to update the model.

### BodyModel folder restructure

The folder names and structure of the whole body model has been streamlined.
e.g. `Main.HumanModel.BodyModel.Right.ShoulderArm.Seg -> Main.HumanModel.BodyModel.Right.ShoulderArm.Segments`

This means that references to the old folder names may break.
You can enable the old names and locations by setting

```AnyScriptDoc
#define BM_COMPATIBILITY_BODYMODEL_STRUCTURE ON
```

This will re-create the old folders as references to the new ones and ease the transition
to use the new structure.

Examples of folders renamed are:

- `Seg` -> `Segments`
- `Jnt` -> `Joints`
- `Mus` -> `Muscles`

Some folders have also been moved to another location. Examples are:

- `ModelParameters`-> `Data.unscaled.ModelParameters`
- `StandardParameters` -> `Data.unscaled.StandardParameters`

Troughout the bodymodel a lot of reference objects have been removed to make the Model Tree view focus more on the most relevant model objects and not references only used for convienient development.

### MoCap models

The metatarsal joint nodes in the TLEM foot model have been updated to be at the joint
centers instead of the contact between the metatarsals and proximal phalanges. This will
affect MoCap models where foot markers, for example RTOE or RMT5, are located relative to
the metatarsal joint nodes using the option `PlaceMarkerAt`. The `sRelOpt` parameter for
such markers must be updated in the marker protocol.

## Load time errors

:::{dropdown}  `'MoCapMarkerFrameAMMR24'  :  Unresolved object`

```
ERROR(SCR.PRS9) :   "MarkerProtocol.any(###)"  :     Defined at :   "MarkerProtocol.any(###)"  :   'MoCapMarkerFrameAMMR24'  :  Unresolved object
```

The `MoCapMarkerFrameAMMR24` have been removed in AMMR4. Remove the argument completely or change it to `ScalingNode`(default). Please see the {anylink-file}`marker protocol <Application/MocapExamples/Plug-in-gait_Simple/Setup/MarkerProtocol.any>` in the gallery models for examples on how to define markers at different bony landmarks.  

:::

:::{dropdown}  `'HeelContactNode'  :  Unresolved object`

```
ERROR(SCR.PRS9) :   "C:\####\GroundDrivers.any(7)"  :   'HeelContactNode'  :  Unresolved object
```

This node has been renamed to `HeelContactNodeLow` in the new GM foot model, and is
now located under different sub-frame, to ensure the model has the same
structure regardless of how detailed the foot model is. This particular error
can be fixed by changing `HeelContactNode` -> `Calcaneus.HeelContactNodeLow`.
See the {ref}`section on foot model errors <Foot Unresolved Objects>`

:::

(Foot Unresolved Objects)=

### Foot model errors

The default foot model for the TLEM leg is now changed to the rigid variant of the
{ref}`GM foot model <GM Foot Model>` instead of the default TLEM foot. This is done to
make use of the more detailed dataset available in the GM foot model. This change might
lead to `Unresolved object` errors for objects referring to objects within the foot model.
These can be resolved by including the name of the intrinsic foot segment in the path. For
example, the unresolved MetatarsalJoint1Node node on the foot:

```AnyScriptDoc
AnyRefNode &MyNode = .Foot.MetatarsalJoint1Node;
```

can be resolved by inserting the intrinsic Metatarsal1 foot segment in the path:

```AnyScriptDoc
AnyRefNode &MyNode = .Foot.Metatarsal1.MetatarsalJoint1Node;
```

Similar errors can be expected for the following:

* `HeelContactNode` -> `Calcaneus.HeelContactNodeLow`
* `ToeLateralContactNode` -> `ProximalPhalange5.ToeLateralContactNode`
* `ToeMedialContactNode` -> `ProximalPhalange1.ToeMedialContactNode`
* `ToeJoint` -> `Metatarsal1.ToeJoint`

It is advised to always construct pointers to foot segment objects using the intrinsic foot segment.
See {ref}`usage of GM foot model <GM foot model usage>` for more info.

If you would like to work with the TLEM foot model, it can be selected by the following
BM Statement:

```AnyScriptDoc
#define BM_FOOT_MODEL _FOOT_MODEL_LEG_FOOT_
```  

## Deprecation warnings
