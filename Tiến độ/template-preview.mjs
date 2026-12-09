export function mountPreview(parent, report, file, data, isCurrent) {
  function add(tag, value, container = parent) {
    const node = document.createElement(tag);
    node.textContent = value;
    container.append(node);
    return node;
  }
  function row(table, cells) {
    const tr = add('tr', '', table);
    for (const value of cells) add('td', value, tr);
    return tr;
  }
  add('h3', file.name);
  const structure = report.structure;
  for (const heading of structure.headings) add('p', heading.style + ' · ' + heading.text);
  for (const part of structure.tables) {
    add('h4', 'Bảng ' + part.index);
    const table = add('table', '');
    for (const source of part.rows) {
      const tr = add('tr', '', table);
      let column = 1;
      for (const cell of source.cells) {
        if (cell.column > column) add('td', '', tr).colSpan = cell.column - column;
        add('td', cell.text, tr).colSpan = cell.span;
        column = cell.column + cell.span;
      }
    }
  }
  for (const sheet of structure.sheets) {
    add('h4', sheet.part);
    if (sheet.merges.length) add('p', 'Ô gộp · ' + sheet.merges.join(', '));
    const table = add('table', '');
    for (const cell of sheet.cells) row(table, [cell.address, cell.text, cell.hasFormula ? 'Công thức' : '']);
  }
  if (structure.truncated) add('p', 'Chỉ hiển thị phần cấu trúc đã quét.');
  if (report.kind === 'pdf') return;
  const markers = [...new Set(report.candidates.map(c => c.marker).filter(Boolean))];
  if (!markers.length) return;
  const fields = new Map();
  for (const key of markers) {
    const label = add('label', key);
    fields.set(key, add('input', '', label));
  }
  const button = add('button', 'Điền và tải bản sao theo mẫu gốc');
  const status = add('p', '');
  button.onclick = async () => {
    if (!isCurrent()) return;
    button.disabled = true;
    try {
      const values = Object.fromEntries([...fields].map(([key, input]) => [key, input.value]));
      const response = await fetch('/api/template/render', {method:'POST', headers:{'Content-Type':'application/json'},
        body:JSON.stringify({synthetic:true, kind:report.kind, data, sha256:report.sha256, values})});
      if (!response.ok) throw Error((await response.json()).error);
      const blob = await response.blob();
      if (!isCurrent()) return;
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = 'Ban_sao_' + file.name;
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 5000);
      status.textContent = 'Đã tạo bản sao.';
    } catch (error) {status.textContent = error.message;}
    finally {button.disabled = false;}
  };
}
