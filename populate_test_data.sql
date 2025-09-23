-- Populate test data for testresults table
INSERT INTO testresults (
    customer_id, serial_number, gwr, device_ip_address, test_type, speed_tier,
    start_time, end_time, download_speed, upload_speed, latency,
    download_test_result, upload_test_result, business_group, test_domain,
    data_source, client_location, server_location, status_code, checksum,
    network_name, test_protocol, firmware_version, test_result_status,
    download_packet_loss, upload_packet_loss, router_model, system_name,
    olt_model, gwr_state, performance_status
) VALUES
-- Sample data with various scenarios
('CID001', 'SN123456', 'GWR-NYC-01', '192.168.1.100', 'Speed Test', '1G', 
 1726876800, 1726876860, 950, 850, 15, 945, 842, 'Residential', 'FIOS',
 'Device', 'New York', 'NYC-Server-01', 0, 'chk001', '1G', 'HTTP',
 'v2.1.3', 'Completed', 0.1, 0.2, 'Router-X1', 'System-A', 'OLT-Model-1',
 'Active', 'Pass'),

('CID002', 'SN123457', 'GWR-LA-02', '192.168.1.101', 'Speed Test', '500M',
 1726876900, 1726876960, 480, 420, 22, 475, 415, 'Business', 'FIOS',
 'Device', 'Los Angeles', 'LA-Server-01', 0, 'chk002', '500M', 'HTTPS',
 'v2.1.4', 'Completed', 0.3, 0.4, 'Router-X2', 'System-B', 'OLT-Model-2',
 'Active', 'Pass'),

('CID003', 'SN123458', 'GWR-CHI-03', '192.168.1.102', 'Speed Test', '2G',
 1726877000, 1726877060, 1800, 1600, 12, 1795, 1598, 'Enterprise', 'FIOS',
 'Remote', 'Chicago', 'CHI-Server-01', 0, 'chk003', '2G', 'HTTP',
 'v2.2.1', 'Completed', 0.05, 0.1, 'Router-Pro', 'System-C', 'OLT-Model-3',
 'Active', 'Pass'),

('CID004', 'SN123459', 'GWR-MIA-04', '192.168.1.103', 'Speed Test', '300M',
 1726877100, 1726877160, 250, 200, 35, 248, 198, 'Residential', 'FIOS',
 'Device', 'Miami', 'MIA-Server-01', 0, 'chk004', '300M', 'HTTPS',
 'v2.1.3', 'Completed', 0.8, 1.2, 'Router-X1', 'System-D', 'OLT-Model-1',
 'Active', 'Slow'),

('CID005', 'SN123460', 'GWR-SEA-05', '192.168.1.104', 'Speed Test', '100M',
 1726877200, 1726877260, 85, 75, 45, 82, 73, 'Business', 'FIOS',
 'Device', 'Seattle', 'SEA-Server-01', 1921, 'chk005', '100M', 'HTTP',
 'v2.0.9', 'Failed', 2.1, 3.5, 'Router-Basic', 'System-E', 'OLT-Model-2',
 'Inactive', 'Fail'),

-- Add more recent data (last 7 days)
('CID006', 'SN123461', 'GWR-NYC-01', '192.168.1.105', 'Speed Test', '1G',
 EXTRACT(EPOCH FROM NOW() - INTERVAL '1 day')::INTEGER, 
 EXTRACT(EPOCH FROM NOW() - INTERVAL '1 day' + INTERVAL '60 seconds')::INTEGER,
 920, 880, 18, 915, 875, 'Residential', 'FIOS', 'Device', 'New York', 
 'NYC-Server-01', 0, 'chk006', '1G', 'HTTPS', 'v2.2.0', 'Completed',
 0.2, 0.3, 'Router-X3', 'System-F', 'OLT-Model-3', 'Active', 'Pass'),

('CID007', 'SN123462', 'GWR-LA-02', '192.168.1.106', 'Speed Test', '500M',
 EXTRACT(EPOCH FROM NOW() - INTERVAL '2 days')::INTEGER,
 EXTRACT(EPOCH FROM NOW() - INTERVAL '2 days' + INTERVAL '60 seconds')::INTEGER,
 450, 400, 25, 445, 395, 'Business', 'FIOS', 'Remote', 'Los Angeles',
 'LA-Server-01', 0, 'chk007', '500M', 'HTTP', 'v2.1.5', 'Completed',
 0.4, 0.6, 'Router-X2', 'System-G', 'OLT-Model-1', 'Active', 'Pass'),

