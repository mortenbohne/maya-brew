from collections.abc import Sequence
from typing import Any

from ... import OpenMaya2, _maya_cmds
from ...exceptions import MayaBrewAttributeError


class Attribute:
    def __init__(self, plug_or_path: OpenMaya2.MPlug | str) -> None:
        if isinstance(plug_or_path, OpenMaya2.MPlug):
            self.plug = plug_or_path
            return
        self.plug = self._plug_from_path(plug_or_path)

    @staticmethod
    def _plug_from_path(path: str) -> OpenMaya2.MPlug:
        selection = OpenMaya2.MSelectionList()
        try:
            try:
                selection.add(path)
                plug = selection.getPlug(0)
            except (RuntimeError, TypeError):
                # Unindexed array children are not selectable; pivot names select components.
                node_path, _, attribute_path = path.partition(".")
                selection.clear()
                selection.add(node_path)
                fn_dep = OpenMaya2.MFnDependencyNode(selection.getDependNode(0))
                plug = fn_dep.findPlug(attribute_path, False)
        except RuntimeError as e:
            raise MayaBrewAttributeError(f"Cannot resolve attribute {path!r}: {e}") from e
        # Selecting a dependency node name yields a null plug instead of raising.
        if plug.isNull:
            raise MayaBrewAttributeError(f"{path!r} is not an attribute path")
        return plug

    def name(self) -> str:
        return self.plug.name()

    def __str__(self) -> str:
        return self.name()

    def get(self) -> Any:
        return _maya_cmds.getAttr(self.name())

    def set(self, value: Any) -> None:
        self._set_native(value)

    def _set_native(self, *values: Any, **flags: Any) -> None:
        _maya_cmds.setAttr(self.name(), *values, **flags)

    def connect(
        self,
        destination: "Attribute | OpenMaya2.MPlug | str",
        *,
        force: bool = False,
        next_available: bool = False,
    ) -> None:
        if isinstance(destination, Attribute):
            destination_name = destination.name()
        else:
            from ..casting import cast

            destination_name = cast(destination).name()

        _maya_cmds.connectAttr(
            self.name(),
            destination_name,
            force=force,
            nextAvailable=next_available,
        )

    def disconnect(
        self,
        destination: "Attribute | OpenMaya2.MPlug | str",
        *,
        next_available: bool = False,
    ) -> None:
        if isinstance(destination, Attribute):
            destination_name = destination.name()
        else:
            from ..casting import cast

            destination_name = cast(destination).name()

        _maya_cmds.disconnectAttr(
            self.name(),
            destination_name,
            nextAvailable=next_available,
        )

    def element(self, index: int) -> "Attribute":
        from ..casting import cast

        return cast(self.plug.elementByLogicalIndex(index))

    def child(self, index: int) -> "Attribute":
        from ..casting import cast

        return cast(self.plug.child(index))

    def delete(self) -> None:
        _maya_cmds.deleteAttr(self.name())


class NumericAttribute(Attribute):
    pass


class NumericBooleanAttribute(NumericAttribute):
    def get(self) -> bool:
        return self.plug.asBool()

    def set(self, value: bool) -> None:
        self._set_native(value)


class NumericByteAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()

    def set(self, value: int) -> None:
        self._set_native(value)


class NumericCharAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()

    def set(self, value: int) -> None:
        self._set_native(value)


class NumericShortAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()

    def set(self, value: int) -> None:
        self._set_native(value)


class NumericIntAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()

    def set(self, value: int) -> None:
        self._set_native(value)


class NumericInt64Attribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt64()

    def set(self, value: int) -> None:
        self._set_native(value)


class NumericFloatAttribute(NumericAttribute):
    def get(self) -> float:
        return self.plug.asFloat()

    def set(self, value: float) -> None:
        self._set_native(value)


