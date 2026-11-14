from ... import OpenMaya2, _maya_cmds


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
            selection.add(path)
            return selection.getPlug(0)
        except (RuntimeError, TypeError):
            node_path, attribute_path = path.split(".", 1)
            selection.clear()
            selection.add(node_path)
            fn_dep = OpenMaya2.MFnDependencyNode(selection.getDependNode(0))
            return fn_dep.findPlug(attribute_path, False)

    def name(self) -> str:
        return self.plug.name()

    def __str__(self) -> str:
        return self.name()

    def get(self):
        return _maya_cmds.getAttr(self.name())

    def set(self, *args, **kwargs) -> None:
        _maya_cmds.setAttr(self.name(), *args, **kwargs)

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
    def set(self, value: float | int) -> None:
        super().set(value)


class NumericBooleanAttribute(NumericAttribute):
    def get(self) -> bool:
        return self.plug.asBool()

    def set(self, value: bool) -> None:
        super().set(value)


class NumericByteAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()


class NumericCharAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()


class NumericShortAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()


class NumericIntAttribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt()


class NumericInt64Attribute(NumericAttribute):
    def get(self) -> int:
        return self.plug.asInt64()


class NumericFloatAttribute(NumericAttribute):
    def get(self) -> float:
        return self.plug.asFloat()


class NumericDoubleAttribute(NumericAttribute):
    def get(self) -> float:
        return self.plug.asDouble()


class Numeric2FloatAttribute(NumericAttribute):
    def set(self, value: tuple[float, float]) -> None:
        super().set(*value, type="float2")


class Numeric3FloatAttribute(NumericAttribute):
    def set(self, value: tuple[float, float, float]) -> None:
        super().set(*value, type="float3")


class Numeric2DoubleAttribute(NumericAttribute):
    def set(self, value: tuple[float, float]) -> None:
        super().set(*value, type="double2")


class Numeric3DoubleAttribute(NumericAttribute):
    def set(self, value: tuple[float, float, float]) -> None:
        super().set(*value, type="double3")


class Numeric4DoubleAttribute(NumericAttribute):
    def set(self, value: tuple[float, float, float, float]) -> None:
        super().set(*value, type="double4")


class UnitAttribute(Attribute):
    def get(self) -> float:
        return _maya_cmds.getAttr(self.name())

    def set(self, value: float) -> None:
        super().set(value)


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
        super().set(value)


class TypedStringAttribute(Attribute):
    def get(self) -> str:
        return self.plug.asString()

    def set(self, value: str) -> None:
        super().set(value, type="string")


class MatrixAttribute(Attribute):
    def set(self, value: tuple[float, ...]) -> None:
        super().set(*value, type="matrix")


def get_bases(class_name: str, parent: type[Attribute]) -> tuple[type[Attribute], ...]:
    extension: type[Attribute] | None = globals().get(class_name)
    if extension is None:
        return (parent,)
    if issubclass(parent, extension):
        return (parent,)
    return (extension, parent)


