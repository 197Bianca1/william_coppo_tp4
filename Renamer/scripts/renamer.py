
from maya import cmds


# Recupere les objets selectionnes dans Maya.
def get_selected_transforms():

    # Recupere la selection.
    objects = cmds.ls(selection=True, long=True) or []

    transforms = []

    # Parcourt les objets selectionnes.
    for obj in objects:

        # Verifie si l'objet est un transform.
        if cmds.objectType(obj) == "transform":
            transform = obj

        else:
            # Recupere le transform parent.
            parents = cmds.listRelatives(
                obj,
                parent=True,
                fullPath=True
            ) or []

            if not parents:
                continue

            transform = parents[0]

        # Evite les doublons.
        if transform not in transforms:
            transforms.append(transform)

    return transforms


# Prepare les nouveaux noms des objets.
def build_rename_plan(
    objects,
    prefix,
    suffix,
    search_text,
    replace_text,
    numbering,
    start_number
):

    plan = []

    # Parcourt les objets selectionnes.
    for index, obj in enumerate(objects):

        # Recupere le nom sans le chemin.
        old_name = obj.split("|")[-1]

        new_name = old_name

        # Remplace une partie du nom.
        if search_text:
            new_name = new_name.replace(
                search_text,
                replace_text
            )

        # Ajoute un numero au nom.
        if numbering:
            number = str(
                start_number + index
            ).zfill(2)

            new_name = new_name + number

        # Ajoute le prefixe et le suffixe.
        new_name = prefix + new_name + suffix

        plan.append((obj, new_name))

    return plan


# Verifie si les nouveaux noms sont valides.
def validate_rename_plan(plan):

    if not plan:
        return False, "Aucun objet selectionne."

    new_names = []

    # Verifie chaque nouveau nom.
    for obj, new_name in plan:

        if not new_name:
            return False, "Un nom ne peut pas etre vide."

        if any(char in new_name for char in "|:"):
            return False, "Le nom contient un caractere interdit."

        if new_name in new_names:
            return False, "Deux objets ont le meme nouveau nom."

        new_names.append(new_name)

    # Recupere les objets selectionnes.
    selected_objects = [obj for obj, name in plan]

    # Verifie les noms deja utilises dans Maya.
    for obj, new_name in plan:

        existing = cmds.ls(new_name, long=True) or []

        for found in existing:

            if found not in selected_objects:
                return False, "Ce nom existe deja : " + new_name

    return True, ""


# Renomme les objets dans Maya.
def rename_objects(plan):

    # Verifie les noms avant le renommage.
    valid, message = validate_rename_plan(plan)

    if not valid:
        raise ValueError(message)

    renamed_objects = []

    # Ouvre un seul groupe pour CTRL+Z.
    cmds.undoInfo(
        openChunk=True,
        chunkName="Renamer"
    )

    try:

        temporary_names = []

        # Donne des noms temporaires aux objets.
        for index, (obj, new_name) in enumerate(plan):

            temporary_name = "__renamer_temp_" + str(index)

            result = cmds.rename(
                obj,
                temporary_name
            )

            temporary_names.append(
                (result, new_name)
            )

        # Applique les noms definitifs.
        for obj, new_name in temporary_names:

            result = cmds.rename(
                obj,
                new_name
            )

            renamed_objects.append(result)

    finally:

        # Ferme le groupe de commandes.
        cmds.undoInfo(closeChunk=True)

    return renamed_objects


# Retourne le nombre d'objets selectionnes.
def get_object_count():

    objects = get_selected_transforms()

    return len(objects)


# Retourne les noms des objets selectionnes.
def get_object_names():

    objects = get_selected_transforms()

    names = []

    for obj in objects:

        name = obj.split("|")[-1]

        names.append(name)

    return names


# Verifie si un objet existe dans Maya.
def object_exists(object_name):

    return cmds.objExists(object_name)


# Recupere le type d'un objet.
def get_object_type(object_name):

    if not cmds.objExists(object_name):
        return None

    return cmds.objectType(object_name)


# Recupere le chemin complet d'un objet.
def get_full_name(object_name):

    if not cmds.objExists(object_name):
        return None

    results = cmds.ls(
        object_name,
        long=True
    ) or []

    if results:
        return results[0]

    return None


# Verifie si une selection existe.
def is_valid_selection():

    objects = get_selected_transforms()

    return len(objects) > 0


# Efface la selection dans Maya.
def clear_selection():

    cmds.select(clear=True)


# Selectionne une liste d'objets.
def select_objects(objects):

    if objects:
        cmds.select(
            objects,
            replace=True
        )


# Retourne le nom court d'un objet.
def get_short_name(object_name):

    return object_name.split("|")[-1]


# Retourne le nom sans son extension.
def remove_suffix(object_name):

    if "." in object_name:
        return object_name.rsplit(".", 1)[0]

    return object_name


# Verifie si le nom contient un texte.
def contains_text(object_name, search_text):

    return search_text in object_name


# Compte les objets selectionnes.
def count_selected_objects():

    objects = cmds.ls(
        selection=True,
        long=True
    ) or []

    return len(objects)


# Retourne le nom d'un objet selectionne par son index.
def get_selected_object(index):

    objects = get_selected_transforms()

    if index < 0 or index >= len(objects):
        return None

    return objects[index]


# Verifie si le nom est deja utilise.
def is_name_available(new_name):

    return not cmds.objExists(new_name)


# Selectionne un objet par son nom.
def select_object(object_name):

    if cmds.objExists(object_name):
        cmds.select(
            object_name,
            replace=True
        )


# Retourne les noms des objets d'une selection.
def get_selection_names():

    objects = get_selected_transforms()

    return [get_short_name(obj) for obj in objects]


# Retourne le premier objet selectionne.
def get_first_selected_object():

    objects = get_selected_transforms()

    if objects:
        return objects[0]

    return None
