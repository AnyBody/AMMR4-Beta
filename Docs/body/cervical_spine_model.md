# The Cervical Spine Model

The cervical spine model is the neck of the human model. It is always present
when the human model is used.

The cervical spine model contains **7 vertebrae** with 3 DoF spherical
joints from T1 to C2, a 1 DoF joint between C2 and skull and **136 muscle
fascicles**. The center of rotations is based on Amevo et al. 1991.

The cervical spine model is part of the Trunk model, and the segments,
joints and kinematics are therefore included by default.

The segments of the cervical spine model are always present, but the muscles are
not enabled by default. 

## Segment structure

The C1-C7 vertebrae and the skull use the shared trunk segment template for
their common segment structure. Each vertebra retains its own cervical
joint-center frames, facet or endplate orientation, and muscle attachment nodes.
The template positions cervical postural frames using the joint-center model
parameters; their anatomical frames use superior articular facets on C1-C2 and
endplate landmarks on C3-C7. The skull
retains its separate head scaling, anatomical frame, inertia, and head-specific
landmarks within its template instantiation.
Matrix-based cervical inertia uses the corresponding vertebra's mass under
`StandardParameters.Cervical`, including `C6Mass` for C6.

Each vertebra exposes `Superior` and `Inferior` endplate and `ICR.deZee`
joint-center frames. The name is shared with the lumbar frames, but the
cervical superior positions use cervical joint-center data; inferior postural
frames inherit the corresponding caudal neighbor's superior joint-center
position. C1-C2 use their superior
articular facets as a surrogate for the superior
endplate; C3-C6 use uncinate process landmarks as temporary lateral endplate
surrogates, while C7 has lateral endplate landmarks. The postural orientations
propagate from T1, so `CervicalLordosis.userValue` can
adjust their sagittal alignment without moving the joint-center landmarks.
Because the
dataset has no measured inferior endplate landmarks for C1-C7, the inferior
footprint is an approximation: in the unscaled model parameters, the superior
footprint is translated from the cranial to the caudal joint center. Like the
other trunk endplate landmarks, these positions are then scaled by the segment
transform. With nonlinear or differing region-specific scaling, the scaled
inferior footprint may not be an exact translation of the scaled superior
footprint or coincide with the inherited inferior postural frame. These derived
frames serve directly as the joint endpoints and anatomical reaction frames.
All seven segments expose
`SuperiorEndplateNodeR/L`; on C3-C6, the original
`UncinateProcessNodeR/L` names remain available as references to those
temporary lateral surrogates.

The C1-C7 vertebrae and skull derive their segment origins from the
`CaudalNode` and `CranialNode` of the joint connecting each segment to its
caudal neighbor, matching the other trunk segments. Each cervical joint
exposes these two endpoint references.
The C0-C1 through C7-T1 joints use the same intervertebral joint template as
the lumbar and thoracic joints. Cervical rotations use caudal-first
postural-frame ordering, while reaction forces use the caudal anatomical frame;
in rigid-thorax models the C7-T1 reaction belongs to the thorax segment.
The cervical intervertebral `rotAnatomical` flexion sign is opposite to the
former cranial-first convention. Disc-curve selection uses the physical
flexion/extension direction and the same left/right bending direction as the
lumbar region, while restoring moments still use the original joint angles.
C0-C1 remains revolute and uses the skull's `C0C1JntNode` as an explicit
cranial frame because the skull has no intervertebral ICR.

At the T1-C7 and C1-skull transitions, each neighboring segment supplies its
own joint frame. The T1-side frame is part of the thoracic segment, while the
C7-side frame is on C7; likewise, C1 supplies a postural frame and the skull
retains its `C0C1JntNode`. Cervical joint identifiers follow the
cranial-to-caudal order used by lumbar joints: `C0C1`, `C1C2`, `C2C3`,
`C3C4`, `C4C5`, `C5C6`, `C6C7`, and `C7T1`. External references to the
previous caudal-to-cranial names must be updated.

:::{note}
Some of the neck muscles are defined by the shoulder
model, so the muscles of the cervical spine model can only be enbled when both
arms with muscles are present.
:::

```{raw} html
<video width="49%" style="display:block; margin: 0 auto;" controls autoplay loop>
    <source src="../_static/CervicalSpine_rotating_model.mp4" type="video/mp4">
Your browser does not support the video tag.
</video>
<!--<img src="../_static/CervicalSpineCloseupBack.jpg" alt="Smiley face" width="49%">-->
```

## Example Configuration

Enabling muscles from the cervical spine model, requires that the arms
also enabled.

:::{seealso}
:class: margin
The {doc}`Trunk configuration parameters <../bm_config/trunk>` for a
full list of Trunk parmaeters.
:::

```{code-block} AnyScriptDoc
:emphasize-lines: 4

#define BM_ARM_RIGHT ON
#define BM_ARM_LEFT ON
#define BM_ARM_MUSCLE_BOTH ON
#define BM_TRUNK_CERVICAL_MUSCLES ON
```




## Resources

More details on the cervical spine can be found online at:

- Thesis: Data on which the cervical spine model, described by [Marike van der
  Horst](https://pure.tue.nl/ws/files/2084228/200211336.pdf)
- Webcast: [A detailed rigid-body cervical spine model based on inverse
  dynamics](https://www.anybodytech.com/em_publication/a-detailed-rigid-body-cervical-spine-model-based-on-inverse-dynamics/)

## References

- de Zee, M., Falla, D., Farina, D. & Rasmussen, J. (2007), "A detailed
  rigid-body cervical spine model based on inverse dynamics", Journal
  of Biomechanics, vol. 40 (2), pp. S284.
