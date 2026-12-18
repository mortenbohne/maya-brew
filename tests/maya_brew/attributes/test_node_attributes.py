import maya.cmds as cmds
import pytest
from maya_brew import attribute_types
from maya_brew.attributes._foundation.attribute_extensions import Attribute
from maya_brew.exceptions import AttributeCastingException


@pytest.fixture
def transform():
    from maya_brew import node_types

    return node_types.Transform.create("node_attributes_transform")


def test_call_returns_attribute_by_name(transform):
    translate = transform.attributes("translate")

    assert type(translate) is attribute_types.Numeric3DoubleAttribute
    assert translate.name() == f"{transform}.translate".lstrip("|")


def test_call_checks_expected_type(transform):
    translate = transform.attributes(
        "translate", attribute_types.Numeric3DoubleAttribute
    )

    assert translate.get() == (0.0, 0.0, 0.0)
    with pytest.raises(AttributeCastingException):
        transform.attributes("translate", attribute_types.NumericDoubleAttribute)


def test_list_attr_returns_wrapped_attributes(transform):
    attributes = transform.attributes.list_attr()

    assert attributes
    assert all(isinstance(attribute, Attribute) for attribute in attributes)


def test_list_attr_filters_by_class(transform):
    distances = transform.attributes.list_attr(attribute_types.UnitDistanceAttribute)
    booleans = transform.attributes.list_attr(attribute_types.NumericBooleanAttribute)

    assert distances
    assert all(isinstance(a, attribute_types.UnitDistanceAttribute) for a in distances)
    assert all(isinstance(a, attribute_types.NumericBooleanAttribute) for a in booleans)


def test_list_attr_passes_list_attr_flags(transform):
    transform.attributes.add_float("weight")

    user_defined = transform.attributes.list_attr(userDefined=True)

    assert [attribute.name().rpartition(".")[2] for attribute in user_defined] == [
        "weight"
    ]


def test_has_attr(transform):
    assert transform.attributes.has_attr("translate")
    assert not transform.attributes.has_attr("weight")


@pytest.mark.parametrize(
    "method, args, expected_class",
    [
        ("add_bool", (), "NumericBooleanAttribute"),
        ("add_int", (), "NumericIntAttribute"),
        ("add_float", (), "NumericDoubleAttribute"),
        ("add_vector", (), "Numeric3DoubleAttribute"),
        ("add_string", (), "TypedStringAttribute"),
        ("add_enum", (["off", "on"],), "EnumAttribute"),
        ("add_matrix", (), "MatrixAttribute"),
        ("add_message", (), "MessageAttribute"),
    ],
)
def test_add_methods_create_on_the_node(transform, method, args, expected_class):
    attribute = getattr(transform.attributes, method)("created", *args)

    assert type(attribute) is getattr(attribute_types, expected_class)
    assert transform.attributes.has_attr("created")


def test_add_methods_forward_options(transform):
    transform.attributes.add_float(
        "weight", default_value=2.0, min_value=0.0, keyable=True
    )

    assert cmds.getAttr(f"{transform}.weight") == 2.0
    assert cmds.attributeQuery("weight", node=str(transform), minimum=True) == [0.0]
    assert cmds.attributeQuery("weight", node=str(transform), keyable=True)
