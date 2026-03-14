from collections import defaultdict
from pathlib import Path
from typing import Dict, Tuple, Optional, Union

from lxml import etree

from src.constants import COLLADA_XSD_PATH, PV_COLLADA_XSD_PATH


class LocalResolver(etree.Resolver):
    def __init__(self, mappings: Dict[str, Path]):
        super().__init__()
        self.mappings = mappings

    def resolve(self, url, pubid, context):
        path: Optional[Path] = self.mappings.get(url) or self.mappings.get(Path(url).name)
        if path and path.exists():
            return self.resolve_filename(str(path), context)
        return None


class PvColladaValidator:

    def __init__(self):

        self._pvc_xsd = Path(PV_COLLADA_XSD_PATH).resolve()
        self._col_xsd = Path(COLLADA_XSD_PATH).resolve()
        self._mappings: Dict[str, Path] = {
            "pvcollada_schema_0.1.xsd": self._pvc_xsd,
            "pvcollada-1.5.xsd": self._pvc_xsd,
            "collada_schema_1_5.xsd": self._col_xsd,
            "https://www.collada.org/2008/03/COLLADASchema": self._col_xsd,
            "https://www.khronos.org/files/collada_schema_1_5.xsd": self._col_xsd,
        }

        parser = etree.XMLParser()
        parser.resolvers.add(LocalResolver(self._mappings))
        self._schema = etree.XMLSchema(etree.parse(str(self._pvc_xsd), parser))

    def validate(self, xml: Union[etree._Element, etree._ElementTree]) -> Tuple[defaultdict[str, int], defaultdict[str, int]]:
        tree = xml if isinstance(xml, etree._ElementTree) else etree.ElementTree(xml)

        validated = self._schema.validate(tree)

        errors = defaultdict(int)
        warnings = defaultdict(int)
        if not validated:
            for error in self._schema.error_log:
                message = f"{error.level_name} L{error.line}:{error.column} - {error.message}"
                if "tracker_parameters" in error.message:
                    warnings[message] += 1
                else:
                    errors[message] += 1
        return warnings, errors
