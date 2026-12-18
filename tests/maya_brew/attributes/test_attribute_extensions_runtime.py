import maya.cmds as cmds
import pytest


def test_cast_common_convenience_methods(native_attribute_plugs):
    from maya_brew.attributes import cast

    float_attr = cast(native_attribute_plugs["floatValue"])
    float_attr.set(3.25)
    assert float_attr.get() == 3.25

    int_attr = cast(native_attribute_plugs["longValue"])
    int_attr.set(42)
    assert int_attr.get() == 42

    angle_attr = cast(native_attribute_plugs["angleValue"])
    angle_attr.set(15.0)
    assert angle_attr.get() == pytest.approx(15.0)

    string_attr = cast(native_attribute_plugs["stringValue"])
    string_attr.set("brew")
    assert string_attr.get() == "brew"

    enum_attr = cast(native_attribute_plugs["enumValue"])
    enum_attr.set(1)
    assert enum_attr.get() == 1


def test_cast_connect_disconnect_and_array_element():
    from maya_brew.attributes import cast

    node = cmds.createNode("network", name="cast_connect_source")
    other = cmds.createNode("network", name="cast_connect_destination")
    cmds.addAttr(node, longName="messageOut", attributeType="message")
    cmds.addAttr(other, longName="messageIn", attributeType="message")
    cmds.addAttr(node, longName="multiDouble", attributeType="double", multi=True)

    source = cast(f"{node}.messageOut")
    destination = cast(f"{other}.messageIn")

    source.connect(destination)
    assert cmds.isConnected(source.name(), destination.name())

    source.disconnect(destination)
    assert not cmds.isConnected(source.name(), destination.name())

    multi = cast(f"{node}.multiDouble")
    element = multi.element(3)
    element.set(9.5)
    assert element.name().endswith("multiDouble[3]")
    assert cmds.getAttr(element.name()) == 9.5


NUMERIC_COMPOUNDS = {
    "short2": ("Numeric2ShortAttribute", "short", (1, 2)),
    "short3": ("Numeric3ShortAttribute", "short", (1, 2, 3)),
    "long2": ("Numeric2IntAttribute", "long", (1, 2)),
    "long3": ("Numeric3IntAttribute", "long", (1, 2, 3)),
    "float2": ("Numeric2FloatAttribute", "float", (1.5, 2.5)),
    "float3": ("Numeric3FloatAttribute", "float", (1.5, 2.5, 3.5)),
    "double2": ("Numeric2DoubleAttribute", "double", (1.5, 2.5)),
    "double3": ("Numeric3DoubleAttribute", "double", (1.5, 2.5, 3.5)),
    "double4": ("Numeric4DoubleAttribute", "double", (1.5, 2.5, 3.5, 4.5)),
}


@pytest.fixture
def numeric_compound_node():
    node = cmds.createNode("network", name="numeric_compounds")
    for compound_type, (_, child_type, values) in NUMERIC_COMPOUNDS.items():
        cmds.addAttr(node, longName=compound_type, attributeType=compound_type)
        for index in range(len(values)):
            cmds.addAttr(
                node,
                longName=f"{compound_type}Child{index}",
                attributeType=child_type,
                parent=compound_type,
            )
    return node


@pytest.fixture
def matrix_node():
    node = cmds.createNode("network", name="matrix_values")
    cmds.addAttr(node, longName="numericMatrix", attributeType="matrix")
    cmds.addAttr(node, longName="floatMatrix", attributeType="fltMatrix")
    cmds.addAttr(node, longName="typedMatrix", dataType="matrix")
    return node


@pytest.fixture
def cube():
    return cmds.polyCube(name="value_cube")[0]


@pytest.mark.parametrize("compound_type", NUMERIC_COMPOUNDS)
def test_numeric_compound_round_trip(numeric_compound_node, compound_type):
    from maya_brew.attributes import cast

    class_name, _, values = NUMERIC_COMPOUNDS[compound_type]
    attribute = cast(f"{numeric_compound_node}.{compound_type}")

    attribute.set(values)

    assert type(attribute).__name__ == class_name
    assert attribute.get() == values
    assert all(type(got) is type(want) for got, want in zip(attribute.get(), values))


