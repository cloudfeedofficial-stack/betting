#!/usr/bin/env python3
"""
Test registrazione con nuovi crediti di benvenuto (2 crediti)
"""

import requests
import random
import string

def test_new_registration():
    """Test registrazione con 2 crediti di benvenuto"""
    base_url = "http://localhost:5000"
    
    print("🎁 TEST REGISTRAZIONE - 2 CREDITI DI BENVENUTO")
    print("=" * 60)
    
    try:
        # Genera username casuale
        random_suffix = ''.join(random.choices(string.digits, k=4))
        username = f"newuser_{random_suffix}"
        
        # Dati registrazione
        registration_data = {
            'nome': 'Nuovo',
            'cognome': 'Utente',
            'username': username,
            'email': f'{username}@test.com',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        
        print(f"👤 Registrazione nuovo utente: {username}")
        
        # Registrazione
        response = requests.post(f"{base_url}/register", data=registration_data)
        
        if response.status_code == 302:
            print("✅ Registrazione completata con redirect")
            
            # Login per verificare crediti
            session = requests.Session()
            login_data = {
                'username': username,
                'password': 'password123'
            }
            
            response = session.post(f"{base_url}/login", data=login_data)
            if response.status_code == 302:
                print("✅ Login effettuato")
                
                # Accedi al generatore per vedere i crediti
                response = session.get(f"{base_url}/generator")
                if response.status_code == 200:
                    html_content = response.text
                    
                    # Cerca i crediti nella navbar
                    if 'Crediti:' in html_content:
                        # Estrai il numero di crediti
                        import re
                        credits_match = re.search(r'Crediti:\s*(\d+)', html_content)
                        if credits_match:
                            credits = int(credits_match.group(1))
                            print(f"💳 Crediti trovati: {credits}")
                            
                            if credits == 2:
                                print("✅ PERFETTO! Utente ha ricevuto 2 crediti di benvenuto")
                            else:
                                print(f"❌ ERRORE! Utente ha {credits} crediti invece di 2")
                        else:
                            print("❌ Non riesco a trovare il numero di crediti")
                    else:
                        print("❌ Informazioni crediti non trovate nella pagina")
                else:
                    print(f"❌ Errore accesso generatore: {response.status_code}")
            else:
                print(f"❌ Errore login: {response.status_code}")
        else:
            print(f"❌ Errore registrazione: {response.status_code}")
            print(f"   Risposta: {response.text[:200]}...")
        
        print(f"\n" + "=" * 60)
        print(f"🎯 TEST REGISTRAZIONE COMPLETATO")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")

if __name__ == "__main__":
    test_new_registration()