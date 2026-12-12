// Original educational quiz scoring module; no network or filesystem access.
export function gradeStudyPack(pack,answers) {
  if(!pack||!Array.isArray(pack.questions)||!answers||typeof answers!=="object"||Array.isArray(answers))throw new Error("INVALID_INPUT");
  const ids=new Set(pack.questions.map(q=>q.id));
  if(ids.size!==pack.questions.length)throw new Error("INVALID_BANK");
  for(const [id,value] of Object.entries(answers)){
    const q=pack.questions.find(x=>x.id===id);
    if(!q||!Number.isInteger(value)||value<0||value>=q.choices.length)throw new Error("INVALID_ANSWER");
  }
  const items=pack.questions.map(q=>{
    if(!Array.isArray(q.choices)||!Number.isInteger(q.key)||q.key<0||q.key>=q.choices.length)throw new Error("INVALID_BANK");
    const answered=Object.prototype.hasOwnProperty.call(answers,q.id);
    return {id:q.id,answered,correct:answered&&answers[q.id]===q.key,explanation:q.explanation,source_id:q.source_id};
  });
  const total=items.length,correct=items.filter(x=>x.correct).length,answered=items.filter(x=>x.answered).length;
  return {total,answered,correct,percent:total?Math.round(10000*correct/total)/100:0,items};
}
