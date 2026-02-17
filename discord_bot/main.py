import discord
import json
import os
from discord.ext import commands

# Chargement de la config
with open('config.json') as f:
    config = json.load(f)

# --- 1. SETUP DES INTENTS (OBLIGATOIRE MAINTENANT) ---
intents = discord.Intents.default()
intents.message_content = True  # Pour lire les messages (commandes & insultes)
intents.members = True          # Pour voir les arrivées (greeting)

bot = commands.Bot(command_prefix=config['prefix'], intents=intents, help_command=None)

# Charger la base de données (si elle n'existe pas, on crée un dict vide)
try:
    with open('db.json', 'r') as f:
        bot.db = json.load(f)
except FileNotFoundError:
    bot.db = {"warns": {}}

# Sauvegarde automatique de la DB
def save_db():
    with open('db.json', 'w') as f:
        json.dump(bot.db, f, indent=4)

# --- 2. CHARGEMENT DES COGS (COMMANDES) ---
async def load_extensions():
    # On parcourt le dossier 'cogs' pour charger les fichiers
    for filename in os.listdir('./cogs'):
        if filename.endswith('.py'):
            await bot.load_extension(f'cogs.{filename[:-3]}')

# --- 3. ÉVÉNEMENTS GLOBAUX ---

@bot.event
async def on_ready():
    print(f'Connecté en tant que {bot.user} !')
    await bot.change_presence(activity=discord.Game(name="!help"))
    await load_extensions() # Charge les commandes au démarrage

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # --- GESTION DES MP (DM Logs) ---
    if isinstance(message.channel, discord.DMChannel):
        log_channel = bot.get_channel(1463123952187736160) # ID de ton channel de log MP
        if log_channel:
            embed = discord.Embed(
                title=f"Message privé de @{message.author}",
                description=message.content,
                color=0xfdfefe
            )
            await log_channel.send(embed=embed)
        return # On arrête là pour les MP

    # Important : permet aux commandes de fonctionner malgré l'event on_message
    await bot.process_commands(message)

# Lancement
bot.run(config['token'])