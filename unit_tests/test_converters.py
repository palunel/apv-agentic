import pytest

from src.utils.converters import mm_to_points


class TestConverters:


    def test_mm_to_points_when_called_returns_correct_value(self):

        distance_in_mm = 1

        result = mm_to_points(distance_in_mm)

        assert result == pytest.approx(2.835, rel=1e-3)
