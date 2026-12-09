"""Synthetic PDF inventory checks."""
import unittest
from io import BytesIO
from pypdf import PdfWriter
from pdf_structure import scan_pdf


def blank_pdf():
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


class TestPdfStructure(unittest.TestCase):
    def test_blank_page(self):
        result = scan_pdf(blank_pdf())
        self.assertEqual(result['page_count'], 1)
        self.assertFalse(result['pages'][0]['has_text'])
        self.assertEqual(result['pages'][0]['width'], 595)

    def test_reject_non_pdf(self):
        with self.assertRaises(ValueError):
            scan_pdf(b'not a pdf')

    def test_reject_oversize(self):
        with self.assertRaises(ValueError):
            scan_pdf(b'%PDF-' + b'x' * (6 * 1024 * 1024))

    def test_reject_encrypted(self):
        writer = PdfWriter()
        writer.add_blank_page(width=100, height=100)
        writer.encrypt('secret')
        out = BytesIO()
        writer.write(out)
        with self.assertRaises(ValueError):
            scan_pdf(out.getvalue())


if __name__ == '__main__':
    unittest.main()
