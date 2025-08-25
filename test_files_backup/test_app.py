#!/usr/bin/env python3
"""
Test script per verificare il funzionamento dell'applicazione
Generatore Schedine Calcio
"""

import pandas as pd
import sys
import os

def test_data_loading():
    """Test del caricamento dei dati"""
    print("🔍 Test caricamento dati...")
    
    # Test file Excel
    try:
        df = pd.read_excel('output_finale.xlsx')
        print(f"✅ File Excel caricato: {len(df)} righe")
        
        # Verifica colonne essenziali
        required_cols = ['data', 'orario', 'manifesto', 'squadra1', 'squadra2', '1', 'x', '2']
        missing_cols = [col for col in required_cols if col not in df.columns]
        
        if missing_cols:
            print(f"❌ Colonne mancanti: {missing_cols}")
            return False
        else:
            print("✅ Tutte le colonne essenziali sono presenti")
            
    except Exception as e:
        print(f"❌ Errore nel caricamento Excel: {e}")
        return False
    
    # Test file tornei
    try:
        from tornei import TORNEI
        print(f"✅ File tornei caricato: {len(TORNEI)} tornei")
    except Exception as e:
        print(f"❌ Errore nel caricamento tornei: {e}")
        return False
    
    return True

def test_quote_conversion():
    """Test della conversione delle quote"""
    print("\n🔍 Test conversione quote...")
    
    # Importa la funzione di conversione
    sys.path.append(os.path.dirname(os.path.abspath(__file__)))
    from app import convert_quota_to_float
    
    test_cases = [
        ('2,50', 2.5),
        ('1,30', 1.3),
        ('10,00', 10.0),
        (None, None),
        ('', None),
        ('invalid', None)
    ]
    
    for input_val, expected in test_cases:
        result = convert_quota_to_float(input_val)
        if result == expected:
            print(f"✅ '{input_val}' -> {result}")
        else:
            print(f"❌ '{input_val}' -> {result} (atteso: {expected})")
            return False
    
    return True

def test_tournament_mapping():
    """Test della mappatura dei tornei"""
    print("\n🔍 Test mappatura tornei...")
    
    try:
        from tornei import TORNEI
        
        # Test alcuni tornei comuni
        test_tournaments = ['ITA1', 'ESP1', 'ENG1', 'GER1', 'FRA1']
        
        for tournament in test_tournaments:
            if tournament in TORNEI:
                print(f"✅ {tournament}: {TORNEI[tournament]}")
            else:
                print(f"❌ Torneo {tournament} non trovato")
                return False
                
    except Exception as e:
        print(f"❌ Errore nel test tornei: {e}")
        return False
    
    return True

def test_data_quality():
    """Test della qualità dei dati"""
    print("\n🔍 Test qualità dati...")
    
    try:
        df = pd.read_excel('output_finale.xlsx')
        
        # Conta partite con quote valide
        valid_1x2 = 0
        valid_over_under = 0
        valid_goal_nogoal = 0
        
        for _, row in df.iterrows():
            # Test quote 1X2
            if pd.notna(row['1']) and pd.notna(row['x']) and pd.notna(row['2']):
                valid_1x2 += 1
            
            # Test quote Over/Under
            if pd.notna(row.get('o2.5')) and pd.notna(row.get('u2.5')):
                valid_over_under += 1
            
            # Test quote Goal/NoGoal
            if pd.notna(row.get('G')) and pd.notna(row.get('NG')):
                valid_goal_nogoal += 1
        
        print(f"✅ Partite con quote 1X2 valide: {valid_1x2}")
        print(f"✅ Partite con quote Over/Under valide: {valid_over_under}")
        print(f"✅ Partite con quote Goal/NoGoal valide: {valid_goal_nogoal}")
        
        if valid_1x2 < 100:
            print("⚠️  Poche partite con quote 1X2 valide")
        
        return True
        
    except Exception as e:
        print(f"❌ Errore nel test qualità dati: {e}")
        return False

def main():
    """Funzione principale di test"""
    print("🚀 AVVIO TEST GENERATORE SCHEDINE CALCIO")
    print("=" * 50)
    
    tests = [
        ("Caricamento Dati", test_data_loading),
        ("Conversione Quote", test_quote_conversion),
        ("Mappatura Tornei", test_tournament_mapping),
        ("Qualità Dati", test_data_quality)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 30)
        
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name}: PASSATO")
            else:
                print(f"❌ {test_name}: FALLITO")
        except Exception as e:
            print(f"❌ {test_name}: ERRORE - {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 RISULTATI FINALI: {passed}/{total} test passati")
    
    if passed == total:
        print("🎉 TUTTI I TEST SONO PASSATI!")
        print("✅ L'applicazione è pronta per l'uso")
        print("\n🚀 Per avviare l'applicazione:")
        print("   python app.py")
        print("   oppure")
        print("   start.bat")
        print("\n🌐 Poi apri il browser su: http://localhost:5000")
    else:
        print("⚠️  ALCUNI TEST SONO FALLITI")
        print("🔧 Controlla i messaggi di errore sopra")
    
    print("\n" + "=" * 50)

if __name__ == "__main__":
    main()