# ============================================================
# IMPORTATIONS
# ============================================================

# cmds permet de communiquer avec la scene Maya.
from maya import cmds

# QMessageBox permet d'afficher des messages a l'utilisateur.
from PySide6 import QtWidgets

# uuid permet de creer des noms temporaires uniques.
import uuid


# ============================================================
# RECUPERATION DE LA SELECTION
# ============================================================

def get_selected_transforms():
    """
    Recupere les objets selectionnes dans Maya.

    Si une shape est selectionnee, on recupere son transform parent.
    On evite egalement de retourner plusieurs fois le meme objet.
    """

    # ls(selection=True) recupere la selection actuelle.
    # long=True retourne les chemins complets des objets.
    objects = cmds.ls(
        selection=True,
        long=True
    ) or []

    # Liste qui contiendra les transforms.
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

            # Si un parent existe, on utilise celui-ci.
            if parent:
                obj = parent[0]

        # Evite les doublons.
        if obj not in transforms:
            transforms.append(obj)

    # Retourne la liste des objets.
    return transforms


# ============================================================
# RECUPERATION DE TOUS LES OBJETS
# ============================================================

def get_all_transforms():
    """
    Recupere tous les transforms de la scene Maya.

    Cette fonction est utilisee lorsque l'option
    'Renommer uniquement la selection' est desactivee.
    """

    # type='transform' permet de recuperer les transforms.
    # long=True retourne les chemins complets.
    objects = cmds.ls(
        type="transform",
        long=True
    ) or []

    return objects


# ============================================================
# CHOIX DES OBJETS A RENOMMER
# ============================================================

def get_target_transforms(selection_only=True):
    """
    Determine quels objets doivent etre renommes.

    selection_only=True :
        Recupere seulement les objets selectionnes.

    selection_only=False :
        Recupere tous les transforms de la scene.
    """

    if selection_only:

        # Retourne uniquement la selection.
        return get_selected_transforms()

    else:

        # Retourne tous les transforms.
        return get_all_transforms()


# ============================================================
# PREPARATION DES NOMS
# ============================================================

def format_name(name, prefix, suffix, replace_spaces=False):
    """
    Prepare le nom, le prefix et le suffix.

    Les espaces a l'interieur des mots sont conserves.
    strip() retire seulement les espaces au debut et a la fin.
    """

    # Nettoie les espaces au debut et a la fin.
    name = name.strip()
    prefix = prefix.strip()
    suffix = suffix.strip()

    # Ajoute un underscore apres le prefix si necessaire.
    if prefix and not prefix.endswith("_"):
        prefix += "_"

    # Ajoute un underscore avant le suffix si necessaire.
    if suffix and not suffix.startswith("_"):
        suffix = "_" + suffix

    # Retourne les trois parties preparees.
    return name, prefix, suffix


# ============================================================
# VERIFICATION DES CONFLITS DE NOMS
# ============================================================

def name_exists_outside_targets(new_name, targets):
    """
    Verifie si le nouveau nom existe deja sur un autre objet.

    targets contient les objets qui seront renommes.
    Ces objets peuvent temporairement liberer leurs noms.
    """

    # Recherche les objets qui correspondent au nom.
    matches = cmds.ls(
        new_name,
        long=True
    ) or []

    # Parcourt les resultats.
    for match in matches:

        # Si le nom appartient a un objet hors de la cible,
        # il s'agit d'un conflit.
        if match not in targets:
            return True

    # Aucun conflit trouve.
    return False


