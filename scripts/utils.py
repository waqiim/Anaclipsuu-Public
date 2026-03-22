import sqlite3
import json
import discord
import random
from discord.ext import commands as cmd
from discord import app_commands
import os
import shutil
import sys



db_url = os.path.join(os.getenv("APPDATA"), 'Anaclipsuu', 'data.db')

#db_url = './data/data.db'

print(db_url)

# Réception Données SQL
def getRowsDB(request : str) -> list:
    try:
        con = sqlite3.connect(db_url)
        c = con.cursor()
        c.execute(request)
        return c.fetchall()
    except Exception as e:
        print(e)
        
        
# Envoie Données SQL
def setRowsDB(request : str):
    try:
        con = sqlite3.connect(db_url)
        c = con.cursor()
        c.execute(request)
        
        con.commit()
        
        con.close()
    except Exception as e:
        print(e)

# Optenir le nombre de donnée 
def getCountDB(request : str) -> int:
    try:
        con = sqlite3.connect(db_url)
        c = con.cursor()
        c.execute(request)
        return int(c.fetchone()[0])
    except Exception as e:
        print(e)
    
    con.close()

def open_json(file : str) -> dict :
    try:
        with open(file, 'r') as jsfile:
            return json.load(jsfile)

    except Exception as e:
        print(e)


def random_surv() -> str:
    surv = random.randint(0,5)

    all_surv = ['Dwight Fairfield', 'Meg Thomas', 'Claudette Morel', 'Jake Park', 'Nea Karlsson', 'Bill Overbeck']

    return all_surv[surv]

def medal_selection(num : int) -> str:
    if num == 1:
        return "🥇"
    elif num == 2:
        return "🥈"
    elif num == 3:
        return "🥉"
    else:
        return "🏅"
    
def reset_db():
    setRowsDB(f"UPDATE users SET jointime=0")
    
def isadmin(id : int) -> bool:
    # Anasuu / Waqim / BX / Bibi
    if id in [960633800696672287,694895977051586650,696329080173494342,856768627272450079]:
        return True
    else:
        return False

    
# Ouverture du fichier json
jsfile = open_json('data/data.json')

# Configuration du Twitch Anaclipsuu
TWITCH_TOKEN = jsfile["TWITCH_TOKEN"]
TWITCH_CLIENT_ID = jsfile["TWITCH_CLIENT_ID"]
BROADCASTER_ID = jsfile["BROADCASTER_ID"]
TWITCH_CHANNEL = jsfile["TWITCH_CHANNEL"]

# Configuration du Bot Anasuuclip
DISCORD_TOKEN = jsfile["DISCORD_TOKEN"]
DISCORD_CHANNEL_ID = jsfile["DISCORD_CHANNEL_ID"]


def help_embed(interaction : discord.Interaction = 0, discord_id : int = 0):
    embed = discord.Embed(title="Voici toutes les commandes disponibles sur Discord", color=0x3d36ba)
    embed.set_thumbnail(url="https://logodownload.org/wp-content/uploads/2017/11/discord-logo-1-1.png")
    embed.add_field(name="/login", value="Lie le compte discord à twitch.", inline=False)
    embed.add_field(name="/join", value="Permet de rejoindre la file d'attente.", inline=False)
    embed.add_field(name="/leave", value="Permet de quitter la file d'attente.", inline=False)
    embed.add_field(name="/list", value="Affiche les 4 premières personnes de la liste d'attente ainsi que ton positionnement.", inline=False)

    if interaction:
        if isadmin(interaction.user.id):
            embed.add_field(name="", value="", inline=False)
            embed.add_field(name="- Commandes Admin -", value="", inline=False)
            embed.add_field(name="/choice", value="Fait le choix des 3 premiers de la liste d'attente.", inline=False)
            embed.add_field(name="/choicepp", value="Fait le choix des 4 premiers de la liste d'attente pour jouer en partie personnalisée.", inline=False)
            embed.add_field(name="/kicklist [utilisateur]", value="Enlève l'utilisateur de la file d'attente.", inline=False)
            embed.add_field(name="/modif [utilisateur] [valeur]", value="Modifie la valeur du jointime d'un utilisateur.", inline=False)
            embed.add_field(name="", value="", inline=False)
    
    if discord_id:
        if isadmin(discord_id):
            embed.add_field(name="", value="", inline=False)
            embed.add_field(name="- Commandes Admin -", value="", inline=False)
            embed.add_field(name="/choice", value="Fait le choix des 3 premiers de la liste d'attente.", inline=False)
            embed.add_field(name="/kicklist [utilisateur]", value="Enlève l'utilisateur de la file d'attente.", inline=False)
            embed.add_field(name="/modif [utilisateur] [valeur]", value="Modifie la valeur du jointime d'un utilisateur.", inline=False)
            embed.add_field(name="", value="", inline=False)
 

    embed.set_author(name="Information", icon_url="https://cdn.discordapp.com/app-icons/1380276271421849620/0002a627c837e1e4679b045698f1cdec.png?size=256")
    embed.set_footer(text="Si tu as un soucis, n'hésites pas à contacter le staff ! :)")


    embed2 = discord.Embed(title="Voici toutes les commandes disponibles sur Twitch", color=0xa12dc4)
    embed2.set_thumbnail(url="https://img.freepik.com/vecteurs-premium/logo-twitch_578229-259.jpg")
    embed2.add_field(name="!clips", value="Crée un clip de 30s et le répertorie dans le discord d'Anasuu.", inline=False)
    embed2.add_field(name="!join", value="Permet de rejoindre la file d'attente.", inline=False)
    embed2.add_field(name="!leave", value="Permet de quitter la file d'attente.", inline=False)
    embed2.add_field(name="!list", value="Affiche les 4 premières personnes de la liste d'attente.", inline=False)
    embed2.add_field(name="!ranklist", value="Affiche ton positionnement dans la liste d'attente.", inline=False)

    embed2.set_author(name="Information", icon_url="https://cdn.discordapp.com/app-icons/1380276271421849620/0002a627c837e1e4679b045698f1cdec.png?size=256")
    embed2.set_footer(text="Si tu as un soucis, n'hésites pas à contacter le staff ! :)")




    return embed,embed2


discord_client = cmd.Bot(command_prefix="!",
                   description="test",
                   intents=discord.Intents.all())
