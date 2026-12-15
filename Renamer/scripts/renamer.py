# IMPORTATIONS

# cmds permet de communiquer avec la scene Maya.
from maya import cmds

# QMessageBox permet d'afficher des messages a l'utilisateur.
from PySide6 import QtWidgets

# uuid permet de creer des noms temporaires uniques.
import uuid


# Recupere les objets selectionnes dans Maya.
def get_selected_transforms():

    # Recupere les objets selectionnes.
    # long=True retourne les chemins complets.
    objects = cmds.ls(
        selection=True,
        long=True
    ) or []

    # Cree une liste pour conserver les transforms.
    transforms = []

    # Parcourt chaque objet selectionne.
    for obj in objects:

        # Verifie si l'objet est une shape.
        if cmds.objectType(obj, isAType="shape"):

            # Recupere le parent de la shape.
            parent = cmds.listRelatives(
                obj,
                parent=True,
                fullPath=True
            )

            # Remplace la shape par son parent.
            if parent:
                obj = parent[0]

        # Evite les doublons.
        if obj not in transforms:
            transforms.append(obj)

    # Retourne la liste des transforms.
    return transforms


# Recupere tous les objets de type transform dans la scene.
def get_all_transforms():

    # Recupere tous les transforms de la scene.
    objects = cmds.ls(
        type="transform",
        long=True
    ) or []

    # Retourne la liste des objets.
    return objects


# Determine quels objets doivent etre renommes.
def get_target_transforms(selection_only=True):

    # Verifie si le renommage concerne uniquement la selection.
    if selection_only:

        # Retourne les objets selectionnes.
        return get_selected_transforms()

    else:

        # Retourne tous les transforms de la scene.
        return get_all_transforms()


# Prepare le nom, le prefix et le suffix.
def format_name(name, prefix, suffix, replace_spaces=False):
    """
    Prepare le nom, le prefix et le suffix.

    Les espaces a l'interieur des mots sont conserves.
    strip() retire seulement les espaces au debut et a la fin.
    """

    # Supprime les espaces au debut et a la fin.
    name = name.strip()
    prefix = prefix.strip()
    suffix = suffix.strip()

    # Ajoute un underscore apres le prefix si necessaire.
    if prefix and not prefix.endswith("_"):
        prefix += "_"

    # Ajoute un underscore avant le suffix si necessaire.
    if suffix and not suffix.startswith("_"):
        suffix = "_" + suffix

    # Retourne les parties du nom preparees.
    return name, prefix, suffix


# Verifie si un nom existe deja sur un autre objet.
def name_exists_outside_targets(new_name, targets):

    # Recherche les objets qui possedent deja ce nom.
    matches = cmds.ls(
        new_name,
        long=True
    ) or []

    # Parcourt les objets trouves.
    for match in matches:

        # Verifie si l'objet appartient a un autre groupe.
        if match not in targets:
            return True

    # Aucun conflit trouve.
    return False


# Prepare les nouveaux noms sans modifier la scene.
def build_rename_plan(
    name,
    prefix,
    suffix,
    number,
    digits,
    replace_spaces,
    keep_unique,
    selection_only=True
):

    # Recupere les objets a renommer.
    objects = get_target_transforms(selection_only)

    # Prepare le nom, le prefix et le suffix.
    name, prefix, suffix = format_name(
        name,
        prefix,
        suffix
    )

    # Verifie si le nom est vide.
    if not name:
        return []

    # Transforme la liste des objets en ensemble.
    selected_names = set(objects)

    # Memorise les nouveaux noms deja attribues.
    reserved_names = set()

    # Cree la liste des operations de renommage.
    plan = []

    # Parcourt les objets a renommer.
    for index, obj in enumerate(objects):

        # Calcule le numero de chaque objet.
        current_number = str(
            number + index
        ).zfill(digits)

        # Assemble le nom complet.
        new_name = (
            prefix
            + name
            + "_"
            + current_number
            + suffix
        )

        # Verifie si le nouveau nom existe deja.
        conflict = (
            name_exists_outside_targets(
                new_name,
                selected_names
            )
            or new_name in reserved_names
        )

        # Ignore l'objet si le nom existe deja
        # et que l'option de noms uniques est active.
        if conflict and keep_unique:

            # Ajoute l'objet a la liste des objets ignores.
            plan.append({
                "object": obj,
                "old_name": obj.split("|")[-1],
                "new_name": None,
                "skipped": True
            })

            continue

        # Recherche un autre nom si un conflit existe.
        if conflict:

            # Conserve le nom initial comme base.
            base_name = new_name

            # Initialise le numero supplementaire.
            extra_number = 1

            # Cherche un nom disponible.
            while True:

                # Cree un nom alternatif.
                candidate = (
                    base_name
                    + "_"
                    + str(extra_number)
                )

                # Verifie si ce nom est deja utilise.
                candidate_conflict = (
                    name_exists_outside_targets(
                        candidate,
                        selected_names
                    )
                    or candidate in reserved_names
                )

                # Conserve le nom si aucun conflit existe.
                if not candidate_conflict:
                    new_name = candidate
                    break

                # Essaie le numero suivant.
                extra_number += 1

        # Reserve le nouveau nom.
        reserved_names.add(new_name)

        # Ajoute les informations dans le plan.
        plan.append({
            "object": obj,
            "old_name": obj.split("|")[-1],
            "new_name": new_name,
            "skipped": False
        })

    # Retourne le plan de renommage.
    return plan


