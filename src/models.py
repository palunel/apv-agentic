import math
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional, Union, List, Dict, Tuple

from lxml import etree
from lxml.etree import _Element, _ElementTree
from pydantic import BaseModel


class HeadQueryParams(BaseModel):
    project_id: str
    run_id: str


class LayoutQueryParams(HeadQueryParams):
    download: Optional[bool] = False
    pdf: Optional[bool] = False
    image: Optional[bool] = False


class LayoutOffsetQueryParams(LayoutQueryParams):
    with_offset: Optional[bool] = False


class Units(str, Enum):
    m = 'meter'
    mm = 'millimeter'


class PvSystQueryParams(HeadQueryParams):
    download: Optional[bool] = True
    force_width: Optional[bool] = False
    unit: Optional[str] = Units.m.value


class BoqEntry(BaseModel):
    blocks_quantities: Optional[Dict[str, int]] = None
    description: str
    index: str
    manufacturer: Optional[str] = None
    model: Optional[str] = None
    quantity: Optional[int] = None
    unit: str


class BoqLine(BaseModel):
    line: BoqEntry


class BoqSection(BaseModel):
    section: Dict


class PointModel(BaseModel):
    x: Union[str, float]
    y: Union[str, float]
    z: Union[str, float]


class MVS(BaseModel):
    anchor_point: PointModel
    block_id: str | int
    dimensions: Dict[str, float]
    id: str
    model: str
    oem: str
    rotation: PointModel


class StringInverter(BaseModel):
    anchor_point: PointModel
    block_id: str | int
    dimensions: Dict[str, float]
    id: str
    model: str
    oem: str
    rotation: PointModel
    tag: str


class Tracker(BaseModel):
    id: str
    anchor_point: PointModel
    dimensions: Dict[str, float]
    rotation: int | None
    block_id: str | int
    name: str
    number_of_strings: int
    piles: List[PointModel]
    string_ids: List[str]
    motor_gap: float
    tracker_config_string: str
    torque_tube_overhang: float


class String(BaseModel):
    id: str
    anchor_point: PointModel
    dimensions: Dict[str, float]
    rotation: PointModel
    block_id: str | int
    model: Optional[str]
    oem: Optional[str]
    table_id: str
    module_layout: str
    pv_module_dimensions: Dict[str, float]
    pv_module_model: str
    pv_module_oem: str


class HUDEntry(BaseModel):
    parameter: str
    value: float
    unit: str


class RenderResponse(BaseModel):
    MVS: List[MVS]
    String_Inverters: List[StringInverter]
    Trackers: List[Tracker]
    Strings: List[Dict]
    Site_Config: Dict
    HUD_Values: List[HUDEntry]


class BlockEntry(BaseModel):
    parameter: str
    unit: Optional[str] = None
    value: Optional[Union[float, str, List]] = None


class BlockTags(BaseModel):
    dc: Optional[List[BlockEntry]] = None
    dc_string_cables: Optional[List[BlockEntry]] = None
    dc_sub_array_cables: Optional[List[BlockEntry]] = None
    general: Optional[List[BlockEntry]] = None
    lv_ac_string_cables: Optional[Union[List[Dict], Dict]] = None
    trenching: Optional[List[BlockEntry]] = None


class DesignSummaryOutput(BaseModel):
    block_tags: BlockTags
    block_values: BlockTags
    electrical_details: BlockTags
    equipment_details: List[BlockEntry]
    routing_config: List[BlockEntry]
    site_config: List[BlockEntry]


class YieldSubCategories(BaseModel):
    heading: str
    lines: Dict[str, Dict[str, Union[str, float, list, None]]]


class YieldOutput(BaseModel):
    site_parameters: YieldSubCategories
    system_parameters: YieldSubCategories
    module: YieldSubCategories
    string_inverter: Optional[YieldSubCategories] = None
    pcu: Optional[YieldSubCategories] = None
    pts: Optional[YieldSubCategories] = None
    models: YieldSubCategories
    collection_losses: YieldSubCategories
    system_losses: YieldSubCategories
    results: YieldSubCategories
    accumulated_results: YieldSubCategories
    combined_losses: YieldSubCategories
    losses_diagram: YieldSubCategories


