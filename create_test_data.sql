-- Create test permissions
INSERT INTO user_permissions (permission_name, category, status, description, is_deleted, is_active, risk_level) VALUES
('view_dashboard', 'Dashboard', 'active', 'View main dashboard', FALSE, TRUE, FALSE),
('view_reports', 'Reports', 'active', 'View system reports', FALSE, TRUE, FALSE),
('manage_users', 'User Management', 'active', 'Create, edit, delete users', FALSE, TRUE, TRUE),
('manage_roles', 'Role Management', 'active', 'Create, edit, delete roles', FALSE, TRUE, TRUE),
('manage_teams', 'Team Management', 'active', 'Create, edit, delete teams', FALSE, TRUE, TRUE),
('view_analytics', 'Analytics', 'active', 'View analytics and metrics', FALSE, TRUE, FALSE),
('export_data', 'Data Export', 'active', 'Export system data', FALSE, TRUE, TRUE),
('system_config', 'System', 'active', 'Configure system settings', FALSE, TRUE, TRUE),
('view_logs', 'Monitoring', 'active', 'View system logs', FALSE, TRUE, FALSE),
('manage_permissions', 'Permission Management', 'active', 'Manage user permissions', FALSE, TRUE, TRUE);

-- Create additional roles
INSERT INTO user_roles (role_name, description, status, is_active, updated_by, is_deleted) VALUES
('viewer', 'Read-only access to dashboards and reports', 'active', TRUE, 1, FALSE),
('analyst', 'Access to analytics and reporting features', 'active', TRUE, 1, FALSE),
('manager', 'Team management and user oversight', 'active', TRUE, 1, FALSE),
('operator', 'System operations and monitoring', 'active', TRUE, 1, FALSE);

-- Create additional teams
INSERT INTO user_team (team_name, status, is_active, description, updated_by) VALUES
('analytics', 'active', TRUE, 'Data Analytics Team', 1),
('operations', 'active', TRUE, 'Operations Team', 1),
('support', 'active', TRUE, 'Customer Support Team', 1),
('engineering', 'active', TRUE, 'Engineering Team', 1),
('management', 'active', TRUE, 'Management Team', 1);

