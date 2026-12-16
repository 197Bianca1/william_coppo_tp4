import importlib
import Ui
import renamer

# lance l'outi l de renommage
def main():

    # recharge les fichier pour prendre en compte les modifications
    importlib.reload(renamer)
    importlib.reload(Ui)

    # garde la fenetre accesible
    global renamer_window

    # cree et affiche l'interface
    renamer_window = Ui.RenamerUI()
    renamer_window.show()

    return renamer_window

# Lance l'outil.
main()