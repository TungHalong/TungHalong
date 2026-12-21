'use strict';
const CameraV26=(()=>{
 const names={dark_clipping:'nhiều điểm ảnh bão hòa tối',bright_clipping:'nhiều điểm ảnh bão hòa sáng',low_detail:'thiếu chi tiết',local_clipping:'vùng bão hòa sáng/tối cục bộ',low_resolution:'độ phân giải thấp'};
 const keys=['dark_clipping','bright_clipping','low_detail','local_clipping'],featureNames=['mean','sd','dark','bright','dx','dy','lap','tile_dark','tile_bright','tile_lowdetail','p10','p90','axis_ratio','smooth_dx','smooth_dy'];
 function features(a,w,h){
  if(!Number.isInteger(w)||!Number.isInteger(h)||w<32||h<32||w>128||h>128||a.length!==w*h||!Array.from(a).every(v=>Number.isFinite(v)&&v>=0&&v<=255))throw Error('Invalid pixels');
  const n=a.length,m=Array.from(a).reduce((s,v)=>s+v,0)/n;
  let sd=0,dark=0,bright=0,dx=0,dy=0,lap=0;const tiles=[];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){let i=y*w+x,v=a[i];sd+=(v-m)**2;dark+=v<=12;bright+=v>=243;if(x)dx+=Math.abs(v-a[i-1]);if(y)dy+=Math.abs(v-a[i-w]);if(x&&y&&x<w-1&&y<h-1)lap+=Math.abs(4*v-a[i-1]-a[i+1]-a[i-w]-a[i+w]);}
  dx/=h*(w-1);dy/=(h-1)*w;
  for(let ty=0;ty<4;ty++)for(let tx=0;tx<4;tx++){
   const x0=Math.floor(tx*w/4),x1=Math.floor((tx+1)*w/4),y0=Math.floor(ty*h/4),y1=Math.floor((ty+1)*h/4);
   let d=0,b=0,e=0,f=0;
   for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){let i=y*w+x,v=a[i];d+=v<=12;b+=v>=243;if(x>x0)e+=Math.abs(v-a[i-1]);if(y>y0)f+=Math.abs(v-a[i-w]);}
   tiles.push([d/((y1-y0)*(x1-x0)),b/((y1-y0)*(x1-x0)),Math.min(e/((y1-y0)*(x1-x0-1)),f/((y1-y0-1)*(x1-x0)))]);
  }
  const sr=Array.from(a).sort((a,b)=>a-b),bw=Math.floor(w/2),bh=Math.floor(h/2),sm=[];
  for(let y=0;y<bh;y++)for(let x=0;x<bw;x++){let i=2*y*w+2*x;sm.push((a[i]+a[i+1]+a[i+w]+a[i+w+1])/4)}
  let sx=0,sy=0;for(let y=0;y<bh;y++)for(let x=0;x<bw;x++){let i=y*bw+x;if(x)sx+=Math.abs(sm[i]-sm[i-1]);if(y)sy+=Math.abs(sm[i]-sm[i-bw]);}sx/=bh*(bw-1);sy/=(bh-1)*bw;
  return {f:[m,Math.sqrt(sd/n),dark/n,bright/n,dx,dy,lap/((h-2)*(w-2)),Math.max(...tiles.map(t=>t[0])),Math.max(...tiles.map(t=>t[1])),tiles.filter(t=>t[2]<1.5).length/16,sr[Math.floor(.1*(n-1))],sr[Math.floor(.9*(n-1))],Math.min(dx,dy)/Math.max(dx,dy,1e-9),sx,sy],tiles};
 }
 function score(f,m){
  try{
   if(!m||m.scope!=='synthetic technical multi-label only'||JSON.stringify(m.features)!==JSON.stringify(featureNames)||!Array.isArray(f)||f.length!==15||m.min.length!==15||m.max.length!==15||!f.every((v,i)=>Number.isFinite(v)&&Number.isFinite(m.min[i])&&Number.isFinite(m.max[i])&&v>=m.min[i]&&v<=m.max[i])||Object.keys(m.models).sort().join(',')!==keys.slice().sort().join(','))return null;
   const out={};
   for(const k of keys){const {trees,threshold}=m.models[k];if(!Array.isArray(trees)||!trees.length||trees.length>16||!(threshold>0&&threshold<1))return null;let vals=[];
    for(const nodes of trees){if(!Array.isArray(nodes)||!nodes.length||nodes.length>127)return null;let i=0,ended=false;
     for(let step=0;step<nodes.length;step++){const v=nodes[i];if(!Array.isArray(v))return null;if(v.length===1){if(!Number.isFinite(v[0])||v[0]<0||v[0]>1)return null;vals.push(v[0]);ended=true;break}
      if(v.length!==4||!Number.isInteger(v[0])||v[0]<0||v[0]>=15||!Number.isFinite(v[1])||!Number.isInteger(v[2])||!Number.isInteger(v[3]))return null;i=f[v[0]]<=v[1]?v[2]:v[3];}
     if(!ended)return null;
    }out[k]=vals.reduce((a,b)=>a+b,0)/vals.length;
   }return out;
  }catch(e){return null}
 }
 function assess(f,tiles,w,h,m){
  const warnings=[];if(Math.min(w,h)<600)warnings.push('low_resolution');
  if(f[2]>.35)warnings.push('dark_clipping');if(f[3]>.35)warnings.push('bright_clipping');
  if(f[4]<1.5||f[5]<1.5||f[6]<3||Math.min(f[13],f[14])<1.1)warnings.push('low_detail');
  if(Math.max(f[7],f[8])>.38&&Math.max(f[7]-f[2],f[8]-f[3])>.18)warnings.push('local_clipping');
  const s=score(f,m),pred=s===null?[]:keys.filter(k=>s[k]>=m.models[k].threshold),flags=Array.from(new Set([...warnings,...pred])).sort();
  return {flags,model_flags:pred,rule_flags:warnings,technical_state:flags.length?'RETAKE_OR_REVIEW':s===null?'MODEL_ABSTAIN':'NO_DETECTED_TECHNICAL_FLAG',model_abstain:s===null,tiles,clinical_clearance:false,diagnosis:null};
 }
 function dimensions(w,h){
  if(!Number.isInteger(w)||!Number.isInteger(h)||w<32||h<32||w*h>40000000)throw Error('Từ chối: kích thước ảnh ngoài phạm vi 32 px – 40 MP.');
  let k=128/Math.max(w,h),a=Math.round(w*k),b=Math.round(h*k);if(Math.min(a,b)<32)throw Error('Từ chối: tỷ lệ ảnh quá dài/hẹp.');return [a,b];
 }
 let cleanup=()=>{};
 function stop(){cleanup();cleanup=()=>{}}
 function mount(root,m){
  stop();let gen=0,stream=null,url=null,disposed=false;
  const $=id=>root.querySelector('#'+id), consent=$('camconsent'),video=$('camvideo'),canvas=$('camcanvas'),status=$('quality'),file=$('photo'),grid=$('camgrid');
  function release(){gen++;if(stream){stream.getTracks().forEach(t=>t.stop());stream=null}video.pause();video.srcObject=null;video.hidden=true;if(url){URL.revokeObjectURL(url);url=null}canvas.width=canvas.height=0;canvas.hidden=true;if(grid)grid.replaceChildren();file.value='';$('camshot').disabled=true;}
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
    const {f,tiles}=features(p,a,b),r=assess(f,tiles,w,h,m);canvas.hidden=false;
    status.textContent=w+' × '+h+' px · '+(r.flags.map(k=>names[k]).join('; ')||'Không phát hiện lỗi theo ngưỡng thử')+(r.model_abstain?' · Mô hình từ chối':' · Mô hình kỹ thuật nhiều nhãn')+' · KHÔNG chẩn đoán hoặc xác nhận ảnh có giá trị lâm sàng.';
    if(grid){grid.replaceChildren();for(const [i,t] of tiles.entries()){const cell=document.createElement('span');const reasons=[];if(t[0]>.38)reasons.push('bão hòa tối');if(t[1]>.38)reasons.push('bão hòa sáng');if(t[2]<1.5)reasons.push('ít chi tiết');cell.className=reasons.length?'cam-tile flagged':'cam-tile';cell.textContent=(i+1)+': '+(reasons.join(', ')||'không cờ kỹ thuật');grid.appendChild(cell)}}
   }catch(e){canvas.width=canvas.height=0;canvas.hidden=true;if(grid)grid.replaceChildren();status.textContent=e.message+' Không chẩn đoán.'}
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
 return {features,score,assess,dimensions,mount,stop};
})();
if(typeof module!=='undefined')module.exports=CameraV26;
