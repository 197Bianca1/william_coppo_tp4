from PySide6 import QtCore, QtWidgets, QtGui

from renamer import (
    build_rename_plan,
    rename_objects,
    get_selected_transforms
)


# Cree la classe principale de l'interface.
class renamerUI(QtWidgets.QWidget):

    # Initialise la fenetre.
    def __init__(self):

        # Initialise le QWidget de base.
        super().__init__()

        # Memorise la derniere selection connue dans Maya.
        self.previous_selection = []

        # Construit les elements de l'interface.
        self.UI_Build()

        # Recupere la selection initiale dans Maya.
        self.previous_selection = get_selected_transforms()

        # Cree un timer pour surveiller la selection.
        self.selection_timer = QtCore.QTimer(self)

        # Connecte le timer a la fonction check_selection.
        self.selection_timer.timeout.connect(
            self.check_selection
        )

        # Verifie la selection toutes les 500 millisecondes.
        self.selection_timer.start(500)

        # Affiche un premier apercu.
        self.update_preview()

    # Construit les elements de l'interface.
    def UI_Build(self):

        # Definit le titre de la fenetre.
        self.setWindowTitle("RENAMER")

        # Definit la largeur et la hauteur de la fenetre.
        self.resize(500, 650)

        # Garde la fenetre au-dessus de Maya.
        self.setWindowFlags(
            QtCore.Qt.Window |
            QtCore.Qt.WindowStaysOnTopHint
        )

        # Cree le layout vertical principal.
        self.main_layout = QtWidgets.QVBoxLayout(self)

        # Ajoute le titre du champ Nom.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Nom :")
        )

        # Cree le champ de saisie du nom principal.
        self.name_input = QtWidgets.QLineEdit()

        # Affiche un exemple dans le champ.
        self.name_input.setPlaceholderText(
            "Exemple : patte bas"
        )

        # Ajoute le champ a l'interface.
        self.main_layout.addWidget(self.name_input)

        # Ajoute le titre du champ Prefix.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Prefix :")
        )

        # Cree le champ de saisie du prefix.
        self.prefix_input = QtWidgets.QLineEdit()

        # Affiche un exemple de prefix.
        self.prefix_input.setPlaceholderText(
            "Exemple : SM"
        )

        # Ajoute le champ a l'interface.
        self.main_layout.addWidget(self.prefix_input)

        # Ajoute le titre du champ Suffix.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Suffix :")
        )

        # Cree le champ de saisie du suffix.
        self.suffix_input = QtWidgets.QLineEdit()

        # Affiche un exemple de suffix.
        self.suffix_input.setPlaceholderText(
            "Exemple : low"
        )

        # Ajoute le champ a l'interface.
        self.main_layout.addWidget(self.suffix_input)

        # Ajoute le titre du numero de depart.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Numero de depart :")
        )

        # Cree un controle permettant de choisir un nombre.
        self.number_input = QtWidgets.QSpinBox()

        # Definit les valeurs minimale et maximale.
        self.number_input.setRange(1, 9999)

        # Definit la valeur initiale.
        self.number_input.setValue(1)

        # Ajoute le controle a l'interface.
        self.main_layout.addWidget(self.number_input)

        # Ajoute le titre du nombre de chiffres.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Nombre de chiffres :")
        )

        # Cree une liste deroulante.
        self.digits = QtWidgets.QComboBox()

        # Ajoute les choix disponibles.
        self.digits.addItems([
            "1 chiffre",
            "2 chiffres",
            "3 chiffres",
            "4 chiffres"
        ])

        # Selectionne trois chiffres par defaut.
        self.digits.setCurrentIndex(2)

        # Ajoute la liste deroulante a l'interface.
        self.main_layout.addWidget(self.digits)

        # Cree une case pour renommer uniquement la selection.
        self.Rename_box = QtWidgets.QCheckBox(
            "Renommer uniquement la selection"
        )

        # Active la case par defaut.
        self.Rename_box.setChecked(True)

        # Ajoute la case a l'interface.
        self.main_layout.addWidget(self.Rename_box)

        # Cree une case pour ignorer les noms deja utilises.
        self.conservation_box = QtWidgets.QCheckBox(
            "Ignorer les noms deja utilises"
        )

        # Ajoute la case a l'interface.
        self.main_layout.addWidget(self.conservation_box)

        # Ajoute le titre de la zone d'apercu.
        self.main_layout.addWidget(
            QtWidgets.QLabel("Apercu :")
        )

        # Cree un label pour afficher les futurs noms.
        self.preview = QtWidgets.QLabel(
            "Selectionnez des objets dans Maya."
        )

        # Autorise le texte sur plusieurs lignes.
        self.preview.setWordWrap(True)

        # Definit la hauteur minimale de l'apercu.
        self.preview.setMinimumHeight(120)

        # Aligne le texte en haut de la zone.
        self.preview.setAlignment(
            QtCore.Qt.AlignTop
        )

        # Ajoute la zone d'apercu.
        self.main_layout.addWidget(self.preview)

        # Cree le bouton pour actualiser l'apercu.
        self.preview_button = QtWidgets.QPushButton(
            "Actualiser l'apercu"
        )

        # Ajoute le bouton a l'interface.
        self.main_layout.addWidget(self.preview_button)

        # Cree le bouton pour executer le renommage.
        self.rename_button = QtWidgets.QPushButton(
            "Renommer"
        )

        # Ajoute le bouton a l'interface.
        self.main_layout.addWidget(self.rename_button)

        # Cree le bouton pour fermer la fenetre.
        self.close_button = QtWidgets.QPushButton(
            "Fermer"
        )

        # Ajoute le bouton a l'interface.
        self.main_layout.addWidget(self.close_button)

        # Connecte le bouton actualiser a la fonction update_preview.
        self.preview_button.clicked.connect(
            self.update_preview
        )

        # Connecte le bouton renommer a la fonction rename.
        self.rename_button.clicked.connect(
            self.rename
        )

        # Connecte le bouton fermer a la fonction close.
        self.close_button.clicked.connect(
            self.close
        )

        # Met a jour l'apercu lorsque le nom change.
        self.name_input.textChanged.connect(
            self.update_preview
        )

        # Met a jour l'apercu lorsque le prefix change.
        self.prefix_input.textChanged.connect(
            self.update_preview
        )

        # Met a jour l'apercu lorsque le suffix change.
        self.suffix_input.textChanged.connect(
            self.update_preview
        )

        # Met a jour l'apercu lorsque le numero change.
        self.number_input.valueChanged.connect(
            self.update_preview
        )

        # Met a jour l'apercu lorsque le nombre de chiffres change.
        self.digits.currentIndexChanged.connect(
            self.update_preview
        )

        # Met a jour l'apercu lorsque la case de selection change.
        self.Rename_box.toggled.connect(
            self.update_preview
        )

        # Met a jour l'apercu lorsque la case des noms uniques change.
        self.conservation_box.toggled.connect(
            self.update_preview
        )

        # Cree un raccourci clavier Ctrl + Entree.
        self.rename_shortcut = QtGui.QShortcut(
            QtGui.QKeySequence("Ctrl+Return"),
            self
        )

        # Execute le renommage avec le raccourci clavier.
        self.rename_shortcut.activated.connect(
            self.rename
        )

    # Verifie si la selection dans Maya a change.
    def check_selection(self):

        # Cette fonction est appelee automatiquement par le timer.
        try:

            # Recupere la selection actuelle.
            current_selection = get_selected_transforms()

            # Compare la selection actuelle avec la precedente.
            if current_selection != self.previous_selection:

                # Memorise la nouvelle selection.
                self.previous_selection = current_selection

                # Actualise l'apercu.
                self.update_preview()

        except Exception:
            # Evite de bloquer l'interface en cas d'erreur.
            pass

    # Actualise les noms affiches dans la zone d'apercu.
    def update_preview(self):

        # Recupere les valeurs des champs de texte.
        name = self.name_input.text()
        prefix = self.prefix_input.text()
        suffix = self.suffix_input.text()

        # Recupere le numero de depart.
        number = self.number_input.value()

        # Convertit l'index de la liste en nombre de chiffres.
        digits = self.digits.currentIndex() + 1

        # Recupere l'etat de la case des noms uniques.
        keep_unique = self.conservation_box.isChecked()

        # Recupere l'etat de la case de selection.
        selection_only = self.Rename_box.isChecked()

        # Verifie si le nom principal est vide.
        if not name.strip():

            # Affiche un message dans la zone d'apercu.
            self.preview.setText(
                "Veuillez entrer un nom."
            )

            return

        try:

            # Prepare les nouveaux noms sans modifier la scene.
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

                # Affiche un message si aucun objet n'est trouve.
                self.preview.setText(
                    "Aucun objet a renommer."
                )

                return

            # Cree une variable pour construire le texte de l'apercu.
            preview_text = ""

            # Parcourt chaque objet du plan.
            for item in plan:

                # Verifie si l'objet doit etre ignore.
                if item["skipped"]:

                    # Affiche le nom actuel et indique qu'il est ignore.
                    preview_text += (
                        item["old_name"]
                        + "  ->  IGNORE (nom deja utilise)\n"
                    )

                else:

                    # Affiche le nom actuel et le nouveau nom.
                    preview_text += (
                        item["old_name"]
                        + "  ->  "
                        + item["new_name"]
                        + "\n"
                    )

            # Affiche les resultats dans la zone d'apercu.
            self.preview.setText(preview_text)

        except Exception as error:

            # Affiche le message d'erreur dans l'apercu.
            self.preview.setText(
                "Erreur dans l'apercu :\n"
                + str(error)
            )

    # Execute le renommage des objets.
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

        # Recupere la selection apres le renommage.
        self.previous_selection = get_selected_transforms()

        # Actualise l'apercu apres le renommage.
        self.update_preview()

    # Gere la fermeture de la fenetre.
    def closeEvent(self, event):

        # Arrete le timer lorsque la fenetre est fermee.
        self.selection_timer.stop()

        # Autorise la fermeture de la fenetre.
        event.accept()