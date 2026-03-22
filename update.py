import os
import subprocess
import time

time.sleep(1)
if os.path.exists("launcherTEMP.exe"):
    if os.path.exists("launcher.exe"):
        os.remove("launcher.exe")
    os.rename("launcherTEMP.exe", "launcher.exe")
    os.startfile("launcher.exe")
"""
if os.path.exists("launcherMAJ.py"):
    if os.path.exists("launcher.py"):
        os.remove("launcher.py")
    os.rename("launcherMAJ.py", "launcher.py")
    subprocess.run(["python", "launcher.py"])"""