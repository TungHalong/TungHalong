import assert from 'node:assert/strict';
import {kpi} from './kpi.mjs';
function snapshot(month,count,total){
 const ratio={count,total,percent:total?count/total*100:null};
 const deadlines={submitted:ratio,accepted:ratio};
 return {month,data:{taskRates:{version:1,baseline:ratio,extra:{count:0,total:0,percent:null},current:deadlines,original:deadlines}}};
}
const s={kpi:{months:[snapshot('2026-12',1,2),snapshot('2027-01',3,4)]}};
const result=kpi.compareMonths(s,'2027-01');
assert.equal(result.previous,'2026-12');
assert.equal(result.rows.length,6);
assert.equal(result.rows[0].points,25);
assert.equal(result.rows[1].points,null);
assert.equal(kpi.compareMonths(s,'2027-03').rows.length,0);
delete s.kpi.months[0].data.taskRates;
assert.equal(kpi.compareMonths(s,'2027-01').rows.length,0);

const example=snapshot('2027-01',1,2);
example.data.day='2027-01-31';
example.data.baselineIds=['T1','T2'];
example.data.rows=['T1','T2'].map((id,i)=>({id,title:id,kind:'planned',originalDue:'2027-01-20',due:'2027-01-23',accepted:i?null:'2027-01-19',submitted:i?null:'2027-01-18'}));
s.kpi.months=[snapshot('2026-12',0,0),example];
const comparison=kpi.compareMonths(s,'2027-01');
assert.deepEqual(comparison.rows[0].afterTasks.map(x=>x.met),[true,false]);
assert.equal(comparison.rows[4].afterTasks[0].deadline,'2027-01-20');
assert.equal(comparison.rows[0].beforeTasks,null);
example.data.rows.pop();
assert.equal(kpi.compareMonths(s,'2027-01').rows[0].afterTasks,null);
