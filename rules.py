"""Business validation rules for gradebook-service."""

from collections.abc import Sequence

from errors import ValidationError

MAX_TOTAL_WEIGHT: float = 100.0
TOLERANCE: float = 1e-9


def ensure_weight_fits(existing_weights: Sequence[float], new_weight: float) -> None:
    """Ensure the combined assessment weights do not exceed the maximum allowed total."""
    if sum(existing_weights) + new_weight > MAX_TOTAL_WEIGHT + TOLERANCE:
        raise ValidationError(f"Total weight cannot exceed {int(MAX_TOTAL_WEIGHT)}")
