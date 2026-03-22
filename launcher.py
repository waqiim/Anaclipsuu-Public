import requests
import os
import zipfile
import json
import customtkinter
import threading
import ctypes
import shutil
import sys
import subprocess
import hashlib

dev = False

class Analyse:
    """
    Tous les éléments afin de lancer sans aucun problème Anaclipsuu.
    """

    def __init__(self):
        if getattr(sys, 'frozen', False):
            self._destination = os.path.dirname(sys.executable) # Récupération du dossier en cours sous .exe
        else:
            self._destination = os.path.dirname(__file__) # Récupération du dossier en cours sous .py

        self._owner = 'waqiim'
        self._repo = "Anaclipsuu"
        self._TOKEN = "TOKEN"
        self._url = f"https://api.github.com/repos/{self._owner}/{self._repo}/releases/latest"
        self._headers = {"Authorization" : f"token {self._TOKEN}"}
        

    def analyse(self): # Processus principale de vérification et d'analyse
        print(self._verif_maj())
        if self._verif_maj() and self._askMessage("Une nouvelle version de Anaclipsuu à été trouvée. Voulez vous l'installer ?", "Mise à jour disponible") == 6 and not dev:
            self._download_zip(self._get_zip(self._url,self._headers))
            self.analyse()
        else:
            self._verif_files()
            self._lancement()
            self._quit_launcher()

    def _verif_files(self): # Vérification des fichiers
        app.change_statue("Vérification des fichiers")
        app.set_progress(0)

        if not os.path.exists("update.exe") and not dev: # Vérification de l'update.exe
            self._errorMessage("update.exe est introuvable. Vérifiez vos fichiers.", "update.exe Not Found")
            self._quit_launcher()

        folder_url = os.path.join(os.getenv("APPDATA"), 'Anaclipsuu') # Path menant au db situé dans le Local dans Appdata

        app.set_progress(0.25)
        if not os.path.exists(folder_url):
            os.mkdir(path=os.path.join(os.getenv("APPDATA"), 'Anaclipsuu')) # Création d'un dossier Anaclipsuu s'il n'existe pas dans ROAMING

        app.set_progress(0.50)
        db_url = os.path.join(os.getenv("APPDATA"), 'Anaclipsuu', 'data.db')

        app.set_progress(0.75) 
        if not os.path.exists(db_url):
            if dev:
                shutil.copy(src='data/data.db', dst=os.path.join(os.getenv("APPDATA"), 'Anaclipsuu')) # Création d'un db s'il n'existe pas dans ROAMING
            else:
                shutil.copy(src='Win64/data/data.db', dst=os.path.join(os.getenv("APPDATA"), 'Anaclipsuu')) # Création d'un db s'il n'existe pas dans ROAMING

        
        if not dev:
            if not os.path.exists("Win64\\anaclipsuu.exe"): # Vérification de anaclipsuu
                self._errorMessage("anaclipsuu.exe est introuvable. Vérifiez vos fichiers.", "anaclipsuu.exe Not Found")
                self._quit_launcher()

        app.set_progress(1)



    def _verif_maj(self): # Vérification des mises à jours disponibles
        r = requests.get(self._url, headers=self._headers)
        r.raise_for_status()

        if os.path.exists("manifest.json"): # Récupération de la version via manifest.json
            with open("manifest.json", "r") as f:
                _version = json.load(f)["version"]

            if r.json()["tag_name"] != _version:
                return True
        else:
            return True
        
        return False

    def _get_zip(self, url : str, headers : dict) -> str: # Récupération du lien redirigeant vers le ZIP 
        r = requests.get(url, headers=headers)
        print(json.dumps(r.json(), indent=4))

        for assets in r.json()["assets"]:
            if assets["name"] == "Anaclipsuu.zip" or assets["name"].endswith(".zip"):
                return assets["url"]

    def _download_zip(self, url : str, extract : bool = True): # Téléchargement du ZIP et extraction

        if os.path.exists("Anaclipsuu.zip"): # Suppression d'un Anaclipsuu.zip déjà existent
            os.remove("Anaclipsuu.zip")

        if os.path.exists("Win64"): # Suppression du dossier Win64 pour mise à jour
            shutil.rmtree("Win64")

        r = requests.get(url, headers={"Authorization": f"token {self._TOKEN}", "Accept": "application/octet-stream"}, stream=True)
        r.raise_for_status()

        size_each = 1 / (int(r.headers.get('Content-Length', 0)) // (1024*1024))

        app.change_statue("Téléchargement des fichiers")
        app.set_progress(0)

        with open("Anaclipsuu.zip", "wb") as f: # Téléchargement du ZIP
            for chuck in r.iter_content(chunk_size=1024*1024):
                f.write(chuck)
                app.set_progress(app.progress_var.get()+size_each)
        

        app.change_statue("Installation des fichiers")
        app.set_progress(0)

        if extract: # Extraction du ZIP
            with zipfile.ZipFile("Anaclipsuu.zip") as zip:
                total = 1/len(zip.infolist())
                for file in zip.infolist():
                    if file.filename.split("/",)[-1] != "launcher.exe":
                        zip.extract(file,self._destination)
                        app.set_progress(app.progress_var.get()+total)
                    else:
                        data = zip.read(file)
                        with open(os.path.join(self._destination, "launcherTEMP.exe"), "wb") as l:
                            l.write(data )

                
            os.remove("Anaclipsuu.zip")

        self._update_launcher() 
        

    def _update_launcher(self): # Vérification d'une potentiel mise à jours du launcher
        launcher = self._getHash(os.path.abspath(sys.argv[0]))
        launcherTemp = self._getHash("launcherTEMP.exe")

        if launcher != launcherTemp and not dev:
            os.startfile("update.exe")
            self._quit_launcher()
        else:
            os.remove("launcherTEMP.exe")

    def _lancement(self): # Lancement de Anaclipsuu
        app.change_statue("Lancement de Anaclipsuu")
        if not dev:
            os.startfile("Win64\\anaclipsuu.exe")
        else :        
            subprocess.run(["python", "main.py"])

    def _quit_launcher(self): # Ferme le logiciel
        app.quit()

    def _getHash(self, dir : str): # Récupère le hash d'un logiciel (signature)
        h = hashlib.sha256()
        with open(dir, "rb") as f:
            # Lecture du fichier par blocs de 8 Ko (plus efficace)
            for chunk in iter(lambda: f.read(8192), b""):
                h.update(chunk)
        
        return h.hexdigest()

    def _errorMessage(self, text : str, title : str): # Envoie un message d'erreur
        app.attributes("-topmost", 0) 
        ctypes.windll.user32.MessageBoxW(0,text,title,16)

    def _askMessage(self, text : str, title : str): # Envoie un message d'information
        app.attributes("-topmost", 0)
        value = ctypes.windll.user32.MessageBoxW(0,text,title,36)
        app.attributes("-topmost", 1)

        return value

class Launcher(customtkinter.CTk):
    """
    Page d'affichage du launcher. Elle permet d'avoir un 
    visuel sur la situation de l'état de la vérification
    des fichiers ou du téléchargement et installation.
    """
    def __init__(self, fg_color = None, **kwargs): # Attribut de l'interface graphique
        super().__init__(fg_color, **kwargs)

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
    
        win_width = 400
        win_height = 150
        self.geometry("400x150")
        self.attributes("-topmost", 1)
        self.geometry(f"{win_width}x{win_height}+{screen_width // 2 - win_width // 2}+{screen_height // 2 - win_height // 2}")
        
        self.title = customtkinter.CTkLabel(self, text="Anaclipsuu", font=customtkinter.CTkFont(family="Helvetica", weight="bold", size=45),)
        self.title.pack(pady=30)

        self.progress_var = customtkinter.DoubleVar()
        self.progress_bar = customtkinter.CTkProgressBar(self, variable=self.progress_var, progress_color="#BB80BB")
        self.progress_bar.pack()
        self.progress_var.set(0)

        self.statue = customtkinter.CTkLabel(self, text="Vérification de mise à jour")
        self.statue.pack()
        self.after(300, lambda: self._launcher())
        
        self.overrideredirect(True)
        
        self._Analyse = Analyse()

    def _launcher(self): # Exécution de logiciel en double de l'interface graphique
        threading.Thread(target=lambda: self._Analyse.analyse(), daemon=True).start()

    def change_statue(self, text : str): # Change le statue du launcher
        self.statue.configure(text=text)
        self.statue.pack()

    def set_progress(self, value : float): # Met la progression de la barre de chargement
        self.progress_var.set(value)


app = Launcher()
app.mainloop()
