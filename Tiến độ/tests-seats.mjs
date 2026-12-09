import assert from 'node:assert/strict';
import {resolveSeat} from './seats.mjs';
import {wardDraft,roleDisplay} from './role-suggestions.mjs';
const {roles}=wardDraft();
for(const r of roles){assert.equal(resolveSeat(r.id,roles),r.id);assert.equal(resolveSeat(roleDisplay(r,roles),roles),r.id);}
assert.equal(resolveSeat('Trợ lý Tác huấn',roles),null);
assert.equal(resolveSeat('DEMO-01',roles),null);
