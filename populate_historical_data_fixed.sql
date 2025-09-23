-- Generate comprehensive test data for different time periods
-- Today's data (50 records)
INSERT INTO testresults (
    customer_id, serial_number, gwr, device_ip_address, test_type, speed_tier,
    start_time, end_time, download_speed, upload_speed, latency,
    download_test_result, upload_test_result, business_group, test_domain,
    data_source, client_location, server_location, status_code, checksum,
    network_name, test_protocol, firmware_version, test_result_status,
    download_packet_loss, upload_packet_loss, router_model, system_name,
    olt_model, gwr_state, performance_status
) 
SELECT 
    'CID' || LPAD((ROW_NUMBER() OVER())::TEXT, 3, '0'),
    'SN' || LPAD((ROW_NUMBER() OVER())::TEXT, 6, '0'),
    'GWR-' || (ARRAY['NYC', 'LA', 'CHI', 'MIA', 'SEA'])[((ROW_NUMBER() OVER() - 1) % 5) + 1] || '-' || LPAD(((ROW_NUMBER() OVER() - 1) % 10 + 1)::TEXT, 2, '0'),
    '192.168.' || ((ROW_NUMBER() OVER() - 1) % 255 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 254 + 1),
    'Speed Test',
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    EXTRACT(EPOCH FROM (NOW() - (RANDOM() * INTERVAL '24 hours')))::INTEGER,
    EXTRACT(EPOCH FROM (NOW() - (RANDOM() * INTERVAL '24 hours') + INTERVAL '60 seconds'))::INTEGER,
    CASE 
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '100M' THEN 80 + RANDOM() * 20
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '150M' THEN 120 + RANDOM() * 30
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '300M' THEN 250 + RANDOM() * 50
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '500M' THEN 450 + RANDOM() * 50
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '1G' THEN 900 + RANDOM() * 100
        ELSE 1800 + RANDOM() * 200
    END,
    CASE 
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '100M' THEN 70 + RANDOM() * 20
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '150M' THEN 100 + RANDOM() * 30
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '300M' THEN 200 + RANDOM() * 50
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '500M' THEN 400 + RANDOM() * 50
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '1G' THEN 800 + RANDOM() * 100
        ELSE 1600 + RANDOM() * 200
    END,
    10 + RANDOM() * 40,
    CASE 
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '100M' THEN (80 + RANDOM() * 20) * 0.95
        ELSE (900 + RANDOM() * 100) * 0.95
    END,
    CASE 
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '100M' THEN (70 + RANDOM() * 20) * 0.95
        ELSE (800 + RANDOM() * 100) * 0.95
    END,
    (ARRAY['Residential', 'Business', 'Enterprise'])[((ROW_NUMBER() OVER() - 1) % 3) + 1],
    'FIOS',
    (ARRAY['Device', 'Remote'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    (ARRAY['New York', 'Los Angeles', 'Chicago', 'Miami', 'Seattle'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    (ARRAY['NYC-Server-01', 'LA-Server-01', 'CHI-Server-01', 'MIA-Server-01', 'SEA-Server-01'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    CASE WHEN RANDOM() < 0.05 THEN (ARRAY[1921, 2900, 6508])[((ROW_NUMBER() OVER() - 1) % 3) + 1] ELSE 0 END,
    'chk' || LPAD((ROW_NUMBER() OVER())::TEXT, 6, '0'),
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    (ARRAY['HTTP', 'HTTPS'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    'v2.' || ((ROW_NUMBER() OVER() - 1) % 3 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 10),
    CASE WHEN RANDOM() < 0.05 THEN 'Failed' ELSE 'Completed' END,
    RANDOM() * 2,
    RANDOM() * 3,
    'Router-' || (ARRAY['X1', 'X2', 'Pro', 'Basic', 'Standard'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    'System-' || (ARRAY['A', 'B', 'C', 'D', 'E', 'F'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    'OLT-Model-' || ((ROW_NUMBER() OVER() - 1) % 3 + 1),
    (ARRAY['Active', 'Inactive'])[CASE WHEN RANDOM() < 0.1 THEN 2 ELSE 1 END],
    CASE 
        WHEN RANDOM() < 0.05 THEN 'Fail'
        WHEN RANDOM() < 0.15 THEN 'Slow'
        ELSE 'Pass'
    END
FROM generate_series(1, 50);

-- One week ago data (100 records)
INSERT INTO testresults (
    customer_id, serial_number, gwr, device_ip_address, test_type, speed_tier,
    start_time, end_time, download_speed, upload_speed, latency,
    download_test_result, upload_test_result, business_group, test_domain,
    data_source, client_location, server_location, status_code, checksum,
    network_name, test_protocol, firmware_version, test_result_status,
    download_packet_loss, upload_packet_loss, router_model, system_name,
    olt_model, gwr_state, performance_status
) 
SELECT 
    'CID' || LPAD((ROW_NUMBER() OVER() + 1000)::TEXT, 4, '0'),
    'SN' || LPAD((ROW_NUMBER() OVER() + 100000)::TEXT, 6, '0'),
    'GWR-' || (ARRAY['NYC', 'LA', 'CHI', 'MIA', 'SEA'])[((ROW_NUMBER() OVER() - 1) % 5) + 1] || '-' || LPAD(((ROW_NUMBER() OVER() - 1) % 10 + 1)::TEXT, 2, '0'),
    '192.168.' || ((ROW_NUMBER() OVER() - 1) % 255 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 254 + 1),
    'Speed Test',
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '7 days' - (RANDOM() * INTERVAL '24 hours')))::INTEGER,
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '7 days' - (RANDOM() * INTERVAL '24 hours') + INTERVAL '60 seconds'))::INTEGER,
    CASE 
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '100M' THEN 80 + RANDOM() * 20
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '1G' THEN 900 + RANDOM() * 100
        ELSE 450 + RANDOM() * 50
    END,
    CASE 
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '100M' THEN 70 + RANDOM() * 20
        WHEN (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1] = '1G' THEN 800 + RANDOM() * 100
        ELSE 400 + RANDOM() * 50
    END,
    10 + RANDOM() * 40,
    (80 + RANDOM() * 20) * 0.95,
    (70 + RANDOM() * 20) * 0.95,
    (ARRAY['Residential', 'Business', 'Enterprise'])[((ROW_NUMBER() OVER() - 1) % 3) + 1],
    'FIOS',
    (ARRAY['Device', 'Remote'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    (ARRAY['New York', 'Los Angeles', 'Chicago', 'Miami', 'Seattle'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    (ARRAY['NYC-Server-01', 'LA-Server-01', 'CHI-Server-01', 'MIA-Server-01', 'SEA-Server-01'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    CASE WHEN RANDOM() < 0.05 THEN (ARRAY[1921, 2900, 6508])[((ROW_NUMBER() OVER() - 1) % 3) + 1] ELSE 0 END,
    'chk' || LPAD((ROW_NUMBER() OVER() + 10000)::TEXT, 6, '0'),
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    (ARRAY['HTTP', 'HTTPS'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    'v2.' || ((ROW_NUMBER() OVER() - 1) % 3 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 10),
    CASE WHEN RANDOM() < 0.05 THEN 'Failed' ELSE 'Completed' END,
    RANDOM() * 2,
    RANDOM() * 3,
    'Router-' || (ARRAY['X1', 'X2', 'Pro', 'Basic', 'Standard'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    'System-' || (ARRAY['A', 'B', 'C', 'D', 'E', 'F'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    'OLT-Model-' || ((ROW_NUMBER() OVER() - 1) % 3 + 1),
    (ARRAY['Active', 'Inactive'])[CASE WHEN RANDOM() < 0.1 THEN 2 ELSE 1 END],
    CASE 
        WHEN RANDOM() < 0.05 THEN 'Fail'
        WHEN RANDOM() < 0.15 THEN 'Slow'
        ELSE 'Pass'
    END
FROM generate_series(1, 100);

-- One month ago data (200 records)
INSERT INTO testresults (
    customer_id, serial_number, gwr, device_ip_address, test_type, speed_tier,
    start_time, end_time, download_speed, upload_speed, latency,
    download_test_result, upload_test_result, business_group, test_domain,
    data_source, client_location, server_location, status_code, checksum,
    network_name, test_protocol, firmware_version, test_result_status,
    download_packet_loss, upload_packet_loss, router_model, system_name,
    olt_model, gwr_state, performance_status
) 
SELECT 
    'CID' || LPAD((ROW_NUMBER() OVER() + 2000)::TEXT, 4, '0'),
    'SN' || LPAD((ROW_NUMBER() OVER() + 200000)::TEXT, 6, '0'),
    'GWR-' || (ARRAY['NYC', 'LA', 'CHI', 'MIA', 'SEA'])[((ROW_NUMBER() OVER() - 1) % 5) + 1] || '-' || LPAD(((ROW_NUMBER() OVER() - 1) % 10 + 1)::TEXT, 2, '0'),
    '192.168.' || ((ROW_NUMBER() OVER() - 1) % 255 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 254 + 1),
    'Speed Test',
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '30 days' - (RANDOM() * INTERVAL '7 days')))::INTEGER,
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '30 days' - (RANDOM() * INTERVAL '7 days') + INTERVAL '60 seconds'))::INTEGER,
    75 + RANDOM() * 25,
    65 + RANDOM() * 25,
    15 + RANDOM() * 35,
    (75 + RANDOM() * 25) * 0.93,
    (65 + RANDOM() * 25) * 0.93,
    (ARRAY['Residential', 'Business', 'Enterprise'])[((ROW_NUMBER() OVER() - 1) % 3) + 1],
    'FIOS',
    (ARRAY['Device', 'Remote'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    (ARRAY['New York', 'Los Angeles', 'Chicago', 'Miami', 'Seattle'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    (ARRAY['NYC-Server-01', 'LA-Server-01', 'CHI-Server-01', 'MIA-Server-01', 'SEA-Server-01'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    CASE WHEN RANDOM() < 0.08 THEN (ARRAY[1921, 2900, 6508])[((ROW_NUMBER() OVER() - 1) % 3) + 1] ELSE 0 END,
    'chk' || LPAD((ROW_NUMBER() OVER() + 20000)::TEXT, 6, '0'),
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    (ARRAY['HTTP', 'HTTPS'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    'v2.' || ((ROW_NUMBER() OVER() - 1) % 3 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 10),
    CASE WHEN RANDOM() < 0.08 THEN 'Failed' ELSE 'Completed' END,
    RANDOM() * 2.5,
    RANDOM() * 3.5,
    'Router-' || (ARRAY['X1', 'X2', 'Pro', 'Basic', 'Standard'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    'System-' || (ARRAY['A', 'B', 'C', 'D', 'E', 'F'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    'OLT-Model-' || ((ROW_NUMBER() OVER() - 1) % 3 + 1),
    (ARRAY['Active', 'Inactive'])[CASE WHEN RANDOM() < 0.12 THEN 2 ELSE 1 END],
    CASE 
        WHEN RANDOM() < 0.08 THEN 'Fail'
        WHEN RANDOM() < 0.20 THEN 'Slow'
        ELSE 'Pass'
    END
FROM generate_series(1, 200);

-- Two months ago data (150 records)
INSERT INTO testresults (
    customer_id, serial_number, gwr, device_ip_address, test_type, speed_tier,
    start_time, end_time, download_speed, upload_speed, latency,
    download_test_result, upload_test_result, business_group, test_domain,
    data_source, client_location, server_location, status_code, checksum,
    network_name, test_protocol, firmware_version, test_result_status,
    download_packet_loss, upload_packet_loss, router_model, system_name,
    olt_model, gwr_state, performance_status
) 
SELECT 
    'CID' || LPAD((ROW_NUMBER() OVER() + 3000)::TEXT, 4, '0'),
    'SN' || LPAD((ROW_NUMBER() OVER() + 300000)::TEXT, 6, '0'),
    'GWR-' || (ARRAY['NYC', 'LA', 'CHI', 'MIA', 'SEA'])[((ROW_NUMBER() OVER() - 1) % 5) + 1] || '-' || LPAD(((ROW_NUMBER() OVER() - 1) % 10 + 1)::TEXT, 2, '0'),
    '192.168.' || ((ROW_NUMBER() OVER() - 1) % 255 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 254 + 1),
    'Speed Test',
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '60 days' - (RANDOM() * INTERVAL '10 days')))::INTEGER,
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '60 days' - (RANDOM() * INTERVAL '10 days') + INTERVAL '60 seconds'))::INTEGER,
    70 + RANDOM() * 30,
    60 + RANDOM() * 30,
    20 + RANDOM() * 30,
    (70 + RANDOM() * 30) * 0.90,
    (60 + RANDOM() * 30) * 0.90,
    (ARRAY['Residential', 'Business', 'Enterprise'])[((ROW_NUMBER() OVER() - 1) % 3) + 1],
    'FIOS',
    (ARRAY['Device', 'Remote'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    (ARRAY['New York', 'Los Angeles', 'Chicago', 'Miami', 'Seattle'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    (ARRAY['NYC-Server-01', 'LA-Server-01', 'CHI-Server-01', 'MIA-Server-01', 'SEA-Server-01'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    CASE WHEN RANDOM() < 0.10 THEN (ARRAY[1921, 2900, 6508])[((ROW_NUMBER() OVER() - 1) % 3) + 1] ELSE 0 END,
    'chk' || LPAD((ROW_NUMBER() OVER() + 30000)::TEXT, 6, '0'),
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    (ARRAY['HTTP', 'HTTPS'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    'v2.' || ((ROW_NUMBER() OVER() - 1) % 3 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 10),
    CASE WHEN RANDOM() < 0.10 THEN 'Failed' ELSE 'Completed' END,
    RANDOM() * 3,
    RANDOM() * 4,
    'Router-' || (ARRAY['X1', 'X2', 'Pro', 'Basic', 'Standard'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    'System-' || (ARRAY['A', 'B', 'C', 'D', 'E', 'F'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    'OLT-Model-' || ((ROW_NUMBER() OVER() - 1) % 3 + 1),
    (ARRAY['Active', 'Inactive'])[CASE WHEN RANDOM() < 0.15 THEN 2 ELSE 1 END],
    CASE 
        WHEN RANDOM() < 0.10 THEN 'Fail'
        WHEN RANDOM() < 0.25 THEN 'Slow'
        ELSE 'Pass'
    END
FROM generate_series(1, 150);

-- Three months ago data (100 records)
INSERT INTO testresults (
    customer_id, serial_number, gwr, device_ip_address, test_type, speed_tier,
    start_time, end_time, download_speed, upload_speed, latency,
    download_test_result, upload_test_result, business_group, test_domain,
    data_source, client_location, server_location, status_code, checksum,
    network_name, test_protocol, firmware_version, test_result_status,
    download_packet_loss, upload_packet_loss, router_model, system_name,
    olt_model, gwr_state, performance_status
) 
SELECT 
    'CID' || LPAD((ROW_NUMBER() OVER() + 4000)::TEXT, 4, '0'),
    'SN' || LPAD((ROW_NUMBER() OVER() + 400000)::TEXT, 6, '0'),
    'GWR-' || (ARRAY['NYC', 'LA', 'CHI', 'MIA', 'SEA'])[((ROW_NUMBER() OVER() - 1) % 5) + 1] || '-' || LPAD(((ROW_NUMBER() OVER() - 1) % 10 + 1)::TEXT, 2, '0'),
    '192.168.' || ((ROW_NUMBER() OVER() - 1) % 255 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 254 + 1),
    'Speed Test',
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '90 days' - (RANDOM() * INTERVAL '15 days')))::INTEGER,
    EXTRACT(EPOCH FROM (NOW() - INTERVAL '90 days' - (RANDOM() * INTERVAL '15 days') + INTERVAL '60 seconds'))::INTEGER,
    65 + RANDOM() * 35,
    55 + RANDOM() * 35,
    25 + RANDOM() * 25,
    (65 + RANDOM() * 35) * 0.85,
    (55 + RANDOM() * 35) * 0.85,
    (ARRAY['Residential', 'Business', 'Enterprise'])[((ROW_NUMBER() OVER() - 1) % 3) + 1],
    'FIOS',
    (ARRAY['Device', 'Remote'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    (ARRAY['New York', 'Los Angeles', 'Chicago', 'Miami', 'Seattle'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    (ARRAY['NYC-Server-01', 'LA-Server-01', 'CHI-Server-01', 'MIA-Server-01', 'SEA-Server-01'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    CASE WHEN RANDOM() < 0.15 THEN (ARRAY[1921, 2900, 6508])[((ROW_NUMBER() OVER() - 1) % 3) + 1] ELSE 0 END,
    'chk' || LPAD((ROW_NUMBER() OVER() + 40000)::TEXT, 6, '0'),
    (ARRAY['100M', '150M', '300M', '500M', '1G', '2G'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    (ARRAY['HTTP', 'HTTPS'])[((ROW_NUMBER() OVER() - 1) % 2) + 1],
    'v2.' || ((ROW_NUMBER() OVER() - 1) % 3 + 1) || '.' || ((ROW_NUMBER() OVER() - 1) % 10),
    CASE WHEN RANDOM() < 0.15 THEN 'Failed' ELSE 'Completed' END,
    RANDOM() * 4,
    RANDOM() * 5,
    'Router-' || (ARRAY['X1', 'X2', 'Pro', 'Basic', 'Standard'])[((ROW_NUMBER() OVER() - 1) % 5) + 1],
    'System-' || (ARRAY['A', 'B', 'C', 'D', 'E', 'F'])[((ROW_NUMBER() OVER() - 1) % 6) + 1],
    'OLT-Model-' || ((ROW_NUMBER() OVER() - 1) % 3 + 1),
    (ARRAY['Active', 'Inactive'])[CASE WHEN RANDOM() < 0.20 THEN 2 ELSE 1 END],
    CASE 
        WHEN RANDOM() < 0.15 THEN 'Fail'
        WHEN RANDOM() < 0.35 THEN 'Slow'
        ELSE 'Pass'
    END
FROM generate_series(1, 100);