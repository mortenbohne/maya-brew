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


@pytest.fixture
def translate_path():
    import maya.cmds as cmds

    return cmds.polyCube(name="casting_cube")[0] + ".translate"


@pytest.mark.parametrize(
    "expected_class_name",
    ["Numeric3DoubleAttribute", "NumericAttribute", "Attribute"],
    ids=["exact", "family", "root"],
)
def test_cast_accepts_expected_type_and_broader_classes(
    translate_path, expected_class_name
):
    from maya_brew.attributes import attribute_types
    from maya_brew.attributes.casting import cast

    expected_type = getattr(attribute_types, expected_class_name)

    attribute = cast(translate_path, expected_type)

    assert type(attribute) is attribute_types.Numeric3DoubleAttribute


def test_cast_accepts_handwritten_extension_as_expected_type(translate_path):
    from maya_brew.attributes._foundation import attribute_extensions
    from maya_brew.attributes.casting import cast

    attribute = cast(translate_path, attribute_extensions.Numeric3DoubleAttribute)

    assert attribute.get() == (0.0, 0.0, 0.0)


def test_cast_rejects_unexpected_type(translate_path):
    from maya_brew.attributes.attribute_types import NumericDoubleAttribute
    from maya_brew.attributes.casting import cast
    from maya_brew.exceptions import AttributeCastingException, MayaBrewAttributeError

    with pytest.raises(
        AttributeCastingException,
        match="Expected NumericDoubleAttribute for .*translate.*got Numeric3DoubleAttribute",
    ) as raised:
        cast(translate_path, NumericDoubleAttribute)

    assert isinstance(raised.value, MayaBrewAttributeError)
