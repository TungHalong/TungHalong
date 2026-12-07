"""Local OOXML marker scanner and renderer. Synthetic documents only."""
from io import BytesIO
import hashlib, re, zipfile, math
from lxml import etree as ET

W = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
S = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
XML = 'http://www.w3.org/XML/1998/namespace'
MARK = re.compile(r'\{\{([A-Z][A-Z0-9_]{0,39})\}\}')
MAX_FILE = 6 * 1024 * 1024
MAX_TOTAL = 40 * 1024 * 1024
MAX_PART = 12 * 1024 * 1024
MAX_BLOCKS = 2000
MAX_TEXT = 120000


def xml(raw):
    parser = ET.XMLParser(resolve_entities=False, no_network=True, load_dtd=False, huge_tree=False)
    root = ET.fromstring(raw, parser)
    if root.getroottree().docinfo.doctype:
        raise ValueError('DTD is not allowed')
    return root


def archive(data):
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_FILE:
        raise ValueError('File exceeds 6 MiB or is empty')
    with zipfile.ZipFile(BytesIO(data)) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if len(infos) > 1500 or len(set(names)) != len(names):
            raise ValueError('Too many or duplicate ZIP entries')
        if sum(i.file_size for i in infos) > MAX_TOTAL:
            raise ValueError('Uncompressed archive too large')
        for i in infos:
            p = i.filename
            low = p.lower()
            if p.startswith('/') or '\\' in p or '..' in p.split('/') or ':' in p or i.flag_bits & 1 or i.file_size > MAX_PART:
                raise ValueError('Unsupported ZIP entry')
            if any(x in low for x in ('vbaproject', 'activex/', 'embeddings/', 'externallinks/', '_xmlsignatures/')):
                raise ValueError('Macros, embedded files, external links and signatures are not supported')
        parts = {i.filename: z.read(i) for i in infos}
    if '[Content_Types].xml' not in parts:
        raise ValueError('Not an Office OOXML package')
    ct = xml(parts['[Content_Types].xml'])
    if any('macroenabled' in x.get('ContentType', '').lower() for x in ct):
        raise ValueError('Macro-enabled document not supported')
    for name, raw in parts.items():
        if name.endswith('.rels'):
            if any(x.get('TargetMode', '').lower() == 'external' for x in xml(raw)):
                raise ValueError('External relationships not supported')
    return infos, parts


def text_group(nodes):
    return ''.join(n.text or '' for n in nodes)


def groups(parts, kind):
    """Yield supported parts and groups; no text joins across paragraphs/cells."""
    if kind == 'docx':
        if 'word/document.xml' not in parts or 'xl/workbook.xml' in parts:
            raise ValueError('Not a DOCX file')
        names = [p for p in parts if p == 'word/document.xml' or re.fullmatch(r'word/(header|footer)\d+\.xml', p)]
        for name in names:
            root = xml(parts[name]); found = []
            for idx, p in enumerate(root.iter(f'{{{W}}}p'), 1):
                ns = {'w': W}
                # Only direct plain runs. Do not touch fields, hyperlinks, revisions or drawings.
                nodes = p.xpath('./w:r/w:t', namespaces=ns)
                all_nodes = p.xpath('.//w:t', namespaces=ns)
                txt = text_group(all_nodes)
                unsafe = len(nodes) != len(all_nodes) or bool(p.xpath('./w:r/w:br|./w:r/w:tab|./w:r/w:instrText|./w:r/w:fldChar|./w:r/w:drawing|./w:r/w:pict', namespaces=ns))
                if MARK.search(txt) and unsafe:
                    raise ValueError(f'Unsupported marker paragraph {name}:{idx}')
                if nodes and not unsafe:
                    found.append((f'{name}:p{idx}', nodes))
            yield name, root, found
    elif kind == 'xlsx':
        if 'xl/workbook.xml' not in parts or 'word/document.xml' in parts:
            raise ValueError('Not an XLSX file')
        ns = {'s': S}
        names = [p for p in parts if p == 'xl/sharedStrings.xml' or re.fullmatch(r'xl/worksheets/sheet\d+\.xml', p)]
        for name in names:
            root = xml(parts[name]); found = []
            if name == 'xl/sharedStrings.xml':
                for i, si in enumerate(root.xpath('./s:si', namespaces=ns)):
                    nodes = si.xpath('./s:t|./s:r/s:t', namespaces=ns)
                    if nodes:
                        found.append((f'{name}:si{i}', nodes))
            else:
                for c in root.xpath('.//s:sheetData/s:row/s:c', namespaces=ns):
                    formula = c.find(f'{{{S}}}f')
                    if formula is not None and MARK.search(formula.text or ''):
                        raise ValueError('Markers in formulas are not supported')
                    if c.get('t') == 'inlineStr':
                        nodes = c.xpath('./s:is/s:t|./s:is/s:r/s:t', namespaces=ns)
                        if nodes:
                            if formula is not None:
                                raise ValueError('Inline string formula not supported')
                            found.append((f'{name}:{c.get("r", "?")}', nodes))
            yield name, root, found
    else:
        raise ValueError('Use docx or xlsx')


