import sys

import maya_brew as mb


def test_sketched_usage():
    transform = mb.node_types.Transform.create("top_level_cube")

    t = transform.attributes("translate", mb.attribute_types.Numeric3DoubleAttribute)

    assert repr(type(t)) == (
        "<class 'maya_brew.attribute_types.Numeric3DoubleAttribute'>"
    )
    assert str(t.get()) == "(0, 0, 0)"


def test_top_level_modules_are_imported():
    for name in ("node_types", "attribute_types", "datatypes", "cmds"):
        assert name in vars(mb)


def _resolves_from_public_module(cls):
    return getattr(sys.modules[cls.__module__], cls.__name__) is cls


def test_classes_report_and_resolve_from_public_modules():
    transform = mb.node_types.Transform.create("public_path_transform")
    network = mb.node_types.Network.create("public_path_network")
    translate = transform.attributes("translate")

    for cls in (type(transform), type(network), type(translate)):
        assert cls.__module__ in ("maya_brew.node_types", "maya_brew.attribute_types")
        assert _resolves_from_public_module(cls)


def test_runtime_built_attribute_classes_report_public_module(monkeypatch, tmp_path):
    from maya_brew.attributes._foundation import attribute_registry

    monkeypatch.syspath_prepend(str(tmp_path))
    (tmp_path / "brew_empty_attribute_root").mkdir()
    monkeypatch.setattr(
        attribute_registry,
        "generated_package_name",
        lambda: "brew_empty_attribute_root",
    )

    registry = attribute_registry.AttributeRegistry()

    assert {cls.__module__ for cls in registry._type_classes.values()} == {
        "maya_brew.attribute_types"
    }
