import importlib

import Renamer.scripts.renamer as renamer
import Renamer.scripts.Ui as Ui


def main():

    # Recharge les modules pour prendre en compte les modifications.
    importlib.reload(renamer)
    importlib.reload(Ui)

    # Cree et affiche la fenetre.
    global renamer_window

    renamer_window = Ui.renamerUI()
    renamer_window.show()

    return renamer_window


# Lance l'outil.
main()


