import assert from 'node:assert/strict';
import {kpi} from './kpi.mjs';
import {core} from './core.mjs';
const state=core.blank();
const m='2026-12',day=m+'-12';
const task={id:'demo1',month:m,kind:'extra',quantity:4,coefficient:2,stage:'accepted',created:m+'-01',
 original:{day:m+'-01',due:m+'-05'},due:m+'-10',submission:{day:m+'-07'},accepted:{day:m+'-09'},milestones:[]};
state.tasks=[task,{...task,id:'demo2',stage:'active',quantity:1,accepted:null,submission:null}];
const rates=kpi.report(state,m,day).taskRates;
assert.deepEqual(rates.baseline,{count:0,total:0,percent:null});
assert.equal(rates.extra.percent,50);
assert.equal(rates.original.submitted.count,0);
assert.equal(rates.current.submitted.count,1);
assert.equal(rates.original.accepted.percent,0);
assert.equal(rates.current.accepted.percent,50);
assert.equal(kpi.report(state,m,m+'-06').taskRates.current.accepted.percent,null);
