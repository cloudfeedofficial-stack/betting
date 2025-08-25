# 🏆 Schedina Bot - Generatore Automatico di Schedine Calcio

Un'applicazione web avanzata che utilizza algoritmi intelligenti per generare schedine calcio personalizzate con sistema di autenticazione e crediti.

## ✨ Caratteristiche Principali

### 🎯 Generazione Schedine Intelligente
- **Algoritmi Avanzati**: Analisi statistica per ottimizzare le probabilità
- **Personalizzazione Completa**: Scegli tornei, quote, numero partite
- **Tipi Multipli**: Classica, Poker, Attendibile, Doppia, Tris, Bomba, Over/Under, Goal/NoGoal
- **Immagini HD**: Conversione automatica in immagini professionali

### 👤 Sistema Utenti Completo
- **Registrazione/Login**: Sistema sicuro con hash password
- **Crediti**: Sistema di crediti per l'utilizzo (1 credito = 1 schedina)
- **Tornei Salvati**: Memorizza le preferenze dell'utente
- **Cronologia**: Tracciamento delle transazioni

### 💰 Sistema Monetizzazione
- **Crediti di Benvenuto**: 10 crediti gratuiti alla registrazione
- **Piani Flessibili**: Base (50 crediti), Pro (200 crediti), Premium (500 crediti)
- **Simulazione Pagamenti**: Pronto per integrazione payment gateway

### 🎨 Interfaccia Moderna
- **Design Responsive**: Ottimizzato per desktop e mobile
- **Bootstrap 5**: UI moderna e professionale
- **Banner Personalizzati**: Upload e gestione banner custom
- **Animazioni**: Interfaccia fluida e coinvolgente

## 🚀 Installazione e Avvio

### Prerequisiti
```bash
Python 3.8+
pip (gestore pacchetti Python)
```

### 1. Clona il Repository
```bash
git clone <repository-url>
cd schedina-bot
```

### 2. Installa le Dipendenze
```bash
pip install -r requirements.txt
```

### 3. Avvia l'Applicazione
```bash
python app.py
```

### 4. Accedi all'Applicazione
Apri il browser e vai su: `http://localhost:5000`

## 📁 Struttura del Progetto

```
schedina-bot/
├── app.py                      # Applicazione Flask principale
├── database.py                 # Gestione database SQLite
├── schedina_generator.py       # Generazione immagini schedine
├── requirements.txt            # Dipendenze Python
├── schedina_bot.db            # Database SQLite (creato automaticamente)
├── output_finale.xlsx         # Dati partite e quote
├── static/                    # File statici
│   ├── banners/              # Banner personalizzati
│   ├── schedine/             # Immagini schedine generate
│   └── css/                  # Stili personalizzati
└── templates/                 # Template HTML
    ├── base.html             # Template base
    ├── home.html             # Homepage
    ├── generator.html        # Generatore schedine
    ├── pricing.html          # Pagina prezzi
    ├── login.html            # Pagina login
    └── register.html         # Pagina registrazione
```

## 🎮 Come Utilizzare

### 1. Registrazione
- Vai su `/register`
- Compila il form con i tuoi dati
- Ricevi 10 crediti gratuiti di benvenuto

### 2. Login
- Usa le tue credenziali o l'account demo:
  - **Username**: demo
  - **Password**: demo123

### 3. Genera Schedine
- Accedi al generatore (`/generator`)
- Scegli il tipo di schedina
- Personalizza i parametri
- Clicca "Genera Schedina" (consuma 1 credito)

### 4. Scarica Immagini
- Visualizza la schedina generata
- Clicca "Genera Immagine"
- Scarica l'immagine HD

### 5. Gestisci Crediti
- Visualizza i crediti rimanenti nella navbar
- Acquista crediti dalla pagina `/pricing`
- Monitora l'utilizzo

## 🛠️ Configurazione

### Database
Il database SQLite viene creato automaticamente al primo avvio. Include:
- **users**: Dati utenti e crediti
- **credit_transactions**: Cronologia transazioni
- **user_sessions**: Gestione sessioni (opzionale)

### Personalizzazione
- **Banner**: Carica banner personalizzati (800x120px consigliato)
- **Tornei**: Modifica `output_finale.xlsx` per aggiornare i dati
- **Stili**: Personalizza CSS in `templates/base.html`

