from rules import ensure_weight_fits


def test_empty_existing_weights_fits():
    ensure_weight_fits([], 50)
