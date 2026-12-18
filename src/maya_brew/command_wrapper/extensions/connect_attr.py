from typing import Any

from ... import _maya_cmds
from ..extension_utils import AttributeTarget, _attribute_target_names, _call_command


def connectAttr(*args: AttributeTarget, **kwargs: Any) -> None:
    targets = _attribute_target_names(args)
    _call_command("connectAttr", _maya_cmds.connectAttr, targets, kwargs)

