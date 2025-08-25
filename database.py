#!/usr/bin/env python3
"""
Modulo per la gestione del database SQLite
"""

import sqlite3
import hashlib
import json
from datetime import datetime
import os

DATABASE_PATH = 'schedina_bot.db'

def get_db_connection():
    """Crea una connessione al database"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # Per accedere alle colonne per nome
    return conn

def init_database():
    """Inizializza il database creando le tabelle necessarie"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Tabella utenti
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cognome TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            crediti INTEGER DEFAULT 2,
            tornei_preferiti TEXT DEFAULT '[]',
            data_registrazione DATETIME DEFAULT CURRENT_TIMESTAMP,
            ultimo_accesso DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Aggiungi colonna tornei_preferiti se non esiste (per database esistenti)
    try:
        cursor.execute('ALTER TABLE users ADD COLUMN tornei_preferiti TEXT DEFAULT "[]"')
    except sqlite3.OperationalError:
        pass  # Colonna già esistente
    
    # Tabella transazioni crediti
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS credit_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            tipo TEXT NOT NULL,  -- 'add' o 'consume'
            quantita INTEGER NOT NULL,
            descrizione TEXT,
            data_transazione DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Tabella sessioni (opzionale, per gestire sessioni persistenti)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            session_token TEXT UNIQUE NOT NULL,
            data_creazione DATETIME DEFAULT CURRENT_TIMESTAMP,
            data_scadenza DATETIME NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Tabella per le selezioni tornei degli utenti
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_tournament_selections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            tournament_code TEXT NOT NULL,
            is_selected BOOLEAN DEFAULT 1,
            last_updated DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            UNIQUE(user_id, tournament_code)
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Database inizializzato correttamente")

def hash_password(password):
    """Crea un hash sicuro della password"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(nome, cognome, username, email, password):
    """Crea un nuovo utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verifica se username o email esistono già
        cursor.execute('SELECT id FROM users WHERE username = ? OR email = ?', (username, email))
        if cursor.fetchone():
            return False, "Username o email già esistenti"
        
        # Crea l'utente
        password_hash = hash_password(password)
        cursor.execute('''
            INSERT INTO users (nome, cognome, username, email, password_hash, crediti)
            VALUES (?, ?, ?, ?, ?, 2)
        ''', (nome, cognome, username, email, password_hash))
        
        user_id = cursor.lastrowid
        
        # Aggiungi transazione per crediti di benvenuto
        cursor.execute('''
            INSERT INTO credit_transactions (user_id, tipo, quantita, descrizione)
            VALUES (?, 'add', 2, 'Crediti di benvenuto')
        ''', (user_id,))
        
        conn.commit()
        conn.close()
        
        return True, f"Utente {username} registrato con successo! Hai ricevuto 2 crediti di benvenuto."
        
    except Exception as e:
        return False, f"Errore nella registrazione: {str(e)}"

def verify_user(username, password):
    """Verifica le credenziali dell'utente e restituisce i dati se valide"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        cursor.execute('''
            SELECT id, nome, cognome, username, email, crediti, tornei_preferiti
            FROM users 
            WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        user = cursor.fetchone()
        if user:
            # Aggiorna ultimo accesso
            cursor.execute('UPDATE users SET ultimo_accesso = CURRENT_TIMESTAMP WHERE id = ?', (user['id'],))
            conn.commit()
            
            # Converte tornei_preferiti da JSON
            tornei_preferiti = json.loads(user['tornei_preferiti']) if user['tornei_preferiti'] else []
            
            user_data = {
                'user_id': user['id'],
                'nome': user['nome'],
                'cognome': user['cognome'],
                'username': user['username'],
                'email': user['email'],
                'crediti': user['crediti'],
                'tornei_preferiti': tornei_preferiti
            }
            
            conn.close()
            return user_data
        
        conn.close()
        return None
        
    except Exception as e:
        print(f"Errore nella verifica utente: {e}")
        return None

def get_user_by_id(user_id):
    """Ottiene i dati dell'utente per ID"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, nome, cognome, username, email, crediti, tornei_preferiti
            FROM users 
            WHERE id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        if user:
            tornei_preferiti = json.loads(user['tornei_preferiti']) if user['tornei_preferiti'] else []
            
            user_data = {
                'user_id': user['id'],
                'nome': user['nome'],
                'cognome': user['cognome'],
                'username': user['username'],
                'email': user['email'],
                'crediti': user['crediti'],
                'tornei_preferiti': tornei_preferiti
            }
            
            conn.close()
            return user_data
        
        conn.close()
        return None
        
    except Exception as e:
        print(f"Errore nel recupero utente: {e}")
        return None

def consume_credit(user_id, descrizione="Generazione schedina"):
    """Consuma 1 credito dall'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verifica crediti disponibili
        cursor.execute('SELECT crediti FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        
        if not user:
            return False, "Utente non trovato"
        
        if user['crediti'] < 1:
            return False, "Crediti insufficienti"
        
        # Consuma il credito
        cursor.execute('UPDATE users SET crediti = crediti - 1 WHERE id = ?', (user_id,))
        
        # Registra la transazione
        cursor.execute('''
            INSERT INTO credit_transactions (user_id, tipo, quantita, descrizione)
            VALUES (?, 'consume', 1, ?)
        ''', (user_id, descrizione))
        
        conn.commit()
        conn.close()
        
        return True, "Credito consumato con successo"
        
    except Exception as e:
        return False, f"Errore nel consumo credito: {str(e)}"

def add_credits(user_id, quantita, descrizione="Acquisto crediti"):
    """Aggiunge crediti all'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Verifica che l'utente esista
        cursor.execute('SELECT id FROM users WHERE id = ?', (user_id,))
        if not cursor.fetchone():
            return False, "Utente non trovato"
        
        # Aggiungi crediti
        cursor.execute('UPDATE users SET crediti = crediti + ? WHERE id = ?', (quantita, user_id))
        
        # Registra la transazione
        cursor.execute('''
            INSERT INTO credit_transactions (user_id, tipo, quantita, descrizione)
            VALUES (?, 'add', ?, ?)
        ''', (user_id, quantita, descrizione))
        
        conn.commit()
        conn.close()
        
        return True, f"Aggiunti {quantita} crediti con successo!"
        
    except Exception as e:
        return False, f"Errore nell'aggiunta crediti: {str(e)}"

