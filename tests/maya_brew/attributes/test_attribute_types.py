import pytest


def test_every_registered_class_and_alias_resolves_by_name():
    from maya_brew.attributes import attribute_types
    from maya_brew.attributes._foundation.native_attribute_hierarchy import (
        AttributeType,
        discover_attribute_subtypes,
        subtype_class_names,
    )
    from maya_brew.attributes.casting import _REGISTRY

    type_classes = _REGISTRY._type_classes
    for wrapper in type_classes.values():
        assert getattr(attribute_types, wrapper.__name__) is wrapper
    for family, subtypes in discover_attribute_subtypes().items():
        for value, aliases in subtypes.items():
            for alias in subtype_class_names(family, aliases):
                assert (
                    getattr(attribute_types, alias)
                    is type_classes[AttributeType(family, value)]
                )


def test_alias_names_match_generated_snapshot_aliases():
    from maya_brew.attributes import attribute_types

    assert attribute_types.Numeric2LongAttribute is attribute_types.Numeric2IntAttribute


def test_root_name_is_the_generated_class_not_the_extension_base():
    from maya_brew.attributes import attribute_types
    from maya_brew.attributes._foundation import attribute_extensions

    assert attribute_types.Attribute is not attribute_extensions.Attribute
    assert issubclass(attribute_types.Attribute, attribute_extensions.Attribute)


@pytest.mark.parametrize("name", ["NotAnAttributeClass", "_private"])
def test_unknown_name_raises_attribute_error(name):
    from maya_brew.attributes import attribute_types

    with pytest.raises(AttributeError):
        getattr(attribute_types, name)
