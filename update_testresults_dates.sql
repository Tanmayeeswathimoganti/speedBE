-- Update test_date column in testresults table for proper date-based queries

-- Update today's data (last 24 hours)
UPDATE testresults 
SET test_date = DATE(TO_TIMESTAMP(start_time))
WHERE start_time >= EXTRACT(EPOCH FROM (NOW() - INTERVAL '24 hours'))::INTEGER;

-- Update hourly data (last 24 hours with hourly distribution)
UPDATE testresults 
SET test_date = DATE(TO_TIMESTAMP(start_time))
WHERE start_time >= EXTRACT(EPOCH FROM (NOW() - INTERVAL '24 hours'))::INTEGER
  AND start_time < EXTRACT(EPOCH FROM NOW())::INTEGER;

-- Update weekly data (last 7 days)
UPDATE testresults 
SET test_date = DATE(TO_TIMESTAMP(start_time))
WHERE start_time >= EXTRACT(EPOCH FROM (NOW() - INTERVAL '7 days'))::INTEGER
  AND start_time < EXTRACT(EPOCH FROM (NOW() - INTERVAL '24 hours'))::INTEGER;

-- Update monthly data (last 30 days)
UPDATE testresults 
SET test_date = DATE(TO_TIMESTAMP(start_time))
WHERE start_time >= EXTRACT(EPOCH FROM (NOW() - INTERVAL '30 days'))::INTEGER
  AND start_time < EXTRACT(EPOCH FROM (NOW() - INTERVAL '7 days'))::INTEGER;

-- Update older data (2-3 months)
UPDATE testresults 
SET test_date = DATE(TO_TIMESTAMP(start_time))
WHERE start_time < EXTRACT(EPOCH FROM (NOW() - INTERVAL '30 days'))::INTEGER;

-- Create index on test_date for better query performance
CREATE INDEX IF NOT EXISTS idx_testresults_test_date ON testresults(test_date);

-- Verify the updates
SELECT 
    DATE_TRUNC('day', test_date) as date_group,
    COUNT(*) as record_count,
    MIN(test_date) as min_date,
    MAX(test_date) as max_date
FROM testresults 
WHERE test_date IS NOT NULL
GROUP BY DATE_TRUNC('day', test_date)
ORDER BY date_group DESC
LIMIT 10;