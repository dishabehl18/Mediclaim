import os
DB_PATH = os.getenv("MEDICLAIM_DB", "data/processed/mediclaim.db")
DATA_PATH = os.getenv("MEDICLAIM_DATA")  # optional CSV; unset = built-in synthetic data
COLUMN_MAP = {}  # source column name -> MediClaim column name
COLUMNS = ["claim_id","patient_id","provider_id","submission_date","service_date","procedure_code",
           "diagnosis_code","billed_amount","allowed_amount","paid_amount","claim_status",
           "insurance_type","provider_specialty"]
REQUIRED = ["claim_id","patient_id","provider_id","service_date","procedure_code","billed_amount"]
CODE_PATTERN = r"^(\d{5}|[A-Z]\d{4})$"  # CPT/HCPCS format only, not code validity
IQR_K, Z_LIMIT, CONTAMINATION = 1.5, 3.0, 0.05
