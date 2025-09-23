-- Create admin user with hashed password
INSERT INTO users (
    ldap_id, 
    is_test_user, 
    is_active, 
    first_name, 
    last_name, 
    email, 
    description, 
    updated_by, 
    acc_type, 
    password
) VALUES (
    'user01',
    FALSE,
    TRUE,
    'Admin',
    'User',
    'admin@example.com',
    'Test admin user',
    1,
    'local',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj3bp.Gm.F5e'  -- password1 hashed with bcrypt
);

-- Get the user ID for role assignment
DO $$
DECLARE
    user_id INTEGER;
    admin_role_id INTEGER;
    default_team_id INTEGER;
BEGIN
    -- Get the newly created user ID
    SELECT id INTO user_id FROM users WHERE ldap_id = 'user01';
    
    -- Get admin role ID
    SELECT id INTO admin_role_id FROM user_roles WHERE role_name = 'admin';
    
    -- Get default team ID
    SELECT id INTO default_team_id FROM user_team WHERE team_name = 'eview';
    
    -- Create team role mapping for admin user
    INSERT INTO team_role_map (
        user_id, 
        role_id, 
        team_id, 
        updated_by
    ) VALUES (
        user_id,
        admin_role_id,
        default_team_id,
        1
    );
END $$;