# Execute le renommage des objets dans Maya.
def rename_objects(
    window,
    name,
    prefix,
    suffix,
    number,
    digits,
    replace_spaces,
    keep_unique,
    selection_only=True
):

    # Verifie que le champ principal contient un nom.
    if not name.strip():

        # Affiche un avertissement si le nom est vide.
        QtWidgets.QMessageBox.warning(
            window,
            "Renamer",
            "Veuillez entrer un nom."
        )

        return

    # Prepare le plan de renommage.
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

    # Verifie que des objets sont disponibles.
    if not plan:

        # Affiche un avertissement.
        QtWidgets.QMessageBox.warning(
            window,
            "Renamer",
            "Aucun objet a renommer."
        )

        return

    # Conserve seulement les objets qui seront renommes.
    rename_items = [
        item for item in plan
        if not item["skipped"]
    ]

    # Calcule le nombre d'objets ignores.
    skipped_count = len(plan) - len(rename_items)

    # Verifie si tous les objets sont ignores.
    if not rename_items:

        # Affiche un message d'information.
        QtWidgets.QMessageBox.information(
            window,
            "Renamer",
            "Tous les noms sont deja utilises."
        )

        return

    # Cree une liste pour memoriser les noms temporaires.
    temporary_objects = []

    # Memorise une eventuelle erreur.
    error_message = None

    # Initialise le compteur d'objets renommes.
    renamed_count = 0

    # Regroupe les commandes dans une seule action annulable.
    cmds.undoInfo(
        openChunk=True,
        chunkName="Renamer"
    )

    try:

        # Renomme temporairement les objets
        # pour eviter les conflits entre les noms.
        for item in rename_items:

            # Cree un identifiant temporaire unique.
            temporary_name = (
                "TEMP_RENAMER_"
                + uuid.uuid4().hex[:12]
            )

            # Applique le nom temporaire dans Maya.
            temp_result = cmds.rename(
                item["object"],
                temporary_name
            )

            # Memorise le nom temporaire et le nom definitif.
            temporary_objects.append({
                "temporary": temp_result,
                "new_name": item["new_name"]
            })

        # Attribue les noms definitifs aux objets.
        for item in temporary_objects:

            # Renomme l'objet avec son nom final.
            cmds.rename(
                item["temporary"],
                item["new_name"]
            )

            # Augmente le compteur.
            renamed_count += 1

    except Exception as error:

        # Recupere le message d'erreur.
        error_message = str(error)

    finally:

        # Ferme le Undo Chunk.
        cmds.undoInfo(closeChunk=True)

    # Verifie si une erreur est survenue.
    if error_message:

        # Affiche une boite de dialogue en cas d'erreur.
        QtWidgets.QMessageBox.critical(
            window,
            "Erreur Renamer",
            "Une erreur est survenue :\n\n"
            + error_message
            + "\n\nUtilisez Ctrl+Z pour annuler."
        )

    else:

        # Affiche le resultat du renommage.
        QtWidgets.QMessageBox.information(
            window,
            "Renamer",
            str(renamed_count)
            + " objet(s) renomme(s).\n"
            + str(skipped_count)
            + " objet(s) ignore(s)."
        )