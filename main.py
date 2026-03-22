import discord
from discord import app_commands
from discord.ext import commands as discord_commands
from twitchio.ext import commands
import requests
import datetime
import asyncio
from PIL import Image, ImageDraw, ImageFont, ImageTk
import tkinter as tk
import json
import sys
import os 
import keyboard

if getattr(sys, 'frozen', False): # Change le répertoire de travail
    # Cas exécutable (.exe)
    os.chdir(os.path.dirname(sys.executable))

import scripts.listing as listing
from scripts.utils import *


listin = listing.Listing()

user_deadbywho = []

not_allowed = "Vous n'avez pas la permission d'utiliser cette commande."

dev = False

#===========================
# ========  GUI  ==========
#===========================

def gui():
    """
    Page de démarage du logiciel
    """

    root = tk.Tk()


    root.overrideredirect(True)

    maincolor = "#BB80BB"

    root.configure(bg=maincolor)

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    win_width = 500
    win_height = 300
    # Charger la police personnalisée (TrueType Font)
    police = ImageFont.truetype("./font/Sombong Amat.ttf", size=60)

    # Créer une image avec Pillow
    image = Image.new("RGBA", (500, 100), (30, 30, 30, 255))  # fond sombre
    draw = ImageDraw.Draw(image)
    draw.text((47, 23), "Anaclipsuu", font=police)

    # Convertir l'image Pillow en image Tkinter
    tk_image = ImageTk.PhotoImage(image)

    # Afficher dans un Label Tkinter
    label = tk.Label(root, image=tk_image, bg="#1e1e1e")
    label.place(relx=0.5, rely=0.5, anchor='center')

    if dev:
        version = open('manifest.json', 'r')
    else:
        version = open('../manifest.json', 'r')
        
    version = json.load(version)["version"]

    version_label = tk.Label(root, text=version, font=('Arial', 10), bg=maincolor)
    version_label.place(relx=0, rely=1, y=-10, anchor='w')

    copyright_label = tk.Label(root, text="© Anafamily", font=('Arial', 10), bg=maincolor)
    copyright_label.place(relx=1, rely=1, y=-10, anchor='e')


    root.geometry(f"{win_width}x{win_height}+{screen_width // 2 - win_width // 2}+{screen_height // 2 - win_height // 2}")

    root.after(2000, lambda : root.destroy())


    root.attributes("-topmost", 1)

    root.mainloop() 


# Initialisation du Bot Discord
@discord_client.event
async def on_ready():
    await discord_client.tree.sync()
    activity = discord.Streaming(name="avec Anasuu", url="https://www.twitch.tv/anasuu")

    await discord_client.change_presence(status=discord.Status.online, activity=activity)
    print(f"[Discord] Connecté en tant que {discord_client.user}")



#===========================
# ======== Clips ==========
#===========================

# Commande qui envoie un message discord dès qu'un clip est crée
async def send_to_discord(url, timecode):
    chanel = discord_client.get_channel(DISCORD_CHANNEL_ID)

    if chanel:
        await chanel.send(f"# 🎬 - Nouveau clip\n## Créé  à {timecode}\n{url}")

#===========================
#===========================
#===========================




#===========================
# ===== File d'attente =====
#===========================


#========= Viewers ============

# Commande de la liaison twitch à discord
@discord_client.tree.command(name="login", description="Commande de connexion avec le compte twitch via discord.")
async def connect(interaction : discord.Interaction):
        a = listing.SetTwitchUser(listin)
        await interaction.response.send_modal(a)

            

# Commande de rejoindre la file d'attente
@discord_client.tree.command(name='join', description="Permet de rejoindre la file d'attente.")
async def join(interaction : discord.Interaction):
    if getCountDB(f"SELECT COUNT(*) FROM users WHERE discord_id={interaction.user.id}"):

        joinn = listin.join(discord_id=interaction.user.id)

        if not joinn:
            await interaction.response.send_message(f"{interaction.user.mention}, tu es déjà dans la file d'attente.", ephemeral=True)

        await interaction.response.send_message(f"Tu es maintenant inscrit dans la file d'attente {interaction.user.mention}.")
    else:
        await interaction.response.send_message(f"{interaction.user.mention}, tu n'es pas inscrit chez Anaclipsuu... Pour t'inscrire, utilise la commande /login et entre ton pseudo twitch. Si tu as besoin d'aide n'hésite pas à taper la commande /help ou à contacter le staff :)", ephemeral=True)


