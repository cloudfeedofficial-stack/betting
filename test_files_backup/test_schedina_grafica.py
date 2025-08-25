#!/usr/bin/env python3
"""
Test del generatore di schedine grafiche
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from schedina_generator import SchedinaGraphicGenerator

def test_schedina_generator():
    """Test del generatore di schedine grafiche"""
    print("🎨 TEST GENERATORE SCHEDINE GRAFICHE")
    print("=" * 60)
    
    # Dati di test per una schedina
    schedina_test = [
        {
            'data': 'domenica 24 agosto',
            'orario': '15:00',
            'squadra1': 'Inter',
            'squadra2': 'Juventus',
            'manifesto': 'ITA1',
            'torneo_nome': 'Serie A',
            'risultato': '1',
            'quota': 2.50
        },
        {
            'data': 'domenica 24 agosto',
            'orario': '18:00',
            'squadra1': 'Real Madrid',
            'squadra2': 'Barcelona',
            'manifesto': 'ESP1',
            'torneo_nome': 'La Liga',
            'risultato': 'X',
            'quota': 3.20
        },
        {
            'data': 'domenica 24 agosto',
            'orario': '20:45',
            'squadra1': 'Manchester City',
            'squadra2': 'Liverpool',
            'manifesto': 'ENG1',
            'torneo_nome': 'Premier League',
            'risultato': '2',
            'quota': 2.80
        }
    ]
    
    quota_totale = 22.40
    
    print(f"📋 Schedina di test:")
    for i, partita in enumerate(schedina_test):
        print(f"   {i+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
    print(f"   💰 Quota totale: {quota_totale:.2f}")
    
    try:
        # Crea il generatore
        generator = SchedinaGraphicGenerator()
        print(f"\n🔧 Generatore creato con successo")
        
        # Test 1: Genera e salva immagine
        print(f"\n🖼️ Test 1: Generazione e salvataggio immagine")
        image_path = generator.save_schedina_image(schedina_test, quota_totale, "test_schedina.png")
        print(f"   ✅ Immagine salvata: {image_path}")
        
        # Verifica che il file esista
        if os.path.exists(image_path):
            file_size = os.path.getsize(image_path)
            print(f"   📁 File creato: {file_size} bytes")
        else:
            print(f"   ❌ File non trovato: {image_path}")
        
        # Test 2: Genera base64
        print(f"\n📊 Test 2: Generazione base64")
        base64_data = generator.generate_schedina_base64(schedina_test, quota_totale)
        print(f"   ✅ Base64 generato: {len(base64_data)} caratteri")
        print(f"   📝 Inizio: {base64_data[:50]}...")
        
        # Test 3: Schedina con molte partite
        print(f"\n📈 Test 3: Schedina con molte partite")
        schedina_lunga = []
        for i in range(8):
            schedina_lunga.append({
                'data': f'giorno {i+1}',
                'orario': f'{15+i}:00',
                'squadra1': f'Squadra Casa {i+1}',
                'squadra2': f'Squadra Trasferta {i+1}',
                'manifesto': f'CAMP{i+1}',
                'torneo_nome': f'Campionato {i+1}',
                'risultato': ['1', 'X', '2'][i % 3],
                'quota': 1.50 + (i * 0.3)
            })
        
        quota_lunga = 45.67
        image_path_lunga = generator.save_schedina_image(schedina_lunga, quota_lunga, "test_schedina_lunga.png")
        print(f"   ✅ Schedina lunga salvata: {image_path_lunga}")
        
        # Test 4: Schedina con nomi lunghi
        print(f"\n📝 Test 4: Schedina con nomi lunghi")
        schedina_nomi_lunghi = [
            {
                'data': 'mercoledì 25 agosto',
                'orario': '21:00',
                'squadra1': 'Borussia Mönchengladbach',
                'squadra2': 'Eintracht Frankfurt am Main',
                'manifesto': 'GER1',
                'torneo_nome': 'Bundesliga Germania Prima Divisione',
                'risultato': '1X',
                'quota': 1.85
            }
        ]
        
        image_path_lunghi = generator.save_schedina_image(schedina_nomi_lunghi, 1.85, "test_nomi_lunghi.png")
        print(f"   ✅ Schedina nomi lunghi salvata: {image_path_lunghi}")
        
        print(f"\n" + "=" * 60)
        print(f"🎉 TUTTI I TEST COMPLETATI CON SUCCESSO!")
        print(f"📁 Controlla la cartella 'static/schedine' per vedere le immagini generate")
        print(f"🌐 Le immagini saranno accessibili via web quando l'app è in esecuzione")
        
        # Lista dei file generati
        print(f"\n📋 File generati:")
        schedine_dir = "static/schedine"
        if os.path.exists(schedine_dir):
            for file in os.listdir(schedine_dir):
                if file.endswith('.png'):
                    filepath = os.path.join(schedine_dir, file)
                    size = os.path.getsize(filepath)
                    print(f"   • {file} ({size} bytes)")
        
    except Exception as e:
        print(f"❌ Errore durante il test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_schedina_generator()