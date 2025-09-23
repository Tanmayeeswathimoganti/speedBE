-- Update test_date column with full datetime (not just date)

-- Update all records to have proper datetime in test_date column
UPDATE testresults 
SET test_date = TO_TIMESTAMP(start_time)::DATE
WHERE test_date IS NULL OR test_date != TO_TIMESTAMP(start_time)::DATE;

-- Verify the updates with datetime grouping
SELECT 
    TO_CHAR(TO_TIMESTAMP(start_time), 'YYYY-MM-DD HH24:00:00') as hour_group,
    COUNT(*) as record_count
FROM testresults 
WHERE start_time >= EXTRACT(EPOCH FROM (NOW() - INTERVAL '24 hours'))::INTEGER
GROUP BY TO_CHAR(TO_TIMESTAMP(start_time), 'YYYY-MM-DD HH24:00:00')
ORDER BY hour_group DESC
LIMIT 10;