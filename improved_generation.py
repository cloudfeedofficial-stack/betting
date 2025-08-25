#!/usr/bin/env python3
"""
Funzioni migliorate per la generazione delle schedine con debug dettagliato
"""

import random
import pandas as pd

def get_all_possible_bets(row, convert_quota_func):
    """Ottiene tutte le possibili scommesse da una partita"""
    # Definisce tutte le possibili scommesse con i loro nomi visualizzati
    bet_mappings = [
        ('1', '1'),           # Vittoria casa
        ('x', 'X'),           # Pareggio
        ('2', '2'),           # Vittoria ospite
        ('1x', '1X'),         # Casa o pareggio
        ('2x', '2X'),         # Ospite o pareggio
        ('12', '12'),         # Casa o ospite
        ('u1.5', 'U1.5'),     # Under 1.5 gol
        ('o1.5', 'O1.5'),     # Over 1.5 gol
        ('u2.5', 'U2.5'),     # Under 2.5 gol
        ('o2.5', 'O2.5'),     # Over 2.5 gol
        ('u3.5', 'U3.5'),     # Under 3.5 gol
        ('o3.5', 'O3.5'),     # Over 3.5 gol
        ('G', 'Goal'),        # Goal (entrambe segnano)
        ('NG', 'NG'),         # NoGoal (almeno una non segna)
        ('casaSI', 'Casa Gol'), # Casa segna
        ('casaNO', 'Casa NG'),  # Casa non segna
        ('ospiteSI', 'Ospite Gol'), # Ospite segna
        ('ospiteNO', 'Ospite NG')   # Ospite non segna
    ]
    
    available_bets = []
    
    for column_name, display_name in bet_mappings:
        if column_name in row.index:
            quota = convert_quota_func(row[column_name])
            if quota is not None and quota > 0:
                available_bets.append({
                    'column': column_name,
                    'display': display_name,
                    'quota': quota
                })
    
    return available_bets

def generate_classica_schedina_improved(df, quota_min, quota_max, min_partite=1, selected_tournaments=None, selected_dates=None, filter_matches_func=None, convert_quota_func=None, tornei_dict=None, convert_time_func=None):
    """Genera una schedina classica con approccio deterministico e debug"""
    print(f"🎲 [DEBUG] Generazione schedina classica:")
    print(f"   Parametri: quota_min={quota_min}, quota_max={quota_max}, min_partite={min_partite}")
    print(f"   Filtri: tornei={selected_tournaments}, date={selected_dates}")
    
    df_filtered = filter_matches_func(selected_tournaments, selected_dates)
    print(f"   Partite dopo filtri: {len(df_filtered)}")
    
    if df_filtered.empty:
        print("❌ [DEBUG] Nessuna partita disponibile dopo i filtri")
        return None, "Nessuna partita disponibile per i tornei selezionati"
    
    # Filtra le partite con quote valide per TUTTE le possibili scommesse
    valid_matches = []
    quote_stats = {'min': float('inf'), 'max': 0, 'count': 0}
    
    for idx, row in df_filtered.iterrows():
        # Ottieni tutte le possibili scommesse per questa partita
        available_bets = get_all_possible_bets(row, convert_quota_func)
        
        if available_bets:  # Se ci sono scommesse disponibili
            match_info = {
                'index': idx,
                'data': row['data'],
                'orario': convert_time_func(row['orario']) if convert_time_func else row['orario'],
                'squadra1': row['squadra1'],
                'squadra2': row['squadra2'],
                'manifesto': row['manifesto'],
                'available_bets': available_bets
            }
            valid_matches.append(match_info)
            
            # Statistiche quote
            for bet in available_bets:
                quote_stats['min'] = min(quote_stats['min'], bet['quota'])
                quote_stats['max'] = max(quote_stats['max'], bet['quota'])
                quote_stats['count'] += 1
    
    print(f"   Partite con quote valide: {len(valid_matches)}")
    if quote_stats['count'] > 0:
        print(f"   Range quote disponibili: {quote_stats['min']:.2f} - {quote_stats['max']:.2f}")
    
    if not valid_matches:
        print("❌ [DEBUG] Nessuna partita con quote valide")
        return None, "Nessuna partita con quote valide trovata"
    
    # Strategia migliorata: usa approccio deterministico
    return generate_classica_deterministic(valid_matches, quota_min, quota_max, min_partite, tornei_dict)

def generate_classica_deterministic(valid_matches, quota_min, quota_max, min_partite, tornei_dict):
    """Genera schedina classica con approccio deterministico usando TUTTE le possibili scommesse"""
    print(f"🔧 [DEBUG] Approccio deterministico con {len(valid_matches)} partite disponibili")
    
    # Crea tutte le possibili combinazioni di partite con TUTTE le quote disponibili
    all_options = []
    for match in valid_matches:
        for bet in match['available_bets']:
            all_options.append({
                'match': match,
                'scelta': bet['column'],
                'quota': bet['quota'],
                'risultato': bet['display']
            })
    
    print(f"   Opzioni totali disponibili: {len(all_options)}")
    
    # Ordina per quota (dal più basso al più alto per controllo migliore)
    all_options.sort(key=lambda x: x['quota'])
    
    # Prova diverse strategie
    strategies = [
        ("Bilanciata", lambda opts: generate_balanced_strategy(opts, quota_min, quota_max, min_partite, tornei_dict)),
        ("Quote Basse Prima", lambda opts: generate_low_quotes_first(opts, quota_min, quota_max, min_partite, tornei_dict)),
        ("Quote Medie", lambda opts: generate_medium_quotes(opts, quota_min, quota_max, min_partite, tornei_dict)),
        ("Casuale Controllata", lambda opts: generate_controlled_random(opts, quota_min, quota_max, min_partite, tornei_dict))
    ]
    
    for strategy_name, strategy_func in strategies:
        print(f"   🎯 Tentativo strategia: {strategy_name}")
        result = strategy_func(all_options)
        if result[0] is not None:
            print(f"   ✅ Successo con strategia: {strategy_name}")
            return result
        else:
            print(f"   ❌ Fallita strategia: {strategy_name} - {result[1]}")
    
    print("❌ [DEBUG] Tutte le strategie sono fallite")
    return None, f"Impossibile generare schedina con i parametri richiesti (min_partite={min_partite}, quota_min={quota_min}, quota_max={quota_max})"

def generate_balanced_strategy(all_options, quota_min, quota_max, min_partite, tornei_dict):
    """Strategia bilanciata: cerca di raggiungere la quota target con il minimo di partite"""
    quota_target = (quota_min + quota_max) / 2
    print(f"     Target quota bilanciata: {quota_target:.2f}")
    
    schedina = []
    quota_totale = 1.0
    used_matches = set()
    
    # Ordina le opzioni per vicinanza alla quota target ideale per partita
    quota_per_partita = quota_target ** (1/min_partite) if min_partite > 0 else 2.0
    all_options.sort(key=lambda x: abs(x['quota'] - quota_per_partita))
    
    # Aggiungi un po' di casualità: prendi le migliori opzioni e mescolale
    best_options = all_options[:min(len(all_options), 20)]  # Top 20 opzioni
    random.shuffle(best_options)
    remaining_options = all_options[20:]
    all_options = best_options + remaining_options
    
    for option in all_options:
        if option['match']['index'] in used_matches:
            continue
            
        nuova_quota = quota_totale * option['quota']
        
        # Aggiungi se non abbiamo ancora il minimo, o se ci avvicina al target senza superare il max
        if len(schedina) < min_partite or (nuova_quota <= quota_max and len(schedina) < 10):
            schedina.append({
                'index': option['match']['index'],
                'data': option['match']['data'],
                'orario': option['match']['orario'],
                'squadra1': option['match']['squadra1'],
                'squadra2': option['match']['squadra2'],
                'manifesto': option['match']['manifesto'],
                'torneo_nome': tornei_dict.get(option['match']['manifesto'], option['match']['manifesto']) if tornei_dict else option['match']['manifesto'],
                'risultato': option['risultato'],
                'quota': option['quota']
            })
            quota_totale = nuova_quota
            used_matches.add(option['match']['index'])
            
            # Verifica se abbiamo raggiunto i criteri
            if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
                print(f"     ✅ Schedina completata: {len(schedina)} partite, quota {quota_totale:.2f}")
                return schedina, quota_totale
            
            # Se abbiamo superato il massimo con il minimo di partite, ferma
            if quota_totale > quota_max and len(schedina) >= min_partite:
                break
    
    # Verifica finale
    if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
        return schedina, quota_totale
    else:
        return None, f"Strategia bilanciata: {len(schedina)} partite, quota {quota_totale:.2f} (fuori range)"

def generate_low_quotes_first(all_options, quota_min, quota_max, min_partite, tornei_dict):
    """Strategia quote basse: inizia con quote basse e aggiunge gradualmente"""
    print(f"     Strategia quote basse prima")
    
    # Ordina per quota crescente
    all_options.sort(key=lambda x: x['quota'])
    
    schedina = []
    quota_totale = 1.0
    used_matches = set()
    
    for option in all_options:
        if option['match']['index'] in used_matches:
            continue
            
        nuova_quota = quota_totale * option['quota']
        
        # Aggiungi se non supera il massimo o se non abbiamo ancora il minimo
        if nuova_quota <= quota_max or len(schedina) < min_partite:
            schedina.append({
                'index': option['match']['index'],
                'data': option['match']['data'],
                'orario': option['match']['orario'],
                'squadra1': option['match']['squadra1'],
                'squadra2': option['match']['squadra2'],
                'manifesto': option['match']['manifesto'],
                'torneo_nome': tornei_dict.get(option['match']['manifesto'], option['match']['manifesto']) if tornei_dict else option['match']['manifesto'],
                'risultato': option['risultato'],
                'quota': option['quota']
            })
            quota_totale = nuova_quota
            used_matches.add(option['match']['index'])
            
            # Verifica se abbiamo raggiunto i criteri
            if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
                print(f"     ✅ Schedina completata: {len(schedina)} partite, quota {quota_totale:.2f}")
                return schedina, quota_totale
    
    # Verifica finale
    if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
        return schedina, quota_totale
    else:
        return None, f"Quote basse prima: {len(schedina)} partite, quota {quota_totale:.2f} (fuori range)"

def generate_medium_quotes(all_options, quota_min, quota_max, min_partite, tornei_dict):
    """Strategia quote medie: usa quote nel range 1.5-3.0"""
    print(f"     Strategia quote medie")
    
    # Filtra per quote medie
    medium_options = [opt for opt in all_options if 1.5 <= opt['quota'] <= 3.0]
    if not medium_options:
        medium_options = all_options  # Fallback
    
    schedina = []
    quota_totale = 1.0
    used_matches = set()
    
    # Mescola per varietà
    random.shuffle(medium_options)
    
    for option in medium_options:
        if option['match']['index'] in used_matches:
            continue
            
        nuova_quota = quota_totale * option['quota']
        
        if nuova_quota <= quota_max or len(schedina) < min_partite:
            schedina.append({
                'index': option['match']['index'],
                'data': option['match']['data'],
                'orario': option['match']['orario'],
                'squadra1': option['match']['squadra1'],
                'squadra2': option['match']['squadra2'],
                'manifesto': option['match']['manifesto'],
                'torneo_nome': tornei_dict.get(option['match']['manifesto'], option['match']['manifesto']) if tornei_dict else option['match']['manifesto'],
                'risultato': option['risultato'],
                'quota': option['quota']
            })
            quota_totale = nuova_quota
            used_matches.add(option['match']['index'])
            
            if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
                print(f"     ✅ Schedina completata: {len(schedina)} partite, quota {quota_totale:.2f}")
                return schedina, quota_totale
    
    if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
        return schedina, quota_totale
    else:
        return None, f"Quote medie: {len(schedina)} partite, quota {quota_totale:.2f} (fuori range)"

def generate_controlled_random(all_options, quota_min, quota_max, min_partite, tornei_dict):
    """Strategia casuale controllata: casuale ma con controlli intelligenti"""
    print(f"     Strategia casuale controllata")
    
    for attempt in range(50):  # Massimo 50 tentativi
        schedina = []
        quota_totale = 1.0
        used_matches = set()
        available_options = [opt for opt in all_options]
        random.shuffle(available_options)
        
        for option in available_options:
            if option['match']['index'] in used_matches:
                continue
                
            nuova_quota = quota_totale * option['quota']
            
            # Logica intelligente: se siamo vicini al target, sii più selettivo
            if len(schedina) >= min_partite and quota_totale >= quota_min:
                if nuova_quota > quota_max:
                    continue  # Salta se supera il massimo
            
            if nuova_quota <= quota_max or len(schedina) < min_partite:
                schedina.append({
                    'index': option['match']['index'],
                    'data': option['match']['data'],
                    'orario': option['match']['orario'],
                    'squadra1': option['match']['squadra1'],
                    'squadra2': option['match']['squadra2'],
                    'manifesto': option['match']['manifesto'],
                    'torneo_nome': tornei_dict.get(option['match']['manifesto'], option['match']['manifesto']) if tornei_dict else option['match']['manifesto'],
                    'risultato': option['risultato'],
                    'quota': option['quota']
                })
                quota_totale = nuova_quota
                used_matches.add(option['match']['index'])
                
                if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
                    print(f"     ✅ Schedina completata (tentativo {attempt+1}): {len(schedina)} partite, quota {quota_totale:.2f}")
                    return schedina, quota_totale
        
        # Se questo tentativo non ha funzionato, prova di nuovo
        if len(schedina) >= min_partite and quota_min <= quota_totale <= quota_max:
            return schedina, quota_totale
    
    return None, f"Casuale controllata: falliti 50 tentativi"

def generate_attendibile_schedina_improved(df, quota_max, min_partite=1, selected_tournaments=None, selected_dates=None, filter_matches_func=None, convert_quota_func=None, tornei_dict=None, convert_time_func=None):
    """Genera una schedina Attendibile migliorata con debug"""
    print(f"🛡️ [DEBUG] Generazione schedina attendibile:")
    print(f"   Parametri: quota_max={quota_max}, min_partite={min_partite}")
    print(f"   Filtri: tornei={selected_tournaments}, date={selected_dates}")
    
    df_filtered = filter_matches_func(selected_tournaments, selected_dates)
    print(f"   Partite dopo filtri: {len(df_filtered)}")
    
    if df_filtered.empty:
        print("❌ [DEBUG] Nessuna partita disponibile dopo i filtri")
        return None, "Nessuna partita disponibile per i tornei selezionati"
    
    # Usa TUTTE le possibili scommesse per schedina attendibile (filtrando per quote basse)
    valid_options = []
    quote_stats = {'found': 0, 'valid': 0}
    
    for idx, row in df_filtered.iterrows():
        # Ottieni tutte le possibili scommesse per questa partita
        available_bets = get_all_possible_bets(row, convert_quota_func)
        
        for bet in available_bets:
            quote_stats['found'] += 1
            
            # Per schedina attendibile, considera solo quote <= quota_max
            if bet['quota'] <= quota_max:
                valid_options.append({
                    'index': idx,
                    'data': row['data'],
                    'orario': convert_time_func(row['orario']) if convert_time_func else row['orario'],
                    'squadra1': row['squadra1'],
                    'squadra2': row['squadra2'],
                    'manifesto': row['manifesto'],
                    'quota': bet['quota'],
                    'tipo': bet['column'],
                    'risultato': bet['display']
                })
                quote_stats['valid'] += 1
    
    print(f"   Quote esaminate: {quote_stats['found']}, valide (≤{quota_max}): {quote_stats['valid']}")
    print(f"   Opzioni attendibili disponibili: {len(valid_options)}")
    
    if not valid_options:
        print(f"❌ [DEBUG] Nessuna partita con quote ≤ {quota_max} trovata")
        return None, f"Nessuna partita con quote <= {quota_max} trovata"
    
    # Strategia per attendibile: ordina per quota crescente e seleziona le migliori
    valid_options.sort(key=lambda x: x['quota'])
    
    schedina = []
    quota_totale = 1.0
    used_matches = set()
    
    print(f"   🎯 Generazione attendibile con {len(valid_options)} opzioni")
    
    for option in valid_options:
        if option['index'] in used_matches:
            continue
            
        nuova_quota = quota_totale * option['quota']
        
        # Aggiungi se non supera il massimo o se non abbiamo ancora il minimo
        if nuova_quota <= quota_max or len(schedina) < min_partite:
            schedina.append({
                'index': option['index'],
                'data': option['data'],
                'orario': option['orario'],
                'squadra1': option['squadra1'],
                'squadra2': option['squadra2'],
                'manifesto': option['manifesto'],
                'torneo_nome': tornei_dict.get(option['manifesto'], option['manifesto']) if tornei_dict else option['manifesto'],
                'risultato': option['risultato'],
                'quota': option['quota']
            })
            quota_totale = nuova_quota
            used_matches.add(option['index'])
            
            print(f"     Aggiunta partita {len(schedina)}: {option['squadra1']} vs {option['squadra2']} - {option['risultato']} ({option['quota']:.2f})")
            
            # Verifica se abbiamo raggiunto i criteri
            if len(schedina) >= min_partite and quota_totale <= quota_max:
                print(f"   ✅ Schedina attendibile completata: {len(schedina)} partite, quota {quota_totale:.2f}")
                return schedina, quota_totale
    
    # Verifica finale
    if len(schedina) >= min_partite and quota_totale <= quota_max:
        print(f"   ✅ Schedina attendibile finale: {len(schedina)} partite, quota {quota_totale:.2f}")
        return schedina, quota_totale
    else:
        print(f"   ❌ Schedina attendibile non valida: {len(schedina)} partite, quota {quota_totale:.2f}")
        return None, f"Impossibile generare una schedina attendibile con almeno {min_partite} partite e quota massima {quota_max}"

def get_result_label(column):
    """Converte il nome della colonna in etichetta risultato"""
    labels = {
        '1x': '1X',
        '2x': '2X', 
        '12': '1/2',
        'o1.5': 'Over 1.5',
        'casaSI': 'Casa Gol',
        'ospiteSI': 'Ospite Gol',
        'h1': 'H1',
        'h2': 'H2'
    }
    return labels.get(column, column.upper())