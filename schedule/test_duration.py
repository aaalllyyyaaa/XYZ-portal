from datetime import time

from schedule.duration import format_duration, shift_minutes


def test_full_hours():
    assert shift_minutes(time(9, 0), time(15, 0)) == 360


def test_partial_hour():
    assert shift_minutes(time(9, 30), time(13, 45)) == 255


def test_same_start_and_end():
    assert shift_minutes(time(9, 0), time(9, 0)) is None


def test_end_before_start():
    assert shift_minutes(time(15, 0), time(9, 0)) is None


def test_format_full_hours():
    assert format_duration(360) == "6 h"


def test_format_hours_and_minutes():
    assert format_duration(255) == "4 h 15 min"


def test_format_minutes_only():
    assert format_duration(45) == "45 min"


def test_format_invalid_shift():
    assert format_duration(None) == "—"

""" тест с ошибкой"""
def test_quality_gate():
    assert False