-- MySQL setup script for PickMeTrend
-- Run this script as a MySQL root user to set up the database and user

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS pickmetrend CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

-- Drop user if exists to avoid errors
DROP USER IF EXISTS 'pickmetrend_user'@'localhost';

-- Create user with the password from your .env file
CREATE USER 'pickmetrend_user'@'localhost' IDENTIFIED BY '15sixteen';

-- Grant all privileges to the user on the database
GRANT ALL PRIVILEGES ON pickmetrend.* TO 'pickmetrend_user'@'localhost';

-- Flush privileges to apply changes
FLUSH PRIVILEGES;

-- Show the created user and their privileges
SELECT user, host FROM mysql.user WHERE user = 'pickmetrend_user';
SHOW GRANTS FOR 'pickmetrend_user'@'localhost';