def update_user_tournaments(user_id, tornei_list):
    """Aggiorna i tornei preferiti dell'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        tornei_json = json.dumps(tornei_list)
        cursor.execute('UPDATE users SET tornei_preferiti = ? WHERE id = ?', (tornei_json, user_id))
        
        conn.commit()
        conn.close()
        
        return True
        
    except Exception as e:
        print(f"Errore nell'aggiornamento tornei: {e}")
        return False

def get_user_credit_history(user_id, limit=50):
    """Ottiene la cronologia dei crediti dell'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT tipo, quantita, descrizione, data_transazione
            FROM credit_transactions 
            WHERE user_id = ?
            ORDER BY data_transazione DESC
            LIMIT ?
        ''', (user_id, limit))
        
        transactions = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in transactions]
        
    except Exception as e:
        print(f"Errore nel recupero cronologia: {e}")
        return []

def get_user_stats():
    """Ottiene statistiche generali degli utenti (per admin)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Numero totale utenti
        cursor.execute('SELECT COUNT(*) as total_users FROM users')
        total_users = cursor.fetchone()['total_users']
        
        # Crediti totali nel sistema
        cursor.execute('SELECT SUM(crediti) as total_credits FROM users')
        total_credits = cursor.fetchone()['total_credits'] or 0
        
        # Utenti registrati oggi
        cursor.execute('''
            SELECT COUNT(*) as today_registrations 
            FROM users 
            WHERE DATE(data_registrazione) = DATE('now')
        ''')
        today_registrations = cursor.fetchone()['today_registrations']
        
        # Transazioni oggi
        cursor.execute('''
            SELECT COUNT(*) as today_transactions 
            FROM credit_transactions 
            WHERE DATE(data_transazione) = DATE('now')
        ''')
        today_transactions = cursor.fetchone()['today_transactions']
        
        conn.close()
        
        return {
            'total_users': total_users,
            'total_credits': total_credits,
            'today_registrations': today_registrations,
            'today_transactions': today_transactions
        }
        
    except Exception as e:
        print(f"Errore nel recupero statistiche: {e}")
        return None

def update_user_tournaments(user_id, selected_tournaments):
    """Aggiorna le selezioni tornei dell'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Prima cancella tutte le selezioni esistenti per questo utente
        cursor.execute('DELETE FROM user_tournament_selections WHERE user_id = ?', (user_id,))
        
        # Inserisci le nuove selezioni
        for tournament_code in selected_tournaments:
            cursor.execute('''
                INSERT INTO user_tournament_selections (user_id, tournament_code, is_selected)
                VALUES (?, ?, 1)
            ''', (user_id, tournament_code))
        
        conn.commit()
        conn.close()
        
        return True, "Selezioni tornei aggiornate con successo"
        
    except Exception as e:
        return False, f"Errore nell'aggiornamento selezioni tornei: {str(e)}"

def get_user_tournaments(user_id):
    """Recupera le selezioni tornei dell'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT tournament_code 
            FROM user_tournament_selections 
            WHERE user_id = ? AND is_selected = 1
        ''', (user_id,))
        
        tournaments = [row['tournament_code'] for row in cursor.fetchall()]
        
        conn.close()
        
        return tournaments
        
    except Exception as e:
        print(f"Errore nel recupero selezioni tornei: {e}")
        return []

def toggle_user_tournament(user_id, tournament_code, is_selected):
    """Attiva/disattiva un singolo torneo per l'utente"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Inserisci o aggiorna la selezione
        cursor.execute('''
            INSERT OR REPLACE INTO user_tournament_selections 
            (user_id, tournament_code, is_selected, last_updated)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, tournament_code, is_selected))
        
        conn.commit()
        conn.close()
        
        return True, "Selezione torneo aggiornata"
        
    except Exception as e:
        return False, f"Errore nell'aggiornamento selezione torneo: {str(e)}"

if __name__ == "__main__":
    # Test del database
    print("🧪 Test del database...")
    init_database()
    
    # Test creazione utente
    success, message = create_user("Test", "User", "testuser", "test@example.com", "password123")
    print(f"Creazione utente: {message}")
    
    # Test login
    user = verify_user("testuser", "password123")
    if user:
        print(f"Login riuscito: {user['nome']} {user['cognome']} - Crediti: {user['crediti']}")
        
        # Test consumo credito
        success, message = consume_credit(user['user_id'], "Test schedina")
        print(f"Consumo credito: {message}")
        
        # Test aggiunta crediti
        success, message = add_credits(user['user_id'], 5, "Test acquisto")
        print(f"Aggiunta crediti: {message}")
        
        # Verifica crediti finali
        updated_user = get_user_by_id(user['user_id'])
        print(f"Crediti finali: {updated_user['crediti']}")
    
    print("✅ Test completato!")