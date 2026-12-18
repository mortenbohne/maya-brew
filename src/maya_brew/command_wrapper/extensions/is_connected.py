from typing import Any

from ... import _maya_cmds
from ..extension_utils import AttributeTarget, _attribute_target_names, _call_command


def isConnected(*args: AttributeTarget, **kwargs: Any) -> bool:
    targets = _attribute_target_names(args)
    return bool(_call_command("isConnected", _maya_cmds.isConnected, targets, kwargs))

