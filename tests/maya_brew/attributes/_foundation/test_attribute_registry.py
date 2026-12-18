import maya.cmds as cmds
import pytest
from maya_brew.attributes._foundation.native_attribute_hierarchy import (
    AttributeType,
    query_attribute_type,
)
from maya_brew.exceptions import MayaBrewAttributeError


@pytest.fixture
def registry(patched_attribute_snapshot):
    from maya_brew.attributes._foundation import attribute_registry

    return attribute_registry.AttributeRegistry()


@pytest.fixture
def registry_target(registry, patched_attribute_snapshot, non_dag_plug):
    attribute_type = query_attribute_type(non_dag_plug)
    family_type = AttributeType(attribute_type.family)
    return {
        "registry": registry,
        "attribute_type": attribute_type,
        "family_type": family_type,
        "family_class": patched_attribute_snapshot.TYPE_CLASSES[family_type],
    }


def test_registry_loads_native_snapshot_classes(patched_attribute_snapshot, registry):
    for (
        attribute_type,
        expected_class,
    ) in patched_attribute_snapshot.TYPE_CLASSES.items():
        assert registry.get_class(attribute_type) is expected_class
        assert registry.get_class(attribute_type) is expected_class


def test_registry_class_wraps_native_plug(
    patched_attribute_snapshot, non_dag_plug, registry_target
):
    wrapper = registry_target["registry"].get_class(registry_target["attribute_type"])
    attribute = wrapper(non_dag_plug)

    assert (
        type(attribute)
        is patched_attribute_snapshot.TYPE_CLASSES[registry_target["attribute_type"]]
    )
    assert attribute._attribute_type == registry_target["attribute_type"]
    assert attribute.plug.name() == non_dag_plug.name()
    assert str(attribute) == non_dag_plug.name()
    assert cmds.getAttr(str(attribute)) == cmds.getAttr(non_dag_plug.name())


def test_registry_falls_back_to_family_class_when_subtype_missing(
    registry_target, monkeypatch
):
    narrowed = dict(registry_target["registry"]._type_classes)
    narrowed.pop(registry_target["attribute_type"])
    monkeypatch.setattr(registry_target["registry"], "_type_classes", narrowed)

    assert (
        registry_target["registry"].get_class(registry_target["attribute_type"])
        is registry_target["family_class"]
    )


def test_registry_wraps_missing_type_without_family_fallback(
    registry_target, monkeypatch
):
    narrowed = dict(registry_target["registry"]._type_classes)
    narrowed.pop(registry_target["attribute_type"])
    narrowed.pop(registry_target["family_type"])
    monkeypatch.setattr(registry_target["registry"], "_type_classes", narrowed)

    with pytest.raises(MayaBrewAttributeError):
        registry_target["registry"].get_class(registry_target["attribute_type"])


def test_registry_imports_snapshot_once_per_instance(non_dag_plug, monkeypatch):
    from maya_brew.attributes._foundation import attribute_registry

    calls: list[str] = []
    import_module = attribute_registry.importlib.import_module

    def tracked(name: str):
        calls.append(name)
        return import_module(name)

    monkeypatch.setattr(attribute_registry.importlib, "import_module", tracked)
    registry = attribute_registry.AttributeRegistry()
    attribute_type = query_attribute_type(non_dag_plug)

    registry.get_class(attribute_type)
    registry.get_class(attribute_type)

    assert len(calls) == 1


@pytest.fixture
def snapshotless_registry(temporary_package_loader, monkeypatch):
    from maya_brew.attributes._foundation import attribute_registry

    empty_root = temporary_package_loader("brew_snapshotless_attributes")
    monkeypatch.setattr(
        attribute_registry, "generated_package_name", lambda: empty_root.__name__
    )
    return attribute_registry.AttributeRegistry()


def _class_identity(wrapper):
    return (
        wrapper.__name__,
        wrapper._attribute_type,
        [base.__name__ for base in wrapper.__mro__],
    )


def test_registry_without_snapshot_builds_snapshot_equivalent_classes(
    patched_attribute_snapshot, snapshotless_registry
):
    runtime_classes = snapshotless_registry._type_classes

    assert runtime_classes.keys() == patched_attribute_snapshot.TYPE_CLASSES.keys()
    for (
        attribute_type,
        snapshot_class,
    ) in patched_attribute_snapshot.TYPE_CLASSES.items():
        assert _class_identity(runtime_classes[attribute_type]) == _class_identity(
            snapshot_class
        )


def test_registry_without_snapshot_wraps_native_plug(
    snapshotless_registry, native_attribute_plugs
):
    plug = native_attribute_plugs["numericVector"]
    wrapper = snapshotless_registry.get_class(query_attribute_type(plug))

    attribute = wrapper(plug)
    attribute.set((1.0, 2.0, 3.0))

    assert type(attribute).__name__ == "Numeric3DoubleAttribute"
    assert attribute.get() == (1.0, 2.0, 3.0)


def test_registry_reraises_broken_snapshot_import(tmp_path, monkeypatch):
    from maya_brew.attributes._foundation import attribute_registry

    package_name = "brew_broken_attribute_snapshot"
    snapshot = tmp_path / package_name / f"maya_{cmds.about(majorVersion=True)}"
    snapshot.mkdir(parents=True)
    (snapshot / "constants.py").write_text("import brew_module_that_does_not_exist\n")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.setattr(
        attribute_registry, "generated_package_name", lambda: package_name
    )

    with pytest.raises(ModuleNotFoundError, match="brew_module_that_does_not_exist"):
        attribute_registry.AttributeRegistry()


def test_registry_without_snapshot_resolves_class_and_alias_names(
    snapshotless_registry,
):
    canonical = snapshotless_registry.get_class_by_name("Numeric2IntAttribute")

    assert snapshotless_registry.get_class_by_name("Numeric2LongAttribute") is canonical
    with pytest.raises(MayaBrewAttributeError, match="NotAnAttributeClass"):
        snapshotless_registry.get_class_by_name("NotAnAttributeClass")
