"""Read-only, bounded structure inventory for synthetic PDF documents."""
from io import BytesIO
import hashlib
from pypdf import PdfReader

MAX_FILE = 6 * 1024 * 1024
MAX_PAGES = 100
MAX_TEXT = 120000


def scan_pdf(data):
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_FILE:
        raise ValueError('PDF trống hoặc vượt 6 MiB')
    if not data.startswith(b'%PDF-'):
        raise ValueError('Không phải tệp PDF')
    reader = PdfReader(BytesIO(data), strict=True)
    if reader.is_encrypted:
        raise ValueError('Không hỗ trợ PDF mã hóa')
    if len(reader.pages) > MAX_PAGES:
        raise ValueError('PDF vượt 100 trang')
    pages = []
    total = 0
    for number, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ''
        total += len(text)
        if total > MAX_TEXT:
            raise ValueError('Văn bản PDF vượt giới hạn')
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        pages.append({'page': number, 'width': float(page.mediabox.width),
                      'height': float(page.mediabox.height), 'lines': lines[:200],
                      'line_count': len(lines), 'has_text': bool(lines)})
    return {'kind': 'pdf', 'sha256': hashlib.sha256(data).hexdigest(),
            'page_count': len(pages), 'pages': pages,
            'warning': 'Chỉ nhận diện văn bản; trang quét ảnh cần OCR và kiểm tra thủ công. Không dùng PDF làm mẫu xuất.'}
