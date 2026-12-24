DROP TABLE IF EXISTS claim_analysis; DROP TABLE IF EXISTS claim_procedures;
DROP TABLE IF EXISTS claims; DROP TABLE IF EXISTS patients; DROP TABLE IF EXISTS providers;
CREATE TABLE patients(patient_id TEXT PRIMARY KEY);
CREATE TABLE providers(provider_id TEXT PRIMARY KEY, provider_specialty TEXT);
-- row_id is the key so that duplicate claim_ids are kept for review
CREATE TABLE claims(row_id INTEGER PRIMARY KEY, claim_id TEXT, patient_id TEXT REFERENCES patients,
  provider_id TEXT REFERENCES providers, submission_date TEXT, service_date TEXT, billed_amount REAL,
  allowed_amount REAL, paid_amount REAL, claim_status TEXT, insurance_type TEXT);
CREATE TABLE claim_procedures(row_id INTEGER PRIMARY KEY REFERENCES claims, procedure_code TEXT, diagnosis_code TEXT);
CREATE TABLE claim_analysis(row_id INTEGER PRIMARY KEY REFERENCES claims, iso_score REAL,
  exposure REAL NOT NULL CHECK(exposure>=0), priority TEXT CHECK(priority IN ('High','Medium','Low')), explanation TEXT);
CREATE INDEX ix_match ON claims(patient_id, provider_id, service_date);
CREATE INDEX ix_provider ON claims(provider_id);
