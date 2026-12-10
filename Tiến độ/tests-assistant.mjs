import assert from 'node:assert/strict';
import {shortlist,explicitFields} from './assistant.mjs';
import {wardDraft} from './role-suggestions.mjs';
const pack=wardDraft();
assert.match(shortlist(pack,'BC11 doi chieu so van ban','')[0].title,/văn bản/);
assert.equal(shortlist(pack,'BC06','bc05').length,0);
assert.deepEqual(explicitFields('số lượng 2, hạn 29/2','2028-02'),{quantity:'2',due:'2028-02-29'});
assert.deepEqual(explicitFields('số lượng 2.5, hạn 29/2','2027-02'),{});
