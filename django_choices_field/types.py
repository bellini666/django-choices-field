import enum
from typing import TYPE_CHECKING, Self

from django.db import models


class IntegerChoicesFlag(models.IntegerChoices, enum.Flag):
    """Enumerated integer choices."""

    if TYPE_CHECKING:

        def __or__(self, other: Self) -> Self: ...

        def __and__(self, other: Self) -> Self: ...

        def __xor__(self, other: Self) -> Self: ...

        def __invert__(self) -> Self: ...

        __ror__ = __or__
        __rand__ = __and__
        __rxor__ = __xor__
