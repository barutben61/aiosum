-- Demo user (password: demo123)
INSERT INTO users (username, email, full_name, hashed_password, is_active) 
VALUES ('demo', 'demo@eyayos.com', 'Demo User', '$2b$12$LQv3c1yqBwEHxPuNyh7NUeHDUcHHDJLxM6cyqQmlzbWBcye6Aahvm', true)
ON CONFLICT (username) DO NOTHING;

-- Admin user (password: admin123)  
INSERT INTO users (username, email, full_name, hashed_password, is_active)
VALUES ('admin', 'admin@eyayos.com', 'Administrator', '$2b$12$LQv3c1yqBwEHxPuNyh7NUeHDUcHHDJLxM6cyqQmlzbWBcye6Aahvm', true)
ON CONFLICT (username) DO NOTHING;

-- Test user (password: test123)
INSERT INTO users (username, email, full_name, hashed_password, is_active)
VALUES ('test', 'test@eyayos.com', 'Test User', '$2b$12$LQv3c1yqBwEHxPuNyh7NUeHDUcHHDJLxM6cyqQmlzbWBcye6Aahvm', true)
ON CONFLICT (username) DO NOTHING;
