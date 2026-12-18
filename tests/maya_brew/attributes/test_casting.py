import pytest
from maya_brew import OpenMaya2
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    query_attribute_type,
)


@pytest.mark.parametrize("input_kind", ["path", "plug"])
def test_cast_returns_snapshot_classes(
    native_attribute_plugs, patched_attribute_snapshot, input_kind
):
    from maya_brew.attributes.casting import cast

    for plug in native_attribute_plugs.values():
        target = plug.name() if input_kind == "path" else plug
        attribute_type = query_attribute_type(plug)

        attribute = cast(target)

        assert (
            type(attribute) is patched_attribute_snapshot.TYPE_CLASSES[attribute_type]
        )
        assert attribute._attribute_type == attribute_type
        assert isinstance(attribute.plug, OpenMaya2.MPlug)
        assert attribute.name() == plug.name()
        assert str(attribute) == plug.name()
        assert attribute.plug.isArray == plug.isArray
        assert attribute.plug.isElement == plug.isElement


def test_cast_is_exported_from_attributes():
    from maya_brew import attributes
    from maya_brew.attributes.casting import cast

    assert attributes.cast is cast
