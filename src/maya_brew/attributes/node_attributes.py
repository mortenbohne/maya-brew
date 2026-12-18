"""Attribute operations grouped on a node, reached through ``node.attributes``."""

from collections.abc import Mapping, Sequence
from typing import TYPE_CHECKING, Any, TypeVar, Unpack, overload

from .. import _maya_cmds
from ..exceptions import NodeException
from . import creation
from ._foundation.attribute_extensions import Attribute
from .casting import cast
from .creation import AttributeFlags

if TYPE_CHECKING:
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
    from ..nodes._foundation.node_extensions import Node

T = TypeVar("T", bound=Attribute)


class NodeAttributes:
    """Call with a name to get an attribute; use the methods to list, check or add.

    Method names follow maya.cmds and PyMEL (listAttr, hasAttr, addAttr) in snake_case.

    There is no dot access to attributes here, so method names cannot shadow
    Maya attribute names; use ``node.at.<name>`` for that.
    """

    def __init__(self, node: "Node") -> None:
        self._node = node

    @overload
    def __call__(self, name: str) -> Attribute: ...

    @overload
    def __call__(self, name: str, expected_type: type[T]) -> T: ...

    def __call__(self, name: str, expected_type: type[T] | None = None) -> Attribute:
        path = f"{self._node}.{name}"
        if expected_type is None:
            return cast(path)
        return cast(path, expected_type)

    @overload
    def list_attr(self, attr_type: type[T], **flags: Any) -> list[T]: ...

    @overload
    def list_attr(self, attr_type: None = None, **flags: Any) -> list[Attribute]: ...

    def list_attr(
        self, attr_type: type[T] | None = None, **flags: Any
    ) -> list[T] | list[Attribute]:
        """List attributes, optionally only those of ``attr_type``; flags go to listAttr."""
        try:
            names = _maya_cmds.listAttr(str(self._node), **flags)
        except RuntimeError as e:
            raise NodeException(f"Cannot list attributes on '{self._node}': {e}") from e
        attributes = [cast(f"{self._node}.{name}") for name in names or []]
        if attr_type is None:
            return attributes
        return [
            attribute for attribute in attributes if isinstance(attribute, attr_type)
        ]

    def has_attr(self, name: str) -> bool:
        return bool(_maya_cmds.attributeQuery(name, node=str(self._node), exists=True))

    def add_bool(
        self,
        name: str,
        *,
        default_value: bool | None = None,
        **flags: Unpack[AttributeFlags],
    ) -> "NumericBooleanAttribute":
        return creation.add_bool(self._node, name, default_value=default_value, **flags)

    def add_int(
        self,
        name: str,
        *,
        default_value: int | None = None,
        min_value: int | None = None,
        max_value: int | None = None,
        soft_min_value: int | None = None,
        soft_max_value: int | None = None,
        **flags: Unpack[AttributeFlags],
    ) -> "NumericIntAttribute":
        return creation.add_int(
            self._node,
            name,
            default_value=default_value,
            min_value=min_value,
            max_value=max_value,
            soft_min_value=soft_min_value,
            soft_max_value=soft_max_value,
            **flags,
        )

    def add_float(
        self,
        name: str,
        *,
        default_value: float | None = None,
        min_value: float | None = None,
        max_value: float | None = None,
        soft_min_value: float | None = None,
        soft_max_value: float | None = None,
        **flags: Unpack[AttributeFlags],
    ) -> "NumericDoubleAttribute":
        return creation.add_float(
            self._node,
            name,
            default_value=default_value,
            min_value=min_value,
            max_value=max_value,
            soft_min_value=soft_min_value,
            soft_max_value=soft_max_value,
            **flags,
        )

    def add_vector(
        self,
        name: str,
        *,
        default_value: tuple[float, float, float] | None = None,
        **flags: Unpack[AttributeFlags],
    ) -> "Numeric3DoubleAttribute":
        return creation.add_vector(
            self._node, name, default_value=default_value, **flags
        )

    def add_string(
        self, name: str, **flags: Unpack[AttributeFlags]
    ) -> "TypedStringAttribute":
        return creation.add_string(self._node, name, **flags)

    def add_enum(
        self,
        name: str,
        options: Sequence[str] | Mapping[str, int],
        *,
        default_value: int | None = None,
        **flags: Unpack[AttributeFlags],
    ) -> "EnumAttribute":
        return creation.add_enum(
            self._node, name, options, default_value=default_value, **flags
        )

    def add_matrix(
        self, name: str, **flags: Unpack[AttributeFlags]
    ) -> "MatrixAttribute":
        return creation.add_matrix(self._node, name, **flags)

    def add_message(
        self, name: str, **flags: Unpack[AttributeFlags]
    ) -> "MessageAttribute":
        return creation.add_message(self._node, name, **flags)
