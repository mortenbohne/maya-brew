# maya-brew

> **Status: Pre-Alpha** – Interfaces are experimental and may change without notice. Pin exact versions if using in
> automation.

What you need after a long day of wrestling with Maya Python.

[![Super-Linter](https://github.com/mortenbohne/maya-brew/actions/workflows/linter.yml/badge.svg)](https://github.com/marketplace/actions/super-linter)

---

## Overview

`maya-brew` aims to provide safer, more structured interaction patterns when scripting or tooling inside Autodesk Maya.

Goals:

- Reduce foot‑guns when using Python inside Maya
- Offer utilities that behave well with Maya’s quirks

## Background

`maya-brew` draws inspiration from some of the ergonomic goals that motivated
[PyMEL](https://github.com/LumaPictures/pymel): making Maya’s Python interface feel more “Pythonic,” safer, and more
discoverable. PyMEL historically provided rich object wrappers around nodes, attributes, and other scene elements;
for many workflows this improved readability and reduced boilerplate.

However, over time several practical factors led to the decision to start a lightweight alternative instead of
extending PyMEL itself:

- Scope & Complexity: PyMEL’s dynamic wrapping and layered abstractions can introduce startup overhead, indirection, and
  occasional debugging friction.
- Historical Churn: A long evolution, multiple contributors, and some legacy design choices make selective modernization
  non‑trivial.
- Maintenance & Momentum: While still usable, PyMEL no longer appears to have the same pace of active development or
  broad community push it once did.
- Adoption Fit: Many pipelines only need a thin set of safety/ergonomic helpers—not a full object layer over
  `maya.cmds`.

### Acknowledgment

PyMEL significantly influenced how many technical artists approach Maya scripting, and this project stands on that
conceptual foundation. `maya-brew` simply narrows the focus: take the useful ergonomic ideas, shed the heavy wrapping,
and keep to the canonical APIs.

## Native node wrappers

User-facing exceptions are defined in `maya_brew.exceptions`. Catch specific
failures such as `NoMatchingNodes`, broader categories such as
`NodeCastingException`, or `MayaBrewException` for all library-defined errors.

Python node classes follow Maya's node-type inheritance, including intermediate
ancestors. `create` makes a new node of a concrete class, passing extra
keywords to `createNode`; abstract classes such as `DagNode` raise
`AbstractNodeCreationError`. `cast` selects the exact native class for an
existing node; direct constructors remain explicit.

```python
import maya_brew as mb
from maya_brew.nodes.casting import cast

group = mb.node_types.Transform.create("group")
child = mb.node_types.Transform.create("child", parent=group)  # createNode flags
cube, history = mb.cmds.polyCube(name="cube")  # wrapped commands return nodes too

node = cast("child")
assert isinstance(node, mb.node_types.Transform)

transform = cast("child", mb.node_types.Transform)  # Typed and checked as Transform
```

### Attributes

Attribute classes are generated per Maya version, like node classes.
`node.attributes` groups attribute operations under `maya.cmds`/PyMEL names.
Matrix and 3-double values come back as `mb.datatypes.Matrix`/`Vector`:
immutable OpenMaya subclasses that compare and hash like tuples.

```python
import maya_brew as mb

cube = mb.node_types.Transform.create("cube")

translate = cube.attributes("translate", mb.attribute_types.Numeric3DoubleAttribute)
translate.set((1.0, 2.0, 3.0))
translate.get() == (1.0, 2.0, 3.0)  # True

weight = cube.attributes.add_float("weight", default_value=1.0, keyable=True)
cube.attributes.has_attr("weight")  # True
doubles = cube.attributes.list_attr(mb.attribute_types.NumericDoubleAttribute)

cube.at.visibility  # quick, untyped access
```

### Command wrappers

`maya_brew.cmds` provides typed wrappers around selected `maya.cmds` commands.
Wrapper docstrings describe differences from Maya's behavior. Use `maya.cmds`
directly for commands that are not yet wrapped.

Currently wrapped commands:

- `ambientLight`
- `blendShape`
- `cluster`
- `circle`
- `cone`
- `connectJoint`
- `CreateJiggleDeformer`
- `createNode`
- `CreateWrap`
- `cylinder`
- `deltaMush`
- `deformer`
- `directionalLight`
- `flexor`
- `ikHandle`
- `ikHandleDisplayScale`
- `ikSolver`
- `ikSystemInfo`
- `insertJoint`
- `joint`
- `jointDisplayScale`
- `lattice`
- `ls`
- `mirrorJoint`
- `nonLinear`
- `nurbsCube`
- `nurbsPlane`
- `nurbsSquare`
- `pointLight`
- `polyCone`
- `polyCube`
- `polyCylinder`
- `polyHelix`
- `polyPipe`
- `polyPlane`
- `polyPlatonicSolid`
- `polyPrimitive`
- `polyPrism`
- `polyPyramid`
- `polySphere`
- `polyTorus`
- `proximityWrap`
- `removeJoint`
- `sculpt`
- `skinCluster`
- `softMod`
- `spaceLocator`
- `sphere`
- `spotLight`
- `tension`
- `textureDeformer`
- `torus`
- `wire`
- `wrinkle`

Regenerate wrappers and stubs with:

```bash
mayapy -m tools.generate
```

This command inspects the current Maya runtime, regenerates versioned node
hierarchy snapshots, and regenerates command wrapper runtime/stub files from
Maya help + tool metadata.

Generation internals and design notes live in docstrings under `tools/`.

### Generated hierarchies

Offline generation infrastructure lives in `tools/node_hierarchy`, outside the
installed runtime package. Its versioned outputs live exclusively in
`src/maya_brew/nodes/_generated/maya_<version>`:

| Artifact       | Purpose                                                     |
| -------------- | ----------------------------------------------------------- |
| `classes.py`   | Explicit, importable native classes                         |
| `constants.py` | `TYPE_CLASSES` mapping from Maya names to generated classes |

The runtime selects generated classes by Maya's major version, with runtime
fallback for missing releases or types.
