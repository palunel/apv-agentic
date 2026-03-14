import uuid

from src.constants import POINTS_PER_INCH, MM_PER_INCH


def mm_to_points(value: float) -> float:
    return value * POINTS_PER_INCH / MM_PER_INCH


class IDSanitizer:
    _item_counter = 0

    @staticmethod
    def is_uuid(text: str) -> bool:
        try:
            uuid.UUID(text)
            return True
        except (ValueError, AttributeError, TypeError):
            return False

    @staticmethod
    def sanitize(text: str, item: str = None) -> str:
        # UUID IDs are long and may result in unparsable xml
        if IDSanitizer.is_uuid(text):
            id_out = f"{item.lower()}_{IDSanitizer._item_counter}"
            IDSanitizer._item_counter += 1
            return id_out
        return text


class UnitConverter:
    @staticmethod
    def mm_from_m(meters: float) -> int:
        return int(round(float(meters) * 1_000.0, 0))

    @staticmethod
    def m_from_m(meters: float) -> float:
        return float(int(round(meters * 1_000.0, 0)) / 1_000)


class NumberFormatter:
    @staticmethod
    def compact(x: float) -> str:
        return f"{x:.6f}".rstrip("0").rstrip(".")
