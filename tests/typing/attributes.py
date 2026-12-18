from typing import Any, NoReturn, assert_type

from maya_brew import OpenMaya2
from maya_brew.attributes import cast
from maya_brew.attributes._foundation.attribute_extensions import (
    Attribute as AttributeBase,
)
from maya_brew.attribute_types import (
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
from maya_brew.datatypes import Matrix, Vector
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
    assert_type(cast("n.t", Numeric3DoubleAttribute).get(), Vector)
    assert_type(cast("n.l2", Numeric2IntAttribute).get(), tuple[int, int])
    assert_type(cast("n.m", MatrixAttribute).get(), Matrix)
    assert_type(cast("n.tm", TypedMatrixAttribute).get(), Matrix)
    assert_type(cast("n.untyped").get(), Any)


def check_setters(matrix: OpenMaya2.MMatrix, vector: OpenMaya2.MVector) -> None:
    cast("n.t", Numeric3DoubleAttribute).set((1.0, 2.0, 3.0))
    cast("n.t", Numeric3DoubleAttribute).set(vector)
    cast("n.t", Numeric3DoubleAttribute).set(Vector(1.0, 2.0, 3.0))
    cast("n.m", MatrixAttribute).set(Matrix())
    cast("n.m", MatrixAttribute).set(matrix)
    cast("n.m", MatrixAttribute).set([0.0] * 16)
    cast("n.s", TypedStringAttribute).set("brew")

    cast("n.t", Numeric3DoubleAttribute).set(1.0)  # type: ignore[arg-type]
    cast("n.t", Numeric3DoubleAttribute).set((1.0, 2.0))  # type: ignore[arg-type]
    cast("n.l2", Numeric2IntAttribute).set((1, 2, 3))  # type: ignore[arg-type]
    cast("n.s", TypedStringAttribute).set(1)  # type: ignore[arg-type]
    cast("n.v", NumericBooleanAttribute).set("on")  # type: ignore[arg-type]


def check_node_entry_points(node: Node) -> None:
    assert_type(node.at.translate, AttributeBase)
    assert_type(node.attributes.list_attr(), list[AttributeBase])
    assert_type(
        node.attributes.list_attr(Numeric3DoubleAttribute),
        list[Numeric3DoubleAttribute],
    )
    assert_type(node.attributes("translate"), AttributeBase)
    assert_type(
        node.attributes("translate", Numeric3DoubleAttribute), Numeric3DoubleAttribute
    )
    assert_type(node.attributes.has_attr("translate"), bool)
    assert_type(node.attributes.add_float("weight"), NumericDoubleAttribute)
    assert_type(node.attributes.add_vector("offset"), Numeric3DoubleAttribute)
    node.attributes.add_float("weight", keyabel=True)  # type: ignore[call-arg]


def check_datatypes(matrix: Matrix, vector: Vector) -> None:
    assert_type(matrix.as_tuple(), tuple[float, ...])
    assert_type(matrix.rows(), tuple[tuple[float, float, float, float], ...])
    assert_type(vector.as_tuple(), tuple[float, float, float])
    assert_type(matrix == (1.0,) * 16, bool)
    assert_type(vector != (1.0, 2.0, 3.0), bool)
    assert_type(Matrix(matrix * matrix), Matrix)


def check_creation(node: Node) -> None:
    from maya_brew.attributes import creation
    from maya_brew.attribute_types import (
        MessageAttribute,
        NumericIntAttribute,
    )

    assert_type(creation.add_bool(node, "b"), NumericBooleanAttribute)
    assert_type(creation.add_int("n", "i", min_value=0), NumericIntAttribute)
    assert_type(creation.add_float(node, "f", keyable=True), NumericDoubleAttribute)
    assert_type(creation.add_vector(node, "v"), Numeric3DoubleAttribute)
    assert_type(creation.add_string(node, "s"), TypedStringAttribute)
    assert_type(creation.add_enum(node, "e", ["off", "on"]), EnumAttribute)
    assert_type(creation.add_matrix(node, "m"), MatrixAttribute)
    assert_type(creation.add_message(node, "msg"), MessageAttribute)

    creation.add_float(node, "f", keyabel=True)  # type: ignore[call-arg]
    creation.add_int(node, "i", default_value=1.5)  # type: ignore[arg-type]
    creation.add_vector(node, "v", default_value=(1.0, 2.0))  # type: ignore[arg-type]


def check_ported_methods(plug: OpenMaya2.MPlug) -> None:
    assert_type(cast(plug).node(), Node)
    assert_type(cast(plug).is_readable(), bool)


def check_immutable_datatypes(matrix: Matrix, vector: Vector) -> None:
    assert_type(hash(vector), int)
    assert_type({vector: "a"}[vector], str)
    assert_type(vector.x, float)
    assert_type(vector.normalize(), NoReturn)
    assert_type(matrix.setToIdentity(), NoReturn)


def check_top_level_access() -> None:
    import maya_brew as mb

    transform = mb.node_types.Transform.create("cube")
    assert_type(transform, mb.node_types.Transform)
    assert_type(
        transform.attributes("translate", mb.attribute_types.Numeric3DoubleAttribute),
        mb.attribute_types.Numeric3DoubleAttribute,
    )
    assert_type(mb.datatypes.Vector(1, 2, 3).as_tuple(), tuple[float, float, float])
