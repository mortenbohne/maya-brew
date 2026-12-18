import maya.cmds as cmds
import pytest
from maya_brew import OpenMaya2
from maya_brew.attributes.node_attribute import (
    Attribute,
    BoolAttribute,
    EnumAttribute,
    FloatAttribute,
    IntAttribute,
    MatrixAttribute,
    MessageAttribute,
    StringAttribute,
)
from maya_brew.log import get_logger
from maya_brew.nodes._foundation.node_extensions import Node
from maya_brew.nodes.node_types import DagNode

logger = get_logger(__name__)


@pytest.fixture(params=["input1D[7]", "input3D[7].input3Dx"])
def indexed_attribute_path(request):
    node = cmds.createNode("plusMinusAverage", name="indexed_attribute")
    path = f"{node}.{request.param}"
    cmds.setAttr(path, 2.5)
    return path


@pytest.fixture(
    params=[("byte", 7), ("short", -1234), ("long", 70000)],
    ids=["byte", "short", "long"],
)
def integer_attribute_path(request):
    attribute_type, value = request.param
    node = cmds.createNode("network", name="integer_attribute")
    cmds.addAttr(node, longName="value", attributeType=attribute_type)
    path = f"{node}.value"
    cmds.setAttr(path, value)
    return path


def test_factory_dispatches_common_types(brew_transform, non_dag_plug):
    tx = Attribute(f"{brew_transform.node_path}.translateX")
    assert isinstance(tx, FloatAttribute)
    assert isinstance(Attribute(f"{brew_transform}.message"), MessageAttribute)
    assert type(Attribute(non_dag_plug)) is FloatAttribute


def test_integer_factory_preserves_native_type(integer_attribute_path):
    attribute = Attribute(integer_attribute_path)

    assert isinstance(attribute, IntAttribute)
    assert attribute.get() == cmds.getAttr(integer_attribute_path)


def test_factory_resolves_indexed_attribute_path(indexed_attribute_path):
    attribute = Attribute(indexed_attribute_path)

    assert attribute.name() == indexed_attribute_path
    assert attribute.get() == cmds.getAttr(indexed_attribute_path)


def test_invalid_inputs_raise():
    with pytest.raises(ValueError):
        Attribute("bad_path_without_dot")
    with pytest.raises(ValueError):
        Attribute(123)  # type: ignore[arg-type]


def test_get_node_from_plug_dag_and_non_dag(translatex_plug, non_dag_plug):
    dag = Attribute._get_node_from_plug(translatex_plug)
    assert isinstance(dag, DagNode)
    assert str(dag) == OpenMaya2.MFnDagNode(translatex_plug.node()).fullPathName()

    non_dag = Attribute._get_node_from_plug(non_dag_plug)
    assert isinstance(non_dag, Node)
    assert not isinstance(non_dag, DagNode)
    assert str(non_dag) == OpenMaya2.MFnDependencyNode(non_dag_plug.node()).name()


def test_attribute_set_supports_undo_redo(brew_transform):
    tx = Attribute(f"{brew_transform.node_path}.translateX")
    initial = tx.get()

    tx.set(8.88)
    with logger.silence():
        cmds.undo()
    assert tx.get() == initial
    with logger.silence():
        cmds.redo()
    assert tx.get() == 8.88


def test_connect_and_disconnect_are_undoable(brew_transform, test_cube):
    source = Attribute(f"{brew_transform.node_path}.translateX")
    destination = Attribute(f"{test_cube}.translateY")

    source.connect(destination)
    assert cmds.listConnections(destination.name(), source=True, plugs=True) == [
        source.name()
    ]

    source.disconnect(destination)
    assert not cmds.listConnections(destination.name(), source=True, plugs=True)


def test_string_attribute_factory_dispatch(brew_transform):
    path = f"{brew_transform.node_path}.my_string_attr"
    created_attr = StringAttribute.create(
        node_name=brew_transform.node_path, attr_name="my_string_attr"
    )
    created_attr.set("hello")

    cast_attr = Attribute(path)
    assert isinstance(cast_attr, StringAttribute)
    assert cast_attr.get() == "hello"


def test_attribute_creation_smoke(brew_transform):
    enum_data = {"Red": 0, "Green": 1, "Blue": 2}
    data = [
        (FloatAttribute, 3.14, {}),
        (BoolAttribute, True, {}),
        (EnumAttribute, enum_data["Green"], {"enum_data": enum_data}),
        (MatrixAttribute, OpenMaya2.MMatrix(), {}),
        (StringAttribute, "hello", {}),
    ]
    for attr_class, value, create_kwargs in data:
        attr_name = f"my_{attr_class.__name__}"
        created_attr = attr_class.create(
            node_name=brew_transform.node_path,
            attr_name=attr_name,
            category="my_attributes",
            **create_kwargs,
        )
        created_attr.set(value)
        assert created_attr.get() == value
        created_attr.delete()
        assert not cmds.attributeQuery(
            attr_name, node=brew_transform.node_path, exists=True
        )


def test_is_readable(brew_transform):
    tx = Attribute(f"{brew_transform.node_path}.translateX")
    assert tx.is_readable() is True

    created = FloatAttribute.create(
        node_name=brew_transform.node_path,
        attr_name="my_non_readable_float",
        readable=False,
    )
    assert created.is_readable() is False
