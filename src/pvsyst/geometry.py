from typing import Sequence, Tuple, List

from src.models import Point3D, AxisInfo


class AxisStrategy:

    def execute(self, quad: Sequence[Point3D]) -> AxisInfo:
        xs = [p.x for p in quad]
        ys = [p.y for p in quad]
        zs = [p.z for p in quad]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        z = sum(zs) / len(zs)
        center_x = (min_x + max_x) / 2.0
        center_y = (min_y + max_y) / 2.0
        range_x = max_x - min_x
        range_y = max_y - min_y
        if range_y >= range_x:
            return AxisInfo(Point3D(center_x, min_y, z), Point3D(center_x, max_y, z), "NS")
        return AxisInfo(Point3D(min_x, center_y, z), Point3D(max_x, center_y, z), "EW")


class DefaultRotationPolicy:

    def __init__(self, active_limit_deg: float = 60.0) -> None:
        self.active_limit_deg = float(active_limit_deg)

    def limits_for(self, axis_kind: str) -> Tuple[float, float, float, float]:
        angle = self.active_limit_deg
        if axis_kind == "NS":
            return -angle, angle, 0.0, 0.0
        return 0.0, 0.0, -angle, angle


class Triangulator:
    @staticmethod
    def quad_index_string() -> str:
        return "0 1 2 0 2 3"


class GeometryBuilder:
    @staticmethod
    def flatten_xyz(vertices: Sequence[Point3D]) -> List[float]:
        out: List[float] = []
        for v in vertices:
            out.extend(v.as_list())
        return out