# Commande de quitter la file d'attente
@discord_client.tree.command(name="leave", description="Permet de quitter la file d'attente.")
async def leave(interaction : discord.Interaction):
    if getCountDB(f"SELECT COUNT(*) FROM users WHERE discord_id={interaction.user.id}"):

        leavee = listin.leave(discord_id=interaction.user.id)

        if not leavee:
            await interaction.response.send_message(f"{interaction.user.mention}, tu n'es pas dans la file d'attente.", ephemeral=True)

        await interaction.response.send_message(f"Tu es maintenant parti de la file d'attente {interaction.user.mention}.")
    else:
        await interaction.response.send_message(f"{interaction.user.mention}, tu n'es pas inscrit chez Anaclipsuu... Pour t'inscrire, utilise la commande /login et entre ton pseudo twitch. Si tu as besoin d'aide n'hésite pas à taper la commande /help ou à contacter le staff :)", ephemeral=True)



# Commande d'affichage de la file d'attente
@discord_client.tree.command(name="list", description="Permet de voir les 4 premières personnes dans la file d'attente afin d'anticiper divers problèmes.")
async def showchoice(interaction : discord.Interaction):
    users = listin.get_selection_users()
    embed = discord.Embed(title="Liste des viewers voulant jouer.", colour=0xc000f5)
    for i in range(len(users)):
        embed.add_field(name=medal_selection(i+1), value=f"<@{users[i][1]}> | {users[i][3]} : a joué {users[i][4]} fois", inline=False)

    if not len(users):
        embed.add_field(name="Aucun utilisateur dans la file d'attente.", value="", inline=False)

    all_rank = getRowsDB(f"SELECT discord_id FROM users WHERE onhold=1 ORDER BY jointime ASC")
    print(all_rank)
    try: 
        rank = all_rank.index((interaction.user.id,)) + 1
        print(rank)
        embed.set_footer(text=f"{interaction.user.name}, vous êtes à la {rank}e place.")

    except:
        embed.set_footer(text=f"{interaction.user.name}, vous n'êtes pas dans la file d'attente.")

    await interaction.response.send_message(embed=embed)

# Commande d'aide afin de voir toutes les commandes mis à disposition
@discord_client.tree.command(name="help", description="Affiche toutes les commandes disponibles.")
async def aide(interaction : discord.Interaction):
    embed_discord,embed_twitch = help_embed(interaction)

    await interaction.user.send(embed=embed_discord)
    await interaction.user.send(embed=embed_twitch)
    await interaction.response.send_message(f"{interaction.user.mention}, va vérifier dans tes MP pour voir les commandes disponible ;).", ephemeral=True)

#======== Admin ============

# Commande de la sélection des 3 permières personnes de la file d'attente
@discord_client.tree.command(name='choice', description="Permet de choisir les 3 premiers avec qui jouer.")
async def choice(interaction : discord.Interaction):  
    if isadmin(interaction.user.id):
        users = listin.selection_users()
        embed = discord.Embed(title="Voici les personnes avec qui tu vas jouer !", color=0x8f00f5)
        
        for i in range(len(users)):
            embed.add_field(name=medal_selection(i+1), value=f"<@{users[i][1]}> | {users[i][3]} : avait joué {users[i][4]} fois", inline=False)
        await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message(not_allowed, ephemeral=True)

@discord_client.tree.command(name='choicepp', description="Permet de choisir les 4 premiers avec qui jouer en partie personnalisée.")
async def choice(interaction : discord.Interaction):  
    if isadmin(interaction.user.id):
        users = listin.selection_userspp()
        embed = discord.Embed(title="Voici les personnes avec qui tu vas jouer !", color=0x00d8f5)
        
        for i in range(len(users)):
            embed.add_field(name=medal_selection(i+1), value=f"<@{users[i][1]}> | {users[i][3]} : avait joué {users[i][4]} fois", inline=False)
        await interaction.response.send_message(embed=embed)
    else:
        await interaction.response.send_message(not_allowed, ephemeral=True)

