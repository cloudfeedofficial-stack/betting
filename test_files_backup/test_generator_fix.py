#!/usr/bin/env python3
"""
Test specifico per verificare il problema del generatore
"""

import requests
import json

def test_generator_apis():
    """Test delle API del generatore"""
    base_url = "http://localhost:5000"
    
    print("🔧 TEST GENERATORE - VERIFICA PROBLEMI")
    print("=" * 50)
    
    try:
        # Test 1: API Tornei
        print("📋 Test 1: API Tornei")
        response = requests.get(f"{base_url}/api/tournaments")
        if response.status_code == 200:
            tournaments = response.json()
            print(f"✅ API Tornei OK: {len(tournaments)} tornei caricati")
            if len(tournaments) > 0:
                print(f"   Esempio: {tournaments[0]['code']} - {tournaments[0]['name']}")
        else:
            print(f"❌ API Tornei ERRORE: {response.status_code}")
            print(f"   Risposta: {response.text}")
        
        # Test 2: API Date
        print(f"\n📅 Test 2: API Date")
        response = requests.get(f"{base_url}/api/dates")
        if response.status_code == 200:
            dates = response.json()
            print(f"✅ API Date OK: {len(dates)} date disponibili")
            if len(dates) > 0:
                print(f"   Esempio: {dates[0]}")
        else:
            print(f"❌ API Date ERRORE: {response.status_code}")
            print(f"   Risposta: {response.text}")
        
        # Test 3: Accesso al generatore senza login
        print(f"\n🔐 Test 3: Accesso generatore senza login")
        response = requests.get(f"{base_url}/generator")
        if response.status_code == 302:
            print(f"✅ Redirect corretto (302) - richiede login")
        elif response.status_code == 200:
            print(f"⚠️ Generatore accessibile senza login")
        else:
            print(f"❌ Errore inaspettato: {response.status_code}")
        
        # Test 4: Login e accesso al generatore
        print(f"\n👤 Test 4: Login e accesso generatore")
        
        # Crea sessione per mantenere i cookie
        session = requests.Session()
        
        # Login con account demo
        login_data = {
            'username': 'demo',
            'password': 'demo123'
        }
        
        response = session.post(f"{base_url}/login", data=login_data)
        if response.status_code == 302:
            print(f"✅ Login demo OK")
            
            # Ora prova ad accedere al generatore
            response = session.get(f"{base_url}/generator")
            if response.status_code == 200:
                print(f"✅ Generatore accessibile dopo login")
                
                # Verifica che la pagina contenga gli elementi necessari
                html_content = response.text
                if 'tipoSchedina' in html_content:
                    print(f"✅ Select tipo schedina presente")
                else:
                    print(f"❌ Select tipo schedina MANCANTE")
                
                if 'tournamentSelector' in html_content:
                    print(f"✅ Container tornei presente")
                else:
                    print(f"❌ Container tornei MANCANTE")
                
                if 'dateSelector' in html_content:
                    print(f"✅ Container date presente")
                else:
                    print(f"❌ Container date MANCANTE")
                
                if 'parametriDinamici' in html_content:
                    print(f"✅ Container parametri dinamici presente")
                else:
                    print(f"❌ Container parametri dinamici MANCANTE")
                    
            else:
                print(f"❌ Generatore non accessibile: {response.status_code}")
        else:
            print(f"❌ Login demo fallito: {response.status_code}")
        
        print(f"\n" + "=" * 50)
        print(f"🎯 DIAGNOSI COMPLETATA")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
        print("   Assicurati che l'applicazione sia in esecuzione:")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")

if __name__ == "__main__":
    test_generator_apis()