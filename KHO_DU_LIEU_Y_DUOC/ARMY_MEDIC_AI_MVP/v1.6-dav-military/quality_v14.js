'use strict';
// A trained nearest-centroid model for synthetic image-quality classes only.
(function(root){
 const labels=['too_dark','too_bright','low_detail','textured'];
 function classify(p,m){
  if(p.length!==4096||p.some(v=>!Number.isFinite(v)||v<0||v>255))throw Error('Invalid pixels');
  if(m.purpose!=='synthetic_image_quality_only'||JSON.stringify(m.labels)!==JSON.stringify(labels)||m.scale.length!==5||m.centroids.length!==4||m.scale.some(v=>!Number.isFinite(v)||v<=0)||m.centroids.some(a=>a.length!==5||a.some(v=>!Number.isFinite(v))))throw Error('Invalid model');
  let avg=p.reduce((a,b)=>a+b,0)/4096/255,sd=Math.sqrt(p.reduce((a,v)=>a+(v/255-avg)**2,0)/4096),edge=0;
  for(let y=0;y<64;y++)for(let x=1;x<64;x++)edge+=Math.abs(p[y*64+x]-p[y*64+x-1]);
  let f=[avg,sd,edge/(64*63*255),p.filter(v=>v<20).length/4096,p.filter(v=>v>235).length/4096];
  let d=m.centroids.map((c,i)=>({label:labels[i],distance:c.reduce((a,v,j)=>a+((f[j]-v)/m.scale[j])**2,0)})).sort((a,b)=>a.distance-b.distance);
  let margin=d[1].distance-d[0].distance;
  return {label:d[0].distance<=m.max_distance&&margin>=m.min_margin?d[0].label:'abstain',distance:d[0].distance,margin,clinical:false};
 }
 root.QualityV14={classify};
 if(typeof module!=='undefined')module.exports={classify};
})(typeof window==='undefined'?globalThis:window);
