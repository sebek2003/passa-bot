import discord
from discord.ext import commands
import json
import os
import datetime

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Konfiguracja
CHANNEL_TO_WATCH = 1305850312971517952  # ID kanału z wiadomościami
RESULT_CHANNEL = 1525412447354224651    # ID kanału z wynikiem
DATA_FILE = "stats.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f: return json.load(f)
    return {"users": {}, "last_reset": str(datetime.date.today())}

def save_data(data):
    with open(DATA_FILE, "w") as f: json.dump(data, f)

@bot.event
async def on_message(message):
    if message.author.bot or message.channel.id != CHANNEL_TO_WATCH:
        return

    data = load_data()
    
    # Reset o północy
    today = str(datetime.date.today())
    if data["last_reset"] != today:
        data = {"users": {}, "last_reset": today}
        save_data(data)

    if len(message.content) >= 4:
        uid = str(message.author.id)
        if uid not in data["users"]:
            data["users"][uid] = {"count": 0, "passa": 0}
        
        data["users"][uid]["count"] += 1

        if data["users"][uid]["count"] >= 3:
            data["users"][uid]["count"] = 0
            data["users"][uid]["passa"] += 1
            
            channel = bot.get_channel(RESULT_CHANNEL)
            if channel:
                await channel.send(f"Użytkownik {message.author.mention} ma już 🔥{data['users'][uid]['passa']} passy!")
        
        save_data(data)

bot.run(os.environ['TOKEN'])
