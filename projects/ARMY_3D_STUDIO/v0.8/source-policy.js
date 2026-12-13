"use strict";
const catalog=require("./catalog.json");
const createPolicy=function createPolicy(catalog){
 const ids=new Set(catalog.assets.map(a=>a.id));
 function plan(request){
  if(!request||typeof request!=="object"||Array.isArray(request))throw Error("invalid request");
  const {source,operation,assetId}=request;
  if(source==="curated"&&operation==="view"&&ids.has(assetId))return {mode:"curated_view",networkAtRuntime:false,geometryGenerated:false,publicationAllowed:false,status:"planned_not_integrated",assetId};
  if(source==="local"&&operation==="view_original_media"&&assetId===undefined)return {mode:"original_media_2d",networkAtRuntime:false,geometryGenerated:false,publicationAllowed:false,status:"existing_v06_separate"};
  throw Error("unsupported workflow");
 }
 return {plan};
};
module.exports=createPolicy(catalog);
