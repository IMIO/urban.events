# -*- coding: utf-8 -*-

from collective.exportimport.import_content import ImportContent
from enum import Enum
from plone import api
from zope.component.hooks import getSite

import json
import os


def get_configs():
    """Return the configs defined in `URBAN_EVENT_CONFIGS` env variable"""
    configs = os.environ.get("URBAN_EVENT_CONFIGS", "default,standard")
    return configs.split(",")


class ExistingContent(Enum):
    SKIP = 0
    REPLACE = 1
    UPDATE = 2
    IGNORE = 3


def remove_uid(data):
    new_data = []

    for item in data:
        if "UID" in item:
            del item["UID"]
        if "UID" in item["parent"]:
            del item["parent"]["UID"]
        new_data.append(item)

    return new_data


def remove_none(data):
    return [{k: v for k, v in item.items() if v is not None} for item in data]


def fix_description_field(data, mode):
    """Ensure that there is not null value for description that generate an error"""
    for item in data:
        check = False
        if mode in (
            ExistingContent.UPDATE,
            ExistingContent.SKIP,
            ExistingContent.REPLACE,
        ):
            check = "description" in item and item["description"] is None
        if check is True:
            item["description"] = ""
    return data


def fix_id(id):
    if "portal_urban" not in id:
        raise ValueError("'portal_urban' not in {}".format(id))
    path = id.split("portal_urban", 1)[1]
    root_site = getSite()
    return os.path.normpath(
        os.path.join(
            "/".join(root_site.getPhysicalPath()), "portal_urban", path.lstrip("/")
        )
    )


def fix_all_ids(data, replacements=[]):
    new_data = []

    for item in data:
        item["@id"] = fix_id(item["@id"])
        item["parent"]["@id"] = fix_id(item["parent"]["@id"])

        for old, new in replacements:
            item["@id"] = item["@id"].replace(old, new)
            item["parent"]["@id"] = item["parent"]["@id"].replace(old, new)
        new_data.append(item)

    return new_data


def fix_all_paths(data, replacements=[]):
    new_data = []

    for item in data:
        item["path"] = fix_id(item["path"])

        for old, new in replacements:
            item["path"] = item["path"].replace(old, new)
        new_data.append(item)

    return new_data


def handle_update_keys(data, handle_existing_content, update_keys=None):
    if handle_existing_content is not ExistingContent.UPDATE:
        return data
    if update_keys is None:
        return data
    default_keep_keys = ["@id", "@type", "parent", "@relative_path", "UID", "id"]
    all_keep_keys = default_keep_keys + update_keys
    output_data = []
    for item in data:
        output_item = {}
        for key in all_keep_keys:
            if key not in item:
                continue
            output_item[key] = item[key]
        output_data.append(output_item)
    return output_data


def ordering_content(
    json_path, context, id_replacements=None, filter_ordering=False, item_to_order=None
):
    if id_replacements is None:
        id_replacements = []
    if item_to_order is None:
        item_to_order = []

    if not os.path.isfile(json_path):
        raise ValueError("{} does not exist".format(json_path))

    if isinstance(context, str):
        portal = api.portal.get()
        context = portal.unrestrictedTraverse(context)

    with open(json_path, "r") as f:
        data = json.load(f)

    if filter_ordering:
        data = [item for item in data if item.get("id") in item_to_order]

    if not data:
        return

    ordering_content_view = context.unrestrictedTraverse(
        "@@import_urban_config_ordering"
    )

    data = fix_all_paths(data, id_replacements)

    ordering_content_view.import_ordering(data)


def import_json_config(
    json_path,
    context,
    handle_existing_content=ExistingContent.SKIP,
    update_keys=None,
    id_replacements=[],
):
    """
    This function is used to import a json file (exported with c.exportimport)

    :param json_path: Path to the json to be imported
    :type json_path: String
    :param context: Path to or object of the context where the json will be imported
    :type context: String or plone object
    :param handle_existing_content: Value dictate what to do if content already exist
    :type handle_existing_content: urban.eventconfigs.utils.ExistingContent
    :param update_keys: List of key to update if ExistingContent.UPDATE is selected to handle_existing_content
    :type update_keys: List of string
    :param id_replacements: List of ids to be replaced
    :type id_replacements: List of List of String
    :raises ValueError: Raise if the json doesn't exist
    """

    if not os.path.isfile(json_path):
        raise ValueError("{} does not exist".format(json_path))

    with open(json_path, "r") as f:
        data = json.load(f)

    portal = api.portal.get()

    if isinstance(context, str):
        context = portal.restrictedTraverse(context)

    import_content = context.unrestrictedTraverse("@@import_urban_config")

    import_content.import_to_current_folder = False
    import_content.handle_existing_content = handle_existing_content.value
    import_content.limit = None
    import_content.commit = None
    import_content.import_old_revisions = False
    import_content.import_to_current_lic_config_folder = False
    import_content.import_in_same_instance = False
    import_content.fix_parent_path = False
    import_content.handle_missing_parent = 0

    data = remove_uid(data)
    data = fix_description_field(data, handle_existing_content)
    data = remove_none(data)
    data = fix_all_ids(data, id_replacements)
    data = handle_update_keys(data, handle_existing_content, update_keys)

    import_content.start()

    import_content.do_import(data)
    import_content.finish()


