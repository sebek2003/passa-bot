import discord
from discord.ext import commands
import json
import os
import datetime

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

CHANNEL_TO_WATCH = 1305850312971517952
RESULT_CHANNEL = 1525412447354224651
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
    today = str(datetime.date.today())
    uid = str(message.author.id)

    # 1. Reset globalny o północy
    if data.get("last_reset") != today:
        data = {"users": {}, "last_reset": today}
    
    if uid not in data["users"]:
        data["users"][uid] = {"count": 0, "passa": 0, "last_date": None}

    user = data["users"][uid]

    # 2. Sprawdzenie czy użytkownik już dzisiaj zdobył passę
    if user["last_date"] == today:
        return # Przestaje słuchać dla tego użytkownika dzisiaj

    # 3. Liczenie wiadomości (min 4 znaki)
    if len(message.content) >= 4:
        user["count"] += 1

        if user["count"] >= 3:
            user["count"] = 0
            user["passa"] += 1
            user["last_date"] = today # Zapisujemy, że dzisiaj już "zaliczył"
            
            channel = bot.get_channel(RESULT_CHANNEL)
            if channel:
                await channel.send(f"Użytkownik {message.author.mention} ma już 🔥{user['passa']} passy!")
        
        save_data(data)

bot.run(os.environ['TOKEN'])
