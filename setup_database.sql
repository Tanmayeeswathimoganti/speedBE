-- Create database
CREATE DATABASE speedtest;

-- Connect to the database
\c speedtest;

-- Create users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    ldap_id VARCHAR NOT NULL,
    is_test_user BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP DEFAULT NOW(),
    filters JSONB,
    first_name VARCHAR,
    last_name VARCHAR,
    email VARCHAR UNIQUE,
    description TEXT,
    created_dt TIMESTAMP DEFAULT NOW(),
    updated_dt TIMESTAMP DEFAULT NOW(),
    updated_by INTEGER NOT NULL,
    is_online BOOLEAN DEFAULT FALSE,
    acc_type VARCHAR(30),
    password TEXT,
    phone VARCHAR(50),
    employee_id VARCHAR(50)
);

-- Create user_roles table
CREATE TABLE user_roles (
    id SERIAL PRIMARY KEY,
    role_name VARCHAR NOT NULL,
    description TEXT,
    is_deleted BOOLEAN DEFAULT FALSE,
    status VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    updated_dt TIMESTAMP DEFAULT NOW(),
    updated_by INTEGER REFERENCES users(id) ON DELETE SET NULL ON UPDATE CASCADE
);

-- Create user_permissions table
CREATE TABLE user_permissions (
    id SERIAL PRIMARY KEY,
    permission_name VARCHAR,
    updated_dt TIMESTAMP DEFAULT NOW(),
    category VARCHAR,
    status VARCHAR,
    description TEXT,
    is_deleted BOOLEAN DEFAULT FALSE,
    is_active BOOLEAN DEFAULT TRUE,
    risk_level BOOLEAN DEFAULT TRUE
);

-- Create user_team table
CREATE TABLE user_team (
    id SERIAL PRIMARY KEY,
    team_name VARCHAR NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    status VARCHAR DEFAULT 'active',
    is_active BOOLEAN DEFAULT TRUE,
    description TEXT,
    updated_by INTEGER,
    updated_dt TIMESTAMP DEFAULT NOW()
);

-- Create team_role_map table
CREATE TABLE team_role_map (
    id SERIAL PRIMARY KEY,
    role_id INTEGER NOT NULL,
    team_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    updated_by INTEGER NOT NULL,
    updated_dt TIMESTAMP DEFAULT NOW(),
    joined_dt TIMESTAMP DEFAULT NOW(),
    is_deleted BOOLEAN DEFAULT FALSE
);

-- Create testresults table
CREATE TABLE testresults (
    id SERIAL PRIMARY KEY,
    test_date DATE,
    customer_id VARCHAR(50),
    serial_number VARCHAR(50),
    gwr VARCHAR(50),
    device_ip_address VARCHAR(50),
    test_type VARCHAR(50),
    speed_tier VARCHAR(20),
    start_time INTEGER,
    end_time INTEGER,
    download_speed INTEGER,
    upload_speed INTEGER,
    latency INTEGER,
    download_test_result INTEGER,
    upload_test_result INTEGER,
    business_group VARCHAR(20),
    test_domain VARCHAR(20),
    data_source VARCHAR(20),
    client_location VARCHAR(20),
    server_location VARCHAR(20),
    status_code INTEGER,
    checksum VARCHAR(50),
    network_name VARCHAR(20),
    test_protocol VARCHAR(50),
    firmware_version VARCHAR(50),
    test_result_status VARCHAR(50),
    download_packet_loss FLOAT,
    upload_packet_loss FLOAT,
    router_model VARCHAR(50),
    system_name VARCHAR(50),
    olt_model VARCHAR(50),
    gwr_state VARCHAR(50),
    performance_status VARCHAR(50)
);

-- Create fwa_testresults table
CREATE TABLE fwa_testresults (
    id SERIAL PRIMARY KEY,
    execution_id VARCHAR(50),
    schedule_id INTEGER,
    test_mode VARCHAR(50),
    mdn VARCHAR(50),
    mac VARCHAR(50),
    client_id VARCHAR(50),
    device_ip_address VARCHAR(50),
    test_start_time INTEGER,
    test_end_time INTEGER,
    download_test_result FLOAT,
    upload_test_result FLOAT,
    latency FLOAT,
    comments VARCHAR(50),
    imei VARCHAR(50),
    network_type VARCHAR(50),
    gnb VARCHAR(50),
    channel VARCHAR(50),
    device_type VARCHAR(50),
    packet_loss FLOAT,
    jitter FLOAT,
    speedtest_client VARCHAR(50),
    speedtest_server INTEGER,
    session_id VARCHAR(50),
    status VARCHAR(50)
);

-- Create indexes for better performance
CREATE INDEX idx_users_ldap_id ON users(ldap_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_testresults_device_ip ON testresults(device_ip_address);
CREATE INDEX idx_testresults_speed_tier ON testresults(speed_tier);
CREATE INDEX idx_testresults_start_time ON testresults(start_time);
CREATE INDEX idx_testresults_end_time ON testresults(end_time);
CREATE INDEX idx_testresults_checksum ON testresults(checksum);
CREATE INDEX idx_testresults_network_name ON testresults(network_name);
CREATE INDEX idx_testresults_status_code ON testresults(status_code);
CREATE INDEX idx_testresults_performance_status ON testresults(performance_status);

-- Insert default data
INSERT INTO users (ldap_id, is_test_user, acc_type, updated_by) VALUES ('system', FALSE, 'system', 1);
INSERT INTO user_team (team_name, status, is_active, updated_by) VALUES ('eview', 'active', TRUE, 1);
INSERT INTO user_roles (role_name, description, status, is_active, updated_by) VALUES ('user', 'Default user role', 'active', TRUE, 1);
INSERT INTO user_roles (role_name, description, status, is_active, updated_by) VALUES ('admin', 'Administrator role', 'active', TRUE, 1);