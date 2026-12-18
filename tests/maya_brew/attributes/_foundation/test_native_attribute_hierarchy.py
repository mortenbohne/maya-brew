import maya.cmds as cmds
import pytest
from maya_brew import OpenMaya2


def test_discovery_preserves_native_attribute_families():
    from maya_brew.attributes._foundation.native_attribute_hierarchy import (
        discover_attribute_families,
    )

    families = discover_attribute_families()
    native_families = {
        name: cls
        for name, cls in vars(OpenMaya2).items()
        if isinstance(cls, type) and issubclass(cls, OpenMaya2.MFnAttribute)
    }

    assert families.keys() == native_families.keys()
    for name, native_class in native_families.items():
        expected_chain = tuple(
            base.__name__
            for base in reversed(native_class.__mro__)
            if issubclass(base, OpenMaya2.MFnAttribute)
        )
        family = families[name]
        assert family.name == name
        assert family.inheritance == expected_chain
        assert family.parent == (
            expected_chain[-2] if len(expected_chain) > 1 else None
        )


@pytest.mark.parametrize(
    ("family_name", "enum_type"),
    [
        ("MFnNumericAttribute", OpenMaya2.MFnNumericData),
        ("MFnUnitAttribute", OpenMaya2.MFnUnitAttribute),
        ("MFnTypedAttribute", OpenMaya2.MFnData),
    ],
    ids=["numeric", "unit", "typed-data"],
)
def test_subtype_discovery_preserves_native_enum_values(family_name, enum_type):
    from maya_brew.attributes._foundation.native_attribute_hierarchy import (
        discover_attribute_subtypes,
    )

    inventories = discover_attribute_subtypes()
    assert inventories.keys() == {
        "MFnNumericAttribute",
        "MFnUnitAttribute",
        "MFnTypedAttribute",
    }
    subtypes = inventories[family_name]
    native_members = {
        name: value
        for name, value in vars(enum_type).items()
        if name.startswith("k")
        and isinstance(value, int)
        and name not in {"kInvalid", "kLast"}
    }

    assert subtypes.keys() == set(native_members.values())
    assert {
        name: value for value, names in subtypes.items() for name in names
    } == native_members
    for names in subtypes.values():
        assert names == tuple(sorted(names))


@pytest.mark.parametrize(
    ("name", "family", "subtype"),
    [
        ("floatValue", "MFnNumericAttribute", OpenMaya2.MFnNumericData.kFloat),
        ("longValue", "MFnNumericAttribute", OpenMaya2.MFnNumericData.kInt),
        ("angleValue", "MFnUnitAttribute", OpenMaya2.MFnUnitAttribute.kAngle),
        ("distanceValue", "MFnUnitAttribute", OpenMaya2.MFnUnitAttribute.kDistance),
        ("timeValue", "MFnUnitAttribute", OpenMaya2.MFnUnitAttribute.kTime),
        ("stringValue", "MFnTypedAttribute", OpenMaya2.MFnData.kString),
        ("doubleArrayValue", "MFnTypedAttribute", OpenMaya2.MFnData.kDoubleArray),
        ("matrixValue", "MFnTypedAttribute", OpenMaya2.MFnData.kMatrix),
        ("messageValue", "MFnMessageAttribute", None),
        ("enumValue", "MFnEnumAttribute", None),
        ("floatMatrixValue", "MFnMatrixAttribute", None),
    ],
)
def test_query_attribute_type_matches_maya(
    native_attribute_plugs, name, family, subtype
):
    from maya_brew.attributes._foundation.native_attribute_hierarchy import (
        query_attribute_type,
    )

    attribute_type = query_attribute_type(native_attribute_plugs[name])

    assert attribute_type.family == family
    assert attribute_type.subtype == subtype


def test_query_distinguishes_numeric_and_typed_double3(native_attribute_plugs):
    from maya_brew.attributes._foundation.native_attribute_hierarchy import (
        query_attribute_type,
    )

    numeric_plug = native_attribute_plugs["numericVector"]
    typed_plug = native_attribute_plugs["typedVector"]
    assert cmds.getAttr(numeric_plug.name(), type=True) == "double3"
    assert cmds.getAttr(typed_plug.name(), type=True) == "double3"
    assert numeric_plug.isCompound
    assert not typed_plug.isCompound

    numeric_type = query_attribute_type(numeric_plug)
    typed_type = query_attribute_type(typed_plug)

    assert numeric_type.family == "MFnNumericAttribute"
    assert numeric_type.subtype == OpenMaya2.MFnNumericData.k3Double
    assert typed_type.family == "MFnTypedAttribute"
    assert typed_type.subtype == OpenMaya2.MFnData.kNumeric


def test_query_keeps_multi_structure_separate_from_type(native_attribute_plugs):
    from maya_brew.attributes._foundation.native_attribute_hierarchy import (
        query_attribute_type,
    )

    array_plug = native_attribute_plugs["multiDouble"]
    element_plug = native_attribute_plugs["multiDouble[7]"]
    assert array_plug.isArray
    assert element_plug.isElement
    assert element_plug.logicalIndex() == 7

    array_type = query_attribute_type(array_plug)
    element_type = query_attribute_type(element_plug)

    assert array_type.family == "MFnNumericAttribute"
    assert array_type.subtype == OpenMaya2.MFnNumericData.kDouble
    assert element_type == array_type
