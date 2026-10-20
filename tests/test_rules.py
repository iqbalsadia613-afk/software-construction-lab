import pytest
from errors import ValidationError
from rules import ensure_weight_fits


def test_empty_existing_weights_fits():
    ensure_weight_fits([], 50)


def test_exceeding_weight_raises_validation_error():
    with pytest.raises(ValidationError, match="100"):
        ensure_weight_fits([60], 50)


def test_exactly_100_fits():
    ensure_weight_fits([60], 40)
