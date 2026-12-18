# AUTO-GENERATED; DO NOT EDIT.
# @generated
from typing import ClassVar
from maya_brew.attributes._foundation.native_attribute_hierarchy import AttributeType
import maya_brew.attributes._foundation.attribute_extensions as ae


class Attribute(ae.Attribute):
    _attribute_type: ClassVar[AttributeType]


class CompoundAttribute(Attribute):
    _attribute_type: ClassVar[AttributeType]


class EnumAttribute(ae.EnumAttribute, Attribute):
    _attribute_type: ClassVar[AttributeType]


class GenericAttribute(Attribute):
    _attribute_type: ClassVar[AttributeType]


class LightDataAttribute(Attribute):
    _attribute_type: ClassVar[AttributeType]


class MatrixAttribute(ae.MatrixAttribute, Attribute):
    _attribute_type: ClassVar[AttributeType]


class MessageAttribute(ae.MessageAttribute, Attribute):
    _attribute_type: ClassVar[AttributeType]


class NumericAttribute(ae.NumericAttribute, Attribute):
    _attribute_type: ClassVar[AttributeType]


class TypedAttribute(Attribute):
    _attribute_type: ClassVar[AttributeType]


class UnitAttribute(ae.UnitAttribute, Attribute):
    _attribute_type: ClassVar[AttributeType]


class NumericBooleanAttribute(ae.NumericBooleanAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericByteAttribute(ae.NumericByteAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericCharAttribute(ae.NumericCharAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericShortAttribute(ae.NumericShortAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric2ShortAttribute(ae.Numeric2ShortAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric3ShortAttribute(ae.Numeric3ShortAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericIntAttribute(ae.NumericIntAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]

NumericLongAttribute = NumericIntAttribute


class Numeric2IntAttribute(ae.Numeric2IntAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]

Numeric2LongAttribute = Numeric2IntAttribute


class Numeric3IntAttribute(ae.Numeric3IntAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]

Numeric3LongAttribute = Numeric3IntAttribute


class NumericInt64Attribute(ae.NumericInt64Attribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericFloatAttribute(ae.NumericFloatAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric2FloatAttribute(ae.Numeric2FloatAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric3FloatAttribute(ae.Numeric3FloatAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericDoubleAttribute(ae.NumericDoubleAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric2DoubleAttribute(ae.Numeric2DoubleAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric3DoubleAttribute(ae.Numeric3DoubleAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class Numeric4DoubleAttribute(ae.Numeric4DoubleAttribute, NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class NumericAddrAttribute(NumericAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedNumericAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedPluginAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedPluginGeometryAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedStringAttribute(ae.TypedStringAttribute, TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedMatrixAttribute(ae.TypedMatrixAttribute, TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedStringArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedDoubleArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedFloatArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedIntArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedPointArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedVectorArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedMatrixArrayAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedComponentListAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedMeshAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedLatticeAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedNurbsCurveAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedNurbsSurfaceAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedSphereAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedDynArrayAttrsAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedDynSweptGeometryAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedSubdSurfaceAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedNObjectAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedNIdAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedAnyAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class TypedFalloffFunctionAttribute(TypedAttribute):
    _attribute_type: ClassVar[AttributeType]


class UnitAngleAttribute(ae.UnitAngleAttribute, UnitAttribute):
    _attribute_type: ClassVar[AttributeType]


class UnitDistanceAttribute(ae.UnitDistanceAttribute, UnitAttribute):
    _attribute_type: ClassVar[AttributeType]


class UnitTimeAttribute(ae.UnitTimeAttribute, UnitAttribute):
    _attribute_type: ClassVar[AttributeType]
