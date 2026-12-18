import copy
import pickle

import maya.cmds as cmds
import pytest
from maya_brew import OpenMaya2
from maya_brew.datatypes import Matrix, Vector

SCALED = tuple(2.0 * (row == column) for row in range(4) for column in range(4))


@pytest.fixture
def cube():
    return cmds.polyCube(name="datatype_cube")[0]


def test_matrix_converts_to_tuple_and_rows():
    matrix = Matrix(SCALED)

    assert matrix.as_tuple() == SCALED
    assert matrix.rows() == (
        (2.0, 0.0, 0.0, 0.0),
        (0.0, 2.0, 0.0, 0.0),
        (0.0, 0.0, 2.0, 0.0),
        (0.0, 0.0, 0.0, 2.0),
    )


def test_vector_converts_to_tuple():
    assert Vector(1.0, 2.0, 3.0).as_tuple() == (1.0, 2.0, 3.0)


@pytest.mark.parametrize(
    "other",
    [SCALED, list(SCALED), OpenMaya2.MMatrix(SCALED), Matrix(SCALED)],
    ids=["tuple", "list", "mmatrix", "matrix"],
)
def test_matrix_equals_same_values(other):
    matrix = Matrix(SCALED)

    assert matrix == other
    assert not matrix != other
    assert other == matrix


@pytest.mark.parametrize(
    "other",
    [
        (1.0, 2.0, 3.0),
        [1.0, 2.0, 3.0],
        OpenMaya2.MVector(1.0, 2.0, 3.0),
        Vector(1, 2, 3),
    ],
    ids=["tuple", "list", "mvector", "vector"],
)
def test_vector_equals_same_values(other):
    vector = Vector(1.0, 2.0, 3.0)

    assert vector == other
    assert not vector != other
    assert other == vector


@pytest.mark.parametrize(
    "other", [(1.0, 2.0, 4.0), (1.0, 2.0), "abc", 5, None, Matrix()]
)
def test_vector_differs_from_other_values(other):
    vector = Vector(1.0, 2.0, 3.0)

    assert vector != other
    assert not vector == other


def test_equality_is_exact():
    assert Vector(1.0, 0.0, 0.0) != (1.0 + 1e-12, 0.0, 0.0)


def test_openmaya_results_can_be_rewrapped():
    product = Matrix(SCALED) * Matrix(SCALED)

    assert type(product) is OpenMaya2.MMatrix
    assert Matrix(product).rows()[0] == (4.0, 0.0, 0.0, 0.0)
    assert type(Vector(Vector(1, 2, 3) + Vector(1, 1, 1))) is Vector


def test_datatypes_are_valid_openmaya_and_cmds_input(cube):
    translation = Matrix((1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 4.0, 5.0, 6.0, 1))

    assert OpenMaya2.MTransformationMatrix(translation).translation(
        OpenMaya2.MSpace.kWorld
    ) == Vector(4.0, 5.0, 6.0)
    assert OpenMaya2.MFnMatrixData().create(translation).apiTypeStr == "kMatrixData"

    cmds.xform(cube, matrix=translation)
    assert cmds.getAttr(f"{cube}.translate")[0] == (4.0, 5.0, 6.0)

    cmds.xform(cube, translation=Vector(7.0, 8.0, 9.0))
    assert cmds.getAttr(f"{cube}.translate")[0] == (7.0, 8.0, 9.0)


@pytest.mark.parametrize(
    "value, equal_tuple",
    [(Vector(1.0, 2.0, 3.0), (1.0, 2.0, 3.0)), (Matrix(SCALED), SCALED)],
    ids=["vector", "matrix"],
)
def test_hash_matches_equal_tuple(value, equal_tuple):
    assert hash(value) == hash(equal_tuple)
    assert {value: "found"}[equal_tuple] == "found"
    assert len({value, type(value)(equal_tuple), equal_tuple}) == 1


@pytest.mark.parametrize(
    "operation, expected",
    [
        (lambda v: v.__iadd__(Vector(1, 1, 1)), (2.0, 3.0, 4.0)),
        (lambda v: v.__isub__(Vector(1, 1, 1)), (0.0, 1.0, 2.0)),
        (lambda v: v.__imul__(2.0), (2.0, 4.0, 6.0)),
        (lambda v: v.__itruediv__(2.0), (0.5, 1.0, 1.5)),
    ],
    ids=["+=", "-=", "*=", "/="],
)
def test_vector_in_place_operators_rebind_to_new_vector(operation, expected):
    original = Vector(1.0, 2.0, 3.0)
    alias = original

    result = operation(original)

    assert type(result) is Vector
    assert result == expected
    assert alias == (1.0, 2.0, 3.0)


def test_vector_dot_product_stays_a_float():
    vector = Vector(1.0, 2.0, 3.0)

    vector *= Vector(1.0, 1.0, 1.0)

    assert vector == 6.0


def test_matrix_in_place_operators_rebind_to_new_matrix():
    matrix = Matrix()
    alias = matrix

    matrix *= Matrix(SCALED)

    assert type(matrix) is Matrix
    assert matrix == SCALED
    assert alias == Matrix()


@pytest.mark.parametrize(
    "mutate",
    [
        lambda: Vector().__setitem__(0, 1.0),
        lambda: setattr(Vector(), "x", 1.0),
        lambda: setattr(Vector(), "y", 1.0),
        lambda: setattr(Vector(), "z", 1.0),
        lambda: Vector(3, 4, 0).normalize(),
        lambda: Matrix().__setitem__(0, 1.0),
        lambda: Matrix().setElement(0, 0, 2.0),
        lambda: Matrix().setToIdentity(),
        lambda: Matrix().setToProduct(Matrix(), Matrix()),
    ],
    ids=[
        "vector[i]=",
        "vector.x=",
        "vector.y=",
        "vector.z=",
        "normalize",
        "matrix[i]=",
        "setElement",
        "setToIdentity",
        "setToProduct",
    ],
)
def test_mutation_raises(mutate):
    with pytest.raises(TypeError, match="is immutable"):
        mutate()


def test_non_mutating_openmaya_methods_still_work():
    assert Vector(3.0, 4.0, 0.0).normal() == OpenMaya2.MVector(3.0, 4.0, 0.0).normal()
    assert Vector(1.0, 2.0, 3.0).x == 1.0
    assert Matrix(Matrix(SCALED).inverse()).rows()[0] == (0.5, 0.0, 0.0, 0.0)


@pytest.mark.parametrize(
    "duplicate",
    [copy.copy, copy.deepcopy, lambda value: pickle.loads(pickle.dumps(value))],
    ids=["copy", "deepcopy", "pickle"],
)
@pytest.mark.parametrize(
    "value", [Vector(1.0, 2.0, 3.0), Matrix(SCALED)], ids=["vector", "matrix"]
)
def test_copy_and_pickle_preserve_type_and_value(duplicate, value):
    duplicated = duplicate(value)

    assert type(duplicated) is type(value)
    assert duplicated == value


def test_attribute_values_work_as_dict_keys(cube):
    from maya_brew.attributes import cast

    cmds.setAttr(f"{cube}.translate", 1.0, 2.0, 3.0)
    positions = {cast(f"{cube}.translate").get(): cube}

    assert positions[(1.0, 2.0, 3.0)] == cube