# Commande qui enlève une personne de la file d'attente
@discord_client.tree.command(name='kicklist', description="Commande qui permet d'enlever une personne d'une file d'attente.")
@app_commands.describe(membre="Utilisateur")
async def removelist(interaction : discord.Interaction, membre : discord.Member):
    if isadmin(interaction.user.id):

        listin.remove_list(membre.id)

        await interaction.response.send_message(f"L'utilisateur {membre.mention} à bien été enlevé de la liste d'attente !")
    else:
        await interaction.response.send_message(not_allowed, ephemeral=True)
# Modifie le JoinTime d'un utilisateur
@discord_client.tree.command(name="edit", description="Permet la modification du nombre de fois joué d'un utilisateur.")
@app_commands.describe(user = "Utilisateur", valeur = "Modification du Joint Time")
async def modifyjt(interaction : discord.Interaction, user: discord.Member, valeur : int):
    if isadmin(interaction.user.id):

        listin.set_jointime(valeur, user.id)

        await interaction.response.send_message(f"L'utilisateur {user.mention} a bien été modifier et possède maintenant {valeur} JT (jointime).")
    else:
        await interaction.response.send_message(not_allowed, ephemeral=True)

# Reset le Jointime du database
@discord_client.tree.command(name="reset", description="Permet la réinitialisation du JoinTime de la base de donnée.")
async def reset(interaction : discord.Interaction):
    if isadmin(interaction.user.id):
        await interaction.response.send_message(f"Êtes-vous sur de vouloir réinitialiser le jointime pour tout le monde ?", ephemeral=True, view=listing.Boutton_reset())
    else:
        await interaction.response.send_message(not_allowed, ephemeral=True)

        
#===========================
#===========================
#===========================






#===========================
# ===== Dead by Who ======= 
#===========================

# Commande pour rejoindre le mode de jeu DEADBYWHO
@discord_client.tree.command(name='deadbywho', description='Vous ajoute dans une liste qui quand elle atteint 4 personne choisi une personne pour devenir tueur')
async def deadbywho(interaction : discord.Interaction):
    global user_deadbywho

    user_deadbywho.append(interaction.user.id)

    await interaction.response.send_message(f"Vous avez rejoins la file d'attente pour le mode Deadbywho {interaction.user.mention}")

    if len(user_deadbywho) >= 5:
        killer = random.randint(0,4)
        for i in range(len(user_deadbywho)):
            user_member = await interaction.client.fetch_user(user_deadbywho[i])
            if i == killer:
                await user_member.send("Tu es Killer, ton rôle est de tuer tous les survivants sans te faire prendre dans la vocale. Bonne chance 😈")
            else:
                await user_member.send(f"Tu es survivant, met {random_surv()} en Survivant et essaye de gagner. Bonne chance 😉")
        
        user_deadbywho.clear()

#===========================
#===========================
#===========================


# Fonction qui crée le clip et qui renvoie les données le concernant 
def create_clip():
        url = f'https://api.twitch.tv/helix/clips?broadcaster_id={BROADCASTER_ID}'
        
        headers = {
            "Authorization": f"Bearer {TWITCH_TOKEN}",
            "Client-ID": TWITCH_CLIENT_ID,
            'Content-Type': 'application/json'
        }

        response = requests.post(url, headers=headers)
        if response.status_code == 202:
            clip_id = response.json()
            return clip_id #['data'][0]['edit_url'] 
        else:
            print("[Erreur Twitch]", response.text)
            return None

