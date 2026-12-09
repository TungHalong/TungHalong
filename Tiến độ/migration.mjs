import {policy} from './policy.mjs';

// Schema 1 predates flow definitions and template field grouping.
export function migratePackage(input) {
  if (input?.schema !== 1) throw Error('Phiên bản cấu hình chưa được hỗ trợ.');
  const pack = structuredClone(input);
  const changes = [];
  if (!Object.hasOwn(pack, 'flows')) {
    pack.flows = [];
    changes.push('Bổ sung danh mục luồng trống');
  }
  for (const template of pack.templates ?? []) {
    for (const field of template.fields ?? []) {
      for (const [key, value] of Object.entries({section:'Thông tin', subsection:'Chung', required:false, options:[]})) {
        if (Object.hasOwn(field, key)) continue;
        field[key] = value;
        changes.push(template.id + '.' + field.key + ' · ' + key);
      }
    }
  }
  return {pack:policy.validate(pack), changes};
}
