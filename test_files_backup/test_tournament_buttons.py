#!/usr/bin/env python3
"""
Test specifico per i pulsanti di selezione tornei
"""

import requests

def test_tournament_buttons():
    """Test pulsanti selezione tornei"""
    base_url = "http://localhost:5000"
    
    print("🔘 TEST PULSANTI SELEZIONE TORNEI")
    print("=" * 50)
    
    try:
        # Login e accesso al generatore
        session = requests.Session()
        login_data = {'username': 'demo', 'password': 'demo123'}
        response = session.post(f"{base_url}/login", data=login_data)
        response = session.get(f"{base_url}/generator")
        
        if response.status_code == 200:
            html_content = response.text
            
            print("🔍 VERIFICA PULSANTI HTML:")
            
            # Verifica presenza pulsanti
            button_checks = [
                ('btnSelectAllTournaments', 'Pulsante Seleziona Tutti Tornei'),
                ('btnDeselectAllTournaments', 'Pulsante Deseleziona Tutti Tornei'),
                ('btnSelectAllDates', 'Pulsante Seleziona Tutte Date'),
                ('btnDeselectAllDates', 'Pulsante Deseleziona Tutte Date'),
                ('Seleziona Tutti', 'Testo pulsante Seleziona'),
                ('Deseleziona Tutti', 'Testo pulsante Deseleziona')
            ]
            
            for check, description in button_checks:
                if check in html_content:
                    print(f"   ✅ {description}")
                else:
                    print(f"   ❌ {description} MANCANTE")
            
            print(f"\n⚙️ VERIFICA FUNZIONI JAVASCRIPT:")
            
            # Verifica funzioni JavaScript
            js_checks = [
                ('function selectAllTournaments()', 'Funzione selectAllTournaments'),
                ('function deselectAllTournaments()', 'Funzione deselectAllTournaments'),
                ('function selectAllDates()', 'Funzione selectAllDates'),
                ('function deselectAllDates()', 'Funzione deselectAllDates'),
                ("addEventListener('click', selectAllTournaments)", 'Event listener selectAll'),
                ("addEventListener('click', deselectAllTournaments)", 'Event listener deselectAll'),
                ('.tournament-checkbox', 'Selector checkbox tornei'),
                ('.date-checkbox', 'Selector checkbox date')
            ]
            
            for check, description in js_checks:
                if check in html_content:
                    print(f"   ✅ {description}")
                else:
                    print(f"   ❌ {description} MANCANTE")
            
            print(f"\n🎨 VERIFICA STILI PULSANTI:")
            
            # Verifica se i pulsanti sono visibili
            style_checks = [
                ('btn-sm', 'Classe pulsante piccolo'),
                ('btn-outline-light', 'Classe pulsante outline'),
                ('card-header', 'Header card con pulsanti'),
                ('d-flex justify-content-between', 'Layout flex header')
            ]
            
            for check, description in style_checks:
                if check in html_content:
                    print(f"   ✅ {description}")
                else:
                    print(f"   ❌ {description} MANCANTE")
            
            # Estrai la sezione header dei tornei per debug
            print(f"\n🔧 DEBUG HEADER TORNEI:")
            lines = html_content.split('\n')
            in_tournament_header = False
            header_lines = []
            
            for line in lines:
                if 'Selezione Tornei' in line:
                    in_tournament_header = True
                if in_tournament_header:
                    header_lines.append(line.strip())
                    if '</div>' in line and len(header_lines) > 10:
                        break
            
            for i, line in enumerate(header_lines[:15]):  # Prime 15 righe
                print(f"   {i+1:2d}: {line}")
            
        else:
            print(f"❌ Errore accesso generatore: {response.status_code}")
        
        print(f"\n" + "=" * 50)
        print(f"🎯 TEST PULSANTI COMPLETATO")
        
        print(f"\n💡 SE I PULSANTI NON FUNZIONANO:")
        print(f"   1. Verifica che siano visibili nella pagina")
        print(f"   2. Apri console browser (F12) per errori JS")
        print(f"   3. Verifica che i tornei siano caricati")
        print(f"   4. Prova a cliccare manualmente sui pulsanti")
        
    except Exception as e:
        print(f"❌ Errore: {e}")

if __name__ == "__main__":
    test_tournament_buttons()