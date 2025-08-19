-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS portfolio;

-- Create user and grant permissions
CREATE USER IF NOT EXISTS 'portfolio_user'@'%' IDENTIFIED BY 'portfolio_dev_password_2024';
GRANT ALL PRIVILEGES ON portfolio.* TO 'portfolio_user'@'%';
FLUSH PRIVILEGES;

USE portfolio;

-- Create messages table for the backend
CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create chat_logs table for agent logging
CREATE TABLE IF NOT EXISTS chat_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_question TEXT NOT NULL,
    agent_response TEXT NOT NULL,
    response_time_ms INT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    user_ip VARCHAR(45),
    user_agent TEXT,
    session_id VARCHAR(255)
);

-- Create analytics table for insights
CREATE TABLE IF NOT EXISTS question_analytics (
    id INT AUTO_INCREMENT PRIMARY KEY,
    question_type VARCHAR(100),
    question_keywords TEXT,
    response_length INT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Insert some sample data
INSERT INTO messages (message) VALUES 
    ('Welcome to Sophie\'s portfolio!'),
    ('Feel free to ask questions about my experience and projects.');
