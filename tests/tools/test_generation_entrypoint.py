from types import SimpleNamespace

import maya.cmds as cmds
import pytest
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    discover_attribute_families,
    discover_attribute_subtypes,
)
from maya_brew.command_wrapper import _generated as command_generated
from maya_brew.nodes import _generated as node_generated
from tools import generate as entrypoint
from tools.attribute_hierarchy.generate import generate_attribute_files


@pytest.fixture
def generated_destinations(tmp_path, monkeypatch):
    roots = {kind: tmp_path / kind for kind in ("nodes", "commands", "attributes")}
    for root in roots.values():
        root.mkdir()
    monkeypatch.setattr(node_generated, "__file__", str(roots["nodes"] / "__init__.py"))
    monkeypatch.setattr(
        command_generated, "__file__", str(roots["commands"] / "__init__.py")
    )
    monkeypatch.setattr(
        entrypoint,
        "attribute_generated",
        SimpleNamespace(__file__=str(roots["attributes"] / "__init__.py")),
        raising=False,
    )
    return roots


def test_entrypoint_writes_nodes_commands_and_attributes(generated_destinations):
    version = cmds.about(majorVersion=True)

    entrypoint.generate()

    expected_files = {
        "nodes": {"classes.py", "classes.pyi", "constants.py", "__init__.py"},
        "commands": {
            "commands.py",
            "commands.pyi",
            "concrete_nodes.pyi",
            "_commands_ls.pyi",
            "__init__.py",
        },
        "attributes": {"classes.py", "classes.pyi", "constants.py", "__init__.py"},
    }
    for kind, filenames in expected_files.items():
        snapshot = generated_destinations[kind] / f"maya_{version}"
        assert snapshot.is_dir(), f"Missing {kind} snapshot for Maya {version}"
        assert {path.name for path in snapshot.iterdir()} == filenames
        for filename in filenames:
            source = (snapshot / filename).read_text(encoding="utf-8")
            compile(source, str(snapshot / filename), "exec")

    expected_attributes = generate_attribute_files(
        discover_attribute_families(), discover_attribute_subtypes()
    )
    snapshot = generated_destinations["attributes"] / f"maya_{version}"
    for filename, content in expected_attributes.items():
        assert (snapshot / filename).read_bytes() == content.encode("utf-8")

