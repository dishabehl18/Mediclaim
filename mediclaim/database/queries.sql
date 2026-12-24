-- name: duplicates
SELECT patient_id, provider_id, procedure_code, service_date, COUNT(*) AS n
FROM claims JOIN claim_procedures USING(row_id)
WHERE patient_id IS NOT NULL AND provider_id IS NOT NULL AND procedure_code IS NOT NULL AND service_date IS NOT NULL
GROUP BY 1,2,3,4 HAVING n>1;
-- name: providers
SELECT provider_id, provider_specialty, COUNT(*) AS claims, AVG(billed_amount) AS avg_billed, SUM(paid_amount) AS paid
FROM claims JOIN providers USING(provider_id) GROUP BY provider_id;
-- name: monthly
SELECT substr(service_date,1,7) AS month, SUM(billed_amount) AS billed, SUM(paid_amount) AS paid
FROM claims GROUP BY month ORDER BY month;
-- name: rejected
SELECT insurance_type, COUNT(*) AS claims, AVG(claim_status='Rejected') AS rejection_rate
FROM claims GROUP BY insurance_type;
-- name: overpayments
SELECT claim_id, provider_id, paid_amount-allowed_amount AS excess FROM claims
WHERE paid_amount>allowed_amount+0.01 ORDER BY excess DESC;
