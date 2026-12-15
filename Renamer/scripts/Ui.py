# ============================================================
# IMPORTATIONS
# ============================================================

# QtCore : gestion des fenetres, des signaux et des timers.
# QtWidgets : creation des boutons, champs de texte et layouts.
# QtGui : raccourcis clavier et autres elements graphiques.
from PySide6 import QtCore, QtWidgets, QtGui


# Importe les fonctions necessaires depuis renamer.py.
# Cela permet de separer l'interface graphique de la logique Maya.
from Renamer.scripts.renamer import (
    build_rename_plan,
    rename_objects,
    get_selected_transforms
)


# ============================================================
# CLASSE PRINCIPALE DE L'INTERFACE
# ============================================================

class renamerUI(QtWidgets.QWidget):

    # --------------------------------------------------------
    # INITIALISATION
    # --------------------------------------------------------

    def __init__(self):

        # Initialise le QWidget de base.
        super().__init__()

        # Memorise la derniere selection connue dans Maya.
        # Cette variable sert a detecter les changements.
        self.previous_selection = []

        # Construit tous les elements de l'interface.
        self.UI_Build()

        # Recupere la selection initiale dans Maya.
        self.previous_selection = get_selected_transforms()

        # Cree un timer Qt.
        # Il permet de verifier regulierement si la selection change.
        self.selection_timer = QtCore.QTimer(self)

        # Connecte le timer a la fonction check_selection.
        self.selection_timer.timeout.connect(
            self.check_selection
        )

        # Verifie la selection toutes les 500 millisecondes.
        self.selection_timer.start(500)

        # Affiche un premier apercu a l'ouverture.
        self.update_preview()

    # ========================================================
    # CONSTRUCTION DE L'INTERFACE
    # ========================================================

    def UI_Build(self):

        # ----------------------------------------------------
        # CONFIGURATION DE LA FENETRE
        # ----------------------------------------------------

        # Definit le titre de la fenetre.
        self.setWindowTitle("RENAMER")

        # Definit la largeur et la hauteur de la fenetre.
        self.resize(500, 650)

        # Window permet d'avoir une fenetre independante.
        # WindowStaysOnTopHint garde la fenetre au-dessus de Maya.
        self.setWindowFlags(
            QtCore.Qt.Window |
            QtCore.Qt.WindowStaysOnTopHint
        )

        # Cree le layout vertical principal.
        # Les elements seront places les uns sous les autres.
        self.main_layout = QtWidgets.QVBoxLayout(self)

        # ----------------------------------------------------
        # CHAMP NOM
        # ----------------------------------------------------

        # Ajoute un texte descriptif au-dessus du champ.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Nom :")
        )

        # Cree un champ de saisie pour le nom principal.
        self.name_input = QtWidgets.QLineEdit()

        # Affiche un exemple lorsque le champ est vide.
        self.name_input.setPlaceholderText(
            "Exemple : patte bas"
        )

        # Ajoute le champ a l'interface.
        self.main_layout.addWidget(self.name_input)

        # ----------------------------------------------------
        # CHAMP PREFIX
        # ----------------------------------------------------

        # Ajoute le titre du champ Prefix.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Prefix :")
        )

        # Cree le champ pour le prefix.
        self.prefix_input = QtWidgets.QLineEdit()

        # Exemple de prefix.
        self.prefix_input.setPlaceholderText(
            "Exemple : SM"
        )

        # Ajoute le champ a l'interface.
        self.main_layout.addWidget(self.prefix_input)

        # ----------------------------------------------------
        # CHAMP SUFFIX
        # ----------------------------------------------------

        # Ajoute le titre du champ Suffix.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Suffix :")
        )

        # Cree le champ pour le suffix.
        self.suffix_input = QtWidgets.QLineEdit()

        # Exemple de suffix.
        self.suffix_input.setPlaceholderText(
            "Exemple : low"
        )

        # Ajoute le champ a l'interface.
        self.main_layout.addWidget(self.suffix_input)

        # ----------------------------------------------------
        # NUMERO DE DEPART
        # ----------------------------------------------------

        # Ajoute le titre du controle numerique.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Numero de depart :")
        )

        # QSpinBox permet de choisir un nombre entier.
        self.number_input = QtWidgets.QSpinBox()

        # Definit la valeur minimale et maximale.
        self.number_input.setRange(1, 9999)

        # Definit la valeur initiale.
        self.number_input.setValue(1)

        # Ajoute le controle a l'interface.
        self.main_layout.addWidget(self.number_input)

        # ----------------------------------------------------
        # NOMBRE DE CHIFFRES
        # ----------------------------------------------------

        # Ajoute le titre du menu deroulant.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Nombre de chiffres :")
        )

        # QComboBox permet de choisir une option dans une liste.
        self.digits = QtWidgets.QComboBox()

        # Ajoute les differentes options.
        self.digits.addItems([
            "1 chiffre",
            "2 chiffres",
            "3 chiffres",
            "4 chiffres"
        ])

        # Selectionne trois chiffres par defaut.
        self.digits.setCurrentIndex(2)

        # Ajoute le menu a l'interface.
        self.main_layout.addWidget(self.digits)

        # ----------------------------------------------------
        # OPTION : SELECTION UNIQUEMENT
        # ----------------------------------------------------

        # Cree une case a cocher.
        # Lorsqu'elle est activee, seuls les objets selectionnes
        # dans Maya seront renommes.
        self.Rename_box = QtWidgets.QCheckBox(
            "Renommer uniquement la selection"
        )

        # Active la case par defaut.
        self.Rename_box.setChecked(True)

        # Ajoute la case a l'interface.
        self.main_layout.addWidget(self.Rename_box)

        # ----------------------------------------------------
        # OPTION : NOMS UNIQUES
        # ----------------------------------------------------

        # Cree une case qui permet d'ignorer les objets
        # dont le nouveau nom est deja utilise.
        self.conservation_box = QtWidgets.QCheckBox(
            "Ignorer les noms deja utilises"
        )

        # Ajoute la case a l'interface.
        self.main_layout.addWidget(self.conservation_box)

        # ----------------------------------------------------
        # ZONE D'APERCU
        # ----------------------------------------------------

        # Ajoute le titre de la zone d'apercu.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Apercu :")
        )

        # Cree un label qui affichera les futurs noms.
        self.preview = QtWidgets.QLabel(
            "Selectionnez des objets dans Maya."
        )

        # Autorise le texte a passer sur plusieurs lignes.
        self.preview.setWordWrap(True)

        # Definit une hauteur minimale pour l'apercu.
        self.preview.setMinimumHeight(120)

        # Aligne le texte en haut de la zone.
        self.preview.setAlignment(
            QtCore.Qt.AlignTop
        )

        # Ajoute la zone d'apercu.
        self.main_layout.addWidget(self.preview)

        # ----------------------------------------------------
        # BOUTON ACTUALISER
        # ----------------------------------------------------

        # Cree le bouton permettant de recalculer l'apercu.
        self.preview_button = QtWidgets.QPushButton(
            "Actualiser l'apercu"
        )

        # Ajoute le bouton a l'interface.
        self.main_layout.addWidget(self.preview_button)

        # ----------------------------------------------------
        # BOUTON RENOMMER
        # ----------------------------------------------------

        # Cree le bouton qui execute le renommage dans Maya.
        self.rename_button = QtWidgets.QPushButton(
            "Renommer"
        )

        # Ajoute le bouton.
        self.main_layout.addWidget(self.rename_button)

        # ----------------------------------------------------
        # BOUTON FERMER
        # ----------------------------------------------------

        # Cree le bouton pour fermer la fenetre.
        self.close_button = QtWidgets.QPushButton(
            "Fermer"
        )

        # Ajoute le bouton.
        self.main_layout.addWidget(self.close_button)

        # ====================================================
        # CONNEXIONS DES BOUTONS
        # ====================================================

        # clicked est emis lorsque le bouton est clique.
        # La fonction update_preview sera alors executee.
        self.preview_button.clicked.connect(
            self.update_preview
        )

        # Execute le renommage lorsque l'utilisateur clique.
        self.rename_button.clicked.connect(
            self.rename
        )

        # Ferme la fenetre lorsque l'utilisateur clique.
        self.close_button.clicked.connect(
            self.close
        )

        # ====================================================
        # CONNEXIONS DES CHAMPS
        # ====================================================

        # textChanged est emis chaque fois que le texte change.
        # L'apercu se met donc a jour pendant la saisie.
        #
        # IMPORTANT :
        # update_preview ne modifie jamais les champs de texte.
        # Cela evite que le curseur soit deplace ou que du texte
        # disparaisse lorsque l'utilisateur tape un espace.

        self.name_input.textChanged.connect(
            self.update_preview
        )

        self.prefix_input.textChanged.connect(
            self.update_preview
        )

        self.suffix_input.textChanged.connect(
            self.update_preview
        )

        # valueChanged est emis lorsque le nombre change.
        self.number_input.valueChanged.connect(
            self.update_preview
        )

        # currentIndexChanged est emis lorsque l'option change.
        self.digits.currentIndexChanged.connect(
            self.update_preview
        )

        # toggled est emis lorsque la case change d'etat.
        self.Rename_box.toggled.connect(
            self.update_preview
        )

        self.conservation_box.toggled.connect(
            self.update_preview
        )

        # ====================================================
        # RACCOURCI CLAVIER
        # ====================================================

        # Cree un raccourci clavier Ctrl + Entree.
        self.rename_shortcut = QtGui.QShortcut(
            QtGui.QKeySequence("Ctrl+Return"),
            self
        )

        # Execute le renommage avec le raccourci.
        self.rename_shortcut.activated.connect(
            self.rename
        )

    # ========================================================
    # SURVEILLANCE DE LA SELECTION MAYA
    # ========================================================

    def check_selection(self):

        # Cette fonction est appelee automatiquement par le timer.
        # Elle compare la selection actuelle avec la precedente.

        try:

            # Recupere les objets actuellement selectionnes.
            current_selection = get_selected_transforms()

            # Compare les deux listes.
            if current_selection != self.previous_selection:

                # Memorise la nouvelle selection.
                self.previous_selection = current_selection

                # Met a jour l'apercu.
                self.update_preview()

        except Exception:
            # Evite de bloquer l'interface si Maya retourne une erreur.
            pass

    # ========================================================
    # ACTUALISATION DE L'APERCU
    # ========================================================

    def update_preview(self):

        # Recupere les valeurs saisies par l'utilisateur.
        name = self.name_input.text()
        prefix = self.prefix_input.text()
        suffix = self.suffix_input.text()

        # Recupere le numero de depart.
        number = self.number_input.value()

        # currentIndex commence a zero.
        # On ajoute donc 1 pour obtenir le nombre de chiffres.
        digits = self.digits.currentIndex() + 1

        # Recupere l'etat de la case des noms uniques.
        keep_unique = self.conservation_box.isChecked()

        # Recupere l'etat de la case de selection.
        selection_only = self.Rename_box.isChecked()

        # Verifie que le nom principal n'est pas vide.
        if not name.strip():

            self.preview.setText(
                "Veuillez entrer un nom."
            )

            return

        try:

            # Construit les nouveaux noms sans modifier la scene.
            #
            # Le parametre False indique que les espaces
            # ne doivent pas etre remplaces par des underscores.
            plan = build_rename_plan(
                name,
                prefix,
                suffix,
                number,
                digits,
                False,
                keep_unique,
                selection_only
            )

            # Verifie si des objets sont disponibles.
            if not plan:

                self.preview.setText(
                    "Aucun objet a renommer."
                )

                return

            # Variable qui contiendra le texte de l'apercu.
            preview_text = ""

            # Parcourt chaque objet du plan.
            for item in plan:

                # Si l'objet est ignore.
                if item["skipped"]:

                    preview_text += (
                        item["old_name"]
                        + "  ->  IGNORE (nom deja utilise)\n"
                    )

                else:

                    # Affiche ancien nom et nouveau nom.
                    preview_text += (
                        item["old_name"]
                        + "  ->  "
                        + item["new_name"]
                        + "\n"
                    )

            # Affiche le resultat dans le label.
            self.preview.setText(preview_text)

        except Exception as error:

            # Affiche l'erreur dans la zone d'apercu.
            self.preview.setText(
                "Erreur dans l'apercu :\n"
                + str(error)
            )

    # ========================================================
    # EXECUTION DU RENOMMAGE
    # ========================================================

    def rename(self):

        # Appelle la fonction de renommage dans renamer.py.
        rename_objects(
            self,
            self.name_input.text(),
            self.prefix_input.text(),
            self.suffix_input.text(),
            self.number_input.value(),
            self.digits.currentIndex() + 1,

            # False conserve les espaces dans les noms.
            False,

            self.conservation_box.isChecked(),
            self.Rename_box.isChecked()
        )

        # Actualise la selection apres le renommage.
        self.previous_selection = get_selected_transforms()

        # Actualise l'apercu.
        self.update_preview()

    # ========================================================
    # FERMETURE DE LA FENETRE
    # ========================================================

    def closeEvent(self, event):

        # Arrete le timer lorsque la fenetre est fermee.
        self.selection_timer.stop()

        # Autorise la fermeture.
        event.accept()