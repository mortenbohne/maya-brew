"""Look up generated attribute classes for the active Maya major version."""

import importlib

from ... import _maya_cmds
from ...exceptions import MayaBrewAttributeError
from .. import _generated
from .attribute_extensions import Attribute
from .native_attribute_hierarchy import AttributeType


def generated_package_name() -> str:
    return _generated.__name__


class AttributeRegistry:
    def __init__(self) -> None:
        self._class_cache: dict[AttributeType, type[Attribute]] = {}
        version = _maya_cmds.about(majorVersion=True)
        snapshot = importlib.import_module(
            f"{generated_package_name()}.maya_{version}.constants"
        )
        self._type_classes = snapshot.TYPE_CLASSES

    def clear_cache(self) -> None:
        self._class_cache.clear()

    def get_class(self, attribute_type: AttributeType) -> type[Attribute]:
        cached = self._class_cache.get(attribute_type)
        if cached is not None:
            return cached

        try:
            resolved = self._type_classes[attribute_type]
        except KeyError:
            family_key = AttributeType(attribute_type.family)
            try:
                resolved = self._type_classes[family_key]
            except KeyError as e:
                raise MayaBrewAttributeError(
                    f"No generated attribute class is registered for {attribute_type!r}."
                ) from e

        self._class_cache[attribute_type] = resolved
        return resolved
