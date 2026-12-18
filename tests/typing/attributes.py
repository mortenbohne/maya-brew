from typing import Any, assert_type

from maya_brew import OpenMaya2
from maya_brew.attributes import cast
from maya_brew.attributes._foundation.attribute_extensions import (
    Attribute as AttributeBase,
)
from maya_brew.attributes.attribute_types import (
    EnumAttribute,
    MatrixAttribute,
    Numeric2IntAttribute,
    Numeric2LongAttribute,
    Numeric3DoubleAttribute,
    NumericAttribute,
    NumericBooleanAttribute,
    NumericDoubleAttribute,
    TypedMatrixAttribute,
    TypedStringAttribute,
    UnitDistanceAttribute,
)
from maya_brew.nodes._foundation.node_extensions import Node


def check_cast(plug: OpenMaya2.MPlug) -> None:
    assert_type(cast("pCube1.translate"), AttributeBase)
    assert_type(cast(plug), AttributeBase)
    assert_type(
        cast("pCube1.translate", Numeric3DoubleAttribute), Numeric3DoubleAttribute
    )
    assert_type(cast(plug, NumericAttribute), NumericAttribute)
    assert_type(cast("n.l2", Numeric2LongAttribute), Numeric2IntAttribute)


def check_values() -> None:
    assert_type(cast("n.v", NumericBooleanAttribute).get(), bool)
    assert_type(cast("n.d", NumericDoubleAttribute).get(), float)
    assert_type(cast("n.tx", UnitDistanceAttribute).get(), float)
    assert_type(cast("n.e", EnumAttribute).get(), int)
    assert_type(cast("n.s", TypedStringAttribute).get(), str)
    assert_type(cast("n.t", Numeric3DoubleAttribute).get(), tuple[float, float, float])
    assert_type(cast("n.l2", Numeric2IntAttribute).get(), tuple[int, int])
    assert_type(cast("n.m", MatrixAttribute).get(), OpenMaya2.MMatrix)
    assert_type(cast("n.tm", TypedMatrixAttribute).get(), OpenMaya2.MMatrix)
    assert_type(cast("n.untyped").get(), Any)


def check_setters(matrix: OpenMaya2.MMatrix) -> None:
    cast("n.t", Numeric3DoubleAttribute).set((1.0, 2.0, 3.0))
    cast("n.m", MatrixAttribute).set(matrix)
    cast("n.m", MatrixAttribute).set([0.0] * 16)
    cast("n.s", TypedStringAttribute).set("brew")

    cast("n.t", Numeric3DoubleAttribute).set(1.0)  # type: ignore[arg-type]
    cast("n.l2", Numeric2IntAttribute).set((1, 2, 3))  # type: ignore[arg-type]
    cast("n.s", TypedStringAttribute).set(1)  # type: ignore[arg-type]
    cast("n.v", NumericBooleanAttribute).set("on")  # type: ignore[arg-type]


def check_node_entry_points(node: Node) -> None:
    assert_type(node.at.translate, AttributeBase)
    assert_type(node.list_attributes(), list[AttributeBase])
    assert_type(
        node.list_attributes(Numeric3DoubleAttribute), list[Numeric3DoubleAttribute]
    )
