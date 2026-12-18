"""Add simple dynamic attributes to a node and return them as typed wrappers."""

from collections.abc import Mapping, Sequence
from typing import Any, TypedDict, Unpack

from .. import _maya_cmds
from ..attribute_types import (
    EnumAttribute,
    MatrixAttribute,
    MessageAttribute,
    Numeric3DoubleAttribute,
    NumericBooleanAttribute,
    NumericDoubleAttribute,
    NumericIntAttribute,
    TypedStringAttribute,
)
from ..exceptions import MayaBrewAttributeError
from ..nodes._foundation.node_extensions import Node
from .casting import cast


class AttributeFlags(TypedDict, total=False):
    short_name: str
    nice_name: str
    keyable: bool
    hidden: bool
    readable: bool
    writable: bool
    storable: bool
    category: str


_MAYA_FLAG_NAMES = {
    "short_name": "shortName",
    "nice_name": "niceName",
    "keyable": "keyable",
    "hidden": "hidden",
    "readable": "readable",
    "writable": "writable",
    "storable": "storable",
    "category": "category",
}


def add_bool(
    node: Node | str,
    name: str,
    *,
    default_value: bool | None = None,
    **flags: Unpack[AttributeFlags],
) -> NumericBooleanAttribute:
    return cast(
        _add(
            node,
            name,
            {"attributeType": "bool", **_given(defaultValue=default_value)},
            flags,
        ),
        NumericBooleanAttribute,
    )


def add_int(
    node: Node | str,
    name: str,
    *,
    default_value: int | None = None,
    min_value: int | None = None,
    max_value: int | None = None,
    soft_min_value: int | None = None,
    soft_max_value: int | None = None,
    **flags: Unpack[AttributeFlags],
) -> NumericIntAttribute:
    limits = _given(
        defaultValue=default_value,
        minValue=min_value,
        maxValue=max_value,
        softMinValue=soft_min_value,
        softMaxValue=soft_max_value,
    )
    return cast(
        _add(node, name, {"attributeType": "long", **limits}, flags),
        NumericIntAttribute,
    )


def add_float(
    node: Node | str,
    name: str,
    *,
    default_value: float | None = None,
    min_value: float | None = None,
    max_value: float | None = None,
    soft_min_value: float | None = None,
    soft_max_value: float | None = None,
    **flags: Unpack[AttributeFlags],
) -> NumericDoubleAttribute:
    limits = _given(
        defaultValue=default_value,
        minValue=min_value,
        maxValue=max_value,
        softMinValue=soft_min_value,
        softMaxValue=soft_max_value,
    )
    return cast(
        _add(node, name, {"attributeType": "double", **limits}, flags),
        NumericDoubleAttribute,
    )


def add_vector(
    node: Node | str,
    name: str,
    *,
    default_value: tuple[float, float, float] | None = None,
    **flags: Unpack[AttributeFlags],
) -> Numeric3DoubleAttribute:
    """Add a double3 with ``<name>X``/``Y``/``Z`` children, like ``translate``."""
    path = _add(node, name, {"attributeType": "double3"}, flags)
    # Maya keys compound parents and children separately; built-in vectors key both.
    child_flags = _given(keyable=flags.get("keyable"))
    defaults = default_value or (None, None, None)
    for axis, default in zip("XYZ", defaults):
        _maya_cmds.addAttr(
            str(node),
            longName=f"{name}{axis}",
            attributeType="double",
            parent=name,
            **_given(defaultValue=default),
            **child_flags,
        )
    return cast(path, Numeric3DoubleAttribute)


def add_string(
    node: Node | str, name: str, **flags: Unpack[AttributeFlags]
) -> TypedStringAttribute:
    return cast(_add(node, name, {"dataType": "string"}, flags), TypedStringAttribute)


def add_enum(
    node: Node | str,
    name: str,
    options: Sequence[str] | Mapping[str, int],
    *,
    default_value: int | None = None,
    **flags: Unpack[AttributeFlags],
) -> EnumAttribute:
    """Add an enum; a sequence numbers its options from 0, a mapping sets each value."""
    values = options if isinstance(options, Mapping) else _numbered(options)
    enum_name = ":".join(f"{option}={value}" for option, value in values.items())
    return cast(
        _add(
            node,
            name,
            {
                "attributeType": "enum",
                "enumName": enum_name,
                **_given(defaultValue=default_value),
            },
            flags,
        ),
        EnumAttribute,
    )


def add_matrix(
    node: Node | str, name: str, **flags: Unpack[AttributeFlags]
) -> MatrixAttribute:
    return cast(_add(node, name, {"attributeType": "matrix"}, flags), MatrixAttribute)


def add_message(
    node: Node | str, name: str, **flags: Unpack[AttributeFlags]
) -> MessageAttribute:
    return cast(_add(node, name, {"attributeType": "message"}, flags), MessageAttribute)


def _add(
    node: Node | str,
    name: str,
    creation_flags: dict[str, Any],
    flags: AttributeFlags,
) -> str:
    node_name = str(node)
    maya_flags: dict[str, Any] = {
        _MAYA_FLAG_NAMES[flag]: value for flag, value in flags.items()
    }
    try:
        _maya_cmds.addAttr(node_name, longName=name, **creation_flags, **maya_flags)
    except (RuntimeError, ValueError) as e:
        # Maya reports a name clash only as "Found no valid items to add the attribute to".
        raise MayaBrewAttributeError(
            f"Cannot add attribute {name!r} to {node_name!r}; "
            f"the node may not exist or already has an attribute with that name: {e}"
        ) from e
    return f"{node_name}.{name}"


def _given(**flags: Any) -> dict[str, Any]:
    return {flag: value for flag, value in flags.items() if value is not None}


def _numbered(options: Sequence[str]) -> dict[str, int]:
    return {option: index for index, option in enumerate(options)}
