import importlib
import sys

import maya.cmds as cmds
import pytest
from maya_brew import OpenMaya2
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    discover_attribute_families,
    discover_attribute_subtypes,
)
from tools.attribute_hierarchy.generate import write_attribute_snapshot


@pytest.fixture
def native_attribute_plugs():
    node = cmds.createNode("network", name="attribute_type_inventory")
    creation_flags = {
        "floatValue": {"attributeType": "float"},
        "longValue": {"attributeType": "long"},
        "angleValue": {"attributeType": "doubleAngle"},
        "distanceValue": {"attributeType": "doubleLinear"},
        "timeValue": {"attributeType": "time"},
        "stringValue": {"dataType": "string"},
        "doubleArrayValue": {"dataType": "doubleArray"},
        "matrixValue": {"dataType": "matrix"},
        "messageValue": {"attributeType": "message"},
        "enumValue": {"attributeType": "enum", "enumName": "off:on"},
        "floatMatrixValue": {"attributeType": "fltMatrix"},
        "typedVector": {"dataType": "double3"},
        "numericVector": {"attributeType": "double3"},
        "multiDouble": {"attributeType": "double", "multi": True},
    }
    for name, flags in creation_flags.items():
        cmds.addAttr(node, longName=name, **flags)
    for axis in "XYZ":
        cmds.addAttr(
            node,
            longName="numericVector" + axis,
            attributeType="double",
            parent="numericVector",
        )
    cmds.setAttr(node + ".multiDouble[7]", 2.5)

    plugs = {}
    for name in (*creation_flags, "multiDouble[7]"):
        selection = OpenMaya2.MSelectionList()
        selection.add(f"{node}.{name}")
        plugs[name] = selection.getPlug(0)
    return plugs


@pytest.fixture
def temporary_package_loader(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(tmp_path))
    loaded_packages: list[str] = []

    def load(package_name: str, files: dict[str, str] | None = None):
        package_path = tmp_path / package_name
        package_path.mkdir(parents=True, exist_ok=True)
        for filename, content in (files or {}).items():
            (package_path / filename).write_text(content, encoding="utf-8")
        importlib.invalidate_caches()
        loaded_packages.append(package_name)
        return importlib.import_module(package_name)

    yield load

    for package_name in loaded_packages:
        for name in tuple(sys.modules):
            if name == package_name or name.startswith(package_name + "."):
                del sys.modules[name]


@pytest.fixture
def temporary_attribute_snapshot(tmp_path, temporary_package_loader):
    package_name = "brew_attribute_registry_test"
    version = cmds.about(majorVersion=True)
    write_attribute_snapshot(
        discover_attribute_families(),
        discover_attribute_subtypes(),
        version,
        destination_root=tmp_path / package_name,
    )
    root = temporary_package_loader(package_name)
    snapshot = importlib.import_module(f"{package_name}.maya_{version}.constants")

    return root, snapshot


@pytest.fixture
def patched_attribute_snapshot(temporary_attribute_snapshot, monkeypatch):
    from maya_brew.attributes import casting
    from maya_brew.attributes._foundation import attribute_registry

    root, snapshot = temporary_attribute_snapshot
    monkeypatch.setattr(
        attribute_registry,
        attribute_registry.generated_package_name.__name__,
        lambda: root.__name__,
    )
    monkeypatch.setattr(casting, "_REGISTRY", attribute_registry.AttributeRegistry())
    return snapshot