-- Create test users (all active)
INSERT INTO users (ldap_id, is_test_user, is_active, first_name, last_name, email, description, updated_by, acc_type, password) VALUES
('analyst01', FALSE, TRUE, 'John', 'Analyst', 'john.analyst@example.com', 'Data Analyst', 1, 'local', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e'),
('manager01', FALSE, TRUE, 'Sarah', 'Manager', 'sarah.manager@example.com', 'Team Manager', 1, 'local', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e'),
('viewer01', FALSE, TRUE, 'Mike', 'Viewer', 'mike.viewer@example.com', 'Dashboard Viewer', 1, 'local', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e'),
('operator01', FALSE, TRUE, 'Lisa', 'Operator', 'lisa.operator@example.com', 'System Operator', 1, 'local', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e'),
('support01', FALSE, TRUE, 'David', 'Support', 'david.support@example.com', 'Support Agent', 1, 'local', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e');

-- Create role-permission mappings table if not exists
CREATE TABLE IF NOT EXISTS role_permission_map (
    id SERIAL PRIMARY KEY,
    role_id INTEGER NOT NULL,
    permission_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    FOREIGN KEY (role_id) REFERENCES user_roles(id),
    FOREIGN KEY (permission_id) REFERENCES user_permissions(id),
    UNIQUE(role_id, permission_id)
);

-- Assign permissions to roles
DO $$
DECLARE
    admin_role_id INTEGER;
    manager_role_id INTEGER;
    analyst_role_id INTEGER;
    viewer_role_id INTEGER;
    operator_role_id INTEGER;
    user_role_id INTEGER;
BEGIN
    -- Get role IDs
    SELECT id INTO admin_role_id FROM user_roles WHERE role_name = 'admin';
    SELECT id INTO manager_role_id FROM user_roles WHERE role_name = 'manager';
    SELECT id INTO analyst_role_id FROM user_roles WHERE role_name = 'analyst';
    SELECT id INTO viewer_role_id FROM user_roles WHERE role_name = 'viewer';
    SELECT id INTO operator_role_id FROM user_roles WHERE role_name = 'operator';
    SELECT id INTO user_role_id FROM user_roles WHERE role_name = 'user';

    -- Admin gets all permissions
    INSERT INTO role_permission_map (role_id, permission_id)
    SELECT admin_role_id, id FROM user_permissions;

    -- Manager permissions
    INSERT INTO role_permission_map (role_id, permission_id)
    SELECT manager_role_id, id FROM user_permissions 
    WHERE permission_name IN ('view_dashboard', 'view_reports', 'manage_users', 'manage_teams', 'view_analytics', 'export_data');

    -- Analyst permissions
    INSERT INTO role_permission_map (role_id, permission_id)
    SELECT analyst_role_id, id FROM user_permissions 
    WHERE permission_name IN ('view_dashboard', 'view_reports', 'view_analytics', 'export_data');

    -- Viewer permissions
    INSERT INTO role_permission_map (role_id, permission_id)
    SELECT viewer_role_id, id FROM user_permissions 
    WHERE permission_name IN ('view_dashboard', 'view_reports');

    -- Operator permissions
    INSERT INTO role_permission_map (role_id, permission_id)
    SELECT operator_role_id, id FROM user_permissions 
    WHERE permission_name IN ('view_dashboard', 'view_logs', 'system_config');

    -- User permissions (basic)
    INSERT INTO role_permission_map (role_id, permission_id)
    SELECT user_role_id, id FROM user_permissions 
    WHERE permission_name IN ('view_dashboard');
END $$;

-- Assign users to teams and roles
DO $$
DECLARE
    analyst_user_id INTEGER;
    manager_user_id INTEGER;
    viewer_user_id INTEGER;
    operator_user_id INTEGER;
    support_user_id INTEGER;
    
    analyst_role_id INTEGER;
    manager_role_id INTEGER;
    viewer_role_id INTEGER;
    operator_role_id INTEGER;
    user_role_id INTEGER;
    
    analytics_team_id INTEGER;
    management_team_id INTEGER;
    eview_team_id INTEGER;
    operations_team_id INTEGER;
    support_team_id INTEGER;
BEGIN
    -- Get user IDs
    SELECT id INTO analyst_user_id FROM users WHERE ldap_id = 'analyst01';
    SELECT id INTO manager_user_id FROM users WHERE ldap_id = 'manager01';
    SELECT id INTO viewer_user_id FROM users WHERE ldap_id = 'viewer01';
    SELECT id INTO operator_user_id FROM users WHERE ldap_id = 'operator01';
    SELECT id INTO support_user_id FROM users WHERE ldap_id = 'support01';
    
    -- Get role IDs
    SELECT id INTO analyst_role_id FROM user_roles WHERE role_name = 'analyst';
    SELECT id INTO manager_role_id FROM user_roles WHERE role_name = 'manager';
    SELECT id INTO viewer_role_id FROM user_roles WHERE role_name = 'viewer';
    SELECT id INTO operator_role_id FROM user_roles WHERE role_name = 'operator';
    SELECT id INTO user_role_id FROM user_roles WHERE role_name = 'user';
    
    -- Get team IDs
    SELECT id INTO analytics_team_id FROM user_team WHERE team_name = 'analytics';
    SELECT id INTO management_team_id FROM user_team WHERE team_name = 'management';
    SELECT id INTO eview_team_id FROM user_team WHERE team_name = 'eview';
    SELECT id INTO operations_team_id FROM user_team WHERE team_name = 'operations';
    SELECT id INTO support_team_id FROM user_team WHERE team_name = 'support';
    
    -- Create team role mappings
    INSERT INTO team_role_map (user_id, role_id, team_id, updated_by) VALUES
    (analyst_user_id, analyst_role_id, analytics_team_id, 1),
    (manager_user_id, manager_role_id, management_team_id, 1),
    (viewer_user_id, viewer_role_id, eview_team_id, 1),
    (operator_user_id, operator_role_id, operations_team_id, 1),
    (support_user_id, user_role_id, support_team_id, 1);
END $$;