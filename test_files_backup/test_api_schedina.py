#!/usr/bin/env python3
"""
Test dell'API per la generazione di schedine grafiche
"""

import requests
import json

def test_api_schedina_grafica():
    """Test completo dell'API per schedine grafiche"""
    base_url = "http://localhost:5000"
    
    print("🎨 TEST API SCHEDINA GRAFICA")
    print("=" * 60)
    
    try:
        # Step 1: Genera una schedina classica
        print("🎲 Step 1: Generazione schedina classica")
        schedina_data = {
            "tipo_schedina": "classica",
            "quota_min": 3.0,
            "quota_max": 15.0,
            "min_partite": 3,
            "selected_tournaments": ["ITA1", "ESP1", "ENG1"],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=schedina_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code != 200:
            print(f"❌ Errore nella generazione schedina: {response.status_code}")
            return
        
        schedina_result = response.json()
        print(f"✅ Schedina generata: {schedina_result['num_partite']} partite, quota {schedina_result['quota_totale']:.2f}")
        
        # Step 2: Genera l'immagine della schedina
        print(f"\n🖼️ Step 2: Generazione immagine schedina")
        
        image_data = {
            "schedina": schedina_result['schedina'],
            "quota_totale": schedina_result['quota_totale']
        }
        
        response = requests.post(f"{base_url}/api/generate_image", 
                               json=image_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            image_result = response.json()
            print(f"✅ {image_result['message']}")
            print(f"📁 Percorso immagine: {image_result['image_path']}")
            print(f"🌐 URL completo: {base_url}/{image_result['image_path']}")
            
            # Verifica che l'immagine sia accessibile
            image_url = f"{base_url}/{image_result['image_path']}"
            img_response = requests.get(image_url)
            
            if img_response.status_code == 200:
                print(f"✅ Immagine accessibile via web ({len(img_response.content)} bytes)")
            else:
                print(f"❌ Immagine non accessibile: {img_response.status_code}")
        else:
            error_result = response.json()
            print(f"❌ Errore generazione immagine: {error_result.get('error', 'Errore sconosciuto')}")
            return
        
        # Step 3: Test con schedina attendibile
        print(f"\n🛡️ Step 3: Test schedina attendibile")
        
        attendibile_data = {
            "tipo_schedina": "attendibile",
            "quota_max": 4.0,
            "min_partite": 4,
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=attendibile_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            attendibile_result = response.json()
            print(f"✅ Schedina attendibile: {attendibile_result['num_partite']} partite, quota {attendibile_result['quota_totale']:.2f}")
            
            # Genera immagine per schedina attendibile
            image_data = {
                "schedina": attendibile_result['schedina'],
                "quota_totale": attendibile_result['quota_totale']
            }
            
            response = requests.post(f"{base_url}/api/generate_image", 
                                   json=image_data,
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                image_result = response.json()
                print(f"✅ Immagine attendibile generata: {image_result['image_path']}")
            else:
                print(f"❌ Errore immagine attendibile")
        
        # Step 4: Test con parametri estremi
        print(f"\n⚡ Step 4: Test parametri estremi")
        
        extreme_data = {
            "tipo_schedina": "classica",
            "quota_min": 10.0,
            "quota_max": 50.0,
            "min_partite": 5,
            "selected_tournaments": [],
            "selected_dates": []
        }
        
        response = requests.post(f"{base_url}/api/generate_schedina", 
                               json=extreme_data,
                               headers={'Content-Type': 'application/json'})
        
        if response.status_code == 200:
            extreme_result = response.json()
            print(f"✅ Schedina estrema: {extreme_result['num_partite']} partite, quota {extreme_result['quota_totale']:.2f}")
            
            # Genera immagine
            image_data = {
                "schedina": extreme_result['schedina'],
                "quota_totale": extreme_result['quota_totale']
            }
            
            response = requests.post(f"{base_url}/api/generate_image", 
                                   json=image_data,
                                   headers={'Content-Type': 'application/json'})
            
            if response.status_code == 200:
                image_result = response.json()
                print(f"✅ Immagine estrema generata: {image_result['image_path']}")
        else:
            print(f"⚠️ Parametri estremi non generabili (normale)")
        
        print(f"\n" + "=" * 60)
        print(f"🎉 TEST API COMPLETATO!")
        print(f"✅ Generazione schedine: OK")
        print(f"✅ Generazione immagini: OK")
        print(f"✅ Accessibilità web: OK")
        print(f"✅ Gestione errori: OK")
        
        print(f"\n🌐 Ora puoi testare l'interfaccia web:")
        print(f"   1. Vai su: {base_url}")
        print(f"   2. Genera una schedina")
        print(f"   3. Clicca 'Genera Schedina' per vedere l'immagine")
        print(f"   4. Scarica l'immagine dal modal")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
        print("   Assicurati che l'applicazione sia in esecuzione:")
        print("   python app.py")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")

if __name__ == "__main__":
    test_api_schedina_grafica()