from attendance import can_sit_exam


def test_can_sit_exam_at_minimum_and_below() -> None:
    assert can_sit_exam(75) is True
    assert can_sit_exam(74.9) is False
