# database.py
import sqlite3

def init_db():
    """Initialisiert die Datenbank und erstellt die Tabelle, falls sie nicht existiert."""
    conn = sqlite3.connect('leveling.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            xp INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1
        )
    ''')
    conn.commit()
    conn.close()

def get_xp_for_level(level):
    """Berechnet die für das nächste Level benötigten XP."""
    return 5 * (level ** 2) + (50 * level) + 100

def update_user_xp(user_id, xp_to_add):
    """Aktualisiert die XP eines Benutzers, prüft auf Level-Aufstieg und gibt das neue Level zurück."""
    conn = sqlite3.connect('leveling.db')
    cursor = conn.cursor()

    cursor.execute('SELECT xp, level FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()

    if user is None:
        cursor.execute('INSERT INTO users (user_id, xp, level) VALUES (?, ?, ?)', (user_id, xp_to_add, 1))
        conn.commit()
        conn.close()
        return None  # Kein Level-Up beim ersten Mal

    xp, level = user
    new_xp = xp + xp_to_add
    xp_needed = get_xp_for_level(level)
    new_level_achieved = None

    if new_xp >= xp_needed:
        level += 1
        new_level_achieved = level
        cursor.execute('UPDATE users SET xp = ?, level = ? WHERE user_id = ?', (new_xp, level, user_id))
    else:
        cursor.execute('UPDATE users SET xp = ? WHERE user_id = ?', (new_xp, user_id))

    conn.commit()
    conn.close()
    return new_level_achieved

def get_leaderboard(limit=10):
    """Ruft die Bestenliste der Benutzer mit den meisten XP ab."""
    conn = sqlite3.connect('leveling.db')
    cursor = conn.cursor()
    cursor.execute('SELECT user_id, xp, level FROM users ORDER BY xp DESC LIMIT ?', (limit,))
    leaderboard = cursor.fetchall()
    conn.close()
    return leaderboard

def get_user_rank(user_id):
    """Ruft den Rang (XP und Level) eines Benutzers aus der Datenbank ab."""
    conn = sqlite3.connect('leveling.db')
    cursor = conn.cursor()
    cursor.execute('SELECT xp, level FROM users WHERE user_id = ?', (user_id,))
    user = cursor.fetchone()
    conn.close()
    return user