('CID008', 'SN123463', 'GWR-CHI-03', '192.168.1.107', 'Speed Test', '150M',
 EXTRACT(EPOCH FROM NOW() - INTERVAL '3 days')::INTEGER,
 EXTRACT(EPOCH FROM NOW() - INTERVAL '3 days' + INTERVAL '60 seconds')::INTEGER,
 120, 100, 40, 118, 98, 'Residential', 'FIOS', 'Device', 'Chicago',
 'CHI-Server-01', 0, 'chk008', '150M', 'HTTPS', 'v2.1.8', 'Completed',
 1.0, 1.5, 'Router-Standard', 'System-H', 'OLT-Model-2', 'Active', 'Slow'),

-- Failed test cases
('CID009', 'SN123464', 'GWR-MIA-04', '192.168.1.108', 'Speed Test', '1G',
 EXTRACT(EPOCH FROM NOW() - INTERVAL '4 days')::INTEGER,
 EXTRACT(EPOCH FROM NOW() - INTERVAL '4 days' + INTERVAL '60 seconds')::INTEGER,
 0, 0, 0, 0, 0, 'Enterprise', 'FIOS', 'Device', 'Miami', 'MIA-Server-01',
 2900, 'chk009', '1G', 'HTTP', 'v2.0.5', 'Failed', 0, 0, 'Router-Pro',
 'System-I', 'OLT-Model-3', 'Inactive', 'Fail'),

('CID010', 'SN123465', 'GWR-SEA-05', '192.168.1.109', 'Speed Test', '2G',
 EXTRACT(EPOCH FROM NOW() - INTERVAL '5 days')::INTEGER,
 EXTRACT(EPOCH FROM NOW() - INTERVAL '5 days' + INTERVAL '60 seconds')::INTEGER,
 1950, 1750, 10, 1945, 1748, 'Business', 'FIOS', 'Remote', 'Seattle',
 'SEA-Server-01', 0, 'chk010', '2G', 'HTTPS', 'v2.2.2', 'Completed',
 0.1, 0.2, 'Router-Enterprise', 'System-J', 'OLT-Model-1', 'Active', 'Pass');

-- Populate FWA test results
INSERT INTO fwa_testresults (
    execution_id, schedule_id, test_mode, mdn, mac, client_id, device_ip_address,
    test_start_time, test_end_time, download_test_result, upload_test_result,
    latency, comments, imei, network_type, gnb, channel, device_type,
    packet_loss, jitter, speedtest_client, speedtest_server, session_id, status
) VALUES
('EXE001', 1001, 'Auto', '5551234567', '00:11:22:33:44:55', 'CLI001', '10.0.1.100',
 1726876800, 1726876860, 85.5, 25.3, 45, 'Normal test', '123456789012345',
 '5G', 'gNB001', 'CH001', 'Mobile', 0.5, 2.1, 'Client-v1.0', 1, 'SES001', 'Completed'),

('EXE002', 1002, 'Manual', '5551234568', '00:11:22:33:44:56', 'CLI002', '10.0.1.101',
 1726876900, 1726876960, 120.8, 35.7, 38, 'Peak hour test', '123456789012346',
 '5G', 'gNB002', 'CH002', 'Fixed', 0.3, 1.8, 'Client-v1.1', 2, 'SES002', 'Completed'),

('EXE003', 1003, 'Auto', '5551234569', '00:11:22:33:44:57', 'CLI003', '10.0.1.102',
 EXTRACT(EPOCH FROM NOW() - INTERVAL '1 day')::INTEGER,
 EXTRACT(EPOCH FROM NOW() - INTERVAL '1 day' + INTERVAL '60 seconds')::INTEGER,
 95.2, 28.9, 42, 'Recent test', '123456789012347', '4G', 'gNB003', 'CH003',
 'Mobile', 0.8, 2.5, 'Client-v1.2', 1, 'SES003', 'Completed');