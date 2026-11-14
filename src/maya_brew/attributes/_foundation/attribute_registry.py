"""Look up generated attribute classes for the active Maya major version."""

import importlib

from ... import _maya_cmds
from .. import _generated
from .attribute_extensions import Attribute
from .native_attribute_hierarchy import AttributeType


def generated_package_name() -> str:
    return _generated.__name__


class AttributeRegistry:
    def get_class(self, attribute_type: AttributeType) -> type[Attribute]:
        version = _maya_cmds.about(majorVersion=True)
        snapshot = importlib.import_module(
            f"{generated_package_name()}.maya_{version}.constants"
        )
        return snapshot.TYPE_CLASSES[attribute_type]
