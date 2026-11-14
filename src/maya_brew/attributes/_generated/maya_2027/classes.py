# AUTO-GENERATED; DO NOT EDIT.
# @generated
from typing import ClassVar
from maya_brew.attributes._foundation.native_attribute_hierarchy import AttributeType
import maya_brew.attributes._foundation.attribute_extensions as ae


class Attribute(*ae.get_bases('Attribute', ae.Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnAttribute', subtype=None)


class CompoundAttribute(*ae.get_bases('CompoundAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnCompoundAttribute', subtype=None)


class EnumAttribute(*ae.get_bases('EnumAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnEnumAttribute', subtype=None)


class GenericAttribute(*ae.get_bases('GenericAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnGenericAttribute', subtype=None)


class LightDataAttribute(*ae.get_bases('LightDataAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnLightDataAttribute', subtype=None)


class MatrixAttribute(*ae.get_bases('MatrixAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnMatrixAttribute', subtype=None)


class MessageAttribute(*ae.get_bases('MessageAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnMessageAttribute', subtype=None)


class NumericAttribute(*ae.get_bases('NumericAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=None)


class TypedAttribute(*ae.get_bases('TypedAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=None)


class UnitAttribute(*ae.get_bases('UnitAttribute', Attribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnUnitAttribute', subtype=None)


class NumericBooleanAttribute(*ae.get_bases('NumericBooleanAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=1)


class NumericByteAttribute(*ae.get_bases('NumericByteAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=2)


class NumericCharAttribute(*ae.get_bases('NumericCharAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=3)


class NumericShortAttribute(*ae.get_bases('NumericShortAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=4)


class Numeric2ShortAttribute(*ae.get_bases('Numeric2ShortAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=5)


class Numeric3ShortAttribute(*ae.get_bases('Numeric3ShortAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=6)


class NumericIntAttribute(*ae.get_bases('NumericIntAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=7)

NumericLongAttribute = NumericIntAttribute


class Numeric2IntAttribute(*ae.get_bases('Numeric2IntAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=8)

Numeric2LongAttribute = Numeric2IntAttribute


class Numeric3IntAttribute(*ae.get_bases('Numeric3IntAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=9)

Numeric3LongAttribute = Numeric3IntAttribute


class NumericInt64Attribute(*ae.get_bases('NumericInt64Attribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=10)


class NumericFloatAttribute(*ae.get_bases('NumericFloatAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=11)


class Numeric2FloatAttribute(*ae.get_bases('Numeric2FloatAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=12)


class Numeric3FloatAttribute(*ae.get_bases('Numeric3FloatAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=13)


class NumericDoubleAttribute(*ae.get_bases('NumericDoubleAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=14)


class Numeric2DoubleAttribute(*ae.get_bases('Numeric2DoubleAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=15)


class Numeric3DoubleAttribute(*ae.get_bases('Numeric3DoubleAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=16)


class Numeric4DoubleAttribute(*ae.get_bases('Numeric4DoubleAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=17)


class NumericAddrAttribute(*ae.get_bases('NumericAddrAttribute', NumericAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnNumericAttribute', subtype=18)


class TypedNumericAttribute(*ae.get_bases('TypedNumericAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=1)


class TypedPluginAttribute(*ae.get_bases('TypedPluginAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=2)


class TypedPluginGeometryAttribute(*ae.get_bases('TypedPluginGeometryAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=3)


class TypedStringAttribute(*ae.get_bases('TypedStringAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=4)


class TypedMatrixAttribute(*ae.get_bases('TypedMatrixAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=5)


class TypedStringArrayAttribute(*ae.get_bases('TypedStringArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=6)


class TypedDoubleArrayAttribute(*ae.get_bases('TypedDoubleArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=7)


class TypedFloatArrayAttribute(*ae.get_bases('TypedFloatArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=8)


class TypedIntArrayAttribute(*ae.get_bases('TypedIntArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=9)


class TypedPointArrayAttribute(*ae.get_bases('TypedPointArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=10)


class TypedVectorArrayAttribute(*ae.get_bases('TypedVectorArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=11)


class TypedMatrixArrayAttribute(*ae.get_bases('TypedMatrixArrayAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=12)


class TypedComponentListAttribute(*ae.get_bases('TypedComponentListAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=13)


class TypedMeshAttribute(*ae.get_bases('TypedMeshAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=14)


class TypedLatticeAttribute(*ae.get_bases('TypedLatticeAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=15)


class TypedNurbsCurveAttribute(*ae.get_bases('TypedNurbsCurveAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=16)


class TypedNurbsSurfaceAttribute(*ae.get_bases('TypedNurbsSurfaceAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=17)


class TypedSphereAttribute(*ae.get_bases('TypedSphereAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=18)


class TypedDynArrayAttrsAttribute(*ae.get_bases('TypedDynArrayAttrsAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=19)


class TypedDynSweptGeometryAttribute(*ae.get_bases('TypedDynSweptGeometryAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=20)


class TypedSubdSurfaceAttribute(*ae.get_bases('TypedSubdSurfaceAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=21)


class TypedNObjectAttribute(*ae.get_bases('TypedNObjectAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=22)


class TypedNIdAttribute(*ae.get_bases('TypedNIdAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=23)


class TypedAnyAttribute(*ae.get_bases('TypedAnyAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=24)


class TypedFalloffFunctionAttribute(*ae.get_bases('TypedFalloffFunctionAttribute', TypedAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnTypedAttribute', subtype=25)


class UnitAngleAttribute(*ae.get_bases('UnitAngleAttribute', UnitAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnUnitAttribute', subtype=1)


class UnitDistanceAttribute(*ae.get_bases('UnitDistanceAttribute', UnitAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnUnitAttribute', subtype=2)


class UnitTimeAttribute(*ae.get_bases('UnitTimeAttribute', UnitAttribute)):
    _attribute_type: ClassVar[AttributeType] = AttributeType(family='MFnUnitAttribute', subtype=3)
