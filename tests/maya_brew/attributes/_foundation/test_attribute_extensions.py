import importlib

import maya.cmds as cmds
import pytest
from maya_brew import OpenMaya2
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    AttributeType,
    discover_attribute_families,
    discover_attribute_subtypes,
)
from tools.attribute_hierarchy.generate import generate_attribute_files


@pytest.fixture
def load_generated_attributes(temporary_package_loader):
    package_name = "brew_attribute_extensions_test"

    def load():
        artifacts = generate_attribute_files(
            discover_attribute_families(), discover_attribute_subtypes()
        )
        temporary_package_loader(package_name, artifacts)
        classes = importlib.import_module(f"{package_name}.classes")
        constants = importlib.import_module(f"{package_name}.constants")
        return classes, constants.TYPE_CLASSES, artifacts

    return load


@pytest.fixture
def generated_attributes(load_generated_attributes):
    classes, _, _ = load_generated_attributes()
    return classes


@pytest.fixture
def indexed_child_plug():
    node = cmds.createNode("plusMinusAverage", name="generated_attribute_indexed")
    path = node + ".input3D[7].input3Dx"
    cmds.setAttr(path, 2.5)
    selection = OpenMaya2.MSelectionList()
    selection.add(path)
    return selection.getPlug(0)


@pytest.mark.parametrize("input_kind", ["plug", "path"])
def test_generated_attribute_binds_native_plug(
    generated_attributes, non_dag_plug, input_kind
):
    target = non_dag_plug if input_kind == "plug" else non_dag_plug.name()

    attribute = generated_attributes.NumericFloatAttribute(target)

    assert type(attribute) is generated_attributes.NumericFloatAttribute
    assert isinstance(attribute.plug, OpenMaya2.MPlug)
    assert attribute.plug.name() == non_dag_plug.name()
    assert attribute.name() == non_dag_plug.name()
    assert str(attribute) == non_dag_plug.name()


def test_generated_attribute_preserves_indexed_child(
    generated_attributes, indexed_child_plug
):
    attribute = generated_attributes.NumericFloatAttribute(indexed_child_plug.name())

    assert attribute.plug.parent().logicalIndex() == 7
    assert attribute.name() == indexed_child_plug.name()
    assert cmds.getAttr(str(attribute)) == 2.5


def test_generated_attribute_tracks_native_rename(generated_attributes, non_dag_plug):
    attribute = generated_attributes.NumericFloatAttribute(non_dag_plug)
    node_name = OpenMaya2.MFnDependencyNode(non_dag_plug.node()).name()

    renamed = cmds.rename(node_name, "renamed_generated_attribute")

    assert attribute.name() == f"{renamed}.input1X"
    assert str(attribute) == non_dag_plug.name()


def test_handwritten_extension_is_used_by_runtime_and_stub(
    load_generated_attributes, non_dag_plug, monkeypatch
):
    from maya_brew.attributes._foundation import attribute_extensions

    class NumericFloatAttribute(attribute_extensions.Attribute):
        def native_value(self):
            return cmds.getAttr(self.name())

    monkeypatch.setattr(
        attribute_extensions,
        "NumericFloatAttribute",
        NumericFloatAttribute,
        raising=False,
    )
    classes, type_classes, artifacts = load_generated_attributes()

    attribute = classes.NumericFloatAttribute(non_dag_plug)

    assert isinstance(attribute, NumericFloatAttribute)
    assert isinstance(attribute, classes.NumericAttribute)
    assert attribute.native_value() == cmds.getAttr(non_dag_plug.name())
    key = AttributeType("MFnNumericAttribute", OpenMaya2.MFnNumericData.kFloat)
    assert type_classes[key] is type(attribute)

    stub_namespace = {}
    exec(compile(artifacts["classes.pyi"], "classes.pyi", "exec"), stub_namespace)
    assert issubclass(stub_namespace["NumericFloatAttribute"], NumericFloatAttribute)


@pytest.fixture
def path_targets():
    cmds.createNode("network", name="path_network")
    cmds.polyCube(name="path_cube")


@pytest.mark.parametrize(
    "path",
    [
        "path_network",
        "path_network.",
        "path_cube",
        "path_network.doesNotExist",
        "missingNode.translateX",
    ],
)
def test_unresolvable_path_raises_attribute_error(path_targets, path):
    from maya_brew.attributes._foundation.attribute_extensions import Attribute
    from maya_brew.exceptions import MayaBrewAttributeError

    with pytest.raises(MayaBrewAttributeError, match=repr(path).replace(".", r"\.")):
        Attribute(path)


@pytest.mark.parametrize(
    "path", ["path_cube.rotatePivot", "path_network.message", "path_cube.translateX"]
)
def test_resolvable_path_binds_plug(path_targets, path):
    from maya_brew.attributes._foundation.attribute_extensions import Attribute

    assert Attribute(path).name() == path


@pytest.fixture
def owner_targets():
    group = cmds.group(empty=True, name="owner_group")
    child = cmds.polyCube(name="owner_cube")[0]
    cmds.parent(child, group)
    # A second cube with the same short name makes the DAG path ambiguous.
    cmds.polyCube(name="owner_cube")
    network = cmds.createNode("network", name="owner_network")
    cmds.addAttr(network, longName="unreadable", attributeType="double", readable=False)


@pytest.mark.parametrize(
    "path, expected_type, expected_name",
    [
        ("|owner_group|owner_cube.translateX", "Transform", "|owner_group|owner_cube"),
        (
            "|owner_group|owner_cube|owner_cubeShape.visibility",
            "Mesh",
            "|owner_group|owner_cube|owner_cubeShape",
        ),
        ("owner_network.message", "Network", "owner_network"),
    ],
)
def test_node_returns_wrapped_owner(owner_targets, path, expected_type, expected_name):
    from maya_brew.attributes import cast

    owner = cast(path).node()

    assert type(owner).__name__ == expected_type
    assert str(owner) == expected_name


def test_is_readable(owner_targets):
    from maya_brew.attributes import cast

    assert cast("owner_network.message").is_readable()
    assert not cast("owner_network.unreadable").is_readable()
