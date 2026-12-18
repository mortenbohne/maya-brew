"""Discover and classify OpenMaya attribute family/subtype identity."""

from dataclasses import dataclass
from inspect import getmro

from ... import OpenMaya2


@dataclass
class AttributeFamily:
    name: str
    inheritance: tuple[str, ...]

    @property
    def parent(self) -> str | None:
        if len(self.inheritance) < 2:
            return None
        return self.inheritance[-2]


@dataclass(frozen=True)
class AttributeType:
    family: str
    subtype: int | None = None


def family_class_name(family: str) -> str:
    return family.removeprefix("MFn")


def subtype_class_names(family: str, aliases: tuple[str, ...]) -> list[str]:
    """Name a subtype after each native alias; the first name is the canonical class."""
    prefix = family_class_name(family).removesuffix("Attribute")
    return [f"{prefix}{alias.removeprefix('k')}Attribute" for alias in sorted(aliases)]


def discover_attribute_families() -> dict[str, AttributeFamily]:
    families: dict[str, AttributeFamily] = {}
    for name, function_set in vars(OpenMaya2).items():
        if not isinstance(function_set, type) or not issubclass(
            function_set, OpenMaya2.MFnAttribute
        ):
            continue
        inheritance = tuple(
            base.__name__
            for base in reversed(getmro(function_set))
            if issubclass(base, OpenMaya2.MFnAttribute)
        )
        families[name] = AttributeFamily(name, inheritance)
    return families


def discover_attribute_subtypes() -> dict[str, dict[int, tuple[str, ...]]]:
    """Group native enum aliases by value within each attribute family."""
    inventories: dict[str, dict[int, tuple[str, ...]]] = {}
    for function_set, enum_type in (
        (OpenMaya2.MFnNumericAttribute, OpenMaya2.MFnNumericData),
        (OpenMaya2.MFnUnitAttribute, OpenMaya2.MFnUnitAttribute),
        (OpenMaya2.MFnTypedAttribute, OpenMaya2.MFnData),
    ):
        aliases_by_value: dict[int, list[str]] = {}
        # Use vars(enum_type), not dir(enum_type): dir() includes inherited names,
        # which can pull in unrelated k* constants and pollute this family's inventory.
        for name, value in vars(enum_type).items():
            if (
                name.startswith("k")
                and isinstance(value, int)
                and name not in {"kInvalid", "kLast"}
            ):
                aliases_by_value.setdefault(value, []).append(name)
        inventories[function_set.__name__] = {
            value: tuple(sorted(names))
            for value, names in sorted(aliases_by_value.items())
        }
    return inventories


def query_attribute_type(plug: OpenMaya2.MPlug) -> AttributeType:
    """Identify native types independently of plug structure and stored values."""
    attribute = plug.attribute()
    # Numeric compounds also support generic/compound function sets.
    if attribute.hasFn(OpenMaya2.MFn.kNumericAttribute):
        return AttributeType(
            "MFnNumericAttribute",
            OpenMaya2.MFnNumericAttribute(attribute).numericType(),
        )
    if attribute.hasFn(OpenMaya2.MFn.kUnitAttribute):
        return AttributeType(
            "MFnUnitAttribute",
            OpenMaya2.MFnUnitAttribute(attribute).unitType(),
        )
    if attribute.hasFn(OpenMaya2.MFn.kTypedAttribute):
        return AttributeType(
            "MFnTypedAttribute",
            OpenMaya2.MFnTypedAttribute(attribute).attrType(),
        )

    api_type = attribute.apiType()
    compatible_families: list[AttributeFamily] = []
    for family in discover_attribute_families().values():
        function_set_type = getattr(OpenMaya2, family.name)().type()
        if api_type == function_set_type:
            return AttributeType(family.name)
        if attribute.hasFn(function_set_type):
            compatible_families.append(family)

    # Float matrices use kFloatMatrixAttribute but support MFnMatrixAttribute.
    family = max(compatible_families, key=lambda item: len(item.inheritance))
    return AttributeType(family.name)