def import_all_config(
    base_json_path="./profiles/config",
    base_context_path="portal_urban",
    config_type="eventconfigs",
    handle_existing_content=ExistingContent.SKIP,
    match_filename=None,
    update_keys=None,
    blacklist=None,
    id_replacements=None,
    apply_ordering=True,
    filter_ordering=False,
    item_to_order=None,
):
    """
    Function used to import all json inside a folder

    :param base_json_path: Root folder whre to find json, defaults to "./profiles/config"
    :type base_json_path: String, optional
    :param base_context_path: Path to or object of the context where the json will be
                              imported, defaults to "portal_urban"
    :type base_context_path: String or plone object, optional
    :param config_type: config folder where to import, defaults to "eventconfigs"
    :type config_type: String, optional
    :param handle_existing_content: Value dictate what to do if content already exist
    :type handle_existing_content: urban.event.utils.ExistingContent
    :param match_filename: a filename that will be use to restrict the imported configs,
                           defaults to "None"
    :type match_filename: String, optional
    :param update_keys: List of key to update if ExistingContent.UPDATE is selected to handle_existing_content
    :type update_keys: List of string
    :raises ValueError: Raise if the json doesn't exist
    """
    if blacklist is None:
        blacklist = []
    if id_replacements is None:
        id_replacements = []
    if item_to_order is None:
        item_to_order = []

    directory_path = os.path.dirname(os.path.realpath(__file__))

    licences_types = list(
        os.walk(os.path.normpath(os.path.join(directory_path, base_json_path)))
    )

    root_site = getSite()

    # import non ordering
    for root, dirs, files in licences_types:
        if files == []:
            continue
        for file in files:
            if match_filename is not None and file != match_filename:
                continue
            if (not file.endswith(".json")) or file.endswith("_ordering.json"):
                continue
            if file in blacklist:
                continue
            json_path = os.path.join(root, file)
            licence_type = root.split("/")[-1]
            context_plone = os.path.normpath(
                os.path.join(
                    "/".join(root_site.getPhysicalPath()),
                    base_context_path,
                    licence_type,
                    config_type,
                )
            )
            import_json_config(
                json_path=json_path,
                context=context_plone,
                handle_existing_content=handle_existing_content,
                update_keys=update_keys,
                id_replacements=id_replacements,
            )

    if not apply_ordering:
        return

    # import ordering
    for root, dirs, files in licences_types:
        if files == []:
            continue
        for file in files:
            if not file.endswith("_ordering.json"):
                continue
            if match_filename is not None and file != match_filename:
                continue
            if file in blacklist:
                continue
            ordering_json_path = os.path.join(root, file)
            licence_type = root.split("/")[-1]
            context_plone = os.path.normpath(
                os.path.join(
                    "/".join(root_site.getPhysicalPath()),
                    base_context_path,
                    licence_type,
                    config_type,
                )
            )
            ordering_content(
                json_path=ordering_json_path,
                context=context_plone,
                id_replacements=id_replacements,
                filter_ordering=filter_ordering,
                item_to_order=item_to_order,
            )


def update_config_event_types(config, new_event_types=None, old_event_types=None):
    if old_event_types is None:
        old_event_types = []
    if not isinstance(old_event_types, (list, tuple)):
        old_event_types = [old_event_types]
    if new_event_types is None:
        new_event_types = []
    if not isinstance(new_event_types, (list, tuple)):
        new_event_types = [new_event_types]

    event_types = [
        event_type
        for event_type in config.eventType or []
        if event_type not in old_event_types
    ]

    for event_type in new_event_types:
        if event_type not in event_types:
            event_types.append(event_type)

    config.eventType = tuple(event_types)
    config.reindexObject()


# business order of the appeal event configs, both ids of the decision
# included (environmental licences name it "decision-du-recours")
APPEAL_EVENT_CONFIGS_ORDER = [
    "depot-d2019un-recours",
    "accuse-de-reception-recours",
    "analyse-du-recours",
    "avis-de-la-car-sur-recours",
    "decision-recours",
    "decision-du-recours",
    "affichage-du-recours",
    "renonciation",
]


def order_appeal_event_configs(folder):
    """Put the appeal event configs of `folder` in their business order,
    starting at the position of the first one, without moving the others."""
    existing_ids = folder.objectIds()
    ids = [id_ for id_ in APPEAL_EVENT_CONFIGS_ORDER if id_ in existing_ids]
    if not ids:
        return
    start = min(folder.getObjectPosition(id_) for id_ in ids)
    for offset, id_ in enumerate(ids):
        folder.moveObjectToPosition(id_, start + offset)


def order_all_appeal_event_configs(
    portal_urban, licence_types, config_folder_id="eventconfigs"
):
    for licence_type in licence_types:
        if licence_type not in portal_urban.objectIds():
            continue
        licence_config = portal_urban[licence_type]
        if config_folder_id not in licence_config.objectIds():
            continue
        order_appeal_event_configs(licence_config[config_folder_id])
