import maya.cmds as cmds
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    query_attribute_type,
)


def test_registry_loads_native_snapshot_classes(patched_attribute_snapshot):
    from maya_brew.attributes._foundation import attribute_registry

    registry = attribute_registry.AttributeRegistry()

    for attribute_type, expected_class in patched_attribute_snapshot.TYPE_CLASSES.items():
        assert registry.get_class(attribute_type) is expected_class
        assert registry.get_class(attribute_type) is expected_class


def test_registry_class_wraps_native_plug(patched_attribute_snapshot, non_dag_plug):
    from maya_brew.attributes._foundation import attribute_registry

    registry = attribute_registry.AttributeRegistry()
    attribute_type = query_attribute_type(non_dag_plug)

    wrapper = registry.get_class(attribute_type)
    attribute = wrapper(non_dag_plug)

    assert type(attribute) is patched_attribute_snapshot.TYPE_CLASSES[attribute_type]
    assert attribute._attribute_type == attribute_type
    assert attribute.plug.name() == non_dag_plug.name()
    assert str(attribute) == non_dag_plug.name()
    assert cmds.getAttr(str(attribute)) == cmds.getAttr(non_dag_plug.name())