# ============================================================
# CONSTRUCTION DU PLAN DE RENOMMAGE
# ============================================================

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
    """
    Prepare les nouveaux noms sans modifier la scene.

    Cette fonction est utilisee par l'apercu et le renommage.
    Elle permet de connaitre les resultats avant execution.
    """

    # Recupere les objets qui doivent etre renommes.
    objects = get_target_transforms(selection_only)

    # Prepare les parties du nom.
    # Les espaces internes sont conserves.
    name, prefix, suffix = format_name(
        name,
        prefix,
        suffix
    )

    # Si le nom est vide, aucun plan ne peut etre construit.
    if not name:
        return []

    # Convertit la liste des objets en ensemble.
    # Cela facilite les comparaisons.
    selected_names = set(objects)

    # Memorise les nouveaux noms deja attribues dans le plan.
    reserved_names = set()

    # Liste finale des operations.
    plan = []

    # Parcourt tous les objets.
    for index, obj in enumerate(objects):

        # Calcule le numero de l'objet.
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

        # Verifie si le nom existe deja ailleurs.
        conflict = (
            name_exists_outside_targets(
                new_name,
                selected_names
            )
            or new_name in reserved_names
        )

        # Si le nom existe et que l'option est active,
        # on ignore cet objet.
        if conflict and keep_unique:

            plan.append({
                "object": obj,
                "old_name": obj.split("|")[-1],
                "new_name": None,
                "skipped": True
            })

            continue

        # Si le nom existe et que l'option n'est pas active,
        # on cherche un autre nom disponible.
        if conflict:

            # Conserve le nom initial comme base.
            base_name = new_name

            # Commence a ajouter un numero supplementaire.
            extra_number = 1

            while True:

                # Cree un nom alternatif.
                candidate = (
                    base_name
                    + "_"
                    + str(extra_number)
                )

                # Verifie si ce nom alternatif est disponible.
                candidate_conflict = (
                    name_exists_outside_targets(
                        candidate,
                        selected_names
                    )
                    or candidate in reserved_names
                )

                # Si le nom est disponible, on le conserve.
                if not candidate_conflict:
                    new_name = candidate
                    break

                # Sinon, on essaie le numero suivant.
                extra_number += 1

        # Reserve le nouveau nom pour eviter les doublons.
        reserved_names.add(new_name)

        # Ajoute l'operation dans le plan.
        plan.append({
            "object": obj,
            "old_name": obj.split("|")[-1],
            "new_name": new_name,
            "skipped": False
        })

    # Retourne toutes les operations preparees.
    return plan


# ============================================================
# RENOMMAGE DES OBJETS DANS MAYA
# ============================================================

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
    """
    Execute le renommage des objets dans Maya.

    Tous les renommages sont regroupes dans un seul Undo Chunk.
    Un seul Ctrl+Z permet donc d'annuler l'action complete.
    """

    # Verifie que le champ principal contient un nom.
    if not name.strip():

        # Affiche un avertissement.
        QtWidgets.QMessageBox.warning(
            window,
            "Renamer",
            "Veuillez entrer un nom."
        )

        return

    # Construit le plan de renommage.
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

    # Si tous les objets sont ignores, on arrete.
    if not rename_items:

        QtWidgets.QMessageBox.information(
            window,
            "Renamer",
            "Tous les noms sont deja utilises."
        )

        return

    # Liste qui memorise les noms temporaires.
    temporary_objects = []

    # Variable qui memorise une eventuelle erreur.
    error_message = None

    # Compteur d'objets renommes.
    renamed_count = 0

    # --------------------------------------------------------
    # OUVERTURE DU UNDO CHUNK
    # --------------------------------------------------------

    # Regroupe les commandes de renommage.
    cmds.undoInfo(
        openChunk=True,
        chunkName="Renamer"
    )

    try:

        # ----------------------------------------------------
        # PREMIERE ETAPE : NOMS TEMPORAIRES
        # ----------------------------------------------------

        # On renomme temporairement les objets.
        # Cela permet d'eviter les conflits entre objets
        # qui echangent leurs noms.
        for item in rename_items:

            # Cree un identifiant unique.
            temporary_name = (
                "TEMP_RENAMER_"
                + uuid.uuid4().hex[:12]
            )

            # Applique le nom temporaire dans Maya.
            temp_result = cmds.rename(
                item["object"],
                temporary_name
            )

            # Memorise le nom temporaire et le nom final.
            temporary_objects.append({
                "temporary": temp_result,
                "new_name": item["new_name"]
            })

        # ----------------------------------------------------
        # DEUXIEME ETAPE : NOMS DEFINITIFS
        # ----------------------------------------------------

        # Parcourt les objets temporaires.
        for item in temporary_objects:

            # Attribue le nom definitif.
            cmds.rename(
                item["temporary"],
                item["new_name"]
            )

            # Augmente le compteur.
            renamed_count += 1

    except Exception as error:

        # Memorise le message d'erreur.
        error_message = str(error)

    finally:

        # Ferme le Undo Chunk meme si une erreur survient.
        cmds.undoInfo(closeChunk=True)

    # --------------------------------------------------------
    # AFFICHAGE DU RESULTAT
    # --------------------------------------------------------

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

        # Affiche le bilan du renommage.
        QtWidgets.QMessageBox.information(
            window,
            "Renamer",
            str(renamed_count)
            + " objet(s) renomme(s).\n"
            + str(skipped_count)
            + " objet(s) ignore(s)."
        )