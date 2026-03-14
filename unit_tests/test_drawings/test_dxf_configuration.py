from src.drawings.dxf_configuration import ModelExtents, CanvasArea


class TestModelExtents:
    def test_width_returns_difference_of_x_max_and_x_min(self):
        extents = ModelExtents(x_min=10.0, y_min=5.0, x_max=30.0, y_max=15.0)

        result = extents.width


        assert result == 20.0

    def test_height_returns_difference_of_y_max_and_y_min(self):
        extents = ModelExtents(x_min=10.0, y_min=5.0, x_max=30.0, y_max=15.0)

        result = extents.height

        assert result == 10.0

    def test_center_x_returns_midpoint_of_x_range(self):
        extents = ModelExtents(x_min=10.0, y_min=0.0, x_max=30.0, y_max=0.0)

        result = extents.center_x

        assert result == 20.0

    def test_center_y_returns_midpoint_of_y_range(self):
        extents = ModelExtents(x_min=0.0, y_min=5.0, x_max=0.0, y_max=15.0)

        result = extents.center_y

        assert result == 10.0

    def test_aspect_returns_width_divided_by_height(self):
        extents = ModelExtents(x_min=0.0, y_min=0.0, x_max=20.0, y_max=10.0)

        result = extents.aspect

        assert result == 2.0

    def test_aspect_when_height_is_zero_returns_one(self):
        extents = ModelExtents(x_min=0.0, y_min=5.0, x_max=20.0, y_max=5.0)

        result = extents.aspect

        assert result == 1.0

    def test_width_when_x_min_equals_x_max_returns_zero(self):
        extents = ModelExtents(x_min=5.0, y_min=0.0, x_max=5.0, y_max=10.0)

        result = extents.width

        assert result == 0.0

    def test_height_when_y_min_equals_y_max_returns_zero(self):
        extents = ModelExtents(x_min=0.0, y_min=7.0, x_max=10.0, y_max=7.0)

        result = extents.height

        assert result == 0.0


class TestCanvasArea:
    def test_aspect_returns_width_divided_by_height(self):
        canvas = CanvasArea(x0=0.0, y0=0.0, width=200.0, height=100.0)

        result = canvas.aspect

        assert result == 2.0

    def test_aspect_when_height_is_zero_returns_one(self):
        canvas = CanvasArea(x0=0.0, y0=0.0, width=200.0, height=0.0)

        result = canvas.aspect

        assert result == 1

    def test_x1_returns_x0_plus_width(self):
        canvas = CanvasArea(x0=10.0, y0=0.0, width=150.0, height=100.0)

        result = canvas.x1

        assert result == 160.0

    def test_y1_returns_y0_plus_height(self):
        canvas = CanvasArea(x0=0.0, y0=20.0, width=100.0, height=80.0)

        result = canvas.y1

        assert result == 100.0

    def test_str_returns_formatted_string(self):
        canvas = CanvasArea(x0=10.0, y0=20.0, width=300.0, height=200.0)

        result = str(canvas)

        assert result == "CanvasArea: (x0: 10.0, y0: 20.0, width: 300.0, height: 200.0)"

    def test_x1_when_x0_is_zero_returns_width(self):
        canvas = CanvasArea(x0=0.0, y0=0.0, width=250.0, height=100.0)

        result = canvas.x1

        assert result == 250.0

    def test_y1_when_y0_is_zero_returns_height(self):
        canvas = CanvasArea(x0=0.0, y0=0.0, width=100.0, height=150.0)

        result = canvas.y1

        assert result == 150.0