"""Generate versioned node, command, and attribute artifacts for Maya.

Usage:
    mayapy -m tools.generate

The entry point coordinates three generation pipelines:

1) Node hierarchy snapshots (`tools.node_hierarchy.generate`), which emit
   classes/stubs and a `TYPE_CLASSES` map for the active Maya major version.
2) Command wrapper files (`tools.command_wrapper.generate`), which emit runtime
   wrappers and `.pyi` stubs based on extension metadata and `cmds.help()`.
3) Attribute hierarchy snapshots (`tools.attribute_hierarchy.generate`), which
   emit extensible classes/stubs and a native attribute `TYPE_CLASSES` map.

Artifacts are written under generated packages for the active Maya major version.
"""

from pathlib import Path
from typing import cast

import maya.cmds as cmds
from maya_brew.attributes import _generated as attribute_generated
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    discover_attribute_families,
    discover_attribute_subtypes,
)
from maya_brew.log import get_logger
from maya_brew.nodes import _generated
from maya_brew.nodes._foundation.native_node_hierarchy import discover_node_types
from maya_brew.nodes._foundation.node_registry import snapshot_package_name
from tools.attribute_hierarchy.generate import write_attribute_snapshot
from tools.command_wrapper.generate import write_wrappers
from tools.node_hierarchy.generate import generate_node_files

logger = get_logger(__name__)
logger.setLevel("INFO")


def generate() -> None:
    """Regenerate node, command, and attribute artifacts for this Maya session."""
    nodes = discover_node_types()
    version = cmds.about(majorVersion=True)
    package_name = snapshot_package_name(version)
    destination = (
        Path(cast(str, _generated.__file__)).parent / package_name.rpartition(".")[2]
    )
    destination.mkdir(exist_ok=True)
    for filename, content in generate_node_files(nodes).items():
        (destination / filename).write_text(content, encoding="utf-8", newline="\n")
    write_wrappers(nodes, version)
    write_attribute_snapshot(
        discover_attribute_families(),
        discover_attribute_subtypes(),
        version,
        destination_root=Path(cast(str, attribute_generated.__file__)).parent,
    )
    logger.info(f"Generated node, command, and attribute wrappers for Maya {version}")


if __name__ == "__main__":
    generate()
