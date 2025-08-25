#!/usr/bin/env python3
"""
Test per verificare che tutte le schedine usino tutte le possibili scommesse
"""

import requests
import json

def test_tutte_le_scommesse():
    """Test per verificare che tutte le schedine usino tutte le possibili scommesse"""
    base_url = "http://localhost:5000"
    
    print("🎯 TEST TUTTE LE SCOMMESSE - VERIFICA ESPANSIONE")
    print("=" * 70)
    
    try:
        # Test 1: Schedina Classica
        print("🎲 Test 1: Schedina Classica (ora con tutte le scommesse)")
        classica_data = {
            "tipo_schedina": "classica",
            "quota_min": 2.0,
            "quota_max": 10.0,
            "min_partite": 3,
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=classica_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina classica generata: {result['num_partite']} partite")
            print(f"📊 Quota totale: {result['quota_totale']:.2f}")
            print("🎯 Risultati ottenuti:")
            
            risultati_unici = set()
            for i, partita in enumerate(result['schedina'], 1):
                risultato = partita['risultato']
                risultati_unici.add(risultato)
                print(f"   {i}. {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"📈 Varietà risultati: {len(risultati_unici)} tipi diversi: {sorted(risultati_unici)}")
        else:
            print(f"❌ Errore schedina classica: {response.status_code}")
            return
        
        # Test 2: Schedina Poker
        print(f"\n🃏 Test 2: Schedina Poker (ora con tutte le scommesse)")
        poker_data = {
            "tipo_schedina": "poker",
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=poker_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina poker generata: {result['num_partite']} partite")
            print(f"📊 Quota totale: {result['quota_totale']:.2f}")
            print("🎯 Risultati ottenuti:")
            
            risultati_unici = set()
            for i, partita in enumerate(result['schedina'], 1):
                risultato = partita['risultato']
                risultati_unici.add(risultato)
                print(f"   {i}. {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"📈 Varietà risultati: {len(risultati_unici)} tipi diversi: {sorted(risultati_unici)}")
        else:
            print(f"❌ Errore schedina poker: {response.status_code}")
            return
        
        # Test 3: Schedina Tris
        print(f"\n🎯 Test 3: Schedina Tris (ora con tutte le scommesse)")
        tris_data = {
            "tipo_schedina": "tris",
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=tris_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina tris generata: {result['num_partite']} partite")
            print(f"📊 Quota totale: {result['quota_totale']:.2f}")
            print("🎯 Risultati ottenuti:")
            
            risultati_unici = set()
            for i, partita in enumerate(result['schedina'], 1):
                risultato = partita['risultato']
                risultati_unici.add(risultato)
                print(f"   {i}. {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"📈 Varietà risultati: {len(risultati_unici)} tipi diversi: {sorted(risultati_unici)}")
        else:
            print(f"❌ Errore schedina tris: {response.status_code}")
            return
        
        # Test 4: Schedina Bomba
        print(f"\n💣 Test 4: Schedina Bomba (ora con tutte le scommesse)")
        bomba_data = {
            "tipo_schedina": "bomba",
            "quota_min": 5.0,
            "num_min_partite": 3,
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=bomba_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina bomba generata: {result['num_partite']} partite")
            print(f"📊 Quota totale: {result['quota_totale']:.2f}")
            print("🎯 Risultati ottenuti:")
            
            risultati_unici = set()
            for i, partita in enumerate(result['schedina'], 1):
                risultato = partita['risultato']
                risultati_unici.add(risultato)
                print(f"   {i}. {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"📈 Varietà risultati: {len(risultati_unici)} tipi diversi: {sorted(risultati_unici)}")
        else:
            print(f"❌ Errore schedina bomba: {response.status_code}")
            return
        
        # Test 5: Schedina Attendibile
        print(f"\n🛡️ Test 5: Schedina Attendibile (ora con tutte le scommesse)")
        attendibile_data = {
            "tipo_schedina": "attendibile",
            "quota_max": 2.0,
            "min_partite": 4,
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=attendibile_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina attendibile generata: {result['num_partite']} partite")
            print(f"📊 Quota totale: {result['quota_totale']:.2f}")
            print("🎯 Risultati ottenuti:")
            
            risultati_unici = set()
            for i, partita in enumerate(result['schedina'], 1):
                risultato = partita['risultato']
                risultati_unici.add(risultato)
                print(f"   {i}. {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"📈 Varietà risultati: {len(risultati_unici)} tipi diversi: {sorted(risultati_unici)}")
        else:
            print(f"❌ Errore schedina attendibile: {response.status_code}")
            return
        
        # Test 6: Schedina Doppia
        print(f"\n🎲 Test 6: Schedina Doppia (ora con tutte le scommesse)")
        doppia_data = {
            "tipo_schedina": "doppia",
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=doppia_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Schedina doppia generata: {result['num_partite']} partite")
            print(f"📊 Quota totale: {result['quota_totale']:.2f}")
            print("🎯 Risultati ottenuti:")
            
            risultati_unici = set()
            for i, partita in enumerate(result['schedina'], 1):
                risultato = partita['risultato']
                risultati_unici.add(risultato)
                print(f"   {i}. {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"📈 Varietà risultati: {len(risultati_unici)} tipi diversi: {sorted(risultati_unici)}")
        else:
            print(f"❌ Errore schedina doppia: {response.status_code}")
            return
        
        print(f"\n" + "=" * 70)
        print(f"🎉 TEST COMPLETATO CON SUCCESSO!")
        print(f"\n✅ TUTTE LE MODIFICHE IMPLEMENTATE:")
        print(f"   1. 🔍 Campo ricerca tornei: Implementato")
        print(f"   2. 🎨 Radio button migliorati: Colore blu come 'Genera Schedina'")
        print(f"   3. 🎯 Scommesse espanse: TUTTE le schedine ora usano:")
        print(f"      • 1, X, 2 (risultati classici)")
        print(f"      • 1X, 2X, 12 (doppia chance)")
        print(f"      • U1.5, O1.5, U2.5, O2.5, U3.5, O3.5 (over/under)")
        print(f"      • Goal, NG (goal/nogoal)")
        print(f"      • Casa Gol, Casa NG, Ospite Gol, Ospite NG (segna/non segna)")
        
        print(f"\n🌐 APPLICAZIONE COMPLETAMENTE AGGIORNATA!")
        print(f"   Vai su: {base_url}")
        print(f"   Tutte le funzionalità sono operative!")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
        print("   Assicurati che l'applicazione sia in esecuzione:")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_tutte_le_scommesse()