const DIR=["Bắc","Đông Bắc","Đông","Đông Nam","Nam","Tây Nam","Tây","Tây Bắc"];
const TRIGRAM=["Khảm","Cấn","Chấn","Tốn","Ly","Khôn","Đoài","Càn"];
const SON=["Tý","Quý","Sửu","Cấn","Dần","Giáp","Mão","Ất","Thìn","Tốn","Tỵ","Bính","Ngọ","Đinh","Mùi","Khôn","Thân","Canh","Dậu","Tân","Tuất","Càn","Hợi","Nhâm"];
const STARS=["Sinh Khí","Thiên Y","Diên Niên","Phục Vị","Họa Hại","Lục Sát","Ngũ Quỷ","Tuyệt Mệnh"];
const NAMES={"1":"Khảm","2":"Khôn","3":"Chấn","4":"Tốn","6":"Càn","7":"Đoài","8":"Cấn","9":"Ly"};
function norm(a){return ((a%360)+360)%360}
function sector(a,width){return Math.floor((norm(a)+width/2)/width)%Math.round(360/width)}
function distance(a,width){let x=(norm(a)+width/2)%width;return Math.min(x,width-x)}
function kua(y,s){if(!Number.isInteger(y)||y<1900||y>2099||!["nam","nu"].includes(s))return null;let n=y%100;while(n>9)n=Math.floor(n/10)+n%10;let k=s==="nam"?(y<2000?10:9)-n:n+(y<2000?5:6);k=((k-1)%9+9)%9+1;return k===5?(s==="nam"?2:8):k}
function evaluate(r,k,a,error){if(!r||!r.rows[k]||!Number.isFinite(a))return null;let i=sector(a,45),j=sector(a,15),valid=Number.isFinite(error)&&error>=0&&error<=180;return {direction:DIR[i],son:valid&&distance(a,15)>error?SON[j]:null,star:valid&&distance(a,45)>error?STARS[r.rows[k][i]]:null,near:!valid||distance(a,45)<=error,group:[1,3,4,9].includes(k)?"Đông tứ mệnh":"Tây tứ mệnh"}}
function heading(alpha,beta,gamma,mode){if(![alpha,beta,gamma].every(Number.isFinite))return null;let a=alpha*Math.PI/180,b=beta*Math.PI/180,g=gamma*Math.PI/180;let e,n;if(mode==="camera"){e=-(Math.cos(a)*Math.sin(g)+Math.sin(a)*Math.sin(b)*Math.cos(g));n=-(Math.sin(a)*Math.sin(g)-Math.cos(a)*Math.sin(b)*Math.cos(g))}else{e=-Math.sin(a)*Math.cos(b);n=Math.cos(a)*Math.cos(b)}if(Math.hypot(e,n)<0.5)return null;return norm(Math.atan2(e,n)*180/Math.PI)}
function validate(r){return !!r&&r.version==="0.2.0"&&r.status==="external-reference-not-book-verified"&&Object.keys(NAMES).every(k=>Array.isArray(r.rows?.[k])&&r.rows[k].length===8&&r.rows[k].every(x=>Number.isInteger(x)&&x>=0&&x<8)&&new Set(r.rows[k]).size===8)}
export {DIR,TRIGRAM,SON,STARS,NAMES,norm,sector,distance,kua,evaluate,heading,validate};
