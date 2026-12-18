"""Immutable OpenMaya value types that behave like tuples.

Each class subclasses its OpenMaya type, so instances are valid anywhere Maya
expects one. Like tuples they compare equal to and hash like number sequences,
and cannot change in place: ``+=`` and friends rebind to a new value, and
mutating methods raise ``TypeError``. OpenMaya operators return the base type;
wrap the result again, e.g. ``Matrix(a * b)``, to get these methods back.
"""

from collections.abc import Sequence
from typing import Any, NoReturn, Self

from . import OpenMaya2


def _comparable_values(other: object) -> tuple[float, ...] | None:
    if isinstance(other, OpenMaya2.MMatrix):
        return Matrix(other).as_tuple()
    if isinstance(other, OpenMaya2.MVector):
        return Vector(other).as_tuple()
    if isinstance(other, Sequence):
        return tuple(other)
    return None


class _TupleLike:
    """Exact element-wise equality, hashing, copying and no in-place mutation."""

    _openmaya_type: type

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

    def __hash__(self) -> int:
        return hash(self.as_tuple())

    def __reduce__(self) -> tuple[type[Self], tuple[tuple[float, ...]]]:
        return type(self), (self.as_tuple(),)

    def _rewrap(self, result: Any) -> Any:
        if not isinstance(result, self._openmaya_type):
            return result
        # The concrete class is the OpenMaya subclass, whose constructor takes values.
        wrapper: Any = type(self)
        return wrapper(result)

    # In-place operators rebind to a new value, as they do for tuples.
    def __iadd__(self, other: Any) -> Any:
        return self._rewrap(self + other)

    def __isub__(self, other: Any) -> Any:
        return self._rewrap(self - other)

    def __imul__(self, other: Any) -> Any:
        return self._rewrap(self * other)

    def __setitem__(self, index: Any, value: Any) -> NoReturn:
        self._refuse_mutation()

    def _refuse_mutation(self) -> NoReturn:
        name = type(self).__name__
        raise TypeError(
            f"{name} is immutable; modify a plain OpenMaya2.{self._openmaya_type.__name__} "
            f"copy and wrap it in {name}(...) again."
        )


class Matrix(_TupleLike, OpenMaya2.MMatrix):
    _openmaya_type = OpenMaya2.MMatrix

    def as_tuple(self) -> tuple[float, ...]:
        """Return the 16 elements in row-major order."""
        return tuple(self[index] for index in range(16))

    def rows(self) -> tuple[tuple[float, float, float, float], ...]:
        values = self.as_tuple()
        return tuple(
            (values[start], values[start + 1], values[start + 2], values[start + 3])
            for start in range(0, 16, 4)
        )

    def setElement(self, *args: Any) -> NoReturn:
        self._refuse_mutation()

    def setToIdentity(self) -> NoReturn:
        self._refuse_mutation()

    def setToProduct(self, *args: Any) -> NoReturn:
        self._refuse_mutation()


class Vector(_TupleLike, OpenMaya2.MVector):
    _openmaya_type = OpenMaya2.MVector

    def as_tuple(self) -> tuple[float, float, float]:
        return self[0], self[1], self[2]

    def __itruediv__(self, other: Any) -> Any:
        return self._rewrap(self / other)

    def normalize(self) -> NoReturn:
        self._refuse_mutation()

    @property
    def x(self) -> float:
        return self[0]

    @x.setter
    def x(self, value: float) -> NoReturn:
        self._refuse_mutation()

    @property
    def y(self) -> float:
        return self[1]

    @y.setter
    def y(self, value: float) -> NoReturn:
        self._refuse_mutation()

    @property
    def z(self) -> float:
        return self[2]

    @z.setter
    def z(self, value: float) -> NoReturn:
        self._refuse_mutation()