# Classe du Bot Twitch afin de l'Initialiser
class TwitchBot(commands.Bot):
    def __init__(self):
        super().__init__(
            token=TWITCH_TOKEN,
            prefix="!",
            initial_channels=[TWITCH_CHANNEL],
        )

    # Fonction de Démarage
    async def event_ready(self):
        print(f"[Twitch] Connecté en tant que {self.nick}")

    # Commande du clip Twitch
    @commands.command(name="clips")
    async def clip(self, ctx):
        print("[Twitch] Commande !clip reçue.")
        clip_url = create_clip() # Appel de fonction du système de création de clip
        if clip_url:
            url_time = f"https://api.twitch.tv/helix/streams?user_id={BROADCASTER_ID}"
            headers = {
                'Authorization': f'Bearer {TWITCH_TOKEN}',
                'Client-Id': TWITCH_CLIENT_ID,
                }
        
            get_date = requests.get(url_time, headers=headers) # Récupère les données concernant le stream afin de calculer le timecode
            
            if get_date.status_code == 200:
                date = get_date.json().get("data")[0].get('started_at').replace('Z', "").replace('T', ' ').replace("-", '/') # Récupération du timecode de manière structuré

            time_code = datetime.datetime.now().replace(microsecond=0) - (datetime.datetime.strptime(date, "%Y/%m/%d %H:%M:%S").replace(microsecond=0) + datetime.timedelta(hours=1)) # Calcul du timecode
            msg = f"🎬 - Nouveau clip créé  à {time_code} : https://clips.twitch.tv/{clip_url.get('data')[0].get('id')}" # Message Twitch
            print(f"Working ! : {msg}")

           
            await ctx.reply(msg) # Envoie du message sur Twitch
            await send_to_discord(f"https://clips.twitch.tv/{clip_url.get('data')[0].get('id')}", time_code) # Appel de la fonction d'envoie de message Discord
        else:
            print("Not working")

    @commands.command(name="join")
    async def join(self, ctx):
        user_id = ctx.author.id

        if getCountDB(f"SELECT COUNT(*) FROM users WHERE twitch_id={user_id}"):
            isonhold = getCountDB(f"SELECT COUNT(*) FROM users WHERE twitch_id={user_id} AND onhold=1")
            print(isonhold)
            
            if not isonhold:
                setRowsDB(f"UPDATE users SET onhold=1 WHERE twitch_id={user_id}")
                print("JOINED")
                await ctx.reply(f"{ctx.author.name}, tu as désormais rejoins la file d'attente ! anasuuSalut")
            else:
                await ctx.reply(f"{ctx.author.name}, tu es déjà dans la file d'attente anasuuFlemme.")
        else:
            await ctx.reply(f"{ctx.author.name}, il se pourrait qu'il y ait eu un souci avec la commande que tu as exécutée... Essaye de rejoindre le discord et de taper /login afin que tu puisses pleinement profiter du potentiel d'Anaclipsuu. Si le problème persiste, n'hésite pas à contacter un modérateur ! anasuuParfait")


    @commands.command(name="leave")
    async def leave(self, ctx):
        user_id = ctx.author.id
        
        if getCountDB(f"SELECT COUNT(*) FROM users WHERE twitch_id={user_id}"):
            isonhold = getCountDB(f"SELECT COUNT(*) FROM users WHERE twitch_id={user_id} AND onhold=1")
            print(isonhold)
            if isonhold:
                setRowsDB(f"UPDATE users SET onhold=0 WHERE twitch_id={user_id}")
                await ctx.reply(f"{ctx.author.name}, tu as désormais quitté la file d'attente !")
            else:
                await ctx.reply(f"{ctx.author.name}, tu n'es même pas dans la file d'attente anasuuFlemme.")
        else:
            await ctx.reply(f"{ctx.author.name}, il se pourrait qu'il y ait eu un souci avec la commande que tu as exécutée... Essaye de rejoindre le discord et de taper /login afin que tu puisses pleinement profiter du potentiel d'Anaclipsuu. Si le problème persiste, n'hésite pas à contacter un modérateur ! anasuuParfait")
  
    @commands.command(name="ranklist")
    async def ranklist(self, ctx):
        user_id = ctx.author.id
        all_rank = getRowsDB(f"SELECT twitch_id FROM users WHERE onhold=1 ORDER BY jointime ASC")
        print(all_rank)
        try: 
            rank = all_rank.index((int(user_id),)) + 1
            print(rank)
            await ctx.reply(f"{ctx.author.name}, vous êtes à la {rank}e place.")

        except:
            await ctx.reply(f"{ctx.author.name}, vous n'êtes pas dans la file d'attente.")


    @commands.command(name='list')
    async def liste(self, ctx):
        all_user = listin.get_selection_users()
        msg = "|"

        for i in range(len(all_user)):
            msg += f"{medal_selection(i+1)} {all_user[i][3]} |"
        
        if all_user == []:
            msg = "Aucune personne n'est dans la liste d'attente..."

        await ctx.reply(msg)

    @commands.command(name='help')
    async def help(self,ctx):
        user_id = ctx.author.id
        discord_id = getRowsDB(f"SELECT discord_id FROM users WHERE twitch_id={user_id}")

        if discord_id:
            discord_id = discord_id[0][0]
            discord_user = await discord_client.fetch_user(discord_id)
            if discord_user:

                embed_discord,embed_twitch = help_embed(discord_id=discord_id)

                await discord_user.send(embed=embed_discord)
                await discord_user.send(embed=embed_twitch)
                await ctx.reply(f"{ctx.author.name}, va vérifier dans tes MP Discord pour voir les commandes disponible ;).")
            else:
                await ctx.reply(f"{ctx.author.name}, il se pourrait qu'il y ait eu un souci avec la commande que tu as exécutée... Essaye de rejoindre le discord et de taper /login afin que tu puisses pleinement profiter du potentiel d'Anaclipsuu. Si le problème persiste, n'hésite pas à contacter un modérateur ! anasuuParfait")

        else:
            await ctx.reply(f"{ctx.author.name}, il se pourrait qu'il y ait eu un souci avec la commande que tu as exécutée... Essaye de rejoindre le discord et de taper /login afin que tu puisses pleinement profiter du potentiel d'Anaclipsuu. Si le problème persiste, n'hésite pas à contacter un modérateur ! anasuuParfait")

