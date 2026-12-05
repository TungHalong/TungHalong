import {normalize,searchCatalog,exactKey,inventoryReview,duplicateIngredients,reviewGate} from "./core.mjs";
const fixtures = {
  "ingredients": [
    {
      "id": "demo_a",
      "name": "Hoạt chất A",
      "aliases": [
        "Ingredient A",
        "Alias A"
      ]
    },
    {
      "id": "demo_b",
      "name": "Hoạt chất B",
      "aliases": []
    }
  ],
  "products": [
    {
      "id": "a1",
      "name": "Mẫu A1",
      "catalogStatus": "verified_demo",
      "marketStatus": "active_demo",
      "route": "oral",
      "form": "tablet",
      "release": "immediate",
      "components": [
        {
          "id": "demo_a",
          "amount": 100,
          "unit": "mg",
          "basis": "tablet"
        }
      ]
    },
    {
      "id": "a2",
      "name": "Mẫu A2",
      "catalogStatus": "verified_demo",
      "marketStatus": "active_demo",
      "route": "oral",
      "form": "tablet",
      "release": "immediate",
      "components": [
        {
          "id": "demo_a",
          "amount": 100,
          "unit": "mg",
          "basis": "tablet"
        }
      ]
    },
    {
      "id": "ab",
      "name": "Mẫu AB",
      "catalogStatus": "verified_demo",
      "marketStatus": "active_demo",
      "route": "oral",
      "form": "tablet",
      "release": "immediate",
      "components": [
        {
          "id": "demo_a",
          "amount": 100,
          "unit": "mg",
          "basis": "tablet"
        },
        {
          "id": "demo_b",
          "amount": 50,
          "unit": "mg",
          "basis": "tablet"
        }
      ]
    },
    {
      "id": "a_slow",
      "name": "Mẫu A phóng thích chậm",
      "catalogStatus": "verified_demo",
      "marketStatus": "active_demo",
      "route": "oral",
      "form": "tablet",
      "release": "modified",
      "components": [
        {
          "id": "demo_a",
          "amount": 100,
          "unit": "mg",
          "basis": "tablet"
        }
      ]
    },
    {
      "id": "a_bad",
      "name": "Mẫu A chưa kiểm tra",
      "catalogStatus": "pending",
      "marketStatus": "unknown",
      "route": "oral",
      "form": "tablet",
      "release": "immediate",
      "components": [
        {
          "id": "demo_a",
          "amount": 100,
          "unit": "mg",
          "basis": "tablet"
        }
      ]
    }
  ],
  "lots": [
    {
      "id": "lot-1",
      "productId": "a1",
      "state": "usable_demo",
      "expiry": "2027-05-01",
      "quantity": 9
    },
    {
      "id": "lot-expired",
      "productId": "a1",
      "state": "usable_demo",
      "expiry": "2026-12-01",
      "quantity": 99
    },
    {
      "id": "lot-hold",
      "productId": "a2",
      "state": "quarantine",
      "expiry": "2027-05-01",
      "quantity": 99
    },
    {
      "id": "lot-combo",
      "productId": "ab",
      "state": "usable_demo",
      "expiry": "2027-05-01",
      "quantity": 99
    },
    {
      "id": "lot-slow",
      "productId": "a_slow",
      "state": "usable_demo",
      "expiry": "2027-05-01",
      "quantity": 99
    },
    {
      "id": "lot-bad",
      "productId": "a_bad",
      "state": "usable_demo",
      "expiry": "2027-05-01",
      "quantity": 99
    }
  ],
  "flags": {
    "redFlags": "assessed_absent",
    "medicationHistory": "reviewed",
    "allergies": "reviewed",
    "clinicalData": "reviewed",
    "clinicianSelectedTemplate": "yes",
    "templateStatus": "approved_demo"
  }
};
function runTests(f){
  const {ingredients,products,lots,flags}=f;
  const [a1,a2,ab,slow,bad]=products;
  const date="2026-12-05";
  const cases=[
    ["alias_search",()=>searchCatalog(products,ingredients,"Alias A").length===5],
    ["vietnamese_accent_search",()=>searchCatalog(products,ingredients,"mau a1")[0]?.id==="a1"],
    ["empty_query",()=>searchCatalog(products,ingredients,"").length===0],
    ["exact_composition_only",()=>inventoryReview(a1,products,lots,date,5).options.map(x=>x.productId).join()==="a1"],
    ["expired_lot_excluded",()=>inventoryReview(a1,products,lots,date,5).options[0].units===9],
    ["quarantine_excluded",()=>!inventoryReview(a1,products,lots,date,5).options.some(x=>x.productId==="a2")],
    ["combination_not_equivalent",()=>exactKey(a1)!==exactKey(ab)],
    ["modified_release_not_equivalent",()=>exactKey(a1)!==exactKey(slow)],
    ["unverified_excluded",()=>!inventoryReview(a1,products,lots,date,1).options.some(x=>x.productId==="a_bad")],
    ["shortage",()=>inventoryReview(a1,products,lots,date,10).state==="SUPPLY_GAP_FOR_REVIEW"],
    ["invalid_quantity",()=>inventoryReview(a1,products,lots,date,-1).state==="INVALID_INPUT"],
    ["duplicate_across_brands",()=>duplicateIngredients([a1,a2]).duplicates.includes("demo_a")],
    ["duplicate_existing_medication",()=>duplicateIngredients([a1],[ab]).state==="DUPLICATE_REVIEW_REQUIRED"],
    ["unknown_composition",()=>duplicateIngredients([a1,{}]).state==="UNKNOWN_COMPOSITION"],
    ["urgent_gate",()=>reviewGate({...flags,redFlags:"present"},[a1])==="URGENT_ASSESSMENT"],
    ["missing_history_gate",()=>reviewGate({...flags,medicationHistory:"unknown"},[a1])==="REVIEW_BLOCKED"],
    ["unapproved_template_gate",()=>reviewGate({...flags,templateStatus:"draft"},[a1])==="REVIEW_BLOCKED"],
    ["duplicate_gate",()=>reviewGate(flags,[a1,ab])==="REVIEW_BLOCKED"],
    ["unverified_gate",()=>reviewGate(flags,[bad])==="REVIEW_BLOCKED"],
    ["manual_review_only",()=>reviewGate(flags,[a1])==="MANUAL_REVIEW_ONLY"]
  ];
  return cases.map(([name,test])=>{try{return {name,pass:test()===true}}catch(e){return {name,pass:false,error:String(e)}}});
}
const results=runTests(fixtures);console.log(JSON.stringify(results,null,2));if(results.some(r=>!r.pass))process.exitCode=1;
