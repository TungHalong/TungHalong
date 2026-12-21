'use strict';
const CameraV25=(()=>{
 const names={dark:'quá tối',bright:'quá sáng',blurred:'ít chi tiết',local_clipping:'vùng cháy/tối cục bộ',texture_sample:'có biến thiên ảnh',abstain:'từ chối'};
 function features(a,w,h){
  if(!Number.isInteger(w)||!Number.isInteger(h)||w<32||h<32||w>128||h>128||a.length!==w*h||!Array.from(a).every(v=>Number.isFinite(v)&&v>=0&&v<=255))throw Error('Invalid pixels');
  let n=a.length,m=Array.from(a).reduce((s,v)=>s+v,0)/n,sd=0,dark=0,bright=0,dx=0,dy=0,lap=0,tile=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){let i=y*w+x,v=a[i];sd+=(v-m)**2;dark+=v<=12;bright+=v>=243;if(x)dx+=Math.abs(v-a[i-1]);if(y)dy+=Math.abs(v-a[i-w]);if(x&&y&&x<w-1&&y<h-1)lap+=Math.abs(4*v-a[i-1]-a[i+1]-a[i-w]-a[i+w]);}
  for(let ty=0;ty<4;ty++)for(let tx=0;tx<4;tx++){let count=0,k=0;for(let y=Math.floor(ty*h/4);y<Math.floor((ty+1)*h/4);y++)for(let x=Math.floor(tx*w/4);x<Math.floor((tx+1)*w/4);x++){let v=a[y*w+x];k+=v<=12||v>=243;count++}tile=Math.max(tile,k/count);}
  return [m,Math.sqrt(sd/n),dark/n,bright/n,dx/(h*(w-1)),dy/((h-1)*w),tile,lap/((h-2)*(w-2))];
 }
 function infer(f,m){
  try{
   if(!m||m.scope!=='synthetic technical quality only'||!Array.isArray(f)||f.length!==8||m.min.length!==8||m.max.length!==8||!f.every((v,i)=>Number.isFinite(v)&&Number.isFinite(m.min[i])&&Number.isFinite(m.max[i])&&v>=m.min[i]&&v<=m.max[i])||!Array.isArray(m.nodes)||m.nodes.length>200)return 'abstain';
   let i=0;for(let step=0;step<m.nodes.length;step++){const v=m.nodes[i];if(!v)return 'abstain';if('label'in v)return Object.hasOwn(names,v.label)&&Number.isFinite(v.purity)&&v.purity>=.9&&v.purity<=1?v.label:'abstain';if(!Number.isInteger(v.feature)||v.feature<0||v.feature>=8||!Number.isFinite(v.threshold))return 'abstain';i=f[v.feature]<=v.threshold?v.left:v.right;}
  }catch(e){}return 'abstain';
 }
 function assess(f,w,h,m){
  let warnings=[];if(Math.min(w,h)<600)warnings.push('độ phân giải thấp');
  if(f[0]<38||f[2]>.35)warnings.push('quá tối');
  if(f[0]>220||f[3]>.35)warnings.push('quá sáng');
  if(f[4]<1.5||f[5]<1.5||f[7]<4)warnings.push('thiếu chi tiết theo ít nhất một hướng');
  if(f[6]>.35)warnings.push('cháy/tối cục bộ');
  let label=infer(f,m);
  // Any technical warning defeats an apparently favorable ML class. Multi-defect images abstain.
  if(warnings.length>1||(warnings.length&&label==='texture_sample'))label='abstain';
  return {warnings,label,clinicalClearance:false,diagnosis:null};
 }
 function dimensions(w,h){
  if(!Number.isInteger(w)||!Number.isInteger(h)||w<32||h<32||w*h>40000000)throw Error('Từ chối: kích thước ảnh ngoài phạm vi 32 px – 40 MP.');
  let k=96/Math.max(w,h),a=Math.round(w*k),b=Math.round(h*k);if(Math.min(a,b)<32)throw Error('Từ chối: tỷ lệ ảnh quá dài/hẹp.');return [a,b];
 }
 let cleanup=()=>{};
 function stop(){cleanup();cleanup=()=>{}}
 function mount(root,m){
  stop();let gen=0,stream=null,url=null,disposed=false;
  const $=id=>root.querySelector('#'+id), consent=$('camconsent'),video=$('camvideo'),canvas=$('camcanvas'),status=$('quality'),file=$('photo');
  function release(){gen++;if(stream){stream.getTracks().forEach(t=>t.stop());stream=null}video.pause();video.srcObject=null;video.hidden=true;if(url){URL.revokeObjectURL(url);url=null}canvas.width=canvas.height=0;canvas.hidden=true;file.value='';$('camshot').disabled=true;}
  function reset(){release();status.textContent='Đã xóa ảnh và đóng camera; không lưu dữ liệu.'}
  function valid(t){return !disposed&&consent.checked&&gen===t&&!document.hidden}
  cleanup=()=>{disposed=true;release();consent.checked=false;document.removeEventListener('visibilitychange',hidden);window.removeEventListener('pagehide',reset)};
  function hidden(){if(document.hidden)reset()}
  document.addEventListener('visibilitychange',hidden);window.addEventListener('pagehide',reset);
  function controls(){file.disabled=!consent.checked;$('camstart').disabled=!consent.checked;if(!consent.checked)reset()}
  consent.onchange=controls;controls();$('camstop').onclick=reset;
  function draw(img,w,h,t){
   if(!valid(t))return;
   try{let [a,b]=dimensions(w,h);canvas.width=a;canvas.height=b;let ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(img,0,0,a,b);let d=ctx.getImageData(0,0,a,b).data,p=[];
    for(let i=0;i<d.length;i+=4){if(d[i+3]!==255)throw Error('Từ chối ảnh có nền trong suốt.');p.push(.299*d[i]+.587*d[i+1]+.114*d[i+2]);}
    let r=assess(features(p,a,b),w,h,m);canvas.hidden=false;status.textContent=w+' × '+h+' px · '+(r.warnings.join('; ')||'Không phát hiện lỗi theo ngưỡng thử')+' · ML kỹ thuật: '+names[r.label]+' · KHÔNG chẩn đoán hoặc xác nhận ảnh có giá trị lâm sàng.';
   }catch(e){canvas.width=canvas.height=0;canvas.hidden=true;status.textContent=e.message+' Không chẩn đoán.'}
  }
  $('camstart').onclick=async()=>{release();let t=gen;if(!valid(t))return;status.textContent='Đang xin quyền camera...';try{
   if(!navigator.mediaDevices?.getUserMedia)throw Error('Camera không khả dụng trong trình duyệt; dùng ảnh mẫu.');
   const s=await navigator.mediaDevices.getUserMedia({video:{facingMode:{ideal:'environment'},width:{ideal:1280},height:{ideal:720}},audio:false});
   if(!valid(t)){s.getTracks().forEach(x=>x.stop());return}stream=s;video.srcObject=s;video.hidden=false;await video.play();if(!valid(t))return;$('camshot').disabled=false;status.textContent='Camera đang hoạt động; chỉ chụp vật mẫu không định danh.';
  }catch(e){if(valid(t)){release();status.textContent='Không mở được camera; dùng ảnh mẫu. Không tải lên mạng.'}}};
  $('camshot').onclick=()=>{if(valid(gen)&&stream){draw(video,video.videoWidth,video.videoHeight,gen);stream.getTracks().forEach(x=>x.stop());stream=null;video.pause();video.srcObject=null;video.hidden=true;$('camshot').disabled=true}};
  file.onchange=()=>{const f=file.files[0];release();let t=gen;if(!valid(t))return;if(!f||!['image/jpeg','image/png','image/webp'].includes(f.type)||f.size>12000000||!f.size){status.textContent='Chỉ JPEG/PNG/WebP mẫu ≤ 12 MB.';return}
   const im=new Image();const u=URL.createObjectURL(f);url=u;im.onload=()=>{if(valid(t)&&url===u){draw(im,im.naturalWidth,im.naturalHeight,t);URL.revokeObjectURL(u);url=null}};im.onerror=()=>{if(valid(t)&&url===u){URL.revokeObjectURL(u);url=null;status.textContent='Không giải mã được ảnh; đã từ chối.'}};im.src=u;
  };
 }
 return {features,infer,assess,dimensions,mount,stop};
})();
if(typeof module!=='undefined')module.exports=CameraV25;
