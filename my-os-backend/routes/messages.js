import { Router } from 'express';
import mysql from 'mysql2';

const messagesRouter = Router();

const connection = mysql.createConnection({
    host: process.env.MYSQL_HOST || 'localhost',
    port: process.env.MYSQL_PORT || 3306,
    user: process.env.MYSQL_USER || 'portfolio_user',
    password: process.env.MYSQL_PASSWORD || 'portfolio_password',
    database: process.env.MYSQL_DATABASE || 'portfolio'
});

messagesRouter.get('/', async (req, res) => {
    connection.query('SELECT * FROM messages', (err, results) => {
        if (err) {
            console.error('MySQL query error:', err);
            res.status(500).json({ error: 'Failed to fetch messages' });
        } else {
            res.json(results);
        }
    });
});

messagesRouter.post('/send', async (req, res) => {
    if (!req.body) {
        console.error('req.body is undefined');
        return res.status(400).json({ error: 'Request body is missing' });
    }
    
    const { message } = req.body;
    
    if (!message) {
        console.error('message is missing from req.body');
        return res.status(400).json({ error: 'Message is required' });
    }
    
    connection.query('INSERT INTO messages (message) VALUES (?)', [message], (err, results) => {
        if (err) {
            console.error('MySQL insert error:', err);
            res.status(500).json({ error: 'Failed to save message' });
        } else {
            res.json({ message: 'Message saved successfully' });
        }
    });
});

messagesRouter.get('/test-connection', async (req, res) => {
    connection.query('SELECT 1 as test', (err, results) => {
        if (err) {
            console.error('MySQL connection test error:', err);
            res.status(500).json({ 
                error: 'MySQL connection failed', 
                details: err.message,
                host: process.env.MYSQL_HOST || 'localhost',
                database: process.env.MYSQL_DATABASE || 'portfolio'
            });
        } else {
            res.json({ 
                message: 'MySQL connection successful', 
                test: results[0],
                host: process.env.MYSQL_HOST || 'localhost',
                database: process.env.MYSQL_DATABASE || 'portfolio'
            });
        }
    });
});

export default messagesRouter;

