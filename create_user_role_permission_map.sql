-- Create user_role_permission_map table
CREATE TABLE IF NOT EXISTS user_role_permission_map (
    id SERIAL PRIMARY KEY,
    role_id INTEGER NOT NULL,
    permission_id INTEGER NOT NULL,
    created_dt TIMESTAMP DEFAULT NOW(),
    updated_dt TIMESTAMP DEFAULT NOW(),
    updated_by INTEGER NOT NULL,
    is_deleted BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (role_id) REFERENCES roles(id) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(id) ON UPDATE CASCADE ON DELETE CASCADE,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON UPDATE CASCADE ON DELETE SET NULL,
    UNIQUE(role_id, permission_id)
);

-- Insert role-permission mappings
INSERT INTO user_role_permission_map (role_id, permission_id, updated_by) VALUES
-- Admin role gets all permissions
(1, 1, 1), (1, 2, 1), (1, 3, 1), (1, 4, 1), (1, 5, 1), (1, 6, 1), (1, 7, 1), (1, 8, 1), (1, 9, 1), (1, 10, 1),
-- Manager role gets most permissions except user management
(2, 1, 1), (2, 2, 1), (2, 3, 1), (2, 4, 1), (2, 5, 1), (2, 6, 1), (2, 7, 1), (2, 8, 1),
-- Analyst role gets read and analysis permissions
(3, 1, 1), (3, 2, 1), (3, 5, 1), (3, 6, 1), (3, 7, 1),
-- Viewer role gets only read permissions
(4, 1, 1), (4, 2, 1),
-- User role gets basic read permissions
(5, 1, 1), (5, 2, 1)
ON CONFLICT (role_id, permission_id) DO NOTHING;