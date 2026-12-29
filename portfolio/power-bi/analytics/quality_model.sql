-- DueWise portfolio lab: audit the staged fictional import rows.
-- Python validates date, currency, account and integer cents first.
-- A same-account exact key is a potential duplicate, not proof of duplicate intent.
DROP VIEW IF EXISTS audited;
CREATE VIEW audited AS
WITH ranked AS (
    SELECT row_id,
           ROW_NUMBER() OVER (
               PARTITION BY account, posted_date, cleaned_description, amount_cents
               ORDER BY row_id
           ) AS occurrence
    FROM staging
    WHERE validation_error IS NULL
)
SELECT s.*,
       CASE WHEN validation_error IS NOT NULL THEN 'Rejected'
            WHEN r.occurrence > 1 THEN 'Duplicate candidate'
            ELSE 'Accepted' END AS disposition,
       CASE WHEN validation_error IS NOT NULL THEN validation_error
            WHEN r.occurrence > 1 THEN 'Duplicate key'
            ELSE NULL END AS reason
FROM staging AS s
LEFT JOIN ranked AS r USING (row_id);

DROP VIEW IF EXISTS batch_quality;
CREATE VIEW batch_quality AS
SELECT batch_month AS month, batch_account AS account,
       COUNT(*) AS raw_rows,
       SUM(CASE WHEN disposition = 'Accepted' THEN 1 ELSE 0 END) AS accepted_rows,
       SUM(CASE WHEN disposition = 'Duplicate candidate' THEN 1 ELSE 0 END) AS duplicate_rows,
       SUM(CASE WHEN disposition = 'Rejected' THEN 1 ELSE 0 END) AS rejected_rows,
       SUM(CASE WHEN disposition = 'Accepted' AND kind = 'Purchase'
                THEN -amount_cents ELSE 0 END) AS accepted_purchase_cents
FROM audited
GROUP BY batch_month, batch_account;

DROP VIEW IF EXISTS exception_detail;
CREATE VIEW exception_detail AS
SELECT batch_month AS month, batch_account AS account, reason, COUNT(*) AS exception_rows
FROM audited
WHERE disposition <> 'Accepted'
GROUP BY batch_month, batch_account, reason;

-- Example analytical SQL: month-over-month acceptance rate by account.
DROP VIEW IF EXISTS monthly_acceptance;
CREATE VIEW monthly_acceptance AS
WITH metrics AS (
    SELECT month, account, raw_rows, accepted_rows,
           ROUND(100.0 * accepted_rows / NULLIF(raw_rows, 0), 2) AS acceptance_pct
    FROM batch_quality
)
SELECT *, ROUND(acceptance_pct - LAG(acceptance_pct) OVER (
    PARTITION BY account ORDER BY month
), 2) AS mom_change_pp
FROM metrics;
