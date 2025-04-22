// КлиентКоннект - (c) Кузин Александр (09-231) 2025


const express    = require('express');
const bodyParser = require('body-parser');
const path       = require('path');
const db         = require('./database');
const app        = express();
const PORT       = 3000;


app.use(bodyParser.json());
app.use(bodyParser.urlencoded({ extended: true }));

app.use(express.static(path.join(__dirname)));

// Обработка регистрации
app.post('/register', (req, res) => {
    const { full_name, email, workplace, position, password, repeat_password } = req.body;

    if (password !== repeat_password) {
        return res.status(400).json({ error: 'Passwords do not match.' });
    }

    // Добавление записи в БД
    db.run(`INSERT INTO registrations (full_name, email, workplace, position, password) VALUES (?, ?, ?, ?, ?)`,
        [full_name, email, workplace, position, password], function(err) {
            if (err) {
                return res.status(500).json({ error: err.message });
            }

    // Запрос на выдачу всех зарегистрированных пользователей
    db.all(`SELECT * FROM registrations`, [], (err, rows) => {
        if (err) {
            return res.status(500).json({ error: err.message });
        }

        console.log("[SERVER]  Registered users:", rows);
        res.status(201).json({ message: 'User registered successfully!', registrations: rows });
    });
        });
});

// Запуск сервера
app.listen(PORT, () => {
    console.log(`[SERVER]  КлиентКоннект 2025`);
    console.log(`[SERVER]  Running on http://localhost:${PORT}`);
});