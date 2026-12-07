"""Synthetic fixtures only; no real records."""
import unittest, zipfile, hashlib
from io import BytesIO
from lxml import etree as ET
from office_templates import scan, render, W, S, MARK, xml, archive


def pack(parts):
    b = BytesIO()
    with zipfile.ZipFile(b, 'w', zipfile.ZIP_DEFLATED) as z:
        for k, v in parts.items():
            z.writestr(k, v)
    return b.getvalue()


def doc(parts=None):
    p = {'[Content_Types].xml': '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>',
         'word/document.xml': f'<w:document xmlns:w="{W}"><w:body><w:p><w:r><w:rPr><w:b/></w:rPr><w:t>Mo {{</w:t></w:r><w:r><w:t>{{TEN</w:t></w:r><w:r><w:t>}}}} / {{{{SO}}}} ket</w:t></w:r></w:p><w:tbl><w:tr><w:tc><w:p><w:r><w:t>{{{{TEN}}}}</w:t></w:r></w:p></w:tc></w:tr></w:tbl><w:sectPr/></w:body></w:document>',
         'word/header1.xml': f'<w:hdr xmlns:w="{W}"><w:p><w:r><w:t>{{{{TEN}}}}</w:t></w:r></w:p></w:hdr>',
         'word/styles.xml': '<styles/>', 'word/media/image1.png': b'fixture-bytes'}
    p.update(parts or {})
    return pack(p)


def sheet(parts=None):
    p = {'[Content_Types].xml': '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>',
         'xl/workbook.xml': f'<workbook xmlns="{S}"/>',
         'xl/sharedStrings.xml': f'<sst xmlns="{S}"><si><r><t>{{{{TE</t></r><r><t>N}}}}</t></r></si></sst>',
         'xl/worksheets/sheet1.xml': f'<worksheet xmlns="{S}"><sheetData><row r="1"><c r="A1" s="2" t="inlineStr"><is><t>{{{{SO}}}}</t></is></c><c r="B1" t="s"><v>0</v></c><c r="C1"><f>1+1</f><v>2</v></c></row></sheetData><mergeCells><mergeCell ref="A2:B2"/></mergeCells></worksheet>',
         'xl/styles.xml': '<styles/>'}
    p.update(parts or {})
    return pack(p)


