-- Change test_date column from DATE to TIMESTAMP to store date & time
ALTER TABLE testresults ALTER COLUMN test_date TYPE TIMESTAMP;

-- Update all records to have full datetime in test_date column
UPDATE testresults 
SET test_date = TO_TIMESTAMP(start_time);

-- Verify the updates
SELECT 
    test_date,
    TO_CHAR(test_date, 'YYYY-MM-DD HH24:MI:SS') as formatted_datetime,
    COUNT(*) as record_count
FROM testresults 
WHERE test_date >= NOW() - INTERVAL '24 hours'
GROUP BY test_date, TO_CHAR(test_date, 'YYYY-MM-DD HH24:MI:SS')
ORDER BY test_date DESC
LIMIT 10;