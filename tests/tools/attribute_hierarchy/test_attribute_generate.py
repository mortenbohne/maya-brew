# @not-generated

import importlib
import sys

import maya.cmds as cmds
import pytest
from maya_brew import OpenMaya2
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    AttributeType,
    discover_attribute_families,
    discover_attribute_subtypes,
)


@pytest.fixture
def native_inventory():
    return discover_attribute_families(), discover_attribute_subtypes()


@pytest.fixture
def load_generated_package(tmp_path, monkeypatch):
    package_name = "brew_attribute_generation_test"
    package_path = tmp_path / package_name
    package_path.mkdir()
    monkeypatch.syspath_prepend(str(tmp_path))

    def load(artifacts):
        for filename, content in artifacts.items():
            (package_path / filename).write_text(content, encoding="utf-8")
        importlib.invalidate_caches()
        classes = importlib.import_module(f"{package_name}.classes")
        constants = importlib.import_module(f"{package_name}.constants")
        return classes, constants.TYPE_CLASSES

    yield load
    for name in tuple(sys.modules):
        if name == package_name or name.startswith(package_name + "."):
            del sys.modules[name]


@pytest.fixture
def snapshot_destination(tmp_path, monkeypatch):
    package_name = "brew_attribute_snapshot_test"
    monkeypatch.syspath_prepend(str(tmp_path))
    yield package_name, tmp_path / package_name
    for name in tuple(sys.modules):
        if name == package_name or name.startswith(package_name + "."):
            del sys.modules[name]


def test_generation_is_deterministic_and_compiles(native_inventory):
    from tools.attribute_hierarchy import generate

    families, subtypes = native_inventory
    artifacts = generate.generate_attribute_files(families, subtypes)
    reversed_families = dict(reversed(list(families.items())))
    reversed_subtypes = {
        family: {
            value: tuple(reversed(names))
            for value, names in reversed(list(values.items()))
        }
        for family, values in reversed(list(subtypes.items()))
    }

    assert artifacts == generate.generate_attribute_files(
        reversed_families, reversed_subtypes
    )
    assert set(artifacts) == {
        "classes.py",
        "classes.pyi",
        "constants.py",
        "__init__.py",
    }
    assert generate.HEADER == "# AUTO-GENERATED; DO NOT EDIT.\n# @generated\n"
    assert artifacts["__init__.py"] == generate.HEADER
    for filename, content in artifacts.items():
        assert content.startswith(generate.HEADER)
        compile(content, filename, "exec")


def test_generated_classes_preserve_native_identity(
    native_inventory, load_generated_package
):
    from tools.attribute_hierarchy import generate

    families, subtypes = native_inventory
    artifacts = generate.generate_attribute_files(families, subtypes)
    classes, type_classes = load_generated_package(artifacts)
    expected_types = {AttributeType(name) for name in families}
    expected_types.update(
        AttributeType(family, value)
        for family, values in subtypes.items()
        for value in values
    )

    assert type_classes.keys() == expected_types
    assert len(set(type_classes.values())) == len(expected_types)
    for attribute_type, wrapper in type_classes.items():
        assert wrapper._attribute_type == attribute_type

    for name, family in families.items():
        wrapper = type_classes[AttributeType(name)]
        assert getattr(classes, name.removeprefix("MFn")) is wrapper
        parent_name = family.parent
        if parent_name is not None:
            assert issubclass(wrapper, type_classes[AttributeType(parent_name)])

    for family, values in subtypes.items():
        parent = type_classes[AttributeType(family)]
        prefix = family.removeprefix("MFn").removesuffix("Attribute")
        for value, aliases in values.items():
            wrapper = type_classes[AttributeType(family, value)]
            assert issubclass(wrapper, parent)
            for alias in aliases:
                name = f"{prefix}{alias.removeprefix('k')}Attribute"
                assert getattr(classes, name) is wrapper


def test_snapshot_writer_writes_versioned_artifacts(
    native_inventory, snapshot_destination
):
    from tools.attribute_hierarchy import generate

    families, subtypes = native_inventory
    _, destination_root = snapshot_destination
    version = cmds.about(majorVersion=True)
    snapshot_directory = destination_root / f"maya_{version}"
    expected = generate.generate_attribute_files(families, subtypes)

    for _ in range(2):
        generate.write_attribute_snapshot(
            families, subtypes, version, destination_root=destination_root
        )

        assert {path.name for path in destination_root.iterdir()} == {f"maya_{version}"}
        assert {path.name for path in snapshot_directory.iterdir()} == expected.keys()
        for filename, content in expected.items():
            assert (snapshot_directory / filename).read_bytes() == content.encode(
                "utf-8"
            )


def test_written_snapshot_imports_with_native_type_lookup(
    native_inventory, snapshot_destination
):
    from tools.attribute_hierarchy import generate

    families, subtypes = native_inventory
    package_name, destination_root = snapshot_destination
    version = cmds.about(majorVersion=True)
    generate.write_attribute_snapshot(
        families, subtypes, version, destination_root=destination_root
    )
    importlib.invalidate_caches()

    classes = importlib.import_module(f"{package_name}.maya_{version}.classes")
    constants = importlib.import_module(f"{package_name}.maya_{version}.constants")

    assert len(constants.TYPE_CLASSES) == len(families) + sum(
        len(values) for values in subtypes.values()
    )
    for attribute_type, wrapper in constants.TYPE_CLASSES.items():
        assert wrapper._attribute_type == attribute_type
    float_type = AttributeType("MFnNumericAttribute", OpenMaya2.MFnNumericData.kFloat)
    assert constants.TYPE_CLASSES[float_type] is classes.NumericFloatAttribute
    assert classes.NumericIntAttribute is classes.NumericLongAttribute


def test_committed_snapshot_matches_generator(native_inventory):
    from pathlib import Path

    from maya_brew.attributes import _generated
    from tools.attribute_hierarchy.generate import generate_attribute_files

    version = cmds.about(majorVersion=True)
    snapshot = Path(_generated.__file__).parent / f"maya_{version}"

    artifacts = generate_attribute_files(*native_inventory)

    stale = [
        filename
        for filename, content in artifacts.items()
        if (snapshot / filename).read_text(encoding="utf-8") != content
    ]
    assert not stale, (
        f"Committed attribute snapshot for Maya {version} is stale: {stale}. "
        "Regenerate with `mayapy -m tools.generate`."
    )
