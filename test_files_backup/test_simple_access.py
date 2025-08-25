#!/usr/bin/env python3
"""
Test semplice per accedere al generatore
"""

import requests

def test_simple_access():
    """Test semplice di accesso"""
    base_url = "http://localhost:5000"
    
    print("🔍 TEST ACCESSO SEMPLICE")
    print("=" * 40)
    
    try:
        # Test accesso diretto al generatore
        print("1. Test accesso generatore senza login...")
        response = requests.get(f"{base_url}/generator", allow_redirects=False)
        print(f"   Status: {response.status_code}")
        if response.status_code == 302:
            print(f"   ✅ Redirect corretto a: {response.headers.get('Location', 'N/A')}")
        
        # Test login page
        print("\n2. Test pagina login...")
        response = requests.get(f"{base_url}/login")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print("   ✅ Pagina login accessibile")
        
        # Test con sessione e login
        print("\n3. Test login con sessione...")
        session = requests.Session()
        
        # Prima ottieni la pagina di login per eventuali CSRF token
        response = session.get(f"{base_url}/login")
        print(f"   GET login status: {response.status_code}")
        
        # Poi fai il POST di login
        login_data = {
            'username': 'demo',
            'password': 'demo123'
        }
        
        response = session.post(f"{base_url}/login", data=login_data, allow_redirects=False)
        print(f"   POST login status: {response.status_code}")
        
        if response.status_code == 302:
            print(f"   ✅ Login redirect a: {response.headers.get('Location', 'N/A')}")
            
            # Ora prova ad accedere al generatore
            response = session.get(f"{base_url}/generator")
            print(f"   Generatore status: {response.status_code}")
            
            if response.status_code == 200:
                print("   ✅ Generatore accessibile dopo login")
                
                # Verifica presenza sezione tornei compatta
                html = response.text
                if 'tournament-selector-container' in html:
                    print("   ✅ Sezione tornei compatta presente")
                if 'max-height: 400px' in html:
                    print("   ✅ Stili compatti applicati")
                if 'scorri per vedere tutti' in html:
                    print("   ✅ Indicazione scroll presente")
            else:
                print(f"   ❌ Generatore non accessibile: {response.status_code}")
        else:
            print(f"   ❌ Login fallito: {response.status_code}")
            print(f"   Response: {response.text[:200]}...")
        
        print(f"\n" + "=" * 40)
        print(f"🎯 TEST COMPLETATO")
        
    except Exception as e:
        print(f"❌ Errore: {e}")

if __name__ == "__main__":
    test_simple_access()