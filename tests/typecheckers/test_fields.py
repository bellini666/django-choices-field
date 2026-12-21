import pytest
from inline_snapshot import snapshot

from .utils import (
    Result,
    requires_mypy,
    requires_pyright,
    requires_ty,
    typecheck,
)

pytestmark = [requires_pyright, requires_mypy, requires_ty]


CODE = """
from django.db import models

from django_choices_field import IntegerChoicesField, TextChoicesField
from django_choices_field.fields import IntegerChoicesFlagField
from django_choices_field.types import IntegerChoicesFlag


class TextEnum(models.TextChoices):
    FOO = "foo", "Foo Description"
    BAR = "bar", "Bar Description"


class IntegerEnum(models.IntegerChoices):
    FOO = 1, "Foo Description"
    BAR = 2, "Bar Description"


class IntegerFlagEnum(IntegerChoicesFlag):
    FOO = 1
    BAR = 2


class MyModel(models.Model):
    # TextChoicesField - non-null
    text_field = TextChoicesField(
        choices_enum=TextEnum,
        default=TextEnum.FOO,
    )
    # TextChoicesField - nullable
    text_field_nullable = TextChoicesField(
        choices_enum=TextEnum,
        null=True,
    )
    # IntegerChoicesField - non-null
    int_field = IntegerChoicesField(
        choices_enum=IntegerEnum,
        default=IntegerEnum.FOO,
    )
    # IntegerChoicesField - nullable
    int_field_nullable = IntegerChoicesField(
        choices_enum=IntegerEnum,
        null=True,
    )
    # IntegerChoicesFlagField - non-null
    flag_field = IntegerChoicesFlagField(
        choices_enum=IntegerFlagEnum,
        default=IntegerFlagEnum.FOO,
    )
    # IntegerChoicesFlagField - nullable
    flag_field_nullable = IntegerChoicesFlagField(
        choices_enum=IntegerFlagEnum,
        null=True,
    )

    class Meta:
        app_label = "test"


instance = MyModel()

# Reveal types for non-null fields
reveal_type(instance.text_field)
reveal_type(instance.int_field)
reveal_type(instance.flag_field)

# Reveal types for nullable fields
reveal_type(instance.text_field_nullable)
reveal_type(instance.int_field_nullable)
reveal_type(instance.flag_field_nullable)
"""


def test_field_types(subtests: pytest.Subtests):
    results = typecheck(CODE)

    with subtests.test(msg="pyright"):
        assert results.pyright == snapshot(
            [
                Result(
                    type="information",
                    message='Type of "instance.text_field" is "TextEnum"',
                    line=63,
                    column=13,
                ),
                Result(
                    type="information",
                    message='Type of "instance.int_field" is "IntegerEnum"',
                    line=64,
                    column=13,
                ),
                Result(
                    type="information",
                    message='Type of "instance.flag_field" is "IntegerFlagEnum"',
                    line=65,
                    column=13,
                ),
                Result(
                    type="information",
                    message='Type of "instance.text_field_nullable" is "TextEnum | None"',
                    line=68,
                    column=13,
                ),
                Result(
                    type="information",
                    message='Type of "instance.int_field_nullable" is "IntegerEnum | None"',
                    line=69,
                    column=13,
                ),
                Result(
                    type="information",
                    message='Type of "instance.flag_field_nullable" is "IntegerFlagEnum | None"',
                    line=70,
                    column=13,
                ),
            ]
        )

    with subtests.test(msg="mypy"):
        assert results.mypy == snapshot(
            [
                Result(
                    type="note",
                    message='Revealed type is "mypy_test.TextEnum"',
                    line=63,
                    column=13,
                ),
                Result(
                    type="note",
                    message='Revealed type is "mypy_test.IntegerEnum"',
                    line=64,
                    column=13,
                ),
                Result(
                    type="note",
                    message='Revealed type is "mypy_test.IntegerFlagEnum"',
                    line=65,
                    column=13,
                ),
                Result(
                    type="note",
                    message='Revealed type is "mypy_test.TextEnum | None"',
                    line=68,
                    column=13,
                ),
                Result(
                    type="note",
                    message='Revealed type is "mypy_test.IntegerEnum | None"',
                    line=69,
                    column=13,
                ),
                Result(
                    type="note",
                    message='Revealed type is "mypy_test.IntegerFlagEnum | None"',
                    line=70,
                    column=13,
                ),
            ]
        )

    with subtests.test(msg="ty"):
        assert results.ty == snapshot(
            [
                Result(
                    type="information",
                    message="Revealed type: `TextEnum`",
                    line=63,
                    column=13,
                ),
                Result(
                    type="information",
                    message="Revealed type: `IntegerEnum`",
                    line=64,
                    column=13,
                ),
                Result(
                    type="information",
                    message="Revealed type: `IntegerFlagEnum`",
                    line=65,
                    column=13,
                ),
                Result(
                    type="information",
                    message="Revealed type: `TextEnum | None`",
                    line=68,
                    column=13,
                ),
                Result(
                    type="information",
                    message="Revealed type: `IntegerEnum | None`",
                    line=69,
                    column=13,
                ),
                Result(
                    type="information",
                    message="Revealed type: `IntegerFlagEnum | None`",
                    line=70,
                    column=13,
                ),
            ]
        )


USAGE_CODE = """
from typing import Generic, TypeVar

from django.db import models
from typing_extensions import assert_type

from django_choices_field import IntegerChoicesField, TextChoicesField
from django_choices_field.fields import IntegerChoicesFlagField
from django_choices_field.types import IntegerChoicesFlag


class TextEnum(models.TextChoices):
    FOO = "foo", "Foo Description"


class IntegerEnum(models.IntegerChoices):
    FOO = 1, "Foo Description"


class IntegerFlagEnum(IntegerChoicesFlag):
    FOO = 1


def text_or_none() -> TextEnum | None:
    return None


def integer_or_none() -> IntegerEnum | None:
    return None


def flag_or_none() -> IntegerFlagEnum | None:
    return None


T = TypeVar("T", bound=models.TextChoices)


class GenericField(TextChoicesField[T], Generic[T]):
    pass


class FixedField(TextChoicesField[TextEnum]):
    def __init__(self) -> None:
        super().__init__(TextEnum, default=TextEnum.FOO)


class MyModel(models.Model):
    generic = GenericField(TextEnum)
    fixed = FixedField()

    class Meta:
        app_label = "test"


assert_type(MyModel().generic, TextEnum)
assert_type(MyModel().fixed, TextEnum)

TextChoicesField(TextEnum, null=True, default=None)
IntegerChoicesField(IntegerEnum, null=True, default=None)
IntegerChoicesFlagField(IntegerFlagEnum, null=True, default=None)

TextChoicesField(TextEnum, null=True, default=text_or_none)
IntegerChoicesField(IntegerEnum, null=True, default=integer_or_none)
IntegerChoicesFlagField(IntegerFlagEnum, null=True, default=flag_or_none)

# Invalid defaults
TextChoicesField(TextEnum, default="foo")
IntegerChoicesField(IntegerEnum, default=1)
IntegerChoicesFlagField(IntegerFlagEnum, default=1)
"""


@pytest.mark.parametrize("checker", ["pyright", "mypy", "ty"])
def test_field_usage_only_rejects_invalid_defaults(checker: str):
    results: list[Result] = getattr(typecheck(USAGE_CODE), checker)

    first_invalid = USAGE_CODE.splitlines().index("# Invalid defaults") + 2
    assert {r.line for r in results if r.type == "error"} == {
        first_invalid,
        first_invalid + 1,
        first_invalid + 2,
    }
