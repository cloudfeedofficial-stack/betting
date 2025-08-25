#!/usr/bin/env python3
"""
Script per analizzare la struttura dei dati e capire perché i test falliscono
"""

import pandas as pd
import sys
import os

# Aggiungi il percorso dell'app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import df_matches

def analyze_data():
    """Analizza la struttura dei dati"""
    print("🔍 ANALISI DATI SCHEDINE")
    print("=" * 50)
    
    if df_matches is None:
        print("❌ Errore: dati non caricati")
        return
    
    print(f"📊 Totale partite: {len(df_matches)}")
    print(f"📊 Colonne disponibili: {list(df_matches.columns)}")
    
    # Analizza i tornei
    print(f"\n🏆 TORNEI DISPONIBILI:")
    if 'manifesto' in df_matches.columns:
        tornei = df_matches['manifesto'].value_counts().head(10)
        for torneo, count in tornei.items():
            print(f"   {torneo}: {count} partite")
    
    # Analizza le date
    print(f"\n📅 DATE DISPONIBILI:")
    if 'data' in df_matches.columns:
        date = df_matches['data'].value_counts().head(10)
        for data, count in date.items():
            print(f"   {data}: {count} partite")
    
    # Analizza le quote
    print(f"\n💰 ANALISI QUOTE:")
    quote_columns = [col for col in df_matches.columns if 'quota' in col.lower()]
    print(f"   Colonne quote trovate: {quote_columns}")
    
    for col in quote_columns[:5]:  # Prime 5 colonne quote
        if col in df_matches.columns:
            quotes = df_matches[col].dropna()
            if len(quotes) > 0:
                print(f"   {col}: min={quotes.min():.2f}, max={quotes.max():.2f}, media={quotes.mean():.2f}")
    
    # Cerca quote <= 1.3 per attendibile
    print(f"\n🎯 QUOTE PER SCHEDINA ATTENDIBILE (≤ 1.3):")
    for col in quote_columns[:10]:
        if col in df_matches.columns:
            quotes = df_matches[col].dropna()
            low_quotes = quotes[quotes <= 1.3]
            if len(low_quotes) > 0:
                print(f"   {col}: {len(low_quotes)} quote ≤ 1.3 (min: {low_quotes.min():.2f})")
    
    # Mostra esempio di partite
    print(f"\n📋 ESEMPIO PARTITE:")
    for i, (_, match) in enumerate(df_matches.head(3).iterrows()):
        print(f"   {i+1}. {match.get('squadra1', 'N/A')} vs {match.get('squadra2', 'N/A')}")
        print(f"      Torneo: {match.get('manifesto', 'N/A')}, Data: {match.get('data', 'N/A')}")
        # Mostra alcune quote
        for col in quote_columns[:3]:
            if col in match and pd.notna(match[col]):
                print(f"      {col}: {match[col]}")
        print()

if __name__ == "__main__":
    analyze_data()