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

