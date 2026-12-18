import maya.cmds as cmds
import pytest
from maya_brew import attribute_types
from maya_brew.attributes import creation
from maya_brew.exceptions import MayaBrewAttributeError


@pytest.fixture
def node():
    return cmds.createNode("network", name="creation_target")


@pytest.fixture
def wrapped_node(node):
    from maya_brew.nodes.casting import cast

    return cast(node)


IDENTITY = tuple(float(row == column) for row in range(4) for column in range(4))


@pytest.mark.parametrize(
    "add, args, expected_class, value",
    [
        (creation.add_bool, (), "NumericBooleanAttribute", True),
        (creation.add_int, (), "NumericIntAttribute", 7),
        (creation.add_float, (), "NumericDoubleAttribute", 2.5),
        (creation.add_vector, (), "Numeric3DoubleAttribute", (1.0, 2.0, 3.0)),
        (creation.add_string, (), "TypedStringAttribute", "brew"),
        (creation.add_enum, (["off", "on"],), "EnumAttribute", 1),
        (creation.add_matrix, (), "MatrixAttribute", IDENTITY),
    ],
    ids=lambda item: getattr(item, "__name__", None),
)
def test_helper_returns_typed_attribute_that_round_trips(
    node, add, args, expected_class, value
):
    attribute = add(node, "created", *args)

    attribute.set(value)

    assert type(attribute) is getattr(attribute_types, expected_class)
    assert attribute.name() == f"{node}.created"
    assert attribute.get() == value


def test_add_message_returns_connectable_attribute(node):
    source = creation.add_message(node, "source")
    destination = creation.add_message(node, "destination")

    source.connect(destination)

    assert type(source) is attribute_types.MessageAttribute
    assert cmds.isConnected(source.name(), destination.name())


@pytest.mark.parametrize("add", [creation.add_int, creation.add_float])
def test_numeric_helpers_set_default_and_limits(node, add):
    add(
        node,
        "limited",
        default_value=3,
        min_value=0,
        max_value=10,
        soft_min_value=1,
        soft_max_value=5,
    )

    assert cmds.getAttr(f"{node}.limited") == 3
    assert cmds.attributeQuery("limited", node=node, range=True) == [0, 10]
    assert cmds.attributeQuery("limited", node=node, softRange=True) == [1, 5]


def test_add_bool_sets_default(node):
    assert creation.add_bool(node, "enabled", default_value=True).get() is True


def test_add_vector_creates_xyz_children_with_defaults(node):
    vector = creation.add_vector(node, "offset", default_value=(1.0, 2.0, 3.0))

    assert vector.get() == (1.0, 2.0, 3.0)
    assert cmds.attributeQuery("offset", node=node, listChildren=True) == [
        "offsetX",
        "offsetY",
        "offsetZ",
    ]


def test_add_vector_keyable_applies_to_parent_and_children(node):
    creation.add_vector(node, "offset", keyable=True)

    assert cmds.listAttr(node, keyable=True, userDefined=True) == [
        "offset",
        "offsetX",
        "offsetY",
        "offsetZ",
    ]


def test_add_vector_is_undone_in_one_step(node):
    creation.add_vector(node, "offset")

    cmds.undo()

    assert not cmds.attributeQuery("offset", node=node, exists=True)
    assert not cmds.attributeQuery("offsetX", node=node, exists=True)


@pytest.mark.parametrize(
    "options, expected_fields, default_value",
    [
        (["off", "on"], "off:on", 1),
        ({"low": 0, "high": 10}, "low:high=10", 10),
    ],
    ids=["sequence", "mapping"],
)
def test_add_enum_options_and_default(node, options, expected_fields, default_value):
    enum = creation.add_enum(node, "mode", options, default_value=default_value)

    assert cmds.attributeQuery("mode", node=node, listEnum=True) == [expected_fields]
    assert enum.get() == default_value


def test_shared_flags_map_to_maya_flags(node):
    attribute = creation.add_float(
        node,
        "weight",
        short_name="wt",
        nice_name="Blend Weight",
        keyable=True,
        hidden=True,
        readable=False,
        writable=False,
        storable=False,
        category="brew",
    )

    query = {"node": node}
    assert cmds.attributeQuery("weight", shortName=True, **query) == "wt"
    assert cmds.attributeQuery("weight", niceName=True, **query) == "Blend Weight"
    assert cmds.attributeQuery("weight", keyable=True, **query)
    assert cmds.attributeQuery("weight", hidden=True, **query)
    assert not cmds.attributeQuery("weight", writable=True, **query)
    assert not cmds.attributeQuery("weight", storable=True, **query)
    assert cmds.attributeQuery("weight", categories=True, **query) == ["brew"]
    assert not attribute.is_readable()


def test_helpers_accept_wrapped_nodes(wrapped_node):
    attribute = creation.add_float(wrapped_node, "weight")

    assert attribute.name() == f"{wrapped_node}.weight"


@pytest.mark.parametrize(
    "target, name",
    [("creation_target", "message"), ("missing_node", "weight")],
    ids=["name-clash", "missing-node"],
)
def test_failed_creation_raises_attribute_error(node, target, name):
    with pytest.raises(MayaBrewAttributeError, match=f"Cannot add attribute '{name}'"):
        creation.add_float(target, name)