async def clips_keybind(bot):
    print("[Twitch] Commande !clip reçue.")
    clip_url = create_clip() # Appel de fonction du système de création de clip
    if clip_url:
        url_time = f"https://api.twitch.tv/helix/streams?user_id={BROADCASTER_ID}"
        headers = {
            'Authorization': f'Bearer {TWITCH_TOKEN}',
            'Client-Id': TWITCH_CLIENT_ID,
            }
        get_date = requests.get(url_time, headers=headers) # Récupère les données concernant le stream afin de calculer le timecode
        if get_date.status_code == 200:
            date = get_date.json().get("data")[0].get('started_at').replace('Z', "").replace('T', ' ').replace("-", '/') # Récupération du timecode de manière structuré
        time_code = datetime.datetime.now().replace(microsecond=0) - (datetime.datetime.strptime(date, "%Y/%m/%d %H:%M:%S").replace(microsecond=0) + datetime.timedelta(hours=1)) # Calcul du timecode
        msg = f"🎬 - Nouveau clip créé  à {time_code} : https://clips.twitch.tv/{clip_url.get('data')[0].get('id')}" # Message Twitch
        print(f"Working ! : {msg}")

        channel = bot.get_channel("anasuu")
        await channel.send(msg)

        await send_to_discord(f"https://clips.twitch.tv/{clip_url.get('data')[0].get('id')}", time_code) # Appel de la fonction d'envoie de message Discord
    else:
        print("Not working")


# Séparation du twitch et discord pour lancer en même temps
async def main():
    
    bot = TwitchBot() # Appel de la classe TwitchBot
    loop = asyncio.get_running_loop()

    # --- KEYBIND CLIP ---
    def on_clip_key():
        # On programme l'exécution du coroutine dans la boucle principale
        loop.call_soon_threadsafe(asyncio.create_task, clips_keybind(bot))

    keyboard.add_hotkey(")", on_clip_key)
    

    # Execution des 2 bots en même temps
    await asyncio.gather(
        discord_client.start(DISCORD_TOKEN),
        bot.start(),
    )

# Appel de la fonction du script principale à l'execution du Script
if __name__ == "__main__":
    gui()
    asyncio.run(main())