class TestOffice(unittest.TestCase):
    def test_word_scan(self):
        d = doc(); s = scan(d, 'docx')
        self.assertEqual([f['id'] for f in s['fields']], ['TEN', 'SO'])
        self.assertEqual(len(s['fields'][0]['locations']), 3)
        self.assertEqual(s['sha256'], hashlib.sha256(d).hexdigest())
    def test_word_render(self):
        d = doc(); s = scan(d, 'docx'); out = render(d, 'docx', s['sha256'], {'TEN':'Hội nghị & <mẫu>', 'SO':7})
        _, old = archive(d); _, new = archive(out)
        self.assertEqual(new['word/styles.xml'], old['word/styles.xml'])
        self.assertEqual(new['word/media/image1.png'], old['word/media/image1.png'])
        root = xml(new['word/document.xml']); ns = {'w':W}
        p = root.xpath('.//w:body/w:p', namespaces=ns)[0]
        self.assertEqual(''.join(p.xpath('.//w:t/text()', namespaces=ns)), 'Mo Hội nghị & <mẫu> / 7 ket')
        self.assertEqual(len(p.xpath('./w:r/w:rPr/w:b', namespaces=ns)), 1)
        self.assertEqual(scan(out, 'docx')['fields'], [])
    def test_excel(self):
        d = sheet(); s = scan(d,'xlsx'); out = render(d,'xlsx',s['sha256'],{'TEN':'Mẫu','SO':4})
        _, p = archive(out); r = xml(p['xl/worksheets/sheet1.xml']); ns={'s':S}
        self.assertEqual(r.xpath('.//s:c[@r="A1"]/@s',namespaces=ns), ['2'])
        self.assertEqual(r.xpath('.//s:c[@r="A1"]//s:t/text()',namespaces=ns), ['4'])
        self.assertEqual(r.xpath('.//s:f/text()',namespaces=ns), ['1+1'])
        self.assertEqual(r.xpath('.//s:mergeCell/@ref',namespaces=ns), ['A2:B2'])
        self.assertEqual(''.join(xml(p['xl/sharedStrings.xml']).xpath('.//s:t/text()',namespaces=ns)), 'Mẫu')
    def test_fingerprint(self):
        with self.assertRaises(ValueError): render(doc(),'docx','bad',{'TEN':'a','SO':1})
    def test_missing_values(self):
        d=doc(); s=scan(d,'docx')
        with self.assertRaises(ValueError): render(d,'docx',s['sha256'],{'TEN':'a'})
    def test_extra_values(self):
        d=doc(); s=scan(d,'docx')
        with self.assertRaises(ValueError): render(d,'docx',s['sha256'],{'TEN':'a','SO':1,'X':2})
    def test_unsafe_value(self):
        d=doc(); s=scan(d,'docx')
        with self.assertRaises(ValueError): render(d,'docx',s['sha256'],{'TEN':'a\nb','SO':1})
    def test_macro(self):
        with self.assertRaises(ValueError): scan(doc({'word/vbaProject.bin':b'x'}),'docx')
    def test_traversal(self):
        with self.assertRaises(ValueError): scan(doc({'../out':b'x'}),'docx')
    def test_external(self):
        with self.assertRaises(ValueError): scan(doc({'word/_rels/document.xml.rels':'<Relationships><Relationship TargetMode="External"/></Relationships>'}),'docx')
    def test_dtd(self):
        with self.assertRaises(ValueError): xml(b'<!DOCTYPE x [<!ENTITY a "a">]><x>&a;</x>')
    def test_type(self):
        with self.assertRaises(ValueError): scan(sheet(),'docx')
    def test_formula(self):
        with self.assertRaises(ValueError): scan(sheet({'xl/worksheets/sheet1.xml':f'<worksheet xmlns="{S}"><sheetData><row><c><f>{{{{SO}}}}</f></c></row></sheetData></worksheet>'}),'xlsx')
    def test_unsafe_word(self):
        with self.assertRaises(ValueError): scan(doc({'word/document.xml':f'<w:document xmlns:w="{W}"><w:p><w:r><w:t>{{{{TEN}}}}</w:t><w:br/></w:r></w:p></w:document>'}),'docx')
    def test_bad_marker(self):
        with self.assertRaises(ValueError): scan(doc({'word/document.xml':f'<w:document xmlns:w="{W}"><w:p><w:r><w:t>{{{{ten}}}}</w:t></w:r></w:p></w:document>'}),'docx')
    def test_same_run_markers(self):
        d=doc({'word/document.xml':f'<w:document xmlns:w="{W}"><w:p><w:r><w:t>A {{{{TEN}}}} B {{{{SO}}}} C</w:t></w:r></w:p></w:document>'})
        s=scan(d,'docx'); out=render(d,'docx',s['sha256'],{'TEN':'Longer value','SO':1}); _, p=archive(out)
        self.assertEqual(''.join(xml(p['word/document.xml']).itertext()),'A Longer value B 1 C')
    def test_actual_docx(self):
        from docx import Document
        d=Document(); p=d.add_paragraph(); p.add_run('{{TE').bold=True; p.add_run('N}}'); d.add_table(rows=1,cols=1).cell(0,0).text='{{SO}}'
        b=BytesIO(); d.save(b); raw=b.getvalue(); s=scan(raw,'docx')
        out=render(raw,'docx',s['sha256'],{'TEN':'Nội dung','SO':12}); reread=Document(BytesIO(out))
        self.assertEqual(reread.paragraphs[0].text,'Nội dung'); self.assertTrue(reread.paragraphs[0].runs[0].bold); self.assertEqual(reread.tables[0].cell(0,0).text,'12')
    def test_actual_xlsx(self):
        from openpyxl import Workbook, load_workbook
        w=Workbook(); s=w.active; s['A1']='{{TEN}}'; s['A1'].font=s['A1'].font.copy(bold=True); s['B1']='=1+1'; s.merge_cells('A2:B2'); s['A2']='{{SO}}'
        b=BytesIO();w.save(b);raw=b.getvalue(); i=scan(raw,'xlsx'); out=render(raw,'xlsx',i['sha256'],{'TEN':'Mẫu','SO':9}); r=load_workbook(BytesIO(out)).active
        self.assertEqual(r['A1'].value,'Mẫu');self.assertTrue(r['A1'].font.bold);self.assertEqual(r['B1'].value,'=1+1');self.assertEqual(r['A2'].value,'9'); self.assertIn('A2:B2',str(r.merged_cells))

if __name__ == '__main__':
    unittest.main(verbosity=2)
