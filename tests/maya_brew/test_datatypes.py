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
