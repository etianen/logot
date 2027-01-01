from __future__ import annotations

from typing import cast

import pytest

from logot._validate import validate_count, validate_level, validate_name, validate_timeout


def test_validate_level_str_pass() -> None:
    assert validate_level("INFO") == "INFO"


def test_validate_level_int_pass() -> None:
    assert validate_level(20) == 20


def test_validate_level_type_fail() -> None:
    with pytest.raises(TypeError) as ex:
        validate_level(cast(int, 1.5))
    assert str(ex.value) == "Invalid level: 1.5"


def test_validate_name_none_pass() -> None:
    assert validate_name(None) is None


def test_validate_name_str_pass() -> None:
    assert validate_name("logot") == "logot"


def test_validate_name_type_fail() -> None:
    with pytest.raises(TypeError) as ex:
        validate_name(cast(str, 1.5))
    assert str(ex.value) == "Invalid name: 1.5"


def test_validate_timeout_numeric_pass() -> None:
    assert validate_timeout(1.0) == 1.0


def test_validate_timeout_numeric_fail() -> None:
    with pytest.raises(ValueError) as ex:
        validate_timeout(-1.0)
    assert str(ex.value) == "Invalid timeout: -1.0"


def test_validate_timeout_type_fail() -> None:
    with pytest.raises(TypeError) as ex:
        validate_timeout(cast(float, "boom!"))
    assert str(ex.value) == "Invalid timeout: 'boom!'"


def test_validate_count_int_pass() -> None:
    assert validate_count(1) == 1
    assert validate_count(3) == 3
    assert validate_count(True) == 1


def test_validate_count_value_fail() -> None:
    with pytest.raises(ValueError) as ex:
        validate_count(0)
    assert str(ex.value) == "Invalid count: 0"
    with pytest.raises(ValueError) as ex:
        validate_count(-2)
    assert str(ex.value) == "Invalid count: -2"
    with pytest.raises(ValueError) as ex:
        validate_count(False)
    assert str(ex.value) == "Invalid count: False"


def test_validate_count_type_fail() -> None:
    with pytest.raises(TypeError) as ex:
        validate_count(cast(int, "2"))
    assert str(ex.value) == "Invalid count: '2'"
