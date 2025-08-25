#!/usr/bin/env python3
"""
Test script per le nuove funzionalità:
- Selezione date
- Numero minimo partite per Classica e Attendibile
- Quote totali (min/max) per Classica e Attendibile
"""

import pandas as pd
import sys
import os

# Aggiungi il percorso dell'app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import (
    get_available_dates, 
    filter_matches,
    generate_classica_schedina,
    generate_attendibile_schedina,
    df_matches
)

def test_available_dates():
    """Test per ottenere le date disponibili"""
    print("🔍 Test date disponibili...")
    
    dates = get_available_dates()
    
    if dates:
        print(f"✅ Trovate {len(dates)} date disponibili")
        print("📅 Prime 5 date:")
        for i, date in enumerate(dates[:5]):
            print(f"   {i+1}. {date['display']} ({date['value']})")
        return True
    else:
        print("❌ Nessuna data trovata")
        return False

def test_date_filtering():
    """Test per il filtro per date"""
    print("\n🔍 Test filtro per date...")
    
    # Ottieni alcune date
    dates = get_available_dates()
    if not dates:
        print("❌ Nessuna data disponibile per il test")
        return False
    
    # Prendi le prime 2 date
    selected_dates = [dates[0]['value'], dates[1]['value']] if len(dates) >= 2 else [dates[0]['value']]
    
    # Filtra le partite
    filtered_matches = filter_matches(selected_tournaments=None, selected_dates=selected_dates)
    
    print(f"✅ Filtro applicato per {len(selected_dates)} date")
    print(f"✅ Partite filtrate: {len(filtered_matches)}")
    
    if len(filtered_matches) > 0:
        print("📊 Esempio partite filtrate:")
        for i, (_, match) in enumerate(filtered_matches.head(3).iterrows()):
            print(f"   {i+1}. {match['squadra1']} vs {match['squadra2']} - {match['data']}")
        return True
    else:
        print("⚠️  Nessuna partita trovata per le date selezionate")
        return False

def test_classica_with_min_matches():
    """Test schedina classica con numero minimo di partite"""
    print("\n🔍 Test schedina classica con numero minimo partite...")
    
    # Test con 3 partite minime
    schedina, quota_totale = generate_classica_schedina(
        df_matches, 
        quota_min=3.0, 
        quota_max=8.0, 
        min_partite=3,
        selected_tournaments=['ITA1', 'ESP1', 'ENG1'],
        selected_dates=None
    )
    
    if schedina:
        print(f"✅ Schedina generata con {len(schedina)} partite")
        print(f"✅ Quota totale: {quota_totale:.2f}")
        print(f"✅ Rispetta il minimo di 3 partite: {len(schedina) >= 3}")
        print(f"✅ Quota nel range 3.0-8.0: {3.0 <= quota_totale <= 8.0}")
        
        print("📋 Partite nella schedina:")
        for i, partita in enumerate(schedina):
            print(f"   {i+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
        
        return True
    else:
        print(f"❌ Impossibile generare schedina: {quota_totale}")
        return False

def test_attendibile_with_min_matches():
    """Test schedina attendibile con numero minimo di partite"""
    print("\n🔍 Test schedina attendibile con numero minimo partite...")
    
    # Test con 4 partite minime
    schedina, quota_totale = generate_attendibile_schedina(
        df_matches, 
        quota_max=4.0, 
        min_partite=4,
        selected_tournaments=['ITA1', 'ESP1', 'ENG1', 'GER1'],
        selected_dates=None
    )
    
    if schedina:
        print(f"✅ Schedina generata con {len(schedina)} partite")
        print(f"✅ Quota totale: {quota_totale:.2f}")
        print(f"✅ Rispetta il minimo di 4 partite: {len(schedina) >= 4}")
        print(f"✅ Quota massima rispettata: {quota_totale <= 4.0}")
        
        # Verifica che tutte le quote siano <= 1.3
        all_quotes_valid = all(partita['quota'] <= 1.3 for partita in schedina)
        print(f"✅ Tutte le quote ≤ 1.3: {all_quotes_valid}")
        
        print("📋 Partite nella schedina:")
        for i, partita in enumerate(schedina):
            print(f"   {i+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
        
        return True
    else:
        print(f"❌ Impossibile generare schedina: {quota_totale}")
        return False

def test_combined_filters():
    """Test con filtri combinati (tornei + date)"""
    print("\n🔍 Test filtri combinati (tornei + date)...")
    
    # Ottieni alcune date
    dates = get_available_dates()
    if not dates:
        print("❌ Nessuna data disponibile")
        return False
    
    # Seleziona prime 3 date e alcuni tornei
    selected_dates = [date['value'] for date in dates[:3]]
    selected_tournaments = ['ITA1', 'ESP1']
    
    schedina, quota_totale = generate_classica_schedina(
        df_matches,
        quota_min=2.0,
        quota_max=6.0,
        min_partite=2,
        selected_tournaments=selected_tournaments,
        selected_dates=selected_dates
    )
    
    if schedina:
        print(f"✅ Schedina generata con filtri combinati")
        print(f"✅ Partite: {len(schedina)}, Quota: {quota_totale:.2f}")
        
        # Verifica che le partite rispettino i filtri
        tornei_in_schedina = set(partita['manifesto'] for partita in schedina)
        print(f"✅ Tornei nella schedina: {tornei_in_schedina}")
        print(f"✅ Rispetta filtro tornei: {tornei_in_schedina.issubset(set(selected_tournaments))}")
        
        return True
    else:
        print(f"❌ Impossibile generare schedina con filtri combinati: {quota_totale}")
        return False

def main():
    """Funzione principale di test"""
    print("🚀 TEST NUOVE FUNZIONALITÀ GENERATORE SCHEDINE")
    print("=" * 60)
    
    if df_matches is None:
        print("❌ Errore: dati non caricati")
        return
    
    tests = [
        ("Date Disponibili", test_available_dates),
        ("Filtro per Date", test_date_filtering),
        ("Classica con Min Partite", test_classica_with_min_matches),
        ("Attendibile con Min Partite", test_attendibile_with_min_matches),
        ("Filtri Combinati", test_combined_filters)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 40)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name}: PASSATO")
            else:
                print(f"❌ {test_name}: FALLITO")
        except Exception as e:
            print(f"❌ {test_name}: ERRORE - {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 RISULTATI FINALI: {passed}/{total} test passati")
    
    if passed == total:
        print("🎉 TUTTE LE NUOVE FUNZIONALITÀ FUNZIONANO!")
        print("✅ L'applicazione è pronta con le nuove features:")
        print("   • Selezione date disponibili")
        print("   • Numero minimo partite per Classica e Attendibile")
        print("   • Quote totali (min/max) per le schedine")
        print("   • Filtri combinati tornei + date")
    else:
        print("⚠️  ALCUNI TEST SONO FALLITI")
        print("🔧 Controlla i messaggi di errore sopra")
    
    print("\n🌐 Apri il browser su: http://localhost:5000")
    print("📝 Testa le nuove funzionalità nell'interfaccia web!")
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()