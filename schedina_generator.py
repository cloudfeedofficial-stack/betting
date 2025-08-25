#!/usr/bin/env python3
"""
Generatore di schedine grafiche professionali
"""

from PIL import Image, ImageDraw, ImageFont
import os
import io
import base64
from datetime import datetime

class SchedinaGraphicGenerator:
    def __init__(self):
        self.width = 800
        self.height = 600  # Altezza base, verrà adattata
        self.margin = 40
        self.colors = {
            'background': '#FFFFFF',
            'header': '#1E3A8A',  # Blu scuro
            'header_text': '#FFFFFF',
            'border': '#E5E7EB',  # Grigio chiaro
            'text_primary': '#1F2937',  # Grigio scuro
            'text_secondary': '#6B7280',  # Grigio medio
            'accent': '#10B981',  # Verde
            'quota_bg': '#F3F4F6',  # Grigio molto chiaro
            'total_bg': '#FEF3C7',  # Giallo chiaro
            'total_border': '#F59E0B'  # Arancione
        }
        
    def get_font(self, size, bold=False):
        """Ottiene il font appropriato"""
        try:
            if bold:
                return ImageFont.truetype("arial.ttf", size)
            else:
                return ImageFont.truetype("arial.ttf", size)
        except:
            # Fallback al font di default
            return ImageFont.load_default()
    
    def get_dynamic_result_font(self, result_text):
        """Calcola la dimensione del font ottimale per il risultato"""
        text_length = len(result_text)
        
        # Regole per dimensione font basate sulla lunghezza del testo
        if text_length <= 1:  # "1", "2", "X"
            font_size = 18
        elif text_length <= 2:  # "12", "1X", "2X", "NG"
            font_size = 16
        elif text_length <= 4:  # "o1.5", "u2.5", "Goal"
            font_size = 14
        elif text_length <= 6:  # "casaSI", "ospiteSI"
            font_size = 12
        else:  # Testi molto lunghi
            font_size = 10
        
        return font_size, self.get_font(font_size, bold=True)
    
    def calculate_height(self, schedina):
        """Calcola l'altezza necessaria per la schedina"""
        base_height = 200  # Header + footer
        match_height = 80   # Altezza per ogni partita
        spacing = 10       # Spazio tra partite
        
        total_height = base_height + (len(schedina) * match_height) + (len(schedina) * spacing)
        return max(600, total_height)
    
    def draw_header(self, draw, width, custom_banner=None):
        """Disegna l'header della schedina"""
        if custom_banner:
            # Usa banner personalizzato
            return self.draw_custom_header(draw, width, custom_banner)
        else:
            # Header standard
            header_height = 60
            
            # Sfondo header
            draw.rectangle([0, 0, width, header_height], fill=self.colors['header'])
            
            # Titolo centrato
            title_font = self.get_font(28, bold=True)
            title = "SCHEDINA CALCIO"
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (width - title_width) // 2
            draw.text((title_x, 15), title, fill=self.colors['header_text'], font=title_font)
            
            return header_height
    
    def draw_custom_header(self, draw, width, banner_path):
        """Disegna header con banner personalizzato"""
        try:
            # Questo metodo ora restituisce solo l'altezza
            # Il banner verrà incollato nella funzione generate_schedina_image
            banner = Image.open(banner_path)
            
            # Calcola le dimensioni finali
            banner_width = width
            banner_height = int((banner.height * banner_width) / banner.width)
            
            # Limita l'altezza massima
            max_height = 120
            if banner_height > max_height:
                banner_height = max_height
            
            return banner_height
        except Exception as e:
            print(f"Errore nel caricamento del banner: {e}")
            # Fallback all'header standard
            return self.draw_header(draw, width, None)
    
    def draw_match(self, draw, match, y_pos, width, match_num):
        """Disegna una singola partita"""
        match_height = 70
        x_margin = self.margin
        
        # Sfondo della partita
        draw.rectangle([x_margin, y_pos, width - x_margin, y_pos + match_height], 
                      fill=self.colors['quota_bg'], outline=self.colors['border'], width=1)
        
        # Numero partita
        num_font = self.get_font(16, bold=True)
        draw.text((x_margin + 10, y_pos + 10), f"{match_num}.", 
                 fill=self.colors['text_primary'], font=num_font)
        
        # Data e orario
        date_font = self.get_font(12)
        date_text = f"{match['data']} - {match['orario']}"
        draw.text((x_margin + 40, y_pos + 8), date_text, 
                 fill=self.colors['text_secondary'], font=date_font)
        
        # Squadre
        teams_font = self.get_font(16, bold=True)
        teams_text = f"{match['squadra1']} vs {match['squadra2']}"
        # Tronca se troppo lungo
        if len(teams_text) > 35:
            teams_text = teams_text[:32] + "..."
        draw.text((x_margin + 40, y_pos + 25), teams_text, 
                 fill=self.colors['text_primary'], font=teams_font)
        
        # Torneo
        tournament_font = self.get_font(11)
        tournament_text = match.get('torneo_nome', match.get('manifesto', ''))
        if len(tournament_text) > 40:
            tournament_text = tournament_text[:37] + "..."
        draw.text((x_margin + 40, y_pos + 45), tournament_text, 
                 fill=self.colors['text_secondary'], font=tournament_font)
        
        # Risultato e quota (a destra)
        result_text = match['risultato']
        quota_text = f"{match['quota']:.2f}"
        
        # Calcola dimensioni dinamiche per il riquadro del risultato
        result_font_size, result_font = self.get_dynamic_result_font(result_text)
        quota_font = self.get_font(16, bold=True)
        
        # Calcola larghezza del testo per dimensionare il riquadro
        bbox = draw.textbbox((0, 0), result_text, font=result_font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # Dimensioni del riquadro con padding
        padding_x = 8
        padding_y = 6
        box_width = max(30, text_width + padding_x * 2)  # Minimo 30px
        box_height = max(24, text_height + padding_y * 2)  # Minimo 24px
        
        # Posiziona a destra
        quota_x = width - x_margin - 60
        result_x = quota_x - box_width - 10  # 10px di spazio tra risultato e quota
        
        # Centro verticale del riquadro
        box_y = y_pos + (match_height - box_height) // 2
        
        # Sfondo per risultato (dimensioni dinamiche)
        draw.rectangle([result_x, box_y, result_x + box_width, box_y + box_height], 
                      fill=self.colors['accent'], outline=self.colors['accent'])
        
        # Centra il testo nel riquadro
        text_x = result_x + (box_width - text_width) // 2
        text_y = box_y + (box_height - text_height) // 2
        draw.text((text_x, text_y), result_text, fill='white', font=result_font)
        
        # Quota
        draw.text((quota_x, y_pos + 20), quota_text, 
                 fill=self.colors['text_primary'], font=quota_font)
        
        return match_height + 10  # Altezza + spazio
    
    def draw_total(self, draw, quota_totale, num_partite, y_pos, width):
        """Disegna il totale della schedina"""
        total_height = 60
        x_margin = self.margin
        
        # Sfondo totale
        draw.rectangle([x_margin, y_pos, width - x_margin, y_pos + total_height], 
                      fill=self.colors['total_bg'], outline=self.colors['total_border'], width=2)
        
        # Testo riassuntivo
        summary_font = self.get_font(16, bold=True)
        summary_text = f"TOTALE: {num_partite} partite"
        draw.text((x_margin + 20, y_pos + 10), summary_text, 
                 fill=self.colors['text_primary'], font=summary_font)
        
        # Quota totale (grande, a destra)
        quota_font = self.get_font(24, bold=True)
        quota_text = f"QUOTA: {quota_totale:.2f}"
        quota_bbox = draw.textbbox((0, 0), quota_text, font=quota_font)
        quota_width = quota_bbox[2] - quota_bbox[0]
        quota_x = width - x_margin - quota_width - 20
        draw.text((quota_x, y_pos + 15), quota_text, 
                 fill=self.colors['text_primary'], font=quota_font)
        
        return total_height
    
    def draw_footer(self, draw, y_pos, width):
        """Disegna il footer della schedina"""
        footer_height = 40
        
        # Linea separatrice
        draw.line([self.margin, y_pos, width - self.margin, y_pos], 
                 fill=self.colors['border'], width=1)
        
        # Testo footer
        footer_font = self.get_font(12)
        footer_text = "Gioca responsabilmente"
        footer_bbox = draw.textbbox((0, 0), footer_text, font=footer_font)
        footer_width = footer_bbox[2] - footer_bbox[0]
        footer_x = (width - footer_width) // 2
        draw.text((footer_x, y_pos + 15), footer_text, 
                 fill=self.colors['text_secondary'], font=footer_font)
        
        return footer_height
    
    def generate_schedina_image(self, schedina, quota_totale, custom_banner=None):
        """Genera l'immagine della schedina"""
        # Calcola altezza necessaria (considerando il banner personalizzato)
        base_height = self.calculate_height(schedina)
        if custom_banner:
            try:
                banner = Image.open(custom_banner)
                banner_height = min(120, int((banner.height * self.width) / banner.width))
                height = base_height + banner_height - 60  # Sostituisce l'header standard
            except:
                height = base_height
        else:
            height = base_height
        
        # Crea l'immagine
        img = Image.new('RGB', (self.width, height), self.colors['background'])
        draw = ImageDraw.Draw(img)
        
        # Gestisci header personalizzato o standard
        if custom_banner:
            try:
                # Carica e ridimensiona il banner
                banner = Image.open(custom_banner)
                banner_width = self.width
                banner_height = int((banner.height * banner_width) / banner.width)
                
                # Limita l'altezza massima
                max_height = 120
                if banner_height > max_height:
                    banner_height = max_height
                    banner_width = int((banner.width * banner_height) / banner.height)
                
                banner = banner.resize((banner_width, banner_height), Image.Resampling.LANCZOS)
                
                # Incolla il banner
                x_offset = (self.width - banner_width) // 2
                img.paste(banner, (x_offset, 0))
                
                current_y = banner_height + 20
            except Exception as e:
                print(f"Errore nell'applicazione del banner: {e}")
                # Fallback all'header standard
                current_y = self.draw_header(draw, self.width, None)
                current_y += 20
        else:
            # Header standard
            current_y = self.draw_header(draw, self.width, None)
            current_y += 20
        
        # Disegna ogni partita
        for i, match in enumerate(schedina):
            match_height = self.draw_match(draw, match, current_y, self.width, i + 1)
            current_y += match_height
        
        current_y += 10  # Spazio prima del totale
        
        # Disegna totale
        total_height = self.draw_total(draw, quota_totale, len(schedina), current_y, self.width)
        current_y += total_height + 20
        
        # Disegna footer
        self.draw_footer(draw, current_y, self.width)
        
        return img
    
    def save_schedina_image(self, schedina, quota_totale, filename=None, custom_banner=None):
        """Salva l'immagine della schedina"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"schedina_{timestamp}.png"
        
        img = self.generate_schedina_image(schedina, quota_totale, custom_banner)
        
        # Assicurati che la directory esista
        os.makedirs('static/schedine', exist_ok=True)
        filepath = os.path.join('static/schedine', filename)
        
        img.save(filepath, 'PNG', quality=95)
        return filepath
    
    def generate_schedina_base64(self, schedina, quota_totale, custom_banner=None):
        """Genera l'immagine della schedina come stringa base64"""
        img = self.generate_schedina_image(schedina, quota_totale, custom_banner)
        
        # Converti in base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue()).decode()
        
        return f"data:image/png;base64,{img_str}"

# Funzione di utilità per l'app
def create_schedina_image(schedina, quota_totale, save_file=True, custom_banner=None):
    """Crea un'immagine della schedina"""
    generator = SchedinaGraphicGenerator()
    
    if save_file:
        # Salva file e restituisce il percorso
        filepath = generator.save_schedina_image(schedina, quota_totale, custom_banner=custom_banner)
        return filepath
    else:
        # Restituisce base64 per visualizzazione immediata
        return generator.generate_schedina_base64(schedina, quota_totale, custom_banner=custom_banner)