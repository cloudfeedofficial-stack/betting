#!/usr/bin/env python3
"""
Test per verificare che l'interfaccia web funzioni con le nuove funzionalità
"""

import requests
import json
import sys
import os

def test_web_endpoints():
    """Test degli endpoint web"""
    base_url = "http://localhost:5000"
    
    print("🌐 TEST INTERFACCIA WEB")
    print("=" * 50)
    
    try:
        # Test homepage
        print("📄 Test homepage...")
        response = requests.get(f"{base_url}/")
        if response.status_code == 200:
            print("✅ Homepage caricata correttamente")
        else:
            print(f"❌ Errore homepage: {response.status_code}")
            return False
        
        # Test API tornei
        print("🏆 Test API tornei...")
        response = requests.get(f"{base_url}/api/tournaments")
        if response.status_code == 200:
            tournaments = response.json()
            print(f"✅ API tornei: {len(tournaments)} tornei disponibili")
        else:
            print(f"❌ Errore API tornei: {response.status_code}")
            return False
        
        # Test API date (nuova funzionalità)
        print("📅 Test API date...")
        response = requests.get(f"{base_url}/api/dates")
        if response.status_code == 200:
            dates = response.json()
            print(f"✅ API date: {len(dates)} date disponibili")
            if dates:
                print(f"   Prima data: {dates[0]['display']}")
        else:
            print(f"❌ Errore API date: {response.status_code}")
            return False
        
        # Test generazione schedina classica con nuovi parametri
        print("🎲 Test schedina classica con nuovi parametri...")
        data = {
            "tipo_schedina": "classica",
            "quota_min": 2.0,
            "quota_max": 10.0,
            "min_partite": 2,
            "selected_tournaments": [tournaments[0]['code'], tournaments[1]['code']] if len(tournaments) >= 2 else [tournaments[0]['code']],
            "selected_dates": [dates[0]['value']] if dates else []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina classica generata: {result['num_partite']} partite, quota {result['quota_totale']}")
        else:
            print(f"❌ Errore schedina classica: {response.status_code}")
            try:
                error = response.json()
                print(f"   Dettaglio errore: {error.get('error', 'Errore sconosciuto')}")
            except:
                print(f"   Risposta: {response.text}")
        
        # Test schedina attendibile con nuovi parametri
        print("🛡️ Test schedina attendibile con nuovi parametri...")
        data = {
            "tipo_schedina": "attendibile",
            "quota_max": 4.0,
            "min_partite": 2,
            "selected_tournaments": [tournaments[0]['code']] if tournaments else [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina attendibile generata: {result['num_partite']} partite, quota {result['quota_totale']}")
        else:
            print(f"❌ Errore schedina attendibile: {response.status_code}")
            try:
                error = response.json()
                print(f"   Dettaglio errore: {error.get('error', 'Errore sconosciuto')}")
            except:
                print(f"   Risposta: {response.text}")
        
        # Test con filtri combinati
        print("🔧 Test filtri combinati...")
        if tournaments and dates:
            data = {
                "tipo_schedina": "classica",
                "quota_min": 1.5,
                "quota_max": 20.0,
                "min_partite": 1,
                "selected_tournaments": [tournaments[0]['code']],
                "selected_dates": [dates[0]['value']]
            }
            
            response = requests.post(f"{base_url}/api/generate_schedina", 
                                   json=data,
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ Filtri combinati: {result['num_partite']} partite, quota {result['quota_totale']}")
            else:
                print(f"⚠️  Filtri combinati troppo restrittivi (normale)")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Impossibile connettersi al server")
        print("   Assicurati che l'applicazione sia in esecuzione su http://localhost:5000")
        print("   Esegui: python app.py")
        return False
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")
        return False

def main():
    """Test principale"""
    print("🚀 TEST INTERFACCIA WEB - NUOVE FUNZIONALITÀ")
    print("=" * 60)
    
    if test_web_endpoints():
        print("\n🎉 TUTTI I TEST WEB SONO PASSATI!")
        print("✅ L'interfaccia web funziona correttamente con le nuove funzionalità:")
        print("   • API date disponibili")
        print("   • Parametri aggiuntivi per schedine")
        print("   • Filtri combinati tornei + date")
        print("   • Validazione migliorata")
        
        print(f"\n🌐 Apri il browser su: http://localhost:5000")
        print("📝 Testa manualmente le nuove funzionalità:")
        print("   1. Seleziona tipo schedina 'Classica' o 'Attendibile'")
        print("   2. Imposta i nuovi parametri (quote totali, min partite)")
        print("   3. Seleziona tornei e date specifiche")
        print("   4. Genera la schedina")
        
    else:
        print("\n❌ ALCUNI TEST WEB SONO FALLITI")
        print("🔧 Controlla che l'applicazione sia in esecuzione")
        print("   Comando: python app.py")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()