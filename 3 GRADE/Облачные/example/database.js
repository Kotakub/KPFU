// КлиентКоннект - (c) Кузин Александр (09-231) 2025


const sqlite3 = require('sqlite3').verbose();
const db      = new sqlite3.Database('registration.db');

db.serialize(() => {
    db.run(
        `CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            workplace TEXT NOT NULL,
            position TEXT NOT NULL,
            password TEXT NOT NULL
        )`
);
});

module.exports = db;