#!/usr/bin/env python3
"""
Test per verificare il JavaScript del generatore
"""

import requests
import re

def test_generator_javascript():
    """Test del JavaScript del generatore"""
    base_url = "http://localhost:5000"
    
    print("🔧 TEST JAVASCRIPT GENERATORE")
    print("=" * 50)
    
    try:
        # Crea sessione e fai login
        session = requests.Session()
        
        # Login con account demo
        login_data = {
            'username': 'demo',
            'password': 'demo123'
        }
        
        print("👤 Tentativo login...")
        response = session.post(f"{base_url}/login", data=login_data, allow_redirects=False)
        print(f"   Status login: {response.status_code}")
        
        if response.status_code == 302:
            print("✅ Login effettuato, redirect ricevuto")
        
        # Ora accedi al generatore
        print("\n🎯 Accesso al generatore...")
        response = session.get(f"{base_url}/generator")
        
        if response.status_code == 200:
            print("✅ Generatore accessibile")
            html_content = response.text
            
            # Verifica presenza elementi HTML
            print("\n📋 Verifica elementi HTML:")
            
            elements_to_check = [
                ('tipoSchedina', 'Select tipo schedina'),
                ('tournamentSelector', 'Container tornei'),
                ('dateSelector', 'Container date'),
                ('parametriDinamici', 'Container parametri dinamici'),
                ('loadTournaments', 'Funzione loadTournaments'),
                ('loadDates', 'Funzione loadDates'),
                ('updateParametriDinamici', 'Funzione updateParametriDinamici'),
                ('DOMContentLoaded', 'Event listener DOMContentLoaded')
            ]
            
            for element, description in elements_to_check:
                if element in html_content:
                    print(f"   ✅ {description}")
                else:
                    print(f"   ❌ {description} MANCANTE")
            
            # Verifica API endpoints nel JavaScript
            print("\n🔗 Verifica API endpoints:")
            api_endpoints = [
                '/api/tournaments',
                '/api/dates',
                '/api/generate_schedina'
            ]
            
            for endpoint in api_endpoints:
                if endpoint in html_content:
                    print(f"   ✅ {endpoint}")
                else:
                    print(f"   ❌ {endpoint} MANCANTE")
            
            # Verifica funzioni JavaScript specifiche
            print("\n⚙️ Verifica funzioni JavaScript:")
            js_functions = [
                'function loadTournaments',
                'function loadDates',
                'function updateParametriDinamici',
                'function renderTournaments',
                'function renderDates'
            ]
            
            for func in js_functions:
                if func in html_content:
                    print(f"   ✅ {func}")
                else:
                    print(f"   ❌ {func} MANCANTE")
            
            # Estrai e mostra parte del JavaScript per debug
            print("\n🔍 Estratto JavaScript (prime 500 caratteri):")
            js_match = re.search(r'<script[^>]*>(.*?)</script>', html_content, re.DOTALL)
            if js_match:
                js_content = js_match.group(1)[:500]
                print(f"   {js_content}...")
            else:
                print("   ❌ Nessun JavaScript trovato")
                
        else:
            print(f"❌ Generatore non accessibile: {response.status_code}")
            if response.status_code == 302:
                print(f"   Redirect a: {response.headers.get('Location', 'N/A')}")
        
        print(f"\n" + "=" * 50)
        print(f"🎯 TEST JAVASCRIPT COMPLETATO")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")

if __name__ == "__main__":
    test_generator_javascript()