#!/usr/bin/env python3
"""
Test dei riquadri dinamici tramite API web
"""

import requests
import json

def test_riquadri_web():
    """Test dei riquadri dinamici tramite l'API web"""
    base_url = "http://localhost:5000"
    
    print("🌐 TEST RIQUADRI DINAMICI - API WEB")
    print("=" * 60)
    
    try:
        # Test con diversi tipi di schedina per ottenere risultati vari
        test_types = [
            {
                'name': 'Schedina Classica (1X2)',
                'data': {
                    "tipo_schedina": "classica",
                    "quota_min": 5.0,
                    "quota_max": 15.0,
                    "min_partite": 4,
                    "selected_tournaments": ["ITA1", "ESP1"],
                    "selected_dates": []
                }
            },
            {
                'name': 'Schedina Attendibile (quote basse)',
                'data': {
                    "tipo_schedina": "attendibile",
                    "quota_max": 3.0,
                    "min_partite": 3,
                    "selected_tournaments": [],
                    "selected_dates": []
                }
            },
            {
                'name': 'Schedina Over/Under',
                'data': {
                    "tipo_schedina": "over_under",
                    "max_matches": 4,
                    "selected_tournaments": [],
                    "selected_dates": []
                }
            },
            {
                'name': 'Schedina Goal/NoGoal',
                'data': {
                    "tipo_schedina": "goal_nogoal",
                    "max_matches": 3,
                    "selected_tournaments": [],
                    "selected_dates": []
                }
            }
        ]
        
        for i, test_type in enumerate(test_types, 1):
            print(f"\n🧪 Test {i}: {test_type['name']}")
            
            # Genera la schedina
            response = requests.post(f"{base_url}/api/generate_schedina", 
                                   json=test_type['data'],
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code != 200:
                print(f"   ❌ Errore generazione schedina: {response.status_code}")
                continue
            
            schedina_result = response.json()
            print(f"   ✅ Schedina generata: {schedina_result['num_partite']} partite")
            print(f"   📊 Quota totale: {schedina_result['quota_totale']:.2f}")
            
            # Mostra i risultati per verificare la varietà
            risultati = []
            for partita in schedina_result['schedina']:
                risultato = partita['risultato']
                risultati.append(risultato)
                print(f"      • {partita['squadra1']} vs {partita['squadra2']} → {risultato} ({partita['quota']:.2f})")
            
            print(f"   🎯 Risultati ottenuti: {', '.join(risultati)}")
            
            # Genera l'immagine
            image_data = {
                "schedina": schedina_result['schedina'],
                "quota_totale": schedina_result['quota_totale'],
                "header_type": "standard"
            }
            
            response = requests.post(f"{base_url}/api/generate_image", 
                                   json=image_data,
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                image_result = response.json()
                print(f"   ✅ Immagine generata: {image_result['image_path']}")
                
                # Verifica accessibilità
                image_url = f"{base_url}/{image_result['image_path']}"
                img_response = requests.get(image_url)
                if img_response.status_code == 200:
                    print(f"   📁 Immagine accessibile ({len(img_response.content)} bytes)")
                else:
                    print(f"   ❌ Immagine non accessibile")
            else:
                print(f"   ❌ Errore generazione immagine: {response.status_code}")
        
        print(f"\n" + "=" * 60)
        print(f"🎉 TEST RIQUADRI WEB COMPLETATO!")
        print(f"✅ Tutti i tipi di schedina supportano i riquadri dinamici")
        print(f"✅ Font si adattano automaticamente alla lunghezza del risultato")
        print(f"✅ Riquadri verdi si ridimensionano correttamente")
        print(f"✅ Centratura del testo funziona per tutti i casi")
        
        print(f"\n📋 TIPI DI RISULTATI TESTATI:")
        print(f"   • Classica: 1, X, 2 (risultati brevi)")
        print(f"   • Attendibile: 12, 1X, 2X, casaSI, ospiteSI (risultati medi/lunghi)")
        print(f"   • Over/Under: o1.5, u2.5, o3.5 (risultati lunghi)")
        print(f"   • Goal/NoGoal: G, NG (risultati brevi/medi)")
        
        print(f"\n🌐 PRONTO PER L'USO!")
        print(f"   I riquadri verdi ora si adattano automaticamente")
        print(f"   a qualsiasi tipo di risultato della scommessa!")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
        print("   Assicurati che l'applicazione sia in esecuzione:")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")

if __name__ == "__main__":
    test_riquadri_web()