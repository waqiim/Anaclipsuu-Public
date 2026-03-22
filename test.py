import json
import ctypes
import os
import hashlib
import sys
import datetime

"""with open("manifest.json", "w") as f:
    json.dump({"version":"1.5.3"}, f, indent=4)
                


print(ctypes.windll.user32.MessageBoxW(0,"text","title",36)) # 36 = Ask box"""
"""
def _getHash(dir : str):
    h = hashlib.sha256()
    with open(dir, "rb") as f:
        # Lecture du fichier par blocs de 8 Ko (plus efficace)
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    
    return h.hexdigest()

print(os.path.abspath(sys.argv[0]))
launcher = _getHash("launcher.exe")
launcherTemp = _getHash("launcherTEMP.exe")

print(launcher, launcherTemp)
if launcher != launcherTemp:
    print("OK")
else:
    os.remove("launcherTEMP.exe")"""

print(datetime.datetime.now().replace(microsecond=0))