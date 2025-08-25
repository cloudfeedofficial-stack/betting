from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for, session, flash
from werkzeug.utils import secure_filename
import pandas as pd
import random
import json
import os
from datetime import datetime, timedelta
import io
import csv
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from schedina_generator import create_schedina_image
from database import (
    init_database, create_user, verify_user, get_user_by_id, 
    consume_credit, update_user_tournaments, add_credits,
    get_user_tournaments, toggle_user_tournament
)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'static/banners'
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'  # Cambia in produzione!

# Estensioni permesse per i banner
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_all_possible_bets_simple(row):
    """Ottiene tutte le possibili scommesse da una partita (versione semplificata per app.py)"""
    # Definisce tutte le possibili scommesse con i loro nomi visualizzati
    bet_mappings = [
        ('1', '1'),           # Vittoria casa
        ('x', 'X'),           # Pareggio
        ('2', '2'),           # Vittoria ospite
        ('1x', '1X'),         # Casa o pareggio
        ('2x', '2X'),         # Ospite o pareggio
        ('12', '12'),         # Casa o ospite
        ('u1.5', 'U1.5'),     # Under 1.5 gol
        ('o1.5', 'O1.5'),     # Over 1.5 gol
        ('u2.5', 'U2.5'),     # Under 2.5 gol
        ('o2.5', 'O2.5'),     # Over 2.5 gol
        ('u3.5', 'U3.5'),     # Under 3.5 gol
        ('o3.5', 'O3.5'),     # Over 3.5 gol
        ('G', 'Goal'),        # Goal (entrambe segnano)
        ('NG', 'NG'),         # NoGoal (almeno una non segna)
        ('casaSI', 'Casa Gol'), # Casa segna
        ('casaNO', 'Casa NG'),  # Casa non segna
        ('ospiteSI', 'Ospite Gol'), # Ospite segna
        ('ospiteNO', 'Ospite NG')   # Ospite non segna
    ]
    
    available_bets = []
    
    for column_name, display_name in bet_mappings:
        if column_name in row.index:
            quota = convert_quota_to_float(row[column_name])
            if quota is not None and quota > 0:
                available_bets.append({
                    'column': column_name,
                    'display': display_name,
                    'quota': quota
                })
    
    return available_bets

# Carica i dati all'avvio dell'applicazione
def load_data():
    """Carica i dati dal file Excel e dal file tornei.py"""
    try:
        # Carica il file Excel
        df = pd.read_excel('output_finale.xlsx')
        
        # Carica i tornei dal file tornei.py
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from tornei import TORNEI
        tornei_dict = TORNEI
        
        return df, tornei_dict
    except Exception as e:
        print(f"Errore nel caricamento dei dati: {e}")
        return None, None

# Carica i dati globalmente
df_matches, tornei_dict = load_data()

# Inizializza il database
init_database()

# Crea utente demo se non esiste
try:
    create_user("Demo", "User", "demo", "demo@example.com", "demo123")
except:
    pass  # Utente già esistente

def login_required(f):
    """Decorator per richiedere il login"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Devi effettuare il login per accedere a questa pagina.', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def update_session_user():
    """Aggiorna i dati utente nella sessione"""
    if 'user_id' in session:
        user = get_user_by_id(session['user_id'])
        if user:
            session.update(user)
        else:
            session.clear()

def convert_time_to_string(time_decimal):
    """Converte un orario decimale in formato HH:MM"""
    if pd.isna(time_decimal) or time_decimal is None:
        return "00:00"
    
    try:
        # Converte il decimale in ore e minuti
        hours = int(time_decimal)
        minutes = int((time_decimal - hours) * 60)
        
        # Assicura il formato HH:MM
        return f"{hours:02d}:{minutes:02d}"
    except:
        return "00:00"

def convert_quota_to_float(quota_str):
    """Converte una quota da stringa con virgola a float"""
    if pd.isna(quota_str) or quota_str == '' or quota_str is None:
        return None
    try:
        if isinstance(quota_str, str):
            return float(quota_str.replace(',', '.'))
        return float(quota_str)
    except:
        return None

def get_available_tournaments():
    """Restituisce la lista dei tornei disponibili nei dati"""
    if df_matches is None:
        return []
    
    available_tournaments = df_matches['manifesto'].unique()
    tournament_list = []
    
    for tournament in available_tournaments:
        nome_completo = tornei_dict.get(tournament, tournament)
        tournament_list.append({
            'code': tournament,
            'name': nome_completo
        })
    
    return sorted(tournament_list, key=lambda x: x['name'])

def get_available_dates():
    """Restituisce la lista delle date disponibili nei dati"""
    if df_matches is None:
        return []
    
    # Converte le date in formato stringa per la visualizzazione
    dates = df_matches['data'].dropna().unique()
    date_list = []
    
    for date in dates:
        try:
            if pd.isna(date):
                continue
            
            # Converte la data in formato leggibile
            if isinstance(date, str):
                # Se è già una stringa, prova a parsarla
                try:
                    parsed_date = pd.to_datetime(date)
                    formatted_date = parsed_date.strftime('%Y-%m-%d')
                    display_date = parsed_date.strftime('%d/%m/%Y')
                except:
                    formatted_date = str(date)
                    display_date = str(date)
            else:
                # Se è un oggetto datetime
                formatted_date = pd.to_datetime(date).strftime('%Y-%m-%d')
                display_date = pd.to_datetime(date).strftime('%d/%m/%Y')
            
            date_list.append({
                'value': formatted_date,
                'display': display_date
            })
        except:
            continue
    
    # Rimuove duplicati e ordina
    unique_dates = []
    seen = set()
    for date_item in date_list:
        if date_item['value'] not in seen:
            seen.add(date_item['value'])
            unique_dates.append(date_item)
    
    return sorted(unique_dates, key=lambda x: x['value'])

def filter_matches_by_tournaments(selected_tournaments=None):
    """Filtra le partite in base ai tornei selezionati"""
    if df_matches is None:
        return pd.DataFrame()
    
    if selected_tournaments is None or len(selected_tournaments) == 0:
        return df_matches
    
    return df_matches[df_matches['manifesto'].isin(selected_tournaments)]

def filter_matches_by_dates(df, selected_dates=None):
    """Filtra le partite in base alle date selezionate"""
    if df.empty or selected_dates is None or len(selected_dates) == 0:
        return df
    
    # Converte le date selezionate in formato datetime per il confronto
    try:
        selected_dates_dt = [pd.to_datetime(date) for date in selected_dates]
        
        # Filtra le partite
        mask = df['data'].apply(lambda x: pd.to_datetime(x) in selected_dates_dt if pd.notna(x) else False)
        return df[mask]
    except:
        # Se c'è un errore nella conversione, restituisce il dataframe originale
        return df

def filter_matches(selected_tournaments=None, selected_dates=None):
    """Filtra le partite in base ai tornei e alle date selezionate"""
    if df_matches is None:
        return pd.DataFrame()
    
    # Prima filtra per tornei
    df_filtered = filter_matches_by_tournaments(selected_tournaments)
    
    # Poi filtra per date
    df_filtered = filter_matches_by_dates(df_filtered, selected_dates)
    
    return df_filtered

def generate_classica_schedina(df, quota_min, quota_max, min_partite=1, selected_tournaments=None, selected_dates=None):
    """Genera una schedina classica con approccio migliorato e debug"""
    from improved_generation import generate_classica_schedina_improved
    return generate_classica_schedina_improved(
        df, quota_min, quota_max, min_partite, selected_tournaments, selected_dates,
        filter_matches, convert_quota_to_float, tornei_dict, convert_time_to_string
    )

def generate_poker_schedina(df, selected_tournaments=None, selected_dates=None):
    """Genera una schedina Poker (4 partite, quota 3.6-4.4)"""
    return generate_fixed_matches_schedina(df, 4, 3.6, 4.4, selected_tournaments, selected_dates)

def generate_attendibile_schedina(df, quota_max, min_partite=1, selected_tournaments=None, selected_dates=None):
    """Genera una schedina Attendibile migliorata con debug"""
    from improved_generation import generate_attendibile_schedina_improved
    return generate_attendibile_schedina_improved(
        df, quota_max, min_partite, selected_tournaments, selected_dates,
        filter_matches, convert_quota_to_float, tornei_dict, convert_time_to_string
    )

def generate_fixed_matches_schedina(df, num_matches, quota_min, quota_max, selected_tournaments=None, selected_dates=None):
    """Genera una schedina con numero fisso di partite e range di quota usando TUTTE le possibili scommesse"""
    df_filtered = filter_matches(selected_tournaments, selected_dates)
    
    if df_filtered.empty:
        return None, "Nessuna partita disponibile per i tornei selezionati"
    
    # Filtra le partite con quote valide per TUTTE le possibili scommesse
    valid_matches = []
    for idx, row in df_filtered.iterrows():
        # Ottieni tutte le possibili scommesse per questa partita
        available_bets = get_all_possible_bets_simple(row)
        
        if available_bets:  # Se ci sono scommesse disponibili
            valid_matches.append({
                'index': idx,
                'data': row['data'],
                'orario': convert_time_to_string(row['orario']),
                'squadra1': row['squadra1'],
                'squadra2': row['squadra2'],
                'manifesto': row['manifesto'],
                'available_bets': available_bets
            })
    
    if len(valid_matches) < num_matches:
        return None, f"Non ci sono abbastanza partite disponibili (richieste: {num_matches}, disponibili: {len(valid_matches)})"
    
    max_attempts = 1000
    for attempt in range(max_attempts):
        # Seleziona partite casuali
        selected_matches = random.sample(valid_matches, num_matches)
        
        schedina = []
        quota_totale = 1.0
        
        for match in selected_matches:
            # Seleziona una scommessa casuale tra tutte quelle disponibili
            selected_bet = random.choice(match['available_bets'])
            
            schedina.append({
                'index': match['index'],
                'data': match['data'],
                'orario': match['orario'],
                'squadra1': match['squadra1'],
                'squadra2': match['squadra2'],
                'manifesto': match['manifesto'],
                'torneo_nome': tornei_dict.get(match['manifesto'], match['manifesto']),
                'risultato': selected_bet['display'],
                'quota': selected_bet['quota']
            })
            quota_totale *= selected_bet['quota']
        
        # Verifica se la quota totale è nel range desiderato
        if quota_min <= quota_totale <= quota_max:
            return schedina, quota_totale
    
    return None, f"Impossibile generare una schedina con {num_matches} partite nel range {quota_min}-{quota_max} dopo {max_attempts} tentativi"

def generate_over_under_schedina(df, max_matches, selected_tournaments=None, selected_dates=None):
    """Genera una schedina Over/Under"""
    df_filtered = filter_matches(selected_tournaments, selected_dates)
    
    if df_filtered.empty:
        return None, "Nessuna partita disponibile per i tornei selezionati"
    
    # Filtra le partite con quote over/under valide
    valid_matches = []
    for idx, row in df_filtered.iterrows():
        match_data = {
            'index': idx,
            'data': row['data'],
            'orario': convert_time_to_string(row['orario']),
            'squadra1': row['squadra1'],
            'squadra2': row['squadra2'],
            'manifesto': row['manifesto'],
            'opzioni': []
        }
        
        # Controlla tutte le opzioni over/under
        for col in ['u1.5', 'o1.5', 'u2.5', 'o2.5', 'u3.5', 'o3.5']:
            quota = convert_quota_to_float(row[col])
            if quota is not None:
                match_data['opzioni'].append((col, quota))
        
        if match_data['opzioni']:
            valid_matches.append(match_data)
    
    if not valid_matches:
        return None, "Nessuna partita con quote Over/Under trovata"
    
    # Seleziona partite casuali (fino al massimo specificato)
    num_matches = min(max_matches, len(valid_matches))
    selected_matches = random.sample(valid_matches, num_matches)
    
    schedina = []
    quota_totale = 1.0
    
    for match in selected_matches:
        # Seleziona una quota casuale tra quelle disponibili
        tipo_scommessa, quota_scelta = random.choice(match['opzioni'])
        
        schedina.append({
            'index': match['index'],
            'data': match['data'],
            'orario': match['orario'],
            'squadra1': match['squadra1'],
            'squadra2': match['squadra2'],
            'manifesto': match['manifesto'],
            'torneo_nome': tornei_dict.get(match['manifesto'], match['manifesto']),
            'risultato': tipo_scommessa.upper(),
            'quota': quota_scelta
        })
        quota_totale *= quota_scelta
    
    return schedina, quota_totale

def generate_goal_nogoal_schedina(df, max_matches, selected_tournaments=None, selected_dates=None):
    """Genera una schedina Goal/NoGoal"""
    df_filtered = filter_matches(selected_tournaments, selected_dates)
    
    if df_filtered.empty:
        return None, "Nessuna partita disponibile per i tornei selezionati"
    
    # Filtra le partite con quote Goal/NoGoal valide
    valid_matches = []
    for idx, row in df_filtered.iterrows():
        quota_g = convert_quota_to_float(row['G'])
        quota_ng = convert_quota_to_float(row['NG'])
        
        if quota_g is not None or quota_ng is not None:
            match_data = {
                'index': idx,
                'data': row['data'],
                'orario': convert_time_to_string(row['orario']),
                'squadra1': row['squadra1'],
                'squadra2': row['squadra2'],
                'manifesto': row['manifesto'],
                'opzioni': []
            }
            
            if quota_g is not None:
                match_data['opzioni'].append(('G', quota_g))
            if quota_ng is not None:
                match_data['opzioni'].append(('NG', quota_ng))
            
            valid_matches.append(match_data)
    
    if not valid_matches:
        return None, "Nessuna partita con quote Goal/NoGoal trovata"
    
    # Seleziona partite casuali (fino al massimo specificato)
    num_matches = min(max_matches, len(valid_matches))
    selected_matches = random.sample(valid_matches, num_matches)
    
    schedina = []
    quota_totale = 1.0
    
    for match in selected_matches:
        # Seleziona una quota casuale tra quelle disponibili
        risultato, quota_scelta = random.choice(match['opzioni'])
        
        schedina.append({
            'index': match['index'],
            'data': match['data'],
            'orario': match['orario'],
            'squadra1': match['squadra1'],
            'squadra2': match['squadra2'],
            'manifesto': match['manifesto'],
            'torneo_nome': tornei_dict.get(match['manifesto'], match['manifesto']),
            'risultato': risultato,
            'quota': quota_scelta
        })
        quota_totale *= quota_scelta
    
    return schedina, quota_totale

@app.route('/')
def home():
    """Pagina home"""
    return render_template('home.html')

@app.route('/generator')
@login_required
def generator():
    """Pagina generatore schedine (richiede login)"""
    update_session_user()
    if df_matches is None:
        return render_template('error.html', 
                             error="Errore nel caricamento dei dati. Verificare che il file output_finale.xlsx sia presente.")
    
    tournaments = get_available_tournaments()
    dates = get_available_dates()
    return render_template('generator.html', tournaments=tournaments, dates=dates)

@app.route('/pricing')
def pricing():
    """Pagina prezzi"""
    return render_template('pricing.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Pagina login"""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = verify_user(username, password)
        if user:
            session.update(user)
            flash(f'Benvenuto, {user["nome"]}!', 'success')
            return redirect(url_for('generator'))
        else:
            flash('Username o password non corretti.', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Pagina registrazione"""
    if request.method == 'POST':
        nome = request.form['nome']
        cognome = request.form['cognome']
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        
        success, message = create_user(nome, cognome, username, email, password)
        if success:
            flash(message, 'success')
            return redirect(url_for('login'))
        else:
            flash(message, 'error')
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    """Logout utente"""
    session.clear()
    flash('Logout effettuato con successo.', 'success')
    return redirect(url_for('home'))

@app.route('/api/tournaments')
def api_tournaments():
    """API per ottenere la lista dei tornei"""
    tournaments = get_available_tournaments()
    return jsonify(tournaments)

@app.route('/api/dates')
def api_dates():
    """API per ottenere la lista delle date"""
    dates = get_available_dates()
    return jsonify(dates)

@app.route('/api/generate_schedina', methods=['POST'])
@login_required
def api_generate_schedina():
    """API per generare una schedina (richiede login e crediti)"""
    try:
        # Verifica crediti
        if session.get('crediti', 0) < 1:
            return jsonify({'error': 'Crediti insufficienti. Acquista crediti per continuare.'}), 400
        
        data = request.json
        tipo_schedina = data.get('tipo_schedina')
        selected_tournaments = data.get('selected_tournaments', [])
        selected_dates = data.get('selected_dates', [])
        
        # Salva i tornei selezionati per l'utente
        if selected_tournaments:
            update_user_tournaments(session['user_id'], selected_tournaments)
        
        if tipo_schedina == 'classica':
            quota_min = float(data.get('quota_min', 2.0))
            quota_max = float(data.get('quota_max', 10.0))
            min_partite = int(data.get('min_partite', 1))
            schedina, quota_totale = generate_classica_schedina(df_matches, quota_min, quota_max, min_partite, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'poker':
            schedina, quota_totale = generate_poker_schedina(df_matches, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'attendibile':
            quota_max = float(data.get('quota_max', 3.0))
            min_partite = int(data.get('min_partite', 1))
            schedina, quota_totale = generate_attendibile_schedina(df_matches, quota_max, min_partite, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'doppia':
            schedina, quota_totale = generate_fixed_matches_schedina(df_matches, 1, 1.8, 2.0, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'tris':
            schedina, quota_totale = generate_fixed_matches_schedina(df_matches, random.randint(2, 4), 2.8, 3.0, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'bomba':
            quota_min = float(data.get('quota_min', 5.0))
            num_min_partite = int(data.get('num_min_partite', 3))
            schedina, quota_totale = generate_classica_schedina(df_matches, quota_min, quota_min * 2, num_min_partite, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'over_under':
            max_matches = int(data.get('max_matches', 5))
            schedina, quota_totale = generate_over_under_schedina(df_matches, max_matches, selected_tournaments, selected_dates)
        
        elif tipo_schedina == 'goal_nogoal':
            max_matches = int(data.get('max_matches', 5))
            schedina, quota_totale = generate_goal_nogoal_schedina(df_matches, max_matches, selected_tournaments, selected_dates)
        
        else:
            return jsonify({'error': 'Tipo di schedina non riconosciuto'}), 400
        
        if schedina is None:
            return jsonify({'error': quota_totale}), 400
        
        # Consuma 1 credito
        success, message = consume_credit(session['user_id'], f"Generazione schedina {tipo_schedina}")
        if not success:
            return jsonify({'error': message}), 400
        
        # Aggiorna crediti in sessione
        update_session_user()
        
        return jsonify({
            'schedina': schedina,
            'quota_totale': round(quota_totale, 2),
            'num_partite': len(schedina),
            'crediti_rimanenti': session.get('crediti', 0)
        })
    
    except Exception as e:
        return jsonify({'error': f'Errore nella generazione della schedina: {str(e)}'}), 500

@app.route('/api/add_credits', methods=['POST'])
@login_required
def api_add_credits():
    """API per aggiungere crediti (simulazione acquisto)"""
    try:
        data = request.json
        credits = int(data.get('credits', 0))
        price = float(data.get('price', 0))
        
        if credits <= 0:
            return jsonify({'success': False, 'message': 'Numero di crediti non valido'}), 400
        
        # In produzione qui ci sarebbe l'integrazione con il payment gateway
        # Per ora simuliamo l'acquisto
        success, message = add_credits(session['user_id'], credits, f"Acquisto {credits} crediti (€{price})")
        
        if success:
            update_session_user()
            return jsonify({
                'success': True, 
                'message': message,
                'new_credits': session.get('crediti', 0)
            })
        else:
            return jsonify({'success': False, 'message': message}), 400
            
    except Exception as e:
        return jsonify({'success': False, 'message': f'Errore: {str(e)}'}), 500

@app.route('/api/generate_image', methods=['POST'])
def api_generate_image():
    """Genera un'immagine grafica della schedina"""
    try:
        data = request.json
        schedina = data.get('schedina', [])
        quota_totale = data.get('quota_totale', 0)
        header_type = data.get('header_type', 'standard')  # 'standard' o 'personalizzato'
        custom_banner = data.get('custom_banner', None)  # percorso del banner personalizzato
        
        if not schedina:
            return jsonify({'error': 'Nessuna schedina fornita'}), 400
        
        # Genera l'immagine e ottieni il percorso del file
        banner_path = None
        if header_type == 'personalizzato' and custom_banner:
            banner_path = custom_banner
        
        image_path = create_schedina_image(schedina, quota_totale, save_file=True, custom_banner=banner_path)
        
        # Restituisci il percorso relativo per l'accesso web
        web_path = image_path.replace('\\', '/')
        
        return jsonify({
            'success': True,
            'image_path': web_path,
            'message': 'Schedina grafica generata con successo!'
        })
    
    except Exception as e:
        return jsonify({'error': f'Errore nella generazione dell\'immagine: {str(e)}'}), 500

@app.route('/api/upload_banner', methods=['POST'])
def api_upload_banner():
    """Upload di un banner personalizzato"""
    try:
        if 'banner' not in request.files:
            return jsonify({'error': 'Nessun file selezionato'}), 400
        
        file = request.files['banner']
        if file.filename == '':
            return jsonify({'error': 'Nessun file selezionato'}), 400
        
        if file and allowed_file(file.filename):
            # Crea la directory se non esiste
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            # Nome file sicuro con timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"banner_{timestamp}_{secure_filename(file.filename)}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            
            # Salva il file
            file.save(filepath)
            
            # Verifica dimensioni dell'immagine
            try:
                from PIL import Image
                with Image.open(filepath) as img:
                    width, height = img.size
                    
                    # Suggerimenti per le dimensioni
                    recommended_width = 800
                    recommended_height = 120
                    
                    suggestions = []
                    if width < 600:
                        suggestions.append("Larghezza consigliata: almeno 600px")
                    if height > 150:
                        suggestions.append("Altezza consigliata: massimo 150px")
                    if width / height < 4:
                        suggestions.append("Rapporto consigliato: almeno 4:1 (larghezza:altezza)")
                    
                    return jsonify({
                        'success': True,
                        'banner_path': filepath.replace('\\', '/'),
                        'filename': filename,
                        'dimensions': {'width': width, 'height': height},
                        'suggestions': suggestions,
                        'message': 'Banner caricato con successo!'
                    })
            except Exception as img_error:
                # Rimuovi il file se non è un'immagine valida
                os.remove(filepath)
                return jsonify({'error': 'File non è un\'immagine valida'}), 400
        else:
            return jsonify({'error': 'Tipo di file non supportato. Usa PNG, JPG, JPEG o GIF'}), 400
    
    except Exception as e:
        return jsonify({'error': f'Errore nell\'upload: {str(e)}'}), 500

@app.route('/api/export_csv', methods=['POST'])
def api_export_csv():
    """Esporta la schedina in formato CSV"""
    try:
        data = request.json
        schedina = data.get('schedina', [])
        quota_totale = data.get('quota_totale', 0)
        
        # Crea il CSV in memoria
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow(['Data', 'Orario', 'Squadra Casa', 'Squadra Trasferta', 'Torneo', 'Risultato', 'Quota'])
        
        # Dati
        for match in schedina:
            writer.writerow([
                match['data'],
                match['orario'],
                match['squadra1'],
                match['squadra2'],
                match['torneo_nome'],
                match['risultato'],
                match['quota']
            ])
        
        # Riga totale
        writer.writerow(['', '', '', '', '', 'QUOTA TOTALE:', quota_totale])
        
        # Prepara il file per il download
        output.seek(0)
        
        return jsonify({
            'csv_data': output.getvalue(),
            'filename': f'schedina_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        })
    
    except Exception as e:
        return jsonify({'error': f'Errore nell\'esportazione CSV: {str(e)}'}), 500

@app.route('/api/get_user_tournaments', methods=['GET'])
@login_required
def api_get_user_tournaments():
    """API per recuperare le selezioni tornei dell'utente"""
    try:
        selected_tournaments = get_user_tournaments(session['user_id'])
        return jsonify({
            'success': True,
            'selected_tournaments': selected_tournaments
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/save_user_tournaments', methods=['POST'])
@login_required
def api_save_user_tournaments():
    """API per salvare le selezioni tornei dell'utente"""
    try:
        data = request.json
        selected_tournaments = data.get('selected_tournaments', [])
        
        success, message = update_user_tournaments(session['user_id'], selected_tournaments)
        
        return jsonify({
            'success': success,
            'message': message
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/toggle_tournament', methods=['POST'])
@login_required
def api_toggle_tournament():
    """API per attivare/disattivare un singolo torneo"""
    try:
        data = request.json
        tournament_code = data.get('tournament_code')
        is_selected = data.get('is_selected', True)
        
        if not tournament_code:
            return jsonify({'success': False, 'error': 'Codice torneo mancante'}), 400
        
        success, message = toggle_user_tournament(session['user_id'], tournament_code, is_selected)
        
        return jsonify({
            'success': success,
            'message': message
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get_current_credits', methods=['GET'])
@login_required
def api_get_current_credits():
    """API per ottenere i crediti attuali dell'utente"""
    try:
        # Aggiorna i dati dalla sessione
        update_session_user()
        return jsonify({
            'success': True,
            'crediti': session.get('crediti', 0)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    if df_matches is None:
        print("ERRORE: Impossibile caricare i dati. Verificare che i file output_finale.xlsx e tornei.py siano presenti.")
    else:
        print(f"Dati caricati correttamente: {len(df_matches)} partite, {len(tornei_dict)} tornei")
        app.run(debug=True, host='0.0.0.0', port=5000)