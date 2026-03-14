from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


class PageNumCanvas(canvas.Canvas):

    def __init__(self, *args, **kwargs):
        self._version_tag = kwargs.get('version_tag')
        canvas.Canvas.__init__(self, *args, **kwargs)
        self.pages = []

    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)

        for page in self.pages:
            self.__dict__.update(page)
            self.draw_title_page_footer()
            self.draw_body_page_footer(page_count)
            canvas.Canvas.showPage(self)

        canvas.Canvas.save(self)

    def draw_title_page_footer(self):
        page = int(self._pageNumber)
        if page == 1:
            right_footer_text = self._version_tag
            self.setFont("Helvetica", 9)
            self.setFillColor(colors.grey)
            self.drawRightString(A4[0] - 77.5, 30, right_footer_text)

    def draw_body_page_footer(self, page_count):
        page = int(self._pageNumber)
        if page > 1 and page != page_count:
            left_footer_text = "Generated with AutoPV™"
            center_footer_text = "7SecondSolar (Pty) Ltd"
            self.setFont("Helvetica", 9)
            self.drawString(77.5, 30, left_footer_text)
            self.drawCentredString(A4[0] / 2.0, 30, center_footer_text)
            self.drawRightString(A4[0] - 77.5, 30, str(page))
