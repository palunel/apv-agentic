from collections import defaultdict
from typing import List, Any, Dict

from src.constants import SINGLE_ROW, DUAL_ROW
from src.models import Point3D, PvsystTracker


# noinspection PyTypeChecker,PydanticTypeChecker
class Parser:

    def parse(self, items: Dict[str, Any], force_width: bool = False) -> List[PvsystTracker]:
        trackers: List[PvsystTracker] = []
        length_mismatch_error_count = defaultdict(int)

        for tracker_number, item in enumerate(items.get('trackers', []), start=0):
            tracker_type = item.get('type')
            vertex_groups = self._get_vertex_groups(tracker_type, item.get("vertices", []))
            for row_number, vertices in enumerate(vertex_groups, start=1):
                tracker_id = str(f"T{tracker_number}-R{row_number}")
                tracker = self._create_tracker(
                    tracker_id,
                    vertices,
                    item,
                    force_width,
                )
                if not self._length_within_tolerance(tracker):
                    message = (f'The tracker footprint of {tracker.length:.3f}m x {tracker.width:.3f}m '
                               f'does not match the module grid of {tracker.equivalent_length}m x {tracker.width}m.  '
                               f'PVsyst may warn that "Tables are not defined by modules."')
                    length_mismatch_error_count[message] += 1
                trackers.append(tracker)
        if length_mismatch_error_count:
            for warning, count in length_mismatch_error_count.items():
                print(f"For {count} trackers: {warning}")
        return trackers

    def _get_vertex_groups(self, tracker_type: str, vertices: List[List[float]]):
        if tracker_type == SINGLE_ROW:
            return [self._sort_vertices(vertices)]
        if tracker_type == DUAL_ROW:
            sorted_vertices = self._sort_tables(vertices)
            return [sorted_vertices[:4], sorted_vertices[4:8]]
        return []

    def _create_tracker(self, tracker_id: str, vertices: List, item: Dict[str, Any], force_width: bool) -> PvsystTracker:
        return PvsystTracker(
            id=tracker_id,
            vertices=tuple(self._parse_point(point, default_z=0) for point in vertices),
            module_gap_m=item.get('module_gap', 0),
            module=item.get('pv_module'),
            motor_gap_m=item.get('motor_gap', 0),
            modules_in_series=item.get('modules_in_series', 0),
            force_width=force_width
        )

    def _length_within_tolerance(self, tracker):
        return tracker.length_in_tolerance

    def _sort_tables(self, points: List[List[float]]) -> List[Point3D]:
        points = [[round(point[0], 6), round(point[1], 6), point[2] if len(point) > 2 else 0] for point in points]
        left_table = self._sort_vertices(points[:4])
        right_table = self._sort_vertices(points[4:8])
        return left_table + right_table

    def _sort_vertices(self, points: List) -> List[Point3D]:
        points = [[round(point[0], 6), round(point[1], 6), point[2] if len(point) > 2 else 0] for point in points]
        bottom_left = min(points, key=lambda p: (p[1], p[0]))
        top_left = min(points, key=lambda p: (p[0], -p[1]))
        top_right = max(points, key=lambda p: (p[0], p[1]))
        bottom_right = max(points, key=lambda p: (-p[1], p[0]))
        return [bottom_left, top_left, top_right, bottom_right]

    def _parse_point(self, vertex: List, default_z: float = 0.0) -> Point3D:
        if len(vertex) == 3:
            return Point3D(float(vertex[0]), float(vertex[1]), float(vertex[2]))
        return Point3D(float(vertex[0]), float(vertex[1]), float(default_z))
