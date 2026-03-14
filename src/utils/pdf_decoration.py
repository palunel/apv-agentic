import tempfile

from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Flowable

from src.constants import front_logo, back_logo


class Styles:

    def report_title(self) -> ParagraphStyle:
        return ParagraphStyle(
            name='report_title',
            fontName='Helvetica-Bold',
            fontSize=18
        )

    def report_sub_title(self) -> ParagraphStyle:
        return ParagraphStyle(
            name='report_title',
            fontName='Helvetica',
            fontSize=15
        )

    def report_disclaimer(self) -> ParagraphStyle:
        return ParagraphStyle(
            name='report_title',
            fontName='Helvetica',
            fontSize=8
        )


class MarkNextPageAsBackPage(Flowable):
    def wrap(self, availWidth, availHeight):
        return (0, 0)

    def draw(self):
        self.canv._next_page_is_back_page = True


def preprocess_bg_image(src_path: str, crop_bottom_px: int = 2) -> str:
    """
    Crops a few pixels off the bottom and saves as PNG to avoid faint seam artifacts
    in PDF viewers when scaling.
    Returns a filepath to the processed PNG.
    """
    image = PILImage.open(src_path)
    if image.mode != "RGB":
        image = image.convert("RGB")

    width, height = image.size
    crop_bottom_px = min(crop_bottom_px, height - 1)
    image = image.crop((0, 0, width, height - crop_bottom_px))

    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
    tmp.close()
    image.save(tmp.name, format="PNG")
    return tmp.name


class UnifiedCoverBackDecorator:
    """
    One decorator object that handles:
      - cover image (top, width-fit) on page 1
      - back image (bottom, width-fit) on a marked page
    """

    def __init__(
            self,
            cover_image_path: str | None,
            back_image_path: str | None,
            page_size,
            crop_bottom_px: int = 2,
    ):
        self.page_width, self.page_height = page_size
        self.cover_image = preprocess_bg_image(cover_image_path, crop_bottom_px) if cover_image_path else None
        self.back_image = preprocess_bg_image(back_image_path, crop_bottom_px) if back_image_path else None

    def __call__(self, canv, doc):
        # Cover page: always page 1
        if doc.page == 1 and self.cover_image:
            draw_top_width_fit_image(canv, self.cover_image, self.page_width, self.page_height)

        # Back page: only when the previous page marked the next page as back
        if getattr(canv, "_next_page_is_back_page", False) and self.back_image:
            draw_bottom_width_fit_image(canv, self.back_image, self.page_width)
            canv._next_page_is_back_page = False  # consume marker


cover_decorator = UnifiedCoverBackDecorator(
    cover_image_path=front_logo,
    back_image_path=back_logo,
    page_size=A4,
    crop_bottom_px=5,
)


def compute_width_fit_draw_height(image_path: str, page_width: float) -> float:
    """Return the drawn height when scaling image to exactly page_w (aspect preserved)."""
    image = ImageReader(image_path)
    width, height = image.getSize()
    scale = page_width / float(width)
    return float(height) * scale


def draw_top_width_fit_image(canvas, image_path: str, page_width: float, page_height: float, bleed_points=1):
    """Draw image at top of page, width-fit, aspect preserved.
    :param bleed_points:
    """
    image = ImageReader(image_path)
    width, height = image.getSize()
    scale = page_width / float(width)
    draw_height = float(height) * scale
    draw_width = page_width + (2 * bleed_points)

    x = -bleed_points
    y = page_height - draw_height

    canvas.drawImage(image, x, y, width=draw_width, height=draw_height, mask=None)
    return draw_height, y


def draw_bottom_width_fit_image(canvas, image_path: str, page_width: float, bottom_y: float = 0, bleed_points=1):
    """
    Draw image at bottom of page, scaled so its width == page_w, aspect preserved.
    :param bleed_points:
    """
    image = ImageReader(image_path)
    width, height = image.getSize()

    scale = page_width / float(width)
    draw_width = page_width + (2 * bleed_points)
    draw_height = float(height) * scale

    x = -bleed_points
    y = bottom_y

    canvas.drawImage(image, x, y, width=draw_width, height=draw_height, mask=None)
    return draw_height
