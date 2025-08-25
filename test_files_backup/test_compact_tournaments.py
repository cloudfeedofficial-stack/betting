#!/usr/bin/env python3
"""
Test per verificare la sezione tornei compatta
"""

import requests

def test_compact_tournaments():
    """Test della sezione tornei compatta"""
    base_url = "http://localhost:5000"
    
    print("📏 TEST SEZIONE TORNEI COMPATTA")
    print("=" * 50)
    
    try:
        # Login con account demo
        session = requests.Session()
        login_data = {
            'username': 'demo',
            'password': 'demo123'
        }
        
        response = session.post(f"{base_url}/login", data=login_data)
        if response.status_code == 302:
            print("✅ Login effettuato")
            
            # Accedi al generatore
            response = session.get(f"{base_url}/generator")
            if response.status_code == 200:
                html_content = response.text
                
                # Verifica presenza degli stili per la sezione compatta
                checks = [
                    ('tournament-selector-container', 'Container tornei con scroll'),
                    ('max-height: 400px', 'Altezza massima impostata'),
                    ('overflow-y: auto', 'Scroll verticale abilitato'),
                    ('scorri per vedere tutti', 'Indicazione scroll nell\'header'),
                    ('::-webkit-scrollbar', 'Scrollbar personalizzata'),
                    ('tournament-item', 'Stili per elementi tornei'),
                    ('background-color: white', 'Sfondo bianco per elementi'),
                    ('border-radius: 0.25rem', 'Bordi arrotondati'),
                    ('transition: all 0.2s ease', 'Animazioni smooth'),
                    ('transform: translateX(2px)', 'Effetto hover')
                ]
                
                print("\n🎨 Verifica stili sezione tornei:")
                for check, description in checks:
                    if check in html_content:
                        print(f"   ✅ {description}")
                    else:
                        print(f"   ❌ {description} MANCANTE")
                
                # Verifica struttura HTML
                html_checks = [
                    ('tournament-selector-container', 'Container wrapper'),
                    ('tournament-selector', 'Selector interno'),
                    ('Selezione Tornei', 'Titolo sezione'),
                    ('Seleziona Tutti', 'Pulsante seleziona tutti'),
                    ('Deseleziona Tutti', 'Pulsante deseleziona tutti'),
                    ('searchTournaments', 'Campo ricerca')
                ]
                
                print("\n🏗️ Verifica struttura HTML:")
                for check, description in html_checks:
                    if check in html_content:
                        print(f"   ✅ {description}")
                    else:
                        print(f"   ❌ {description} MANCANTE")
                
                print(f"\n📊 Statistiche pagina:")
                print(f"   📄 Dimensione HTML: {len(html_content):,} caratteri")
                
                # Conta le occorrenze di elementi tornei
                tournament_items = html_content.count('tournament-item')
                print(f"   🏆 Elementi torneo trovati: {tournament_items}")
                
                # Verifica responsive
                responsive_checks = [
                    ('@media (max-width: 768px)', 'Media query mobile'),
                    ('max-height: 300px', 'Altezza ridotta su mobile')
                ]
                
                print(f"\n📱 Verifica responsive:")
                for check, description in responsive_checks:
                    if check in html_content:
                        print(f"   ✅ {description}")
                    else:
                        print(f"   ❌ {description} MANCANTE")
                
            else:
                print(f"❌ Errore accesso generatore: {response.status_code}")
        else:
            print(f"❌ Errore login: {response.status_code}")
        
        print(f"\n" + "=" * 50)
        print(f"🎯 TEST SEZIONE TORNEI COMPLETATO")
        print(f"\n💡 MIGLIORAMENTI IMPLEMENTATI:")
        print(f"   📏 Altezza massima: 400px (300px su mobile)")
        print(f"   📜 Scroll verticale automatico")
        print(f"   🎨 Scrollbar personalizzata")
        print(f"   ✨ Effetti hover e animazioni")
        print(f"   📱 Design responsive")
        print(f"   🔍 Indicazione visiva per lo scroll")
        
        print(f"\n🌐 TESTA MANUALMENTE:")
        print(f"   1. Vai su: {base_url}/generator")
        print(f"   2. Login: demo / demo123")
        print(f"   3. Verifica che la sezione tornei sia compatta")
        print(f"   4. Prova a scorrere nella lista tornei")
        print(f"   5. Verifica gli effetti hover sui tornei")
        
    except requests.exceptions.ConnectionError:
        print("❌ ERRORE: Server non raggiungibile")
    except Exception as e:
        print(f"❌ Errore imprevisto: {e}")

if __name__ == "__main__":
    test_compact_tournaments()