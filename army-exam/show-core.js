// Original offline show state machine; demo only.
const ExamShow=(function makeShow(){
 const modes=["all","buzzer","elimination","board"],obj=x=>x!==null&&typeof x==="object"&&!Array.isArray(x),str=(x,n)=>typeof x==="string"&&x.trim().length>0&&x.length<=n,id=x=>typeof x==="string"&&/^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$/.test(x)&&!["constructor","prototype","__proto__","toString","valueOf","hasOwnProperty"].includes(x),uniq=a=>new Set(a).size===a.length,int=(x,a,b)=>Number.isInteger(x)&&x>=a&&x<=b,clone=x=>JSON.parse(JSON.stringify(x)),own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k),fail=m=>{throw Error(m)};
 function normalize(c){
  if(!obj(c)||c.schemaVersion!==1||c.status!=="demo"||!str(c.title,160)||!Array.isArray(c.teams)||!int(c.teams.length,2,12)||!c.teams.every(t=>obj(t)&&id(t.id)&&str(t.name,80))||!uniq(c.teams.map(t=>t.id))||!uniq(c.teams.map(t=>t.name.trim().normalize("NFC").toLocaleLowerCase("vi"))))fail("Cần 2–12 đội giả lập, mã và tên không trùng.");
  if(!Array.isArray(c.rounds)||!int(c.rounds.length,1,12)||!c.rounds.every(r=>obj(r)&&id(r.id)&&str(r.name,120)&&modes.includes(r.mode)&&Array.isArray(r.questions)&&int(r.questions.length,1,100))||!uniq(c.rounds.map(r=>r.id)))fail("Vòng thi không hợp lệ.");
  const questions=c.rounds.flatMap(r=>r.questions);
  if(questions.length>300||!questions.every(q=>obj(q)&&id(q.id)&&str(q.prompt,1500)&&str(q.answer,1500)&&int(q.seconds,5,300)&&int(q.points,1,1000)&&int(q.penalty,0,1000)&&str(q.category,80))||!uniq(questions.map(q=>q.id)))fail("Câu hội thi không hợp lệ hoặc trùng mã.");
  return {schemaVersion:1,status:"demo",title:c.title.trim(),teams:c.teams.map(t=>({id:t.id,name:t.name.trim()})),rounds:c.rounds.map(r=>({id:r.id,name:r.name.trim(),mode:r.mode,questions:r.questions.map(q=>({id:q.id,prompt:q.prompt.trim(),answer:q.answer.trim(),seconds:q.seconds,points:q.points,penalty:q.penalty,category:q.category.trim()}))}))};
 }
 const round=s=>s.config.rounds[s.roundIndex],question=s=>round(s)?.questions.find(q=>q.id===s.currentId),active=s=>s.teams.filter(t=>t.active),remaining=s=>round(s).questions.filter(q=>!s.used.includes(q.id));
 function checkTime(at){if(!Number.isSafeInteger(at)||at<0||at>Number.MAX_SAFE_INTEGER-300000)fail("Thời điểm không hợp lệ.")}
 function init(c,at=0){checkTime(at);const config=normalize(c);return {config,roundIndex:0,phase:"ready",currentId:null,used:[],teams:config.teams.map(t=>({...t,score:0,active:true,eliminatedAt:null})),lockedTeam:null,attempted:[],verdicts:{},deadline:null,remainingMs:null,clock:at,events:[],selection:null}}
 function findTeam(s,k){const t=s.teams.find(t=>t.id===k);if(!t||!t.active)fail("Đội không hợp lệ hoặc đã bị loại.");return t}
 function requirePhase(s,...ps){if(!ps.includes(s.phase))fail("Thao tác không phù hợp trạng thái "+s.phase)}
 function judge(s,t,v){
  if(!["correct","wrong","pass"].includes(v)||own(s.verdicts,t.id))fail("Phán quyết không hợp lệ hoặc đã chấm.");
  const q=question(s);t.score+=v==="correct"?q.points:v==="wrong"?-q.penalty:0;s.verdicts[t.id]=v;s.attempted.push(t.id);
 }
 function close(s){
  const mode=round(s).mode,q=question(s);
  if(mode==="all"||mode==="elimination"){
   for(const t of active(s))if(!own(s.verdicts,t.id))judge(s,t,"pass");
   if(mode==="elimination")for(const t of active(s))if(s.verdicts[t.id]!=="correct"){t.active=false;t.eliminatedAt=s.used.length+1}
  }else if(mode==="board"&&!own(s.verdicts,s.selection))judge(s,findTeam(s,s.selection),"pass");
  s.phase="revealed";s.deadline=null;s.remainingMs=null;s.lockedTeam=null;s.used.push(q.id);
 }
 function apply(state,event,at){
  checkTime(at);if(at<state.clock)fail("Thời điểm không được lùi.");if(!obj(event)||typeof event.type!=="string")fail("Sự kiện không hợp lệ.");
  const s=clone(state),r=round(s),q=question(s),type=event.type;s.clock=at;
  if(type==="open"){
   requirePhase(s,"ready");if(!active(s).length)fail("Không còn đội.");
   const chosen=r.mode==="board"?remaining(s).find(v=>v.id===event.questionId):remaining(s)[0];
   if(!chosen)fail("Câu hỏi không tồn tại hoặc đã dùng.");
   if(r.mode==="board"){findTeam(s,event.teamId);s.selection=event.teamId}else s.selection=null;
   s.currentId=chosen.id;s.phase="live";s.deadline=at+chosen.seconds*1000;s.remainingMs=null;s.lockedTeam=null;s.attempted=[];s.verdicts={};
  }else if(type==="pause"){
   requirePhase(s,"live");if(at>=s.deadline)fail("Đã hết giờ.");s.remainingMs=s.deadline-at;s.deadline=null;s.phase="paused";
  }else if(type==="resume"){
   requirePhase(s,"paused");s.deadline=at+s.remainingMs;s.remainingMs=null;s.phase="live";
  }else if(type==="buzz"){
   requirePhase(s,"live");if(r.mode!=="buzzer"||s.lockedTeam||at>=s.deadline)fail("Không thể giành quyền trả lời.");
   findTeam(s,event.teamId);if(s.attempted.includes(event.teamId))fail("Đội đã trả lời.");s.lockedTeam=event.teamId;
  }else if(type==="judge"){
   requirePhase(s,"live","paused","time_up");if(s.phase==="live"&&at>=s.deadline)fail("Đã hết giờ; hãy ghi nhận hết giờ trước khi chấm.");
   const t=findTeam(s,event.teamId);
   if(r.mode==="buzzer"&&s.lockedTeam!==t.id)fail("Đội chưa giành quyền.");
   if(r.mode==="board"&&s.selection!==t.id)fail("Không phải đội chọn câu.");
   judge(s,t,event.verdict);
   if(r.mode==="buzzer"){s.lockedTeam=null;if(event.verdict==="correct"||active(s).every(t=>s.attempted.includes(t.id)))close(s)}
   else if(r.mode==="board"||active(s).every(t=>own(s.verdicts,t.id)))close(s);
  }else if(type==="expire"){
   requirePhase(s,"live");if(at<s.deadline)fail("Chưa hết giờ.");s.phase="time_up";s.deadline=null;
  }else if(type==="reveal"){
   requirePhase(s,"live","paused","time_up");close(s);
  }else if(type==="advance"){
   requirePhase(s,"revealed");s.currentId=null;s.attempted=[];s.verdicts={};s.selection=null;
   if(r.mode==="elimination"&&active(s).length<=1)s.phase="finished";
   else if(remaining(s).length)s.phase="ready";
   else if(s.roundIndex+1===s.config.rounds.length)s.phase="finished";
   else s.phase="round_end";
  }else if(type==="next_round"){
   requirePhase(s,"round_end");s.roundIndex++;s.phase="ready";
  }else fail("Sự kiện không hỗ trợ.");
  s.events.push({seq:s.events.length+1,at,type,...(type==="open"?{questionId:s.currentId,teamId:s.selection}:{}),...(["buzz","judge"].includes(type)?{teamId:event.teamId}:{}),...(type==="judge"?{verdict:event.verdict}:{})});
  return s;
 }
 function rank(s){
  const sorted=[...s.teams].sort((a,b)=>Number(b.active)-Number(a.active)||(b.eliminatedAt??9999)-(a.eliminatedAt??9999)||b.score-a.score||a.id.localeCompare(b.id));
  let r=0,prev=null;return sorted.map((t,i)=>{const k=[t.active,t.eliminatedAt,t.score].join("|");if(k!==prev)r=i+1;prev=k;return {...t,rank:r}});
 }
 function publicView(s,at=s.clock){
  checkTime(at);const r=round(s),q=question(s);
  return {title:s.config.title,round:r.name,mode:r.mode,phase:s.phase,roundNumber:s.roundIndex+1,totalRounds:s.config.rounds.length,teams:rank(s).map(({id,name,score,active,rank})=>({id,name,score,active,rank})),question:q?{id:q.id,prompt:q.prompt,category:q.category,points:q.points,...(s.phase==="revealed"?{answer:q.answer}:{})}:null,seconds:s.phase==="live"?Math.max(0,Math.ceil((s.deadline-at)/1000)):s.phase==="paused"?Math.ceil(s.remainingMs/1000):0,lockedTeam:s.lockedTeam,selection:s.selection,board:s.phase==="ready"&&r.mode==="board"?r.questions.map(q=>({id:q.id,category:q.category,points:q.points,used:s.used.includes(q.id)})):[]};
 }
 function restore(config,events,at=0){
  if(!Array.isArray(events)||events.length>10000)fail("Nhật ký không hợp lệ.");
  let s=init(config,at);
  for(const e of events){if(!obj(e)||e.seq!==s.events.length+1)fail("Thứ tự nhật ký không hợp lệ.");s=apply(s,e,e.at);if(JSON.stringify(s.events.at(-1))!==JSON.stringify(e))fail("Nhật ký không nhất quán.")}
  return s;
 }
 return {modes,normalize,init,apply,rank,publicView,restore,round,question,active,remaining};
})();
if(typeof module!=="undefined"&&module.exports)module.exports=ExamShow;
if(typeof window!=="undefined")window.ExamShow=ExamShow;
