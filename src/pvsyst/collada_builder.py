from datetime import datetime
from typing import Any, Dict, Sequence, Tuple, List

from lxml import etree as tree

from src.models import Units, Point3D, AxisInfo, ColladaDocument
from src.pvsyst.geometry import GeometryBuilder, Triangulator, AxisStrategy, DefaultRotationPolicy
from src.pvsyst.parser import Parser
from src.utils.converters import IDSanitizer, UnitConverter, NumberFormatter
from src.pvsyst.validators import PvColladaValidator


# noinspection PyAbstractClass,PyTypeChecker,PydanticTypeChecker
class ColladaBuilder:

    def __init__(self, definition: Dict[str, Any], unit: str, version_tag: str, force_width: bool = False) -> None:

        self._definition = definition
        self._unit = Units(unit)
        self._force_width = force_width
        self._version_tag = version_tag

        self._axis_strategy = AxisStrategy()
        self._rotation_policy = DefaultRotationPolicy()
        self._parser = Parser()
        self._ns = "http://www.collada.org/2008/03/COLLADASchema"
        self._ext_ns = "https://pvcollada.org/ns/0.1"

    def make(self, file_path: str) -> ColladaDocument:

        collada = ColladaDocument(
            self._indent(
                self._finalize_scene(
                    self._build_trackers(
                        self._init_document(),
                        self._parser.parse(
                            self._definition, self._force_width
                        )
                    )
                )
            )
        )
        warnings, errors = PvColladaValidator().validate(collada.document)
        if warnings:
            for warning, count in warnings.items():
                print(f'PV Collada Validation warning occurred {count} times: {warning}')
        if errors:
            for error, count in errors.items():
                print(f'PV Collada Validation error occurred {count} times: {error}')
            raise ValueError('PV Collada Schema validation failed.')
        collada.document.write(file_path)
        return collada

    def _init_document(self) -> tree.Element:
        root = tree.Element(
            self._tag("COLLADA"),
            {"version": "1.5.0"},
            nsmap={None: self._ns, "pc": self._ext_ns}
        )
        asset = tree.SubElement(root, self._tag("asset"))
        now = datetime.now().isoformat(timespec="seconds").replace("+00:00", "Z")
        contributor = tree.SubElement(asset, self._tag('contributor'))
        tree.SubElement(contributor, self._tag('authoring_tool')).text = "AutoPV by 7SecondSolar"
        tree.SubElement(contributor, self._tag('comments')).text = (
            f"Project ID: {self._definition.get('project_id', '')}, Run ID: {self._definition.get('run_id', '')}"
        )
        tree.SubElement(asset, self._tag("created")).text = now
        tree.SubElement(asset, self._tag("modified")).text = now
        tree.SubElement(asset, self._tag("revision")).text = self._version_tag
        tree.SubElement(asset, self._tag("title")).text = f"Iteration: {self._definition.get('description', '')}"

        tree.SubElement(
            asset, self._tag("unit"), {"name": self._unit.value, "meter": "1" if self._unit == Units.m else "0.001"}
        )
        tree.SubElement(asset, self._tag("up_axis")).text = "Z_UP"

        return root

    def _tag(self, name: str) -> str:
        assert self._ns is not None
        return f"{{{self._ns}}}{name}"

    def _build_trackers(self, root: tree.Element, trackers: List[Any]) -> tree.Element:
        visual_scene = tree.SubElement(
            tree.SubElement(root, self._tag("library_visual_scenes")),
            self._tag("visual_scene"),
            {"id": "Scene", "name": "Scene"},
        )
        library_geometries = tree.SubElement(root, self._tag("library_geometries"))
        for tracker in trackers:
            tracker_id = IDSanitizer.sanitize(tracker.id, item='tracker')
            axis = self._axis_strategy.execute(tracker.vertices)
            min_phi, max_phi, min_theta, max_theta = self._rotation_policy.limits_for(axis.kind)

            module_mm = (
                UnitConverter.mm_from_m(tracker.module.width_m),
                UnitConverter.mm_from_m(tracker.module.length_m),
            )
            gap_m = UnitConverter.m_from_m(tracker.equivalent_module_gap)

            self._add_tracker_geometry(
                library_geometries=library_geometries,
                visual_scene=visual_scene,
                tracker_id=tracker_id,
                quad=tracker.vertices,
                axis=axis,
                module_mm=module_mm,
                gap_m=gap_m,
                module_meta=(tracker.module.manufacturer, tracker.module.model),
                rotation_limits=(min_phi, max_phi, min_theta, max_theta),
            )
        return root

    def _add_tracker_geometry(
            self,
            library_geometries: tree.Element,
            visual_scene: tree.Element,
            tracker_id: str,
            quad: Sequence[Point3D],
            axis: AxisInfo,
            module_mm: Tuple[int, int],
            gap_m: float,
            module_meta: Tuple[str, str],
            rotation_limits: Tuple[float, float, float, float],
    ) -> None:

        divisor = 1 if self._unit == Units.mm else 1000
        multiplier = 1000 if self._unit == Units.mm else 1

        geom_id = f"{tracker_id}_geom"
        geom_element = tree.SubElement(library_geometries, self._tag("geometry"), {
            "id": geom_id,
            "name": f"tracker_{tracker_id}",
        })
        mesh = tree.SubElement(geom_element, self._tag("mesh"))

        flat = GeometryBuilder.flatten_xyz(quad)
        positions_source_id = f"{geom_id}_positions"
        positions_array_id = f"{positions_source_id}_array"

        source = tree.SubElement(mesh, self._tag("source"), {"id": positions_source_id})
        float_array = tree.SubElement(source, self._tag("float_array"), {
            "id": positions_array_id,
            "count": str(len(flat)),
        })
        float_array.text = " ".join(NumberFormatter.compact(x * multiplier) for x in flat)

        technique_common = tree.SubElement(source, self._tag("technique_common"))
        accessor = tree.SubElement(technique_common, self._tag("accessor"), {
            "source": f"#{positions_array_id}",
            "count": str(len(quad)),
            "stride": "3",
        })
        for n in ("X", "Y", "Z"):
            tree.SubElement(accessor, self._tag("param"), {"name": n, "type": "float"})

        vertices_id = f"{geom_id}_vertices"
        vertices = tree.SubElement(mesh, self._tag("vertices"), {"id": vertices_id})
        tree.SubElement(vertices, self._tag("input"),
                        {"semantic": "POSITION", "source": f"#{positions_source_id}"})

        triangles = tree.SubElement(mesh, self._tag("triangles"), {"count": "2"})
        tree.SubElement(triangles, self._tag("input"),
                        {"semantic": "VERTEX", "source": f"#{vertices_id}", "offset": "0"})
        p = tree.SubElement(triangles, self._tag("p"))
        p.text = Triangulator.quad_index_string()

        gap_mm = gap_m * 1000
        module_width_mm, module_height_mm = module_mm
        manufacturer, model = module_meta
        min_phi, max_phi, min_theta, max_theta = rotation_limits

        tracker = tree.SubElement(mesh, "tracker_parameters")
        tree.SubElement(tracker, "module_width").text = str((round(module_width_mm / divisor, 3)))
        tree.SubElement(tracker, "module_height").text = str((round(module_height_mm / divisor, 3)))
        tree.SubElement(tracker, "module_x_spacing").text = str(round((gap_mm * 10_000 / divisor) / 10_000, 3))
        tree.SubElement(tracker, "module_y_spacing").text = str(round((gap_mm * 10_000 / divisor) / 10_000, 3))
        tree.SubElement(tracker, "module_manufacturer").text = manufacturer
        tree.SubElement(tracker, "module_name").text = model
        tree.SubElement(tracker, "tracker_type").text = "single_axis_trackers"
        axis_vertices = tree.SubElement(tracker, "axis_vertices")
        fa1 = tree.SubElement(axis_vertices, "float_array", {"count": "3"})
        fa1.text = " ".join(NumberFormatter.compact(v * multiplier) for v in axis.p1.as_list())
        fa2 = tree.SubElement(axis_vertices, "float_array", {"count": "3"})
        fa2.text = " ".join(NumberFormatter.compact(v * multiplier) for v in axis.p2.as_list())

        tree.SubElement(tracker, "min_phi").text = str(int(round(min_phi)))
        tree.SubElement(tracker, "max_phi").text = str(int(round(max_phi)))
        tree.SubElement(tracker, "min_theta").text = str(int(round(min_theta)))
        tree.SubElement(tracker, "max_theta").text = str(int(round(max_theta)))

        node = tree.SubElement(visual_scene, self._tag("node"), {
            "id": f"node_{tracker_id}",
            "name": f"tracker_{tracker_id}",
        })
        tree.SubElement(node, self._tag("instance_geometry"), {"url": f"#{geom_id}"})

    def _finalize_scene(self, root: tree.Element) -> tree.Element:
        scene = tree.SubElement(root, self._tag("scene"))
        tree.SubElement(scene, self._tag("instance_visual_scene"), {"url": "#Scene"})
        return root

    # noinspection PyUnboundLocalVariable
    def _indent(self, root: tree.Element, level: int = 0) -> tree.Element:
        i = "" + level * "  "
        if len(root):
            if not root.text or not root.text.strip():
                root.text = i + "  "
            for elements in root:
                self._indent(elements, level + 1)
            if not (elements.tail and elements.tail.strip()):
                elements.tail = i
        if level and (not (root.tail and root.tail.strip())):
            root.tail = i
        return root
