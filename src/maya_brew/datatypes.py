"""OpenMaya value types that also convert to and compare with plain tuples.

Each class subclasses its OpenMaya type, so instances are valid anywhere Maya
expects one. OpenMaya operators return the base type; wrap the result again,
e.g. ``Matrix(a * b)``, to get these methods back.
"""

from collections.abc import Sequence

from . import OpenMaya2


def _comparable_values(other: object) -> tuple[float, ...] | None:
    if isinstance(other, OpenMaya2.MMatrix):
        return Matrix(other).as_tuple()
    if isinstance(other, OpenMaya2.MVector):
        return Vector(other).as_tuple()
    if isinstance(other, Sequence):
        return tuple(other)
    return None


class _ComparesAsTuple:
    """Exact element-wise equality with the OpenMaya type and number sequences."""

    def as_tuple(self) -> tuple[float, ...]:
        raise NotImplementedError

    def __eq__(self, other: object) -> bool:
        values = _comparable_values(other)
        if values is None:
            return NotImplemented
        return self.as_tuple() == values

    # OpenMaya defines its own __ne__, which rejects anything but its own type.
    def __ne__(self, other: object) -> bool:
        equal = self.__eq__(other)
        return equal if equal is NotImplemented else not equal


class Matrix(_ComparesAsTuple, OpenMaya2.MMatrix):
    def as_tuple(self) -> tuple[float, ...]:
        """Return the 16 elements in row-major order."""
        return tuple(self[index] for index in range(16))

    def rows(self) -> tuple[tuple[float, float, float, float], ...]:
        values = self.as_tuple()
        return tuple(
            (values[start], values[start + 1], values[start + 2], values[start + 3])
            for start in range(0, 16, 4)
        )


class Vector(_ComparesAsTuple, OpenMaya2.MVector):
    def as_tuple(self) -> tuple[float, float, float]:
        return self[0], self[1], self[2]
