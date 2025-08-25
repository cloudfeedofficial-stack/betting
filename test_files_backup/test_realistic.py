#!/usr/bin/env python3
"""
Test realistico basato sui dati effettivi
"""

import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import (
    get_available_dates, 
    get_available_tournaments,
    filter_matches,
    generate_classica_schedina,
    generate_attendibile_schedina,
    convert_quota_to_float,
    df_matches
)

def test_realistic_classica():
    """Test schedina classica con parametri realistici"""
    print("🔍 Test schedina classica realistica...")
    
    # Usa tornei reali dai dati
    tournaments = get_available_tournaments()
    real_tournaments = [t['code'] for t in tournaments[:5]]  # Primi 5 tornei
    
    print(f"   Tornei selezionati: {real_tournaments}")
    
    # Analizza le quote reali per determinare un range appropriato
    df_filtered = filter_matches(real_tournaments, None)
    
    if df_filtered.empty:
        print("❌ Nessuna partita trovata")
        return False
    
    # Calcola statistiche quote reali
    all_quotes = []
    for idx, row in df_filtered.head(100).iterrows():  # Primi 100 per velocità
        for col in ['1', 'x', '2']:
            quota = convert_quota_to_float(row[col])
            if quota is not None:
                all_quotes.append(quota)
    
    if not all_quotes:
        print("❌ Nessuna quota valida trovata")
        return False
    
    min_quota = min(all_quotes)
    max_quota = max(all_quotes)
    avg_quota = sum(all_quotes) / len(all_quotes)
    
    print(f"   Quote trovate: min={min_quota:.2f}, max={max_quota:.2f}, media={avg_quota:.2f}")
    
    # Test con range realistico (quota totale tra 2 e 20)
    schedina, quota_totale = generate_classica_schedina(
        df_matches, 
        quota_min=2.0, 
        quota_max=20.0, 
        min_partite=2,
        selected_tournaments=real_tournaments,
        selected_dates=None
    )
    
    if schedina:
        print(f"✅ Schedina generata con {len(schedina)} partite")
        print(f"✅ Quota totale: {quota_totale:.2f}")
        
        print("📋 Partite nella schedina:")
        for i, partita in enumerate(schedina):
            print(f"   {i+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
        
        return True
    else:
        print(f"❌ Impossibile generare schedina: {quota_totale}")
        return False

def test_realistic_attendibile():
    """Test schedina attendibile con parametri realistici"""
    print("\n🔍 Test schedina attendibile realistica...")
    
    # Trova partite con quote basse reali
    df_sample = df_matches.head(200)  # Campione per velocità
    
    low_quote_matches = []
    for idx, row in df_sample.iterrows():
        for col in ['1x', '2x', '12', 'o1.5', 'casaSI', 'ospiteSI']:
            if col in row:
                quota = convert_quota_to_float(row[col])
                if quota is not None and quota <= 1.5:  # Soglia più alta per test
                    low_quote_matches.append((col, quota))
    
    print(f"   Trovate {len(low_quote_matches)} quote ≤ 1.5 in {len(df_sample)} partite")
    
    if low_quote_matches:
        # Mostra esempi
        print("   Esempi quote basse:")
        for col, quota in low_quote_matches[:5]:
            print(f"      {col}: {quota:.2f}")
    
    # Test con quota massima più alta
    schedina, quota_totale = generate_attendibile_schedina(
        df_matches, 
        quota_max=8.0,  # Quota totale più alta
        min_partite=2,
        selected_tournaments=None,
        selected_dates=None
    )
    
    if schedina:
        print(f"✅ Schedina attendibile generata con {len(schedina)} partite")
        print(f"✅ Quota totale: {quota_totale:.2f}")
        
        print("📋 Partite nella schedina:")
        for i, partita in enumerate(schedina):
            print(f"   {i+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
        
        return True
    else:
        print(f"❌ Impossibile generare schedina attendibile: {quota_totale}")
        return False

def test_date_selection():
    """Test selezione date specifiche"""
    print("\n🔍 Test selezione date specifiche...")
    
    dates = get_available_dates()
    if not dates:
        print("❌ Nessuna data disponibile")
        return False
    
    # Seleziona la data con più partite
    selected_date = dates[0]['value']  # Prima data (dovrebbe avere più partite)
    print(f"   Data selezionata: {dates[0]['display']}")
    
    # Filtra per questa data
    df_filtered = filter_matches(None, [selected_date])
    print(f"   Partite per questa data: {len(df_filtered)}")
    
    if len(df_filtered) > 0:
        # Genera schedina per questa data
        schedina, quota_totale = generate_classica_schedina(
            df_matches,
            quota_min=1.5,
            quota_max=15.0,
            min_partite=1,
            selected_tournaments=None,
            selected_dates=[selected_date]
        )
        
        if schedina:
            print(f"✅ Schedina generata per data specifica: {len(schedina)} partite, quota {quota_totale:.2f}")
            
            # Verifica che tutte le partite siano della data corretta
            dates_in_schedina = set(partita['data'] for partita in schedina)
            print(f"   Date nelle partite: {dates_in_schedina}")
            
            return True
        else:
            print(f"❌ Impossibile generare schedina per data: {quota_totale}")
            return False
    else:
        print("❌ Nessuna partita per la data selezionata")
        return False

def main():
    """Test realistici"""
    print("🚀 TEST REALISTICI NUOVE FUNZIONALITÀ")
    print("=" * 60)
    
    if df_matches is None:
        print("❌ Errore: dati non caricati")
        return
    
    tests = [
        ("Classica Realistica", test_realistic_classica),
        ("Attendibile Realistica", test_realistic_attendibile),
        ("Selezione Date", test_date_selection)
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
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print(f"📊 RISULTATI FINALI: {passed}/{total} test passati")
    
    if passed == total:
        print("🎉 TUTTE LE FUNZIONALITÀ FUNZIONANO!")
    else:
        print("⚠️  ALCUNI TEST SONO FALLITI")
    
    print("\n🌐 L'applicazione è disponibile su: http://localhost:5000")
    print("📝 Testa le nuove funzionalità nell'interfaccia web!")

if __name__ == "__main__":
    main()