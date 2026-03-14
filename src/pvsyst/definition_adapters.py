from typing import Dict, Any, List


def adapt_definition(definition: Dict[str, Any], layout: Dict[str, dict]) -> Dict[str, Any]:
    trackers_per_block = [block['trackers'] for block in layout['blocks'].values()]
    trackers = _adapt_tracker(definition, trackers_per_block)
    return {
        "project_id": definition.get("project_id", ""),
        "run_id": definition.get("run_id", ""),
        "description": definition.get("iteration_description", ""),
        "trackers": trackers,
    }


def _adapt_tracker(definition: Dict[str, Any], trackers_per_block: list[list]) -> List[Dict[str, Any]]:
    tracker_definition = definition.get('build_catalogue', {}).get('trackers', {})
    trackers = [tracker for block_trackers in trackers_per_block for tracker in block_trackers]
    for tracker in trackers:
        tracker_mode = tracker.get("mode")
        tracker["pv_module"] = tracker_definition[tracker_mode].get("pv_module", None)
        tracker["module_gap"] = tracker_definition[tracker_mode].get("module_gap", 0)
        tracker["motor_gap"] = tracker_definition[tracker_mode].get("motor_gap", 0)
        tracker["number_of_strings"] = tracker_definition[tracker_mode].get("number_of_strings", 0)
        tracker["modules_in_series"] = tracker_definition[tracker_mode].get("modules_in_series", 0)
        _normalize_vertices(tracker)
    return trackers


def _normalize_vertices(tracker: Dict[str, Any]) -> None:
    tracker["vertices"] = [_vertex_to_list(v) for v in tracker.get("vertices", [])]


def _vertex_to_list(vertex: Dict[str, float] | List[float]) -> List[float]:
    if isinstance(vertex, dict):
        return [vertex.get("x", 0.0), vertex.get("y", 0.0), vertex.get("z", 0.0)]
    return vertex
