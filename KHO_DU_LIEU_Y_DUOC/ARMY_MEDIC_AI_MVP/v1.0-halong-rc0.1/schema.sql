-- ARMY MEDIC RC0.1 schema — thiết kế, chưa áp vào vault gốc.
PRAGMA foreign_keys=ON;
CREATE TABLE reference_source(id TEXT PRIMARY KEY,title TEXT NOT NULL,url TEXT,version TEXT,reviewed_by TEXT,reviewed_at TEXT,review_status TEXT NOT NULL DEFAULT 'pending');
CREATE TABLE ingredient(id TEXT PRIMARY KEY,inn TEXT NOT NULL UNIQUE,atc TEXT,review_status TEXT NOT NULL DEFAULT 'pending');
CREATE TABLE marketed_product(id TEXT PRIMARY KEY,trade_name TEXT NOT NULL,registration_number TEXT,reg_status TEXT NOT NULL DEFAULT 'unverified',manufacturer TEXT,dosage_form TEXT,route TEXT,release_type TEXT,source_id TEXT REFERENCES reference_source(id),verified_at TEXT);
CREATE TABLE product_ingredient(product_id TEXT NOT NULL REFERENCES marketed_product(id),ingredient_id TEXT NOT NULL REFERENCES ingredient(id),strength_value TEXT,strength_unit TEXT,PRIMARY KEY(product_id,ingredient_id));
CREATE TABLE stock_lot(id TEXT PRIMARY KEY,product_id TEXT NOT NULL REFERENCES marketed_product(id),lot_number TEXT NOT NULL,expires_on TEXT,unit TEXT NOT NULL,quantity_on_hand REAL NOT NULL CHECK(quantity_on_hand>=0),location TEXT,inspection_status TEXT NOT NULL DEFAULT 'quarantine');
CREATE TABLE stock_movement(id TEXT PRIMARY KEY,stock_lot_id TEXT NOT NULL REFERENCES stock_lot(id),movement_type TEXT NOT NULL,quantity REAL NOT NULL,approved_by TEXT,at TEXT NOT NULL,reference TEXT);
CREATE TABLE condition_reference(id TEXT PRIMARY KEY,name TEXT NOT NULL,icd10 TEXT,source_id TEXT REFERENCES reference_source(id),guideline_version TEXT,review_status TEXT NOT NULL DEFAULT 'pending');
CREATE TABLE symptom_reference(id TEXT PRIMARY KEY,title TEXT NOT NULL,source_id TEXT REFERENCES reference_source(id),review_status TEXT NOT NULL DEFAULT 'pending');
CREATE TABLE symptom_condition_link(symptom_id TEXT NOT NULL REFERENCES symptom_reference(id),condition_id TEXT NOT NULL REFERENCES condition_reference(id),context TEXT,PRIMARY KEY(symptom_id,condition_id));
CREATE TABLE referral_rule(id TEXT PRIMARY KEY,description TEXT NOT NULL,urgency TEXT NOT NULL,source_id TEXT REFERENCES reference_source(id),review_status TEXT NOT NULL DEFAULT 'pending');
CREATE TABLE clinical_photo(id TEXT PRIMARY KEY,case_ref TEXT NOT NULL,encrypted_path TEXT NOT NULL,consent_ref TEXT,device TEXT,captured_at TEXT NOT NULL,review_status TEXT NOT NULL DEFAULT 'awaiting_clinician');
CREATE TABLE ai_evaluation(id TEXT PRIMARY KEY,model_version TEXT NOT NULL,validation_dataset TEXT,skin_tone_group TEXT,device_group TEXT,sensitivity REAL,specificity REAL,reviewed_by TEXT,approved_for_clinical_use INTEGER NOT NULL DEFAULT 0 CHECK(approved_for_clinical_use=0));
CREATE INDEX idx_product_ingredient ON product_ingredient(ingredient_id);
CREATE INDEX idx_stock_expiry ON stock_lot(expires_on);