## 🧪 Test

### Test Automatici
```bash
# Test database
python database.py

# Test API completa
python test_api_completa.py

# Test sistema completo
python test_complete_system.py
```

### Test Manuali
1. Registrazione nuovo utente
2. Login/Logout
3. Generazione schedine
4. Upload banner
5. Acquisto crediti (simulazione)

## 📊 Tipi di Schedina Supportati

| Tipo | Descrizione | Parametri |
|------|-------------|-----------|
| **Classica** | Schedina personalizzabile | Quote min/max, num partite |
| **Poker** | Esattamente 4 partite | Quote moderate |
| **Attendibile** | Quote basse, alta probabilità | Quote ≤ 1.3 |
| **Doppia** | Una singola partita | Quote 1.8-2.0 |
| **Tris** | 2-4 partite | Quote 2.8-3.0 |
| **Bomba** | Quote molto alte | Quote elevate, rischio alto |
| **Over/Under** | Scommesse sui goal | Over/Under 2.5 |
| **Goal/NoGoal** | Goal/NoGoal | Entrambe squadre segnano |

## 💳 Sistema Crediti

### Piani Disponibili
- **Base**: 50 crediti - €5 (€0.10/schedina)
- **Pro**: 200 crediti - €15 (€0.075/schedina) - *25% sconto*
- **Premium**: 500 crediti - €25 (€0.05/schedina) - *50% sconto*

### Utilizzo Crediti
- 1 credito = 1 schedina generata
- Crediti non scadono mai
- 10 crediti gratuiti alla registrazione

## 🔧 Sviluppo e Personalizzazione

### Aggiungere Nuovi Tipi di Schedina
1. Modifica `app.py` - aggiungi logica in `api_generate_schedina()`
2. Aggiorna `generator.html` - aggiungi opzione nel form
3. Implementa algoritmo di generazione

### Integrare Payment Gateway
1. Sostituisci `/api/add_credits` con vera integrazione
2. Aggiungi webhook per conferme pagamento
3. Implementa gestione errori pagamento

### Personalizzare UI
1. Modifica `templates/base.html` per layout
2. Aggiorna CSS per stili personalizzati
3. Cambia colori e branding

## 🚨 Sicurezza

- **Password Hash**: SHA-256 per sicurezza password
- **Protezione Route**: Decorator `@login_required`
- **Validazione Input**: Sanitizzazione dati utente
- **Session Management**: Gestione sicura sessioni Flask

## 📈 Monitoraggio

### Statistiche Disponibili
```python
from database import get_user_stats
stats = get_user_stats()
# Ritorna: utenti totali, crediti sistema, registrazioni oggi, transazioni oggi
```

### Log e Debug
- Flask debug mode per sviluppo
- Logging transazioni crediti
- Tracciamento errori generazione

## 🤝 Contribuire

1. Fork del repository
2. Crea branch feature (`git checkout -b feature/AmazingFeature`)
3. Commit modifiche (`git commit -m 'Add AmazingFeature'`)
4. Push branch (`git push origin feature/AmazingFeature`)
5. Apri Pull Request

## 📄 Licenza

Questo progetto è sotto licenza MIT. Vedi `LICENSE` per dettagli.

## 🆘 Supporto

### Problemi Comuni

**Errore "Crediti insufficienti"**
- Acquista crediti dalla pagina prezzi
- Verifica login corretto

**Errore caricamento dati**
- Verifica presenza `output_finale.xlsx`
- Controlla formato file Excel

**Problemi database**
- Elimina `schedina_bot.db` per reset
- Riavvia applicazione

### Contatti
- **Email**: info@schedinabot.com
- **Telefono**: +39 123 456 7890
- **Orari**: Lun-Ven 9:00-18:00

---

## 🎉 Changelog

### v2.0.0 (Attuale)
- ✅ Sistema autenticazione completo
- ✅ Gestione crediti e monetizzazione
- ✅ Homepage e pagina prezzi
- ✅ Banner personalizzati
- ✅ Protezione route
- ✅ Database SQLite integrato

### v1.0.0
- ✅ Generazione schedine base
- ✅ Immagini HD
- ✅ Interfaccia web
- ✅ Tipi schedina multipli

---

**Schedina Bot** - *Il futuro delle scommesse calcio è qui!* ⚽🤖