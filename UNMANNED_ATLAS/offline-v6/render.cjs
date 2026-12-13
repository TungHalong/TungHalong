const fs=require('fs'),cp=require('child_process'),{once}=require('events'),Raster=require(require('path').resolve('raster.cjs'))
for (const d of ['Video','Hinh_chieu','Anh_3D','So_do']) fs.mkdirSync('assets/'+d,{recursive:true})
const rigs=JSON.parse(fs.readFileSync('assets/mesh.json'));
const png=(file,data,w,h,args=[])=>{let p=cp.spawnSync('convert',['-size',w+'x'+h,'-depth','8','rgba:-',...args,file],{input:Buffer.from(data.buffer)});if(p.status)throw Error(p.stderr.toString())}
const font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
function canvas(w,h){return new Uint8ClampedArray(w*h*4)}
function place(c,w,x,y,a,W,H){for(let j=0;j<H;j++) c.set(a.subarray(4*j*W,4*(j+1)*W),4*((y+j)*w+x))}
function tone(){
 const a=Buffer.alloc(48000*12*2)
 for(let i=0;i<48000*12;i++){
  let t=i/48000,x=0;
  for(let j=0;j<24;j++){
    let s=t-j*.5;if(s<0||s>3)continue
    let w=Math.PI*2*[293.665,440,554.365,659.25,246.94,369.994,440,554.365,196,293.665,369.994,440,220,329.628,440,554.365,293.665,440,587.33,739.99,146.83,293.665,440,587.33][j]
    x+=Math.min(1,s*90)*Math.exp(-s*2.6)*(Math.sin(s*w)+.22*Math.sin(s*w*2.001)+.11*Math.sin(s*w*3))
   }
   a.writeInt16LE(Math.round(3900*x*Math.min(1,12-t)),2*i)
 }
 fs.writeFileSync('tune.raw',a)
}
tone()
async function main(){
for(const f of fs.readdirSync('assets/Ho_so')){
 const s=JSON.parse(fs.readFileSync('assets/Ho_so/'+f)),m=rigs[s.mesh],id=s.id;
 const unpack=(str,C)=>{let b=Buffer.from(str,'base64');return new C(b.buffer,b.byteOffset,b.length/2)}
 m.v=unpack(m.bv,Int16Array);m.f=unpack(m.bf,Uint16Array);
 let render=(mesh,w,h,a,b,scale=.88,bg=null,ix=-1)=>Raster(mesh,m.mats,w,h,a,b,ix,scale,bg).pixels;
 let img=render(m,1400,960,.9,.43);
 png('assets/Anh_3D/'+id+'.png',img,1400,960)
 png('assets/'+s.mesh+'.webp',img,1400,960,['-resize','800x','-quality','88'])
 let views=canvas(2100,580);
 for(let [i,ab] of [[0,Math.PI/2],[Math.PI/2,0],[0,0]].entries())place(views,2100,i*700,0,render(m,700,580,...ab,.87,'#edf4f6'),700,580)
 png('assets/Hinh_chieu/'+id+'.png',views,2100,580)
 png('assets/ortho5'+id+'.webp',views,2100,580,['-quality','90'])
 let parts=canvas(1500,1040),labels=[];
 for(let g=0;g<4;g++){
  let v=[],f=[],map=new Map;
  for(let i=0;i<m.f.length;i+=5)if(m.f[i+4]===g){
   for(let j=0;j<3;j++){let n=m.f[i+j];if(!map.has(n)){map.set(n,v.length/3);v.push(...m.v.slice(n*3,n*3+3))}f.push(map.get(n))}f.push(g,g)
  }
  let x=g%2*750,y=(g>>1)*520;
  place(parts,1500,x,y,render({v,f},750,440,.73,.49,.85,'#f3f7f8'),750,440)
  labels.push('-annotate','+'+(x+52)+'+'+(y+487),'0'+(1+g)+'    '+s.labels[g])
 }
 png('assets/So_do/'+id+'.png',parts,1500,1040,['-background','#f3f7f8','-alpha','remove','-font',font,'-fill','#122f44','-pointsize','26',...labels])
 if(process.env.STILLS) continue;
 fs.writeFileSync('video.srt',s.tips.map((l,i)=>(i+1)+'\n00:00:'+('0'+(3*i)).slice(-2)+',000 --> 00:00:'+('0'+(3*i+3)).slice(-2)+',000\n'+l+'\n').join('\n'))
 let vf='pad=1280:720:440:40:color=0x102b3a,drawbox=x=399:y=0:w=881:h=720:color=0xeef4f5:t=fill:enable=0,drawbox=x=40:y=55:w=44:h=4:color=0x74e0d0:t=fill'
 const label=(val,x,y,size,color)=>",drawtext=fontfile="+font+":text='"+val+"':fontcolor="+color+":fontsize="+size+":x="+x+":y="+y
 vf+=label("ATLAS 1000   /   V6",40,82,19,"0x8dd8cf")+label("Neobotix",40,161,40,'white')+label(s.title.split(" ")[1],40,216,54,"0xffd78d")+label(id,40,301,20,"0xa2bbca")
 for(let g=0;g<4;g++)vf+=',drawbox=x=40:y='+(403+g*51)+':w=10:h=22:color=0x'+m.mats[g].slice(1)+':t=fill'+label(s.labels[g],65,402+g*51,21,'white')
 vf+=label("MÔ PHỎNG 3D   /   NEOBOTIX GMBH",40,657,15,"0xa2bbca")
 let pro=cp.spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','800x640','-r','24','-i','pipe:0','-f','s16le','-ar','48000','-ac','1','-i','tune.raw','-i','video.srt','-map','0:v','-map','1:a','-map','2:s','-vf',vf,'-threads','3','-preset','veryfast','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-c:a','aac','-b:a','96k','-c:s','mov_text','-metadata:s:s:0','language=vie','-movflags','+faststart','assets/Video/'+id+'.mp4'],{stdio:['pipe','ignore','inherit']});
 let exit=once(pro,'close')
 for(let i=0;i<288;i++){let a=i/288*2*Math.PI+.9, b=.42+.19*Math.sin(i/288*2*Math.PI);
 let q=render(m,800,640,a,b,.86,'#eef4f5',i%72>14&&i%72<63?Math.floor(i/72):-1)
 if(!pro.stdin.write(Buffer.from(q.buffer)))await once(pro.stdin,'drain')}
 pro.stdin.end();if((await exit)[0])throw Error(id);console.log(id,'ok')
}}
main()
