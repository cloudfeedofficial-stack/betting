#!/usr/bin/env python3
"""
Test manuale per aprire il browser e verificare il generatore
"""

import webbrowser
import time

def open_browser_test():
    """Apre il browser per test manuale"""
    print("🌐 APERTURA BROWSER PER TEST MANUALE")
    print("=" * 50)
    
    base_url = "http://localhost:5000"
    
    print(f"1. Aprendo homepage: {base_url}")
    webbrowser.open(base_url)
    
    time.sleep(2)
    
    print(f"2. Aprendo generatore: {base_url}/generator")
    webbrowser.open(f"{base_url}/generator")
    
    print("\n📋 ISTRUZIONI PER IL TEST MANUALE:")
    print("1. Verifica se il generatore richiede login")
    print("2. Se richiede login, usa: demo / demo123")
    print("3. Verifica se appaiono:")
    print("   - Lista tornei")
    print("   - Lista date")
    print("   - Parametri dinamici quando selezioni tipo schedina")
    print("4. Prova a selezionare 'Classica' e verifica i parametri")
    
    print(f"\n🔗 LINK UTILI:")
    print(f"   Homepage: {base_url}")
    print(f"   Login: {base_url}/login")
    print(f"   Generatore: {base_url}/generator")
    print(f"   Prezzi: {base_url}/pricing")

if __name__ == "__main__":
    open_browser_test()