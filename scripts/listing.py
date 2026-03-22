import sqlite3
import requests
from discord.ui import Modal, TextInput
import asyncio
from scripts.utils import *


class Listing:
    def __init__(self):
        super().__init__()
        self.TWITCH_TOKEN = TWITCH_TOKEN
        self.TWITCH_CLIENT_ID = TWITCH_CLIENT_ID


        self.headers = {
            'Authorization': f'Bearer {self.TWITCH_TOKEN}',
            'Client-Id': self.TWITCH_CLIENT_ID,
            }

    # Retourne l'identifiant Twitch grâce à un pseudo
    def get_twitch_id(self, username : str) -> int:        
        response = requests.get(f'https://api.twitch.tv/helix/users?login={username}', headers=self.headers)

        return response.json()['data'][0]['id']
    
    # Retourne un pseudo Twitch grâce à un identifiant
    def get_twitch_username(self, twitch_id : int) -> str :
        response = requests.get(f'https://api.twitch.tv/helix/users?id={twitch_id}', headers=self.headers)
        
        return response.json()['data'][0]['login']
    
    # Vérifie si un utilisateur est présent dans la liste ou non
    def check_user(self, discord_id : int = None, twitch_id : int = None) -> bool :
        if discord_id:
            if getCountDB(f"SELECT COUNT(*) FROM users WHERE discord_id={discord_id}"):
                return True
        elif twitch_id:
            if getCountDB(f"SELECT COUNT(*) FROM users WHERE twitch_id={twitch_id}"):
                return True
        
        return False
    
    # Crée un utilisateur dans le sqlite
    def create_user(self, discord_id : int, twitch_id : int, twitch_username : str) -> None:
        try:
            if not getCountDB(f"SELECT COUNT(*) FROM users WHERE discord_id={discord_id}"):
                setRowsDB(f"INSERT INTO users VALUES(null,{discord_id},{twitch_id},'{twitch_username}',0,0)")
            else:
                setRowsDB(f"UPDATE users SET twitch_id={twitch_id},twitch_username='{twitch_username}' WHERE discord_id={discord_id}")
        except Exception as e:
            print(e)

    # Ajoute de 1 au nombre de fois que la personne a jouer
    def increase_jointime(self, userid : int) -> None:
        setRowsDB(f"UPDATE users SET jointime = jointime + 1 WHERE id={userid}")

    # Réduit de 1 au nombre de fois que la personne a jouer
    def decrease_jointime(self, userid : int) -> None:
        setRowsDB(f"UPDATE users SET jointime = jointime - 1 WHERE id={userid}")

    # Met à jour le jointime d'un utilisateur
    def set_jointime(self, num : int, userid : int) -> None:
        setRowsDB(f"UPDATE users SET jointime={num} WHERE discord_id={userid}")

    # Choisis les 3 premières personnes et les retire de la liste en augmentant le jointime
    def selection_users(self) -> tuple:
        users = getRowsDB("SELECT id,discord_id,twitch_id,twitch_username,jointime FROM users WHERE onhold=1 ORDER BY jointime ASC LIMIT 3")
        
        for user in users:
            setRowsDB(f"UPDATE users SET jointime=jointime+1,onhold=0 WHERE id={user[0]}")

        return users

    def selection_userspp(self) -> tuple:
        users = getRowsDB("SELECT id,discord_id,twitch_id,twitch_username,jointime FROM users WHERE onhold=1 ORDER BY jointime ASC LIMIT 4")
        
        for user in users:
            setRowsDB(f"UPDATE users SET jointime=jointime+1,onhold=0 WHERE id={user[0]}")

        return users
        
    # Affiche les 4 premières personnes de la file d'attente
    def get_selection_users(self) -> tuple:
        users = getRowsDB("SELECT id,discord_id,twitch_id,twitch_username,jointime FROM users WHERE onhold=1 ORDER BY jointime ASC LIMIT 4")
        print(users)
        return users

    # Rejoins la file d'attente
    def join(self, discord_id : int = None, twitch_id : int = None) -> bool:
        if discord_id:
            if not getRowsDB(f"SELECT onhold FROM users WHERE discord_id={discord_id}")[0][0]:
                setRowsDB(f"UPDATE users SET onhold = 1 WHERE discord_id={discord_id}")
                return True
        elif twitch_id:
            print(getRowsDB(f"SELECT onhold FROM users WHERE twitch_id={twitch_id}"))
            if not getRowsDB(f"SELECT onhold FROM users WHERE twitch_id={twitch_id}")[0][0]:
                setRowsDB(f"UPDATE users SET onhold = 1 WHERE twitch_id={twitch_id}")
                return True

        return False

    def leave(self, discord_id : int = None, twitch_id : int = None) -> bool:
        if discord_id:
            if getRowsDB(f"SELECT onhold FROM users WHERE discord_id={discord_id}")[0][0]:
                setRowsDB(f"UPDATE users SET onhold=0 WHERE discord_id={discord_id}")
                return True
    
        return False

        
    # Enlève un utilisateur de la file d'attente
    def remove_list(self, user : int) -> None:
        setRowsDB(f"UPDATE users SET onhold=0 WHERE discord_id={user}")

class SetTwitchUser(Modal):
    def __init__(self, mainclass):
        super().__init__(title="Entrez votre nom d'utilisateur Twitch")

        self.username_entry = TextInput(label="Nom d'Utilisateur", placeholder="Anasuu", required=True)
        self.add_item(self.username_entry)
        self.mainclass = mainclass

    async def on_submit(self, interaction : discord.Interaction):
        idd = await asyncio.to_thread(self.mainclass.get_twitch_id, self.username_entry.value)
        self.mainclass.create_user(interaction.user.id, idd, self.username_entry)
        await interaction.response.send_message(f"{interaction.user.mention} vous êtes désormais inscrit (ou réinscrit) en tant que {self.username_entry} sur Anaclipsuu !")
        
        embed_discord,embed_twitch = help_embed(interaction)
        
        await interaction.user.send(embed=embed_discord)
        await interaction.user.send(embed=embed_twitch)


class Boutton_reset(discord.ui.View):
    @discord.ui.button(label="Oui", style=discord.ButtonStyle.green)
    async def button_yes(self, interaction : discord.Interaction, button : discord.ui.Button):
        reset_db()
        await interaction.response.edit_message(content="La base de donnée a bien été réinitialisé !", view=None)

    @discord.ui.button(label="Non", style=discord.ButtonStyle.red)
    async def button_no(self, interaction : discord.Interaction, button : discord.ui.Button):
        await interaction.response.edit_message(content="La commande a été annulée avec succès !", view=None)