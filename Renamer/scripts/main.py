import os
import sys
import importlib

# Recupere le dossier des scripts.
script_path = os.path.dirname(os.path.abspath(__file__))

# Ajoute le dossier au chemin Python.
if script_path not in sys.path:
    sys.path.insert(0, script_path)

# Importe les fichiers.
import renamer
import Ui


# Lance l'outil Renamer.
def main():

    # Recharge les fichiers.
    importlib.reload(renamer)
    importlib.reload(Ui)

    # Ferme l'ancienne fenetre si elle existe.
    global renamer_window

    try:
        renamer_window.close()
    except:
        pass

    # Cree et affiche la fenetre.
    renamer_window = Ui.RenamerUI()
    renamer_window.show()

    return renamer_window


# Ouvre l'outil.
main()
