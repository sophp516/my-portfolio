import mysql.connector
import os
import json
from datetime import datetime
from typing import Optional

class AgentLogger:
    def __init__(self):
        self.connection = None
        self._connect()
        self._create_tables()
    
    def _connect(self):
        """Connect to MySQL database"""
        try:
            self.connection = mysql.connector.connect(
                host=os.getenv('MYSQL_HOST', 'mysql'),
                port=int(os.getenv('MYSQL_PORT', 3306)),
                database=os.getenv('MYSQL_DATABASE', 'portfolio'),
                user=os.getenv('MYSQL_USER', 'portfolio_user'),
                password=os.getenv('MYSQL_PASSWORD', 'portfolio_password')
            )
            print("Connected to MySQL for logging")
        except Exception as e:
            print(f"Failed to connect to MySQL: {e}")
            self.connection = None
    
    def _create_tables(self):
        """Create logging tables if they don't exist"""
        if not self.connection:
            return
        
        try:
            cursor = self.connection.cursor()
            
            # Create chat_logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_logs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_question TEXT NOT NULL,
                    agent_response TEXT NOT NULL,
                    response_time_ms INT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_ip VARCHAR(45),
                    user_agent TEXT,
                    session_id VARCHAR(255)
                )
            """)
            
            # Create analytics table for insights
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS question_analytics (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    question_type VARCHAR(100),
                    question_keywords TEXT,
                    response_length INT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            self.connection.commit()
            cursor.close()
            print("Logging tables created successfully")
            
        except Exception as e:
            print(f"Failed to create logging tables: {e}")
    
    def log_interaction(self, question: str, response: str, response_time_ms: Optional[int] = None, 
                       user_ip: Optional[str] = None, user_agent: Optional[str] = None, 
                       session_id: Optional[str] = None):
        """Log a user question and agent response"""
        if not self.connection:
            print("No database connection for logging")
            return
        
        try:
            cursor = self.connection.cursor()
            
            # Insert into chat_logs
            cursor.execute("""
                INSERT INTO chat_logs (user_question, agent_response, response_time_ms, 
                                     user_ip, user_agent, session_id)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (question, response, response_time_ms, user_ip, user_agent, session_id))
            
            # Extract question type and keywords for analytics
            question_type = self._categorize_question(question)
            keywords = self._extract_keywords(question)
            
            # Insert into analytics
            cursor.execute("""
                INSERT INTO question_analytics (question_type, question_keywords, response_length)
                VALUES (%s, %s, %s)
            """, (question_type, json.dumps(keywords), len(response)))
            
            self.connection.commit()
            cursor.close()
            
        except Exception as e:
            print(f"Failed to log interaction: {e}")
    
    def _categorize_question(self, question: str) -> str:
        """Categorize the type of question"""
        question_lower = question.lower()
        
        if any(word in question_lower for word in ['react', 'javascript', 'python', 'java', 'rust']):
            return 'programming_language'
        elif any(word in question_lower for word in ['experience', 'work', 'job', 'internship']):
            return 'experience'
        elif any(word in question_lower for word in ['project', 'built', 'developed']):
            return 'projects'
        elif any(word in question_lower for word in ['education', 'college', 'dartmouth', 'gpa']):
            return 'education'
        elif any(word in question_lower for word in ['skill', 'technology', 'framework', 'tool']):
            return 'skills'
        else:
            return 'general'
    
    def _extract_keywords(self, question: str) -> list:
        """Extract key terms from the question"""
        # Simple keyword extraction - you can make this more sophisticated
        keywords = []
        question_lower = question.lower()
        
        tech_keywords = ['react', 'javascript', 'python', 'java', 'rust', 'sql', 'html', 'css', 
                        'node.js', 'express', 'fastapi', 'aws', 'azure', 'docker', 'git']
        
        for keyword in tech_keywords:
            if keyword in question_lower:
                keywords.append(keyword)
        
        return keywords
    
    def get_analytics(self, days: int = 30):
        """Get analytics for the last N days"""
        if not self.connection:
            return None
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT 
                    question_type,
                    COUNT(*) as count,
                    AVG(response_length) as avg_response_length
                FROM question_analytics 
                WHERE timestamp >= DATE_SUB(NOW(), INTERVAL %s DAY)
                GROUP BY question_type
                ORDER BY count DESC
            """, (days,))
            
            results = cursor.fetchall()
            cursor.close()
            return results
            
        except Exception as e:
            print(f"Failed to get analytics: {e}")
            return None
    
    def get_recent_questions(self, limit: int = 10):
        """Get recent questions asked"""
        if not self.connection:
            return None
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            
            cursor.execute("""
                SELECT user_question, timestamp, response_time_ms
                FROM chat_logs 
                ORDER BY timestamp DESC 
                LIMIT %s
            """, (limit,))
            
            results = cursor.fetchall()
            cursor.close()
            return results
            
        except Exception as e:
            print(f"Failed to get recent questions: {e}")
            return None

# Global logger instance
logger = AgentLogger()
