from typing import TypeVar, overload

from .. import OpenMaya2
from ..exceptions import AttributeCastingException
from ._foundation.attribute_extensions import Attribute
from ._foundation.attribute_registry import AttributeRegistry
from ._foundation.native_attribute_hierarchy import query_attribute_type

_REGISTRY = AttributeRegistry()

T = TypeVar("T", bound=Attribute)


@overload
def cast(plug_or_path: OpenMaya2.MPlug | str) -> Attribute: ...


@overload
def cast(plug_or_path: OpenMaya2.MPlug | str, expected_type: type[T]) -> T: ...


def cast(
    plug_or_path: OpenMaya2.MPlug | str, expected_type: type[T] | None = None
) -> Attribute | T:
    """Wrap a plug or path, optionally checking an expected wrapper type."""
    plug = Attribute(plug_or_path).plug
    attribute_class = _REGISTRY.get_class(query_attribute_type(plug))
    attribute = attribute_class(plug)
    if expected_type is not None and not isinstance(attribute, expected_type):
        raise AttributeCastingException(
            f"Expected {expected_type.__name__} for {plug.name()!r}, "
            f"got {type(attribute).__name__}"
        )
    return attribute