class HealthCheckResponse(BaseModel):
    message: str


@dataclass(frozen=True)
class Point3D:
    x: float
    y: float
    z: float = 0.0

    def as_list(self) -> List[float]:
        return [float(self.x), float(self.y), float(self.z)]

    def as_tuple(self) -> tuple[float, float, float]:
        return float(self.x), float(self.y), float(self.z)


@dataclass(frozen=True)
class PVModule:
    manufacturer: str
    model: str
    width_m: float
    length_m: float


class PvsystTracker:
    TOLERANCE = 0.01

    def __init__(
            self,
            id: str,
            module: dict,
            module_gap_m: float = 0.0,
            motor_gap_m: float = 0.0,
            modules_in_series: int = 0,
            vertices: Tuple[Point3D, Point3D, Point3D, Point3D] = field(default_factory=tuple),
            force_width: bool = False
    ):
        self.id = id

        self._module = module
        self._module_gap = module_gap_m
        self._motor_gap = motor_gap_m
        self._modules_per_string = modules_in_series
        self._vertices = vertices
        self._force_width = force_width

    @property
    def module(self) -> PVModule:
        return PVModule(
            manufacturer=self._module.get('manufacturer', 'Generic'),
            model=self._module.get('model', 'Generic Model'),
            width_m=self._module.get('width', 0),
            length_m=self._module.get('length', 0)
        )

    @property
    def centroid(self) -> Point3D:
        if not self._vertices:
            return Point3D(0.0, 0.0, 0.0)
        x = sum(p.x for p in self._vertices) / len(self._vertices)
        y = sum(p.y for p in self._vertices) / len(self._vertices)
        z = sum(p.z for p in self._vertices) / len(self._vertices)
        return Point3D(x, y, z)

    @property
    def length(self) -> float:
        ys = [p.y for p in self._vertices]
        return self._round(max(ys) - min(ys))

    @property
    def equivalent_length(self) -> float:
        return self._round(
            self.module.width_m * self.module_count + self._module_gap * (self.module_count - 2) + self._motor_gap
        )

    @property
    def length_in_tolerance(self) -> bool:
        return abs(self.length - self.equivalent_length) <= PvsystTracker.TOLERANCE

    @property
    def string_length(self):
        return self._modules_per_string * self.module.width_m + (self._modules_per_string - 1) * self.module_gap

    @property
    def strings_per_tracker(self) -> int:
        active_length = round(self.length - self.motor_gap, 3)
        return int(round(active_length / self.string_length, 0))

    @property
    def width(self) -> float | None:
        xs = [p.x for p in self._vertices]
        dx = max(xs) - min(xs)
        if self._force_width:
            return self._round(self.module.length_m)
        return self._round(dx)

    @property
    def module_count(self) -> int:
        return self.strings_per_tracker * self._modules_per_string

    @property
    def module_gap(self) -> float:
        return self._module_gap

    @property
    def equivalent_module_gap(self) -> float:
        return ((self.module_count - 1) * self.module_gap + self.motor_gap) / self.module_count

    @property
    def motor_gap(self) -> float:
        return self._motor_gap

    @property
    def vertices(self) -> Tuple[Point3D, Point3D, Point3D, Point3D]:
        return self._vertices

    @property
    def solar_length(self) -> float:
        return self.module_count * self.module.width_m

    @property
    def total_gap(self) -> float:
        return (self.module_count - 2) * self.module_gap + self.motor_gap

    def _round(self, value: float, digits: int = 3):
        factor = math.pow(10, digits)
        return (int(round(value * factor, 0))) / factor


@dataclass(frozen=True)
class AxisInfo:
    p1: Point3D
    p2: Point3D
    kind: str


@dataclass
class ColladaDocument:
    root: _Element
    tree: Optional[_ElementTree] = None

    @property
    def document(self) -> _ElementTree:
        if self.tree is None:
            self.tree = etree.ElementTree(self.root)
        return self.tree
