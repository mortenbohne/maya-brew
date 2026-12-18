"""Look up generated attribute classes for the active Maya major version."""

import importlib

from ... import _maya_cmds
from ...exceptions import MayaBrewAttributeError
from ...log import get_logger
from .. import _generated
from . import attribute_extensions
from .attribute_extensions import Attribute
from .native_attribute_hierarchy import (
    AttributeType,
    discover_attribute_families,
    discover_attribute_subtypes,
    family_class_name,
    subtype_class_names,
)

logger = get_logger(__name__)

# Classes report the module users import them from, not their generated snapshot.
PUBLIC_MODULE = "maya_brew.attribute_types"


def generated_package_name() -> str:
    return _generated.__name__


def build_runtime_classes() -> dict[AttributeType, type[Attribute]]:
    """Build the same classes a generated snapshot holds, from the running Maya."""
    families = discover_attribute_families()
    wrappers: dict[str, type[Attribute]] = {}
    type_classes: dict[AttributeType, type[Attribute]] = {}
    for family in sorted(families.values(), key=lambda item: len(item.inheritance)):
        parent = Attribute if family.parent is None else wrappers[family.parent]
        attribute_type = AttributeType(family.name)
        wrapper = _create_class(family_class_name(family.name), parent, attribute_type)
        wrappers[family.name] = wrapper
        type_classes[attribute_type] = wrapper

    for family_name, subtypes in discover_attribute_subtypes().items():
        for value, aliases in subtypes.items():
            attribute_type = AttributeType(family_name, value)
            type_classes[attribute_type] = _create_class(
                subtype_class_names(family_name, aliases)[0],
                wrappers[family_name],
                attribute_type,
            )
    return type_classes


def _create_class(
    name: str, parent: type[Attribute], attribute_type: AttributeType
) -> type[Attribute]:
    wrapper = type(
        name,
        attribute_extensions.get_bases(name, parent),
        {"_attribute_type": attribute_type},
    )
    wrapper.__module__ = PUBLIC_MODULE
    return wrapper


class AttributeRegistry:
    def __init__(self) -> None:
        version = _maya_cmds.about(majorVersion=True)
        package_name = f"{generated_package_name()}.maya_{version}"
        module_name = f"{package_name}.constants"
        try:
            snapshot = importlib.import_module(module_name)
        except ModuleNotFoundError as e:
            if e.name not in {package_name, module_name}:
                raise
            logger.warning(
                f"No generated attribute snapshot for Maya {version}; "
                "using runtime-generated classes."
            )
            self._type_classes = build_runtime_classes()
        else:
            self._type_classes = snapshot.TYPE_CLASSES
            for wrapper in self._type_classes.values():
                wrapper.__module__ = PUBLIC_MODULE
        self._classes_by_name = _index_by_name(self._type_classes)

    def get_class(self, attribute_type: AttributeType) -> type[Attribute]:
        try:
            return self._type_classes[attribute_type]
        except KeyError:
            pass
        try:
            return self._type_classes[AttributeType(attribute_type.family)]
        except KeyError as e:
            raise MayaBrewAttributeError(
                f"No generated attribute class is registered for {attribute_type!r}."
            ) from e

    def get_class_by_name(self, name: str) -> type[Attribute]:
        try:
            return self._classes_by_name[name]
        except KeyError as e:
            raise MayaBrewAttributeError(f"No attribute class named {name!r}") from e


def _index_by_name(
    type_classes: dict[AttributeType, type[Attribute]],
) -> dict[str, type[Attribute]]:
    """Index classes by name, including the alias names generated snapshots export."""
    by_name = {wrapper.__name__: wrapper for wrapper in type_classes.values()}
    for family, subtypes in discover_attribute_subtypes().items():
        for value, aliases in subtypes.items():
            wrapper = type_classes[AttributeType(family, value)]
            for alias in subtype_class_names(family, aliases):
                by_name[alias] = wrapper
    return by_name
