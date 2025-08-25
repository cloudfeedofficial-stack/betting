#!/usr/bin/env python3
"""
Analisi dettagliata delle quote
"""

import pandas as pd
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app import df_matches

def analyze_quotes():
    print("🔍 ANALISI DETTAGLIATA QUOTE")
    print("=" * 50)
    
    if df_matches is None:
        print("❌ Errore: dati non caricati")
        return
    
    # Colonne che potrebbero essere quote
    quote_cols = ['1', 'x', '2', 'h', 'h1', 'hx', 'h2', '1x', '2x', '12', 
                  'u1.5', 'o1.5', 'u2.5', 'o2.5', 'u3.5', 'o3.5', 'G', 'NG',
                  'casaSI', 'casaNO', 'ospiteSI', 'ospiteNO']
    
    print("📊 STATISTICHE QUOTE PER COLONNA:")
    for col in quote_cols:
        if col in df_matches.columns:
            values = df_matches[col].dropna()
            if len(values) > 0:
                try:
                    # Converti in numerico
                    numeric_values = pd.to_numeric(values, errors='coerce').dropna()
                    if len(numeric_values) > 0:
                        print(f"   {col:8}: {len(numeric_values):4} valori, "
                              f"min={numeric_values.min():5.2f}, "
                              f"max={numeric_values.max():5.2f}, "
                              f"media={numeric_values.mean():5.2f}")
                        
                        # Conta quote <= 1.3 per attendibile
                        low_quotes = numeric_values[numeric_values <= 1.3]
                        if len(low_quotes) > 0:
                            print(f"            {len(low_quotes)} quote ≤ 1.3")
                except:
                    print(f"   {col:8}: errore conversione numerica")
    
    # Mostra esempio di una partita completa
    print(f"\n📋 ESEMPIO PARTITA COMPLETA:")
    first_match = df_matches.iloc[0]
    print(f"   {first_match['squadra1']} vs {first_match['squadra2']}")
    print(f"   Torneo: {first_match['manifesto']}, Data: {first_match['data']}")
    print("   Quote disponibili:")
    for col in quote_cols:
        if col in first_match and pd.notna(first_match[col]):
            try:
                value = float(first_match[col])
                print(f"      {col:8}: {value:5.2f}")
            except:
                print(f"      {col:8}: {first_match[col]} (non numerico)")

if __name__ == "__main__":
    analyze_quotes()