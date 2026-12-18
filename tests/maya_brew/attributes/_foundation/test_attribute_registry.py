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


def test_registry_caches_class_lookup_per_instance(registry_target, monkeypatch):
    expected = registry_target["registry"].get_class(registry_target["attribute_type"])
    monkeypatch.setattr(registry_target["registry"], "_type_classes", {})

    assert (
        registry_target["registry"].get_class(registry_target["attribute_type"])
        is expected
    )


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
