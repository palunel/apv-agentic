import ezdxf
from ezdxf.document import Drawing
from ezdxf.layouts import Modelspace

from src.constants import Architecture
from src.drawings.dxf_configuration import LayerName, ConstraintType, DxfColoursCad
from src.drawings.renderers.base_renderer import RenderContext
from src.drawings.renderers.component_renderers import TablesRenderer, PilesRenderer, JunctionBoxRenderer, \
    MvsRenderer, StringsRenderer, BorderRenderer, CablesRenderer, KmlRenderer, VersionRenderer, SubstationRenderer, \
    TrackersRenderer


class BaseDrawingBuilder:

    def __init__(self, run_definition, project_information: dict[str, str], facility_model: dict, layers: list[str], version_tag: str,
                 colours, kml_geometry: dict | None = None, include_image: bool = False):
        self._facility = facility_model
        self._project_information = project_information
        self._build_catalogue = run_definition.get("build_catalogue", {})
        self._build_config = run_definition.get("build_config", {})
        self._layers = layers
        self._version_tag = version_tag
        self._drawing: Drawing = ezdxf.new()
        self._modelspace: Modelspace = self._drawing.modelspace()
        self._kml_geometry = kml_geometry
        self._colours: DxfColoursCad = colours
        self._architecture = Architecture(self._build_config.get('site', {}).get('architecture', '001'))
        self._mvs_layer_name = LayerName.pcu_layer.value if self._architecture == Architecture.DCDC else LayerName.pts_layer.value
        self._include_image = include_image
        self._layer_definitions = self._build_layer_definitions()

    def _build_layer_definitions(self):
        return {
            'pv_tables': {
                'renderer': TablesRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.pv_table_layer.value,
                    colour=self._colours.PV_TABLE.true_colour,
                    attr_visible=True,
                    with_offset=False,
                    tag='pv_tables'
                )
            },
            'trackers': {
                'renderer': TrackersRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.pv_tracker_layer.value,
                    colour=self._colours.TRACKER.true_colour,
                    attr_visible=True,
                    with_offset=False,
                    tag='trackers'
                )
            },
            'substation': {
                'renderer': SubstationRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.substation_layer.value,
                    colour=self._colours.SUBSTATION.true_colour,
                    with_offset=False,
                    tag='substation'
                )
            },
            'strings': {
                'renderer': StringsRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.pv_string_layer.value,
                    colour=self._colours.PV_STRING.true_colour,
                    with_offset=False,
                    tag='strings'
                )
            },
            'piles': {
                'renderer': PilesRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.pile_layer.value,
                    colour=self._colours.PILE.true_colour,
                    with_offset=False,
                    tag='piles'
                )
            },
            'junction_boxes': {
                'renderer': JunctionBoxRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.junction_box_layer.value,
                    colour=self._colours.JUNCTION_BOX.true_colour,
                    with_offset=False,
                    tag='junction_boxes'
                )
            },
            'mvs': {
                'renderer': MvsRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_catalogue | self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=self._mvs_layer_name,
                    colour=self._colours.MVS.true_colour,
                    attr_visible=True,
                    with_offset=False,
                    tag='mvs'
                )
            },
            'block_border': {
                'renderer': BorderRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.block_boundary_layer.value,
                    colour=self._colours.BLOCK_BOUNDARY.true_colour,
                    with_offset=False,
                    tag='blocks'
                )
            },
            'input_groups': {
                'renderer': BorderRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.input_layer.value,
                    colour=self._colours.INPUT_GROUP.true_colour,
                    with_offset=False,
                    tag='input_groups'
                )
            },
            'cables': {
                'renderer': CablesRenderer(),
                'context': RenderContext(
                    facility=self._facility,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.cable_layer.value,
                    colour=self._colours.PV_TABLE.true_colour,
                    with_offset=True,
                    tag='cables'
                )
            },
            'kml_dev': {
                'renderer': KmlRenderer(),
                'context': RenderContext(
                    facility=self._kml_geometry,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.dev_area_layer.value,
                    colour=self._colours.DEV_AREA.true_colour,
                    with_offset=False,
                    tag=ConstraintType.DEV.value
                )
            },
            'kml_excl': {
                'renderer': KmlRenderer(),
                'context': RenderContext(
                    facility=self._kml_geometry,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.exclusion_layer.value,
                    colour=self._colours.EXCLUSION_AREA.true_colour,
                    with_offset=False,
                    tag=ConstraintType.EXCLUSION.value
                )
            },
            'kml_other': {
                'renderer': KmlRenderer(),
                'context': RenderContext(
                    facility=self._kml_geometry,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.other_layer.value,
                    colour=self._colours.OTHER_AREA.true_colour,
                    with_offset=False,
                    tag=ConstraintType.OTHER.value
                )
            },
            'version_tag': {
                'renderer': VersionRenderer(),
                'context': RenderContext(
                    facility=self._kml_geometry,
                    spec=self._build_config,
                    drawing=self._drawing,
                    modelspace=self._modelspace,
                    layer=LayerName.version_layer.value,
                    colour=self._colours.VERSION.true_colour,
                    with_offset=False,
                    tag=self._version_tag
                )
            }
        }

    def make(self, file_name: str, **kwargs):
        pass

    def _build_drawing(self):
        for layer in self._layers:
            renderer = self._layer_definitions[layer]['renderer']
            context = self._layer_definitions[layer]['context']
            renderer.execute(context)


