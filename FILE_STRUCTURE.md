# 📁 Struttura File del Progetto

## ✅ **FILE NECESSARI AL PROGRAMMA**

### 🐍 **File Python Principali**
- `app.py` - **Applicazione Flask principale** (ESSENZIALE)
- `database.py` - **Gestione database SQLite** (ESSENZIALE)
- `schedina_generator.py` - **Generatore di schedine** (ESSENZIALE)
- `improved_generation.py` - **Logica migliorata per le schedine** (ESSENZIALE)
- `tornei.py` - **Gestione tornei e partite** (ESSENZIALE)

### 🌐 **Template HTML**
- `templates/base.html` - **Template base** (ESSENZIALE)
- `templates/home.html` - **Homepage** (ESSENZIALE)
- `templates/login.html` - **Pagina login** (ESSENZIALE)
- `templates/register.html` - **Pagina registrazione** (ESSENZIALE)
- `templates/generator.html` - **Generatore schedine** (ESSENZIALE)
- `templates/pricing.html` - **Pagina prezzi** (ESSENZIALE)
- `templates/error.html` - **Pagina errori** (ESSENZIALE)

### 📊 **Database e Configurazione**
- `schedina_bot.db` - **Database SQLite** (ESSENZIALE)
- `requirements.txt` - **Dipendenze Python** (ESSENZIALE)
- `start.bat` - **Script di avvio Windows** (UTILE)

### 📁 **Cartelle Statiche**
- `static/schedine/` - **Immagini schedine generate** (ESSENZIALE)
- `static/banners/` - **Banner personalizzati** (ESSENZIALE)

## 📚 **FILE DI DOCUMENTAZIONE**
- `README.md` - **Documentazione principale** (UTILE)
- `GUIDA_DEBUG.md` - **Guida debug** (UTILE)
- `GUIDA_SCHEDINA_GRAFICA.md` - **Guida grafica** (UTILE)
- `NUOVE_FUNZIONALITA.md` - **Documentazione funzionalità** (UTILE)
- `FILE_STRUCTURE.md` - **Questo file** (UTILE)

## 🔧 **FILE DI ANALISI** (OPZIONALI)
- `analyze_data.py` - **Analisi dati** (OPZIONALE)
- `analyze_quotes.py` - **Analisi quote** (OPZIONALE)
- `output_finale.xlsx` - **Output analisi** (OPZIONALE)

## 🗂️ **CARTELLE DI BACKUP**
- `test_files_backup/` - **File di test spostati** (BACKUP)
- `__pycache__/` - **Cache Python** (AUTOMATICA)
- `.zencoder/` - **File IDE** (AUTOMATICA)

---

## 🚀 **PER AVVIARE IL PROGRAMMA**

### Metodo 1: Script Windows
```bash
start.bat
```

### Metodo 2: Comando diretto
```bash
python app.py
```

### Metodo 3: Con dipendenze
```bash
pip install -r requirements.txt
python app.py
```

---

## 🧹 **FILE RIMOSSI**

I seguenti **25 file di test** sono stati spostati in `test_files_backup/`:
- `test_*.py` - File di test e debug creati durante lo sviluppo

Questi file **NON sono necessari** per il funzionamento del programma e possono essere eliminati definitivamente se non servono per debug futuri.

---

## 📋 **RIEPILOGO**

✅ **File essenziali**: 5 Python + 7 HTML + database + requirements  
📚 **Documentazione**: 5 file MD  
🔧 **Opzionali**: 3 file di analisi  
🗂️ **Backup**: 25 file di test spostati  

**Totale file necessari**: ~15 file principali  
**Cartella ora pulita e organizzata!** 🎉