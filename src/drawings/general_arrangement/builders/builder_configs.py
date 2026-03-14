from dataclasses import dataclass

from src.drawings.base_drawing_builder import BaseDrawingBuilder
from src.drawings.dxf_configuration import LayerTag, ModelKeys
from src.drawings.general_arrangement.builders.ga_builders import GaDxfBuilder, GaPdfBuilder

dataclass(frozen=True)


@dataclass(frozen=True)
class BuilderConfig:
    layers: list[str]
    facility_model_keys: list[str]
    builder: type[BaseDrawingBuilder]


tag = LayerTag
key = ModelKeys

CONCEPT_DXF_CONFIG = BuilderConfig(
    layers=[
        tag.mvs.name,
        tag.trackers.name,
        tag.substation.name,
        tag.kml_dev.name,
        tag.kml_excl.name,
        tag.kml_other.name,
        tag.version_tag.name
    ],
    facility_model_keys=[
        key.auto_layout.name
    ],
    builder=GaDxfBuilder,
)

CONCEPT_PDF_CONFIG = BuilderConfig(
    layers=[
        tag.mvs.name,
        tag.trackers.name,
        tag.substation.name,
        tag.kml_dev.name,
        tag.kml_excl.name,
        tag.kml_other.name,
        tag.version_tag.name
    ],
    facility_model_keys=[
        key.auto_layout.name
    ],
    builder=GaPdfBuilder,
)

DETAILED_DXF_CONFIG = BuilderConfig(
    layers=[
        tag.strings.name,
        tag.mvs.name,
        tag.trackers.name,
        tag.substation.name,
        tag.piles.name,
        tag.junction_boxes.name,
        tag.block_border.name,
        tag.cables.name,
        tag.input_groups.name,
        tag.kml_dev.name,
        tag.kml_excl.name,
        tag.kml_other.name,
        tag.version_tag.name
    ],
    facility_model_keys=[
        key.ac_cables.name,
        key.dc_cables.name,
        key.tables.name,
        key.substation.name,
        key.strings.name,
        key.input_groups.name,
        key.blocks.name,
        key.junction_boxes.name,
        key.mvs.name
    ],
    builder=GaDxfBuilder
)

DETAILED_PDF_CONFIG = BuilderConfig(
    layers=[
        tag.strings.name,
        tag.mvs.name,
        tag.trackers.name,
        tag.substation.name,
        tag.piles.name,
        tag.junction_boxes.name,
        tag.block_border.name,
        tag.cables.name,
        tag.input_groups.name,
        tag.kml_dev.name,
        tag.kml_excl.name,
        tag.kml_other.name,
        tag.version_tag.name
    ],
    facility_model_keys=[
        key.ac_cables.name,
        key.dc_cables.name,
        key.tables.name,
        key.substation.name,
        key.strings.name,
        key.input_groups.name,
        key.blocks.name,
        key.junction_boxes.name,
        key.mvs.name
    ],
    builder=GaPdfBuilder
)
