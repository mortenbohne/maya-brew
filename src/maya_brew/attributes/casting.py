from .. import OpenMaya2
from ._foundation.attribute_extensions import Attribute
from ._foundation.attribute_registry import AttributeRegistry
from ._foundation.native_attribute_hierarchy import query_attribute_type


_REGISTRY = AttributeRegistry()


def cast(plug_or_path: OpenMaya2.MPlug | str) -> Attribute:
    plug = Attribute(plug_or_path).plug
    attribute_type = query_attribute_type(plug)
    attribute_class = _REGISTRY.get_class(attribute_type)
    return attribute_class(plug)
