import maya.cmds as maya_cmds

from maya_brew.attributes import cast


def test_attribute_connection_commands_accept_casted_attributes():
    from maya_brew.command_wrapper import connectAttr, disconnectAttr, isConnected

    source_node = maya_cmds.createNode("network", name="source_network")
    destination_node = maya_cmds.createNode("network", name="destination_network")
    maya_cmds.addAttr(source_node, longName="outMessage", attributeType="message")
    maya_cmds.addAttr(destination_node, longName="inMessage", attributeType="message")

    source = cast(f"{source_node}.outMessage")
    destination = cast(f"{destination_node}.inMessage")

    connectAttr(source, destination)
    assert isConnected(source, destination)

    disconnectAttr(source, destination)
    assert not isConnected(source, destination)