class NumericDoubleAttribute(NumericAttribute):
    def get(self) -> float:
        return self.plug.asDouble()

    def set(self, value: float) -> None:
        self._set_native(value)


class _NumericCompoundAttribute(NumericAttribute):
    def _numeric_data(self) -> tuple[Any, ...]:
        # Reading the data object keeps int compounds as ints; child plugs read as doubles.
        return tuple(OpenMaya2.MFnNumericData(self.plug.asMObject()).getData())


class Numeric2ShortAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[int, int]:
        x, y = self._numeric_data()
        return x, y

    def set(self, value: tuple[int, int]) -> None:
        self._set_native(*value)


class Numeric3ShortAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[int, int, int]:
        x, y, z = self._numeric_data()
        return x, y, z

    def set(self, value: tuple[int, int, int]) -> None:
        self._set_native(*value)


class Numeric2IntAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[int, int]:
        x, y = self._numeric_data()
        return x, y

    def set(self, value: tuple[int, int]) -> None:
        self._set_native(*value)


class Numeric3IntAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[int, int, int]:
        x, y, z = self._numeric_data()
        return x, y, z

    def set(self, value: tuple[int, int, int]) -> None:
        self._set_native(*value)


class Numeric2FloatAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[float, float]:
        x, y = self._numeric_data()
        return x, y

    def set(self, value: tuple[float, float]) -> None:
        self._set_native(*value)


class Numeric3FloatAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[float, float, float]:
        x, y, z = self._numeric_data()
        return x, y, z

    def set(self, value: tuple[float, float, float]) -> None:
        self._set_native(*value)


class Numeric2DoubleAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[float, float]:
        x, y = self._numeric_data()
        return x, y

    def set(self, value: tuple[float, float]) -> None:
        self._set_native(*value)


class Numeric3DoubleAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[float, float, float]:
        x, y, z = self._numeric_data()
        return x, y, z

    def set(self, value: tuple[float, float, float]) -> None:
        self._set_native(*value)


class Numeric4DoubleAttribute(_NumericCompoundAttribute):
    def get(self) -> tuple[float, float, float, float]:
        x, y, z, w = self._numeric_data()
        return x, y, z, w

    def set(self, value: tuple[float, float, float, float]) -> None:
        self._set_native(*value)


class UnitAttribute(Attribute):
    def get(self) -> float:
        return _maya_cmds.getAttr(self.name())

    def set(self, value: float) -> None:
        self._set_native(value)


class UnitAngleAttribute(UnitAttribute):
    pass


class UnitDistanceAttribute(UnitAttribute):
    pass


class UnitTimeAttribute(UnitAttribute):
    pass


class EnumAttribute(Attribute):
    def get(self) -> int:
        return self.plug.asInt()

    def set(self, value: int) -> None:
        self._set_native(value)


class TypedStringAttribute(Attribute):
    def get(self) -> str:
        return self.plug.asString()

    def set(self, value: str) -> None:
        self._set_native(value, type="string")


class _MatrixValueAttribute(Attribute):
    def get(self) -> OpenMaya2.MMatrix:
        try:
            return OpenMaya2.MFnMatrixData(self.plug.asMObject()).matrix()
        except RuntimeError as e:
            # Typed matrix attributes hold no data object until they are first set.
            raise MayaBrewAttributeError(
                f"Attribute '{self.name()}' holds no matrix data: {e}"
            ) from e

    def set(self, value: OpenMaya2.MMatrix | Sequence[float]) -> None:
        self._set_native(*value, type="matrix")


class MatrixAttribute(_MatrixValueAttribute):
    pass


class TypedMatrixAttribute(_MatrixValueAttribute):
    pass


def get_bases(class_name: str, parent: type[Attribute]) -> tuple[type[Attribute], ...]:
    extension: type[Attribute] | None = globals().get(class_name)
    if extension is None:
        return (parent,)
    if issubclass(parent, extension):
        return (parent,)
    return (extension, parent)