def test_translate_round_trip(cube):
    from maya_brew.attributes import cast

    translate = cast(f"{cube}.translate")

    translate.set((1.0, 2.0, 3.0))

    assert translate.get() == (1.0, 2.0, 3.0)
    assert cmds.getAttr(f"{cube}.translate") == [(1.0, 2.0, 3.0)]


@pytest.mark.parametrize(
    "attribute_name", ["numericMatrix", "floatMatrix", "typedMatrix"]
)
@pytest.mark.parametrize("value_kind", ["mmatrix", "sequence"])
def test_matrix_round_trip(matrix_node, attribute_name, value_kind):
    from maya_brew import OpenMaya2
    from maya_brew.attributes import cast

    scaled = OpenMaya2.MMatrix(
        [2.0 * (row == column) for row in range(4) for column in range(4)]
    )
    value = scaled if value_kind == "mmatrix" else tuple(scaled)
    attribute = cast(f"{matrix_node}.{attribute_name}")

    attribute.set(value)

    assert isinstance(attribute.get(), OpenMaya2.MMatrix)
    assert attribute.get() == scaled


def test_unset_typed_matrix_get_raises(matrix_node):
    from maya_brew.attributes import cast
    from maya_brew.exceptions import MayaBrewAttributeError

    with pytest.raises(MayaBrewAttributeError, match="holds no matrix data"):
        cast(f"{matrix_node}.typedMatrix").get()


def test_world_matrix_element_get(cube):
    from maya_brew import OpenMaya2
    from maya_brew.attributes import cast

    cmds.setAttr(f"{cube}.translate", 1.0, 2.0, 3.0)

    world_matrix = cast(f"{cube}.worldMatrix[0]").get()

    assert OpenMaya2.MTransformationMatrix(world_matrix).translation(
        OpenMaya2.MSpace.kWorld
    ) == OpenMaya2.MVector(1.0, 2.0, 3.0)


UNDO_CASES = {
    "translate": ("value_cube.translate", (1.0, 2.0, 3.0)),
    "unit": ("value_cube.translateX", 5.0),
    "boolean": ("value_cube.visibility", False),
    "int_compound": ("numeric_compounds.long2", (3, 4)),
    "matrix": (
        "matrix_values.numericMatrix",
        tuple(2.0 * (row == column) for row in range(4) for column in range(4)),
    ),
    "string": ("undo_values.stringValue", "brew"),
}


@pytest.fixture
def undo_targets(cube, numeric_compound_node, matrix_node):
    node = cmds.createNode("network", name="undo_values")
    cmds.addAttr(node, longName="stringValue", dataType="string")
    cmds.setAttr(f"{node}.stringValue", "before", type="string")


@pytest.mark.parametrize("case", UNDO_CASES)
def test_set_is_undoable(undo_targets, case):
    from maya_brew.attributes import cast

    path, value = UNDO_CASES[case]
    attribute = cast(path)
    before = attribute.get()

    attribute.set(value)
    after = attribute.get()
    cmds.undo()
    undone = attribute.get()
    cmds.redo()

    assert after != before
    assert undone == before
    assert attribute.get() == after


@pytest.fixture
def message_pair():
    source = cmds.createNode("network", name="message_source")
    destination = cmds.createNode("network", name="message_destination")
    cmds.addAttr(source, longName="messageOut", attributeType="message")
    cmds.addAttr(destination, longName="messageIn", attributeType="message")
    return f"{source}.messageOut", f"{destination}.messageIn"


