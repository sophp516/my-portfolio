## Connect to MySQL container
```bash
docker exec -it portfolio-mysql mysql -u portfolio_user -pportfolio_password portfolio

SELECT * FROM messages;
SELECT * FROM chat_logs ORDER BY timestamp DESC LIMIT 10;
SELECT * FROM question_analytics ORDER BY timestamp DESC LIMIT 10;
```