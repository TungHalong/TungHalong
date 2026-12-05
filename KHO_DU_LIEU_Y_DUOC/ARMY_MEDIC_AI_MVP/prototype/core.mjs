/* Synthetic-data prototype only. No diagnosis, dosing, prescribing, dispensing, or clinical validation. */
export function normalize(s){return String(s??"").normalize("NFD").replace(/\p{M}/gu,"").toLowerCase().replace(/đ/g,"d").trim().replace(/\s+/g," ")}

export function searchCatalog(products,ingredients,query){
  const q=normalize(query);
  if(!q)return [];
  const ids=new Set(ingredients.filter(x=>[x.name,...(x.aliases||[])].some(v=>normalize(v)===q)).map(x=>x.id));
  return products.filter(p=>normalize(p.name).includes(q)||p.components.some(c=>ids.has(c.id)));
}

export function exactKey(p){
  if(!p||!p.route||!p.form||!p.release||!Array.isArray(p.components)||!p.components.length)return null;
  if(p.components.some(c=>!c.id||!c.unit||!c.basis||!Number.isFinite(c.amount)||c.amount<=0))return null;
  if(new Set(p.components.map(c=>c.id)).size!==p.components.length)return null;
  return JSON.stringify([p.route,p.form,p.release,p.components.map(c=>[c.id,c.amount,c.unit,c.basis]).sort((a,b)=>a[0].localeCompare(b[0]))]);
}

export function inventoryReview(requirement,products,lots,onDate,requiredUnits){
  if(!Number.isInteger(requiredUnits)||requiredUnits<=0||!/^\d{4}-\d{2}-\d{2}$/.test(onDate)||!exactKey(requirement))return {state:"INVALID_INPUT",options:[]};
  const key=exactKey(requirement);
  const options=products.filter(p=>p.catalogStatus==="verified_demo"&&p.marketStatus==="active_demo"&&exactKey(p)===key).map(p=>{
    const availableLots=lots.filter(l=>l.productId===p.id&&l.state==="usable_demo"&&l.expiry>onDate&&/^\d{4}-\d{2}-\d{2}$/.test(l.expiry)&&Number.isInteger(l.quantity)&&l.quantity>0).sort((a,b)=>a.expiry.localeCompare(b.expiry));
    return {productId:p.id,units:availableLots.reduce((a,b)=>a+b.quantity,0),lotIds:availableLots.map(l=>l.id)};
  }).filter(p=>p.units>=requiredUnits);
  return {state:options.length?"MATCHES_FOR_REVIEW":"SUPPLY_GAP_FOR_REVIEW",options};
}

export function duplicateIngredients(products,alreadyTaken=[]){
  const counts=new Map();
  for(const p of [...products,...alreadyTaken]){
    if(!p||!Array.isArray(p.components)||!p.components.length||p.components.some(c=>!c.id))return {state:"UNKNOWN_COMPOSITION",duplicates:[]};
    for(const id of new Set(p.components.map(c=>c.id)))counts.set(id,(counts.get(id)||0)+1);
  }
  const duplicates=[...counts].filter(([,n])=>n>1).map(([id])=>id).sort();
  return {state:duplicates.length?"DUPLICATE_REVIEW_REQUIRED":"NO_DUPLICATE_DETECTED",duplicates};
}

export function reviewGate(flags,products,alreadyTaken=[]){
  if(flags?.redFlags==="present")return "URGENT_ASSESSMENT";
  if(flags?.redFlags!=="assessed_absent"||flags?.medicationHistory!=="reviewed"||flags?.allergies!=="reviewed"||flags?.clinicalData!=="reviewed"||flags?.clinicianSelectedTemplate!=="yes"||flags?.templateStatus!=="approved_demo"||!products.length)return "REVIEW_BLOCKED";
  if(products.some(p=>p.catalogStatus!=="verified_demo"||p.marketStatus!=="active_demo"||!exactKey(p)))return "REVIEW_BLOCKED";
  if(duplicateIngredients(products,alreadyTaken).state!=="NO_DUPLICATE_DETECTED")return "REVIEW_BLOCKED";
  return "MANUAL_REVIEW_ONLY";
}