def scan(data, kind):
    _, parts = archive(data)
    blocks, fields, total = [], {}, 0
    for _, _, items in groups(parts, kind):
        for loc, nodes in items:
            text = text_group(nodes)
            if not text.strip():
                continue
            total += len(text)
            if total > MAX_TEXT or len(blocks) >= MAX_BLOCKS:
                raise ValueError('Template text too large for prototype')
            matches = list(MARK.finditer(text))
            if '{{' in MARK.sub('', text) or '}}' in MARK.sub('', text):
                raise ValueError(f'Malformed marker at {loc}')
            blocks.append({'location': loc, 'text': text})
            for m in matches:
                fields.setdefault(m.group(1), []).append(loc)
    if len(fields) > 100:
        raise ValueError('At most 100 marker fields')
    return {'kind': kind, 'sha256': hashlib.sha256(data).hexdigest(), 'blocks': blocks,
            'fields': [{'id': k, 'locations': v} for k, v in fields.items()]}


def scalar(v):
    if isinstance(v, bool):
        return 'Có' if v else 'Không'
    if isinstance(v, (int, float)) and math.isfinite(v):
        return str(v)
    if not isinstance(v, str) or len(v) > 10000 or any(ord(c) < 32 or 0xD800 <= ord(c) <= 0xDFFF or ord(c) in (0xFFFE, 0xFFFF) for c in v):
        raise ValueError('Use single-line scalar values, max 10000 characters')
    return v


def replace_group(nodes, values):
    original = text_group(nodes)
    matches = list(MARK.finditer(original))
    offsets = []
    pos = 0
    for n in nodes:
        length = len(n.text or '')
        offsets.append((pos, pos + length)); pos += length
    for m in reversed(matches):
        a, b = m.span(); value = values[m.group(1)]
        touched = [i for i, (lo, hi) in enumerate(offsets) if lo < b and hi > a]
        for i in touched:
            lo, hi = offsets[i]; n = nodes[i]; t = n.text or ''
            left = max(0, a - lo); right = min(hi - lo, b - lo)
            n.text = t[:left] + (value if i == touched[0] else '') + t[right:]
            n.set(f'{{{XML}}}space', 'preserve')
    return bool(matches)


def render(data, kind, expected_sha, values):
    info = scan(data, kind)
    if info['sha256'] != expected_sha:
        raise ValueError('Template fingerprint differs; rescan and confirm')
    keys = {f['id'] for f in info['fields']}
    if not keys or not isinstance(values, dict) or set(values) != keys:
        raise ValueError('Values must exactly cover template marker fields')
    normalized = {k: scalar(v) for k, v in values.items()}
    infos, parts = archive(data)
    for name, root, items in groups(parts, kind):
        changed = False
        for _, nodes in items:
            if replace_group(nodes, normalized):
                changed = True
        if changed:
            parts[name] = ET.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)
    out = BytesIO()
    with zipfile.ZipFile(out, 'w') as z:
        for i in infos:
            z.writestr(i, parts[i.filename])
    return out.getvalue()
