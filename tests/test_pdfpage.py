from io import BytesIO

from pdfminer.high_level import extract_text
from pdfminer.pdfdocument import PDFDocument
from pdfminer.pdfpage import PDFPage
from pdfminer.pdfparser import PDFParser
from tests.helpers import absolute_sample_path


class TestPdfPage:
    def test_page_labels(self):
        path = absolute_sample_path("contrib/pagelabels.pdf")
        expected_labels = ["iii", "iv", "1", "2", "1"]

        with open(path, "rb") as fp:
            parser = PDFParser(fp)
            doc = PDFDocument(parser)
            for i, page in enumerate(PDFPage.create_pages(doc)):
                assert page.label == expected_labels[i]

    def test_page_with_mediabox_reference_to_null(self):
        objects = [
            b"<< /Type /Catalog /Pages 2 0 R >>",
            b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
            b"<< /Type /Page /Parent 2 0 R /MediaBox 4 0 R >>",
            b"null",
        ]
        pdf = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for objid, body in enumerate(objects, 1):
            offsets.append(len(pdf))
            pdf.extend(f"{objid} 0 obj\n".encode("ascii"))
            pdf.extend(body + b"\nendobj\n")
        xref_offset = len(pdf)
        pdf.extend(b"xref\n0 5\n0000000000 65535 f \n")
        for offset in offsets[1:]:
            pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
        pdf.extend(b"trailer\n<< /Size 5 /Root 1 0 R >>\n")
        pdf.extend(f"startxref\n{xref_offset}\n%%EOF\n".encode("ascii"))

        pages = list(PDFPage.get_pages(BytesIO(pdf)))
        assert pages[0].mediabox == (0.0, 0.0, 612.0, 792.0)
        assert extract_text(BytesIO(pdf)) == "\x0c"
