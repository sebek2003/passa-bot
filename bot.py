import discord
from discord.ext import commands
import json
import os
import time

# WPISZ TUTAJ ID KANAŁU
CHANNEL_ID = 1305850312971517952 

DATA_FILE = "passy.json"

def load_data():
    if not os.path.exists(DATA_FILE): return {}
    with open(DATA_FILE, "r") as f: return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f: json.dump(data, f, indent=4)

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_message(message):
    if message.author.bot: return
    
    # SPRAWDZENIE KANAŁU
    if message.channel.id != CHANNEL_ID:
        return

    user_id = str(message.author.id)
    data = load_data()
    now = time.time()

    if user_id not in data:
        data[user_id] = {"count": 0, "streak": 0, "last_timestamp": now}

    # Reset jeśli minęło więcej niż 24h
    if now - data[user_id]["last_timestamp"] > 86400:
        data[user_id]["streak"] = 0
        data[user_id]["count"] = 0
    
    data[user_id]["last_timestamp"] = now

    if len(message.content) >= 4 and data[user_id]["count"] < 3:
        data[user_id]["count"] += 1
        
        if data[user_id]["count"] == 3:
            data[user_id]["streak"] += 1
            await message.channel.send(f"🔥 {message.author.name} ma już passę: {data[user_id]['streak']}!")
            
            # Automatyczne rangi co 25
            streak = data[user_id]["streak"]
            if streak > 0 and streak % 25 == 0:
                role_name = f"🔥PASSA {streak}"
                guild = message.guild
                role = discord.utils.get(guild.roles, name=role_name)
                if not role:
                    role = await guild.create_role(name=role_name, reason="Automatyczna nagroda")
                
                if role not in message.author.roles:
                    await message.author.add_roles(role)
                    await message.channel.send(f"Gratulacje! {message.author.mention} zdobywa rangę {role_name}!")
            
        save_data(data)

    await bot.process_commands(message)

bot.run('MTUyNTQxMzA2NjQ3MTI0NzkzMg.GGlmDV.KqjZWt3iYgaDjn1-mwdZhivMVkPkF9eSVdZaKs')