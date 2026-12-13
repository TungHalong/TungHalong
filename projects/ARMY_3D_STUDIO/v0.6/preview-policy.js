"use strict";
const createPreviewPolicy=function createPreviewPolicy(){
 "use strict";
 const images=Object.freeze({"image/jpeg":["jpg","jpeg"],"image/png":["png"],"image/webp":["webp"]});
 const videos=Object.freeze({"video/mp4":["mp4"],"video/webm":["webm"]});
 const limits=Object.freeze({imageCount:100,imageBytes:20*1024*1024,videoBytes:250*1024*1024,totalBytes:250*1024*1024});
 function check(items){
  if(!Array.isArray(items)||!items.length)throw Error("Chọn ít nhất một tệp.");
  if(items.length>limits.imageCount)throw Error("Quá số lượng tệp cho bản thử.");
  let total=0;const kinds=new Set();
  for(const f of items){
   if(!f||typeof f.name!=="string"||!f.name.trim()||f.name.length>300||typeof f.type!=="string"||!Number.isSafeInteger(f.size)||f.size<=0)throw Error("Thông tin tệp không hợp lệ.");
   const ext=f.name.toLowerCase().split(".").pop();
   const isImage=Object.prototype.hasOwnProperty.call(images,f.type)&&images[f.type].includes(ext);
   const isVideo=Object.prototype.hasOwnProperty.call(videos,f.type)&&videos[f.type].includes(ext);
   if(!isImage&&!isVideo)throw Error("Định dạng không được hỗ trợ.");
   const kind=isImage?"images":"video";kinds.add(kind);
   if(f.size>(isImage?limits.imageBytes:limits.videoBytes))throw Error("Tệp vượt giới hạn dung lượng.");
   total+=f.size;if(total>limits.totalBytes)throw Error("Tổng dung lượng vượt giới hạn.");
  }
  if(kinds.size!==1||kinds.has("video")&&items.length!==1)throw Error("Chọn một bộ ảnh hoặc một video, không trộn lẫn.");
  return {kind:kinds.has("images")?"images":"video",count:items.length,totalBytes:total,output:"2D_media_preview",geometryGenerated:false,verified360:false};
 }
 function move(index,delta,count){
  if(![index,delta,count].every(Number.isSafeInteger)||count<1||count>limits.imageCount||index<0||index>=count||Math.abs(delta)>limits.imageCount)throw Error("Vị trí ảnh không hợp lệ.");
  return (index+delta+count)%count<0?((index+delta)%count+count)%count:(index+delta+count)%count;
 }
 return {limits,check,move};
};
const PreviewPolicy=createPreviewPolicy();
if(typeof module!=="undefined"&&module.exports)module.exports=PreviewPolicy;
if(typeof globalThis!=="undefined")globalThis.PreviewPolicy=PreviewPolicy;
