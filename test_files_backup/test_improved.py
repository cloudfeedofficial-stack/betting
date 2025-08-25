#!/usr/bin/env python3
"""
Test delle funzioni migliorate con debug
"""

import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import (
    generate_classica_schedina,
    generate_attendibile_schedina,
    get_available_tournaments,
    get_available_dates,
    df_matches
)

def test_improved_classica():
    """Test schedina classica migliorata"""
    print("🎲 TEST SCHEDINA CLASSICA MIGLIORATA")
    print("=" * 60)
    
    # Usa parametri realistici
    tournaments = get_available_tournaments()
    selected_tournaments = [t['code'] for t in tournaments[:3]]  # Primi 3 tornei
    
    print(f"Tornei selezionati: {selected_tournaments}")
    
    # Test con parametri diversi
    test_cases = [
        {"quota_min": 2.0, "quota_max": 10.0, "min_partite": 2, "nome": "Bilanciata"},
        {"quota_min": 1.5, "quota_max": 5.0, "min_partite": 3, "nome": "Conservativa"},
        {"quota_min": 5.0, "quota_max": 20.0, "min_partite": 2, "nome": "Rischiosa"},
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n📋 Test {i+1}: {test_case['nome']}")
        print("-" * 40)
        
        schedina, quota_totale = generate_classica_schedina(
            df_matches,
            quota_min=test_case['quota_min'],
            quota_max=test_case['quota_max'],
            min_partite=test_case['min_partite'],
            selected_tournaments=selected_tournaments,
            selected_dates=None
        )
        
        if schedina:
            print(f"✅ Successo: {len(schedina)} partite, quota {quota_totale:.2f}")
            print("📋 Partite generate:")
            for j, partita in enumerate(schedina):
                print(f"   {j+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
        else:
            print(f"❌ Fallito: {quota_totale}")
        
        print()

def test_improved_attendibile():
    """Test schedina attendibile migliorata"""
    print("🛡️ TEST SCHEDINA ATTENDIBILE MIGLIORATA")
    print("=" * 60)
    
    # Test con parametri diversi
    test_cases = [
        {"quota_max": 3.0, "min_partite": 2, "nome": "Sicura"},
        {"quota_max": 5.0, "min_partite": 3, "nome": "Bilanciata"},
        {"quota_max": 8.0, "min_partite": 4, "nome": "Estesa"},
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n📋 Test {i+1}: {test_case['nome']}")
        print("-" * 40)
        
        schedina, quota_totale = generate_attendibile_schedina(
            df_matches,
            quota_max=test_case['quota_max'],
            min_partite=test_case['min_partite'],
            selected_tournaments=None,
            selected_dates=None
        )
        
        if schedina:
            print(f"✅ Successo: {len(schedina)} partite, quota {quota_totale:.2f}")
            print("📋 Partite generate:")
            for j, partita in enumerate(schedina):
                print(f"   {j+1}. {partita['squadra1']} vs {partita['squadra2']} - {partita['risultato']} ({partita['quota']:.2f})")
        else:
            print(f"❌ Fallito: {quota_totale}")
        
        print()

def test_consistency():
    """Test consistenza: genera più volte la stessa richiesta"""
    print("🔄 TEST CONSISTENZA")
    print("=" * 60)
    
    print("Generando 5 schedine classiche con gli stessi parametri...")
    
    successi = 0
    for i in range(5):
        print(f"\n🎯 Tentativo {i+1}:")
        
        schedina, quota_totale = generate_classica_schedina(
            df_matches,
            quota_min=2.0,
            quota_max=8.0,
            min_partite=2,
            selected_tournaments=['CRO1', 'TUR2'],
            selected_dates=None
        )
        
        if schedina:
            successi += 1
            print(f"   ✅ Successo: {len(schedina)} partite, quota {quota_totale:.2f}")
        else:
            print(f"   ❌ Fallito: {quota_totale}")
    
    print(f"\n📊 RISULTATO CONSISTENZA: {successi}/5 successi ({successi*20}%)")
    
    if successi >= 4:
        print("🎉 OTTIMA CONSISTENZA!")
    elif successi >= 2:
        print("✅ Buona consistenza")
    else:
        print("⚠️ Consistenza da migliorare")

def main():
    """Test principale"""
    print("🚀 TEST FUNZIONI MIGLIORATE CON DEBUG")
    print("=" * 80)
    
    if df_matches is None:
        print("❌ Errore: dati non caricati")
        return
    
    print(f"📊 Dataset: {len(df_matches)} partite disponibili")
    
    # Esegui tutti i test
    test_improved_classica()
    test_improved_attendibile()
    test_consistency()
    
    print("\n" + "=" * 80)
    print("🎯 CONCLUSIONI:")
    print("• Le funzioni migliorate includono debug dettagliato")
    print("• Usano strategie multiple per maggiore affidabilità")
    print("• Forniscono informazioni dettagliate sui tentativi")
    print("• Dovrebbero essere più consistenti nelle risposte")
    
    print(f"\n🌐 Testa l'applicazione web su: http://localhost:5000")
    print("📝 Ora dovresti vedere i log di debug nella console quando generi schedine!")

if __name__ == "__main__":
    main()