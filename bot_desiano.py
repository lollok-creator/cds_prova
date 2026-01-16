import telebot
import requests
from bs4 import BeautifulSoup
from PIL import Image, ImageDraw, ImageFont
import io

# --- CONFIGURAZIONE ---
TOKEN = '8389840462:AAEsXBYeOEl8bXoKD2ANefLTxsEeOdliQdc'
URL_CSI = "https://www.csi.milano.it/partite-del-giorno.html?societa=DESIANO&sport=&data=2026-01-16&data_a=2026-01-18&filtro_sub=Filtra"

bot = telebot.TeleBot(TOKEN)

def check_csi_access():
    """Verifica se il sito è raggiungibile e restituisce lo stato"""
    try:
        header = {'User-Agent': 'Mozilla/5.0'} # Simula un browser per evitare blocchi
        response = requests.get(URL_CSI, timeout=10, headers=header)
        
        # Log di controllo in console
        print(f"[LOG] Tentativo di accesso: {URL_CSI}")
        print(f"[LOG] Status Code: {response.status_code}")
        
        if response.status_code == 200:
            return True, response.text
        else:
            return False, f"Errore {response.status_code}: Il sito risponde ma non è accessibile."
    except requests.exceptions.RequestException as e:
        print(f"[LOG] Errore di connessione: {e}")
        return False, "Sito non raggiungibile (Timeout o errore di rete)."

def get_data_csi(html_text):
    """Estrae i dati dall'HTML se l'accesso è riuscito"""
    soup = BeautifulSoup(html_text, 'html.parser')
    partite = []
    tables = soup.find_all('table')
    
    for table in tables:
        rows = table.find_all('tr')
        if len(rows) > 1:
            cols = rows[1].find_all('td')
            if len(cols) >= 5:
                partite.append({
                    "casa": cols[1].get_text(strip=True),
                    "trasferta": cols[3].get_text(strip=True),
                    "info": f"{cols[4].get_text(strip=True)} - {cols[5].get_text(strip=True)}",
                    "campo": cols[7].get_text(strip=True) if len(cols) > 7 else "N.D."
                })
    return partite

# --- COMANDI BOT ---

@bot.message_handler(commands=['partite'])
def send_calendar(message):
    bot.send_message(message.chat.id, "🔍 Verifica connessione al sito CSI...")
    
    successo, risultato = check_csi_access()
    
    if successo:
        bot.send_message(message.chat.id, "✅ Accesso al sito riuscito! Elaboro i dati...")
        data = get_data_csi(risultato)
        
        if data:
            # Qui si richiama la funzione create_image (usa quella del messaggio precedente)
            # img_buffer = create_image(data)
            # bot.send_photo(message.chat.id, img_buffer)
            bot.send_message(message.chat.id, f"Trovate {len(data)} partite. Generazione immagine in corso...")
        else:
            bot.send_message(message.chat.id, "⚠️ Accesso OK, ma nessuna partita trovata per queste date.")
    else:
        bot.send_message(message.chat.id, f"❌ Errore di accesso: {risultato}")

print("Bot avviato...")
bot.polling()