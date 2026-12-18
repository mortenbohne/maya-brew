from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .attributes._generated.maya_2027.classes import *  # noqa: F403, F401

from .attributes._foundation import attribute_extensions as _attribute_extensions


def __getattr__(name: str) -> type[_attribute_extensions.Attribute]:
    from .attributes.casting import _REGISTRY

    if name.startswith("_"):
        raise AttributeError(name)
    wrapper = _REGISTRY.get_class_by_name(name)
    globals()[name] = wrapper
    return wrapper