@pytest.mark.parametrize("destination_kind", ["attribute", "plug", "path"])
def test_connect_and_disconnect_accept_destination_kinds(
    message_pair, destination_kind
):
    from maya_brew.attributes import cast

    source_path, destination_path = message_pair
    destination = {
        "attribute": lambda: cast(destination_path),
        "plug": lambda: cast(destination_path).plug,
        "path": lambda: destination_path,
    }[destination_kind]()
    source = cast(source_path)

    source.connect(destination)
    assert cmds.isConnected(source_path, destination_path)

    source.disconnect(destination)
    assert not cmds.isConnected(source_path, destination_path)


@pytest.fixture
def int64_path():
    from maya_brew import OpenMaya2

    # addAttr has no 64-bit integer type; the API is the only way to create one.
    node = cmds.createNode("network", name="int64_values")
    attribute = OpenMaya2.MFnNumericAttribute().create(
        "bigValue", "bigValue", OpenMaya2.MFnNumericData.kInt64, 0
    )
    selection = OpenMaya2.MSelectionList()
    selection.add(node)
    OpenMaya2.MFnDependencyNode(selection.getDependNode(0)).addAttribute(attribute)
    return f"{node}.bigValue"


@pytest.mark.parametrize("value", [5, 2**40, -(2**40)])
def test_int64_round_trip(int64_path, value):
    from maya_brew.attributes import cast

    attribute = cast(int64_path)

    attribute.set(value)

    assert type(attribute).__name__ == "NumericInt64Attribute"
    assert attribute.get() == value


@pytest.fixture
def meter_scene():
    original = cmds.currentUnit(query=True, linear=True)
    cmds.currentUnit(linear="m")
    yield
    cmds.currentUnit(linear=original)


def test_rotate_round_trips_in_ui_units(cube):
    from maya_brew.attributes import cast

    rotate = cast(f"{cube}.rotate")

    rotate.set((90.0, 45.0, 0.0))

    assert rotate.get() == pytest.approx((90.0, 45.0, 0.0))


def test_translate_round_trips_in_ui_units(cube, meter_scene):
    from maya_brew.attributes import cast

    translate = cast(f"{cube}.translate")

    translate.set((1.0, 2.0, 3.0))

    assert translate.get() == pytest.approx((1.0, 2.0, 3.0))


def test_numeric3_double_returns_vector_and_accepts_mvector(cube):
    from maya_brew import OpenMaya2
    from maya_brew.attributes import cast
    from maya_brew.datatypes import Vector

    translate = cast(f"{cube}.translate")

    translate.set(OpenMaya2.MVector(1.0, 2.0, 3.0))

    assert isinstance(translate.get(), Vector)
    assert translate.get() == (1.0, 2.0, 3.0)


def test_numeric3_double_rejects_two_values_instead_of_padding(cube):
    from maya_brew.attributes import cast

    with pytest.raises(IndexError):
        cast(f"{cube}.translate").set((1.0, 2.0))  # type: ignore[arg-type]


def test_matrix_attribute_returns_matrix(matrix_node):
    from maya_brew.attributes import cast
    from maya_brew.datatypes import Matrix

    assert isinstance(cast(f"{matrix_node}.numericMatrix").get(), Matrix)


@pytest.mark.parametrize("operation", ["get", "set"])
def test_message_attribute_holds_no_value(message_pair, operation):
    from maya_brew.attributes import cast
    from maya_brew.exceptions import MayaBrewAttributeError

    source_path, _ = message_pair
    message = cast(source_path)
    call = message.get if operation == "get" else lambda: message.set(1)

    with pytest.raises(MayaBrewAttributeError, match="holds no value"):
        call()


def test_connect_force_replaces_existing_connection(cube):
    from maya_brew.attributes import cast

    target = cmds.polyCube(name="force_target")[0]
    first = cast(f"{cube}.translateX")
    second = cast(f"{cube}.translateY")
    destination = cast(f"{target}.translateY")
    first.connect(destination)

    with pytest.raises(RuntimeError, match="already has an incoming connection"):
        second.connect(destination)
    second.connect(destination, force=True)

    assert cmds.listConnections(destination.name(), source=True, plugs=True) == [
        second.name()
    ]
