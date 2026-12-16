from maya import cmds
from maya.OpenMayaUI import MQtUtil
from PySide6 import QtWidgets, QtCore, QtGui
from shiboken6 import wrapInstance
import renamer


# Recupere la fenetre principale de Maya.
def get_maya_window():

    pointer = MQtUtil.mainWindow()

    if pointer is None:
        return None

    return wrapInstance(
        int(pointer),
        QtWidgets.QWidget
    )


# Cree l'interface Renamer.
class RenamerUI(QtWidgets.QDialog):

    def __init__(self, parent=get_maya_window()):

        super().__init__(parent)

        # Configure la fenetre.
        self.setWindowTitle("Renamer")
        self.setMinimumWidth(450)

        # Garde la fenetre au-dessus de Maya.
        self.setWindowFlags(
            self.windowFlags()
            | QtCore.Qt.WindowType.WindowStaysOnTopHint
        )

        # Cree les elements de l'interface.
        self.create_widgets()

        # Organise les elements.
        self.create_layouts()

        # Connecte les boutons et les champs.
        self.create_connections()

        # Actualise l'interface lorsque la selection change.
        self.selection_job = cmds.scriptJob(
            event=[
                "SelectionChanged",
                self.update_preview
            ],
            protected=True
        )

        # Raccourci pour annuler la derniere action Maya.
        self.undo_shortcut = QtGui.QShortcut(
            QtGui.QKeySequence("Ctrl+Z"),
            self
        )

        self.undo_shortcut.setContext(
            QtCore.Qt.ShortcutContext.WidgetWithChildrenShortcut
        )

        self.undo_shortcut.activated.connect(
            self.undo_action
        )

        self.update_preview()

    # Cree les elements de l'interface.
    def create_widgets(self):

        # Champ du prefixe.
        self.prefix_label = QtWidgets.QLabel("Prefixe")

        self.prefix_input = QtWidgets.QLineEdit()
        self.prefix_input.setPlaceholderText("Ex : SM_")

        # Champ du suffixe.
        self.suffix_label = QtWidgets.QLabel("Suffixe")

        self.suffix_input = QtWidgets.QLineEdit()
        self.suffix_input.setPlaceholderText("Ex : _Low")

        # Champ de recherche.
        self.search_label = QtWidgets.QLabel("Rechercher")

        self.search_input = QtWidgets.QLineEdit()
        self.search_input.setPlaceholderText("Texte a rechercher")

        # Champ de remplacement.
        self.replace_label = QtWidgets.QLabel("Remplacer")

        self.replace_input = QtWidgets.QLineEdit()
        self.replace_input.setPlaceholderText("Nouveau texte")

        # Case pour activer la numerotation.
        self.numbering_checkbox = QtWidgets.QCheckBox(
            "Activer la numerotation"
        )

        self.numbering_checkbox.setChecked(True)

        # Numero de depart.
        self.start_label = QtWidgets.QLabel("Numero de depart")

        self.start_spinbox = QtWidgets.QSpinBox()
        self.start_spinbox.setMinimum(0)
        self.start_spinbox.setMaximum(9999)
        self.start_spinbox.setValue(1)

        # Tableau de l'apercu.
        self.preview_table = QtWidgets.QTableWidget()

        self.preview_table.setColumnCount(2)

        self.preview_table.setHorizontalHeaderLabels(
            ["Ancien nom", "Nouveau nom"]
        )

        self.preview_table.horizontalHeader().setSectionResizeMode(
            QtWidgets.QHeaderView.ResizeMode.Stretch
        )

        self.preview_table.setEditTriggers(
            QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.preview_table.setSelectionBehavior(
            QtWidgets.QAbstractItemView.SelectionBehavior.SelectRows
        )

        # Texte du nombre d'objets.
        self.count_label = QtWidgets.QLabel(
            "Objets selectionnes : 0"
        )

        # Boutons de l'outil.
        self.preview_button = QtWidgets.QPushButton("Preview")

        self.rename_button = QtWidgets.QPushButton("Rename")

        self.reset_button = QtWidgets.QPushButton("Reset")

        # Ajoute une description aux boutons.
        self.preview_button.setToolTip(
            "Afficher les nouveaux noms"
        )

        self.rename_button.setToolTip(
            "Renommer les objets selectionnes"
        )

        self.reset_button.setToolTip(
            "Reinitialiser les champs"
        )

    # Organise les elements de l'interface.
    def create_layouts(self):

        main_layout = QtWidgets.QVBoxLayout(self)

        # Ligne du prefixe.
        prefix_layout = QtWidgets.QHBoxLayout()

        prefix_layout.addWidget(self.prefix_label)
        prefix_layout.addWidget(self.prefix_input)

        # Ligne du suffixe.
        suffix_layout = QtWidgets.QHBoxLayout()

        suffix_layout.addWidget(self.suffix_label)
        suffix_layout.addWidget(self.suffix_input)

        # Ligne de recherche.
        search_layout = QtWidgets.QHBoxLayout()

        search_layout.addWidget(self.search_label)
        search_layout.addWidget(self.search_input)

        # Ligne de remplacement.
        replace_layout = QtWidgets.QHBoxLayout()

        replace_layout.addWidget(self.replace_label)
        replace_layout.addWidget(self.replace_input)

        # Ligne de numerotation.
        number_layout = QtWidgets.QHBoxLayout()

        number_layout.addWidget(self.start_label)
        number_layout.addWidget(self.start_spinbox)

        # Ligne des boutons.
        button_layout = QtWidgets.QHBoxLayout()

        button_layout.addWidget(self.preview_button)
        button_layout.addWidget(self.rename_button)
        button_layout.addWidget(self.reset_button)

        # Ajoute les lignes a la fenetre.
        main_layout.addLayout(prefix_layout)
        main_layout.addLayout(suffix_layout)

        main_layout.addLayout(search_layout)
        main_layout.addLayout(replace_layout)

        main_layout.addWidget(self.numbering_checkbox)

        main_layout.addLayout(number_layout)

        main_layout.addWidget(self.count_label)

        main_layout.addWidget(self.preview_table)

        main_layout.addLayout(button_layout)

    # Connecte les elements de l'interface.
    def create_connections(self):

        # Actualise l'apercu lorsque le prefixe change.
        self.prefix_input.textChanged.connect(
            self.update_preview
        )

        # Actualise l'apercu lorsque le suffixe change.
        self.suffix_input.textChanged.connect(
            self.update_preview
        )

        # Actualise l'apercu lorsque la recherche change.
        self.search_input.textChanged.connect(
            self.update_preview
        )

        # Actualise l'apercu lorsque le remplacement change.
        self.replace_input.textChanged.connect(
            self.update_preview
        )

        # Actualise l'apercu lorsque la case change.
        self.numbering_checkbox.stateChanged.connect(
            self.update_preview
        )

        # Actualise l'apercu lorsque le numero change.
        self.start_spinbox.valueChanged.connect(
            self.update_preview
        )

        # Connecte les boutons.
        self.preview_button.clicked.connect(
            self.update_preview
        )

        self.rename_button.clicked.connect(
            self.rename_selected_objects
        )

        self.reset_button.clicked.connect(
            self.reset_fields
        )

    # Prepare les nouveaux noms.
    def get_current_plan(self):

        objects = renamer.get_selected_transforms()

        prefix = self.prefix_input.text()

        suffix = self.suffix_input.text()

        search_text = self.search_input.text()

        replace_text = self.replace_input.text()

        numbering = self.numbering_checkbox.isChecked()

        start_number = self.start_spinbox.value()

        plan = renamer.build_rename_plan(
            objects,
            prefix,
            suffix,
            search_text,
            replace_text,
            numbering,
            start_number
        )

        return plan

    # Actualise le tableau de l'apercu.
    def update_preview(self):

        plan = self.get_current_plan()

        self.preview_table.setRowCount(len(plan))

        self.count_label.setText(
            "Objets selectionnes : " + str(len(plan))
        )

        # Affiche les anciens et les nouveaux noms.
        for row, (old_name, new_name) in enumerate(plan):

            old_item = QtWidgets.QTableWidgetItem(
                old_name.split("|")[-1]
            )

            new_item = QtWidgets.QTableWidgetItem(
                new_name
            )

            self.preview_table.setItem(
                row,
                0,
                old_item
            )

            self.preview_table.setItem(
                row,
                1,
                new_item
            )

        # Verifie si le renommage est possible.
        valid, message = renamer.validate_rename_plan(plan)

        self.rename_button.setEnabled(valid)

        if not valid and plan:

            self.rename_button.setToolTip(message)

        else:

            self.rename_button.setToolTip(
                "Renommer les objets"
            )

    # Renomme les objets selectionnes.
    def rename_selected_objects(self):

        plan = self.get_current_plan()

        # Verifie la selection.
        if not plan:

            QtWidgets.QMessageBox.warning(
                self,
                "Renamer",
                "Veuillez selectionner au moins un objet."
            )

            return

        # Verifie les nouveaux noms.
        valid, message = renamer.validate_rename_plan(plan)

        if not valid:

            QtWidgets.QMessageBox.warning(
                self,
                "Renamer",
                message
            )

            return

        # Demande une confirmation.
        answer = QtWidgets.QMessageBox.question(
            self,
            "Confirmation",
            "Voulez-vous renommer les objets selectionnes ?",
            QtWidgets.QMessageBox.StandardButton.Yes
            | QtWidgets.QMessageBox.StandardButton.No
        )

        if answer != QtWidgets.QMessageBox.StandardButton.Yes:
            return

        try:

            # Applique le renommage.
            renamer.rename_objects(plan)

            # Affiche un message de confirmation.
            QtWidgets.QMessageBox.information(
                self,
                "Renamer",
                "Les objets ont ete renommes."
            )

            self.update_preview()

        except Exception as error:

            # Affiche les erreurs.
            QtWidgets.QMessageBox.critical(
                self,
                "Erreur",
                str(error)
            )

    # Reinitialise les champs.
    def reset_fields(self):

        self.prefix_input.clear()

        self.suffix_input.clear()

        self.search_input.clear()

        self.replace_input.clear()

        self.numbering_checkbox.setChecked(True)

        self.start_spinbox.setValue(1)

        self.update_preview()

    # Annule la derniere action Maya.
    def undo_action(self):

        try:

            cmds.undo()

            self.update_preview()

        except Exception as error:

            QtWidgets.QMessageBox.warning(
                self,
                "Undo",
                str(error)
            )

    # Nettoie le scriptJob lorsque la fenetre ferme.
    def closeEvent(self, event):

        if hasattr(self, "selection_job"):

            if cmds.scriptJob(exists=self.selection_job):

                cmds.scriptJob(
                    kill=self.selection_job,
                    force=True
                )

        super().closeEvent(event)
