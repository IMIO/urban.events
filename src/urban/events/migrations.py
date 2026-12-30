# -*- coding: utf-8 -*-

from plone import api
from plone.app.textfield.value import RichTextValue
from urban.events import utils

import logging
import os

logger = logging.getLogger("urban.events: migrations")


CODT_AND_ENV_LICENCE_TYPES = [
    "codt_uniquelicence",
    "codt_uniqueborderinglicence",
    "envclassone",
    "envclasstwo",
]
APPEAL_LICENCE_TYPES = [
    "codt_uniquelicence",
    "codt_uniqueborderinglicence",
    "envclassone",
    "envclasstwo",
    "envclassbordering",
    "codt_buildlicence",
    "codt_parceloutlicence",
    "codt_urbancertificatetwo",
    "codt_article127",
    "article65",
]
DECISION_OF_APPEAL_EVENT_IDS = ["decision-recours", "decision-du-recours"]
DECISION_OF_APPEAL_MARKER = "Products.urban.interfaces.IAppealDecisionEvent"
# appeal key events created without key date: the licence view shows them
# with an empty label and never displays their date
APPEAL_EVENT_IDS_WITHOUT_KEY_DATE = [
    "depot-d2019un-recours",
    "avis-de-la-car-sur-recours",
    "renonciation",
]


def install_event_configs(event_ids, licence_types):
    """Import the given event configs for each licence type, skipping the
    event configs that already exist.

    :param event_ids: an event config id (json filename without extension)
    :param licence_types: list of licence type config folders
    """
    if not isinstance(event_ids, (list, tuple)):
        event_ids = [event_ids]
    logger.info("starting : Import {0} event(s)".format(", ".join(event_ids)))
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    for licence_type in licence_types:
        for event_id in event_ids:
            utils.import_all_config(
                base_json_path="./profiles/config/{0}/{1}".format(
                    cfg_folder,
                    licence_type,
                ),
                match_filename="{0}.json".format(event_id),
                handle_existing_content=utils.ExistingContent.SKIP,
            )
    logger.info("finished: Import of {0} event(s)".format(", ".join(event_ids)))


def update_talcondition_on_events(context):
    logger.info("starting : Update TAL Condition on new events")
    brains = api.content.find(
        container=api.portal.get(),
        id=[
            "en-attente-de-paiement-de-lamende",
            "intention-de-depot-de-plans-modifies",
        ],
        portal_type=["UrbanEventType", "EventConfig"],
    )
    for brain in brains:
        obj = brain.getObject()
        if obj.TALCondition in (None, u"context/is_CODT2024"):
            obj.TALCondition = u"here/is_CODT2024"
            logger.info("Update {0}".format(obj.absolute_url()))
    logger.info("upgrade done!")


def fix_event_type(context):
    logger.info("starting : Update event type on new events")
    brains = api.content.find(
        container=api.portal.get(),
        id="intention-de-depot-de-plans-modifies",
        portal_type=["EventConfig"],
    )
    for brain in brains:
        obj = brain.getObject()
        if obj.eventType in (None, [], ()):
            obj.eventType = (
                "Products.urban.interfaces.IIntentionToSubmitAmendedPlans",
            )
            logger.info("Update {0}".format(obj.absolute_url()))
    logger.info("upgrade done!")


def install_roaddecree_procedure(context):
    logger.info("starting : Import roaddecree events")
    directory_path = os.path.dirname(os.path.realpath(__file__))
    if "liege" not in utils.get_configs():
        path = "./profiles/config/standard/roaddecree/urbantemplates.json"
        utils.import_json_config(
            json_path=os.path.normpath(os.path.join(directory_path, path)),
            context=api.portal.get_tool("portal_urban"),
            handle_existing_content=utils.ExistingContent.UPDATE,
        )

        utils.import_all_config(
            base_json_path="./profiles/config/standard/roaddecree",
            handle_existing_content=utils.ExistingContent.UPDATE,
            blacklist=["urbantemplates.json"],
        )
    logger.info("upgrade done!")


def install_housing_procedure(context):
    logger.info("starting : Import roaddecree events")
    if "liege" in utils.get_configs():
        utils.import_all_config(
            base_json_path="./profiles/config/liege/housing",
            handle_existing_content=utils.ExistingContent.UPDATE,
        )
    else:
        utils.import_all_config(
            base_json_path="./profiles/config/standard/housing",
            handle_existing_content=utils.ExistingContent.UPDATE,
        )


def install_bordering_licence_events(context):
    logger.info("starting : Import PE and PU bordering licence events")
    if "liege" not in utils.get_configs():

        # envclassbordering
        utils.import_all_config(
            base_json_path="./profiles/config/standard/envclassbordering",
            handle_existing_content=utils.ExistingContent.UPDATE,
        )

        # codt_uniqueborderinglicence
        utils.import_all_config(
            base_json_path="./profiles/config/standard/codt_uniqueborderinglicence",
            handle_existing_content=utils.ExistingContent.UPDATE,
        )

    logger.info("upgrade done!")


def import_free_notification_event(context):
    logger.info("starting : Import Free Notification event")
    if "liege" not in utils.get_configs():
        utils.import_all_config(
            base_json_path="./profiles/config/standard/codt_article127",
            handle_existing_content=utils.ExistingContent.UPDATE,
        )

    logger.info("upgrade done!")


def install_uniquelicence_and_envevents(context):
    install_event_configs(
        event_ids=[
            "dossier-abandonne",
            "refus-tacite",
            "information",
            "cession",
        ],
        licence_types=["envclassone", "codt_uniquelicence", "envclasstwo"],
    )


def import_acknowledgment_of_transfer_event(context):
    install_event_configs(
        event_ids="prise-de-connaissance-de-la-cession",
        licence_types=["codt_uniquelicence", "envclassone", "envclasstwo"],
    )


def import_article_65_event(context):
    logger.info("starting : Import Article 65 event")

    if "liege" in utils.get_configs():
        utils.import_all_config(
            base_json_path="./profiles/config/liege/article65",
            handle_existing_content=utils.ExistingContent.SKIP,
        )
    else:
        utils.import_all_config(
            base_json_path="./profiles/config/standard/article65",
            handle_existing_content=utils.ExistingContent.SKIP,
        )

    logger.info("upgrade done!")


def import_abandon_register_modification_event(context):
    install_event_configs(
        event_ids="abandon-register-modification",
        licence_types=CODT_AND_ENV_LICENCE_TYPES,
    )


def import_decision_register_of_modification_event(context):
    install_event_configs(
        event_ids="decision_registre_modifications",
        licence_types=CODT_AND_ENV_LICENCE_TYPES,
    )


def install_provision_of_security_event(context):
    install_event_configs(
        event_ids="constitution_surete",
        licence_types=CODT_AND_ENV_LICENCE_TYPES,
    )


def fix_empty_description_on_event_configs(context):
    logger.info("starting : Fix empty RichText description on event configs")
    brains = api.content.find(
        container=api.portal.get_tool("portal_urban"),
        portal_type=["EventConfig", "OpinionEventConfig"],
    )
    for brain in brains:
        obj = brain.getObject()
        if not isinstance(obj.description, RichTextValue):
            obj.description = RichTextValue(u"", "text/html", "text/html")
            logger.info("Update {0}".format(obj.absolute_url()))

    logger.info("upgrade done!")


def translate_event_title(context):
    logger.info("starting : Translate abandon register modification event title")
    brains = api.content.find(
        container=api.portal.get_tool("portal_urban"),
        id="abandon-register-modification",
        portal_type=["EventConfig"],
    )
    for brain in brains:
        obj = brain.getObject()
        if obj.title == u"Abandon Register Modification":
            obj.title = u"Abandon du registre de modification"
            obj.reindexObject(idxs=["Title", "SearchableText", "sortable_title"])
            logger.info("Update {0}".format(obj.absolute_url()))

    logger.info("upgrade done!")


def import_miscdemandenvironment_events(context):
    logger.info("starting : Import miscdemandenvironment events")

    if "liege" in utils.get_configs():
        utils.import_all_config(
            base_json_path="./profiles/config/liege/miscdemandenvironment",
            handle_existing_content=utils.ExistingContent.SKIP,
        )
    else:
        utils.import_all_config(
            base_json_path="./profiles/config/standard/miscdemandenvironment",
            handle_existing_content=utils.ExistingContent.SKIP,
        )

    logger.info("upgrade done!")


def import_missing_events_and_update_cession_talcondition(context):
    logger.info("starting : Update TAL Condition on cession event configs")
    portal_urban = api.portal.get_tool("portal_urban")
    # codt_uniquelicence event configs were missing in the liege profile when
    # these steps first ran: run them again, existing configs are skipped
    install_uniquelicence_and_envevents(context)
    import_acknowledgment_of_transfer_event(context)
    for licence_type in ["envclassone", "envclasstwo", "codt_uniquelicence"]:
        licence_config = getattr(portal_urban, licence_type, None)
        if licence_config is None or "eventconfigs" not in licence_config:
            continue
        obj = licence_config.eventconfigs.get("cession")
        if obj is None:
            continue
        if not obj.TALCondition:
            obj.TALCondition = u"here/mayAddTransferOfLicenceEvent"
            logger.info("Update {0}".format(obj.absolute_url()))

    logger.info("upgrade done!")


def install_appeal_event_config(context):
    install_event_configs(
        event_ids=[
            "depot-recours",
            "accuse-de-reception-recours",
            "affichage-du-recours",
            "analyse-du-recours",
            "avis-de-la-car-sur-recours",
            "renonciation",
        ],
        licence_types=APPEAL_LICENCE_TYPES,
    )


def install_decision_of_appeal_event_config(context):
    # environmental licences already name this event "decision-du-recours"
    env_licence_types = ["envclassone", "envclasstwo"]
    install_event_configs(
        event_ids="decision-du-recours",
        licence_types=env_licence_types,
    )
    install_event_configs(
        event_ids="decision-recours",
        licence_types=[
            licence_type
            for licence_type in APPEAL_LICENCE_TYPES
            if licence_type not in env_licence_types
        ],
    )


def find_appeal_event_configs(event_ids):
    """Find the appeal event configs"""
    portal_urban = api.portal.get_tool("portal_urban")
    root = "/".join(portal_urban.getPhysicalPath())
    return api.content.find(
        context=portal_urban,
        id=event_ids,
        portal_type="EventConfig",
        path={
            "query": [
                "{0}/{1}".format(root, licence_type)
                for licence_type in APPEAL_LICENCE_TYPES
            ]
        },
    )


def update_key_dates_on_appeal_display_event(context):
    expected_key_dates = ("recourseDecisionDisplayDate", "displayDateEnd")
    brains = find_appeal_event_configs("affichage-du-recours")
    for brain in brains:
        obj = brain.getObject()
        key_dates = list(obj.keyDates or ())
        if key_dates and "eventDate" not in key_dates:
            # keep the key dates that were already updated
            continue
        # replace the stale eventDate, keeping any other updated values
        key_dates = [key_date for key_date in key_dates if key_date != "eventDate"]
        for display_key_date in expected_key_dates:
            if display_key_date not in key_dates:
                key_dates.append(display_key_date)
        obj.keyDates = tuple(key_dates)
        logger.info("Update {0}".format(obj.absolute_url()))


def update_marker_on_decision_recours_event(context):
    logger.info("starting : Set decision of appeal marker on recourse decision events")
    brains = find_appeal_event_configs(DECISION_OF_APPEAL_EVENT_IDS)
    for brain in brains:
        obj = brain.getObject()
        # add the decision of appeal marker, keeping the existing ones
        # (e.g. IRecourseEvent, used by getLastRecourse) and the TAL condition
        event_types = list(obj.eventType or [])
        if DECISION_OF_APPEAL_MARKER not in event_types:
            event_types.append(DECISION_OF_APPEAL_MARKER)
        obj.eventType = tuple(event_types)
        activated = list(obj.activatedFields or [])
        for field in (
            "decisionDate",
            "recourseDecision",
            "recourseDecisionDisplayDate",
        ):
            if field not in activated:
                activated.append(field)
        obj.activatedFields = activated

        obj.reindexObject()
        logger.info("Update {0}".format(obj.absolute_url()))

    logger.info("upgrade done!")


def reorder_article_65_events(context):
    logger.info("starting : Reorder article 65 events")

    directory_path = os.path.dirname(os.path.realpath(__file__))
    root_site = api.portal.get()
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    base_json_path = "./profiles/config/{0}/article65/article65_ordering.json".format(
        cfg_folder,
    )
    ordering_json_path = os.path.normpath(os.path.join(directory_path, base_json_path))

    context_plone = os.path.normpath(
        os.path.join(
            "/".join(root_site.getPhysicalPath()),
            "portal_urban",
            "article65",
            "eventconfigs",
        )
    )

    utils.ordering_content(
        json_path=ordering_json_path,
        context=context_plone,
    )

    logger.info("upgrade done!")


def replace_shared_markers_on_appeal_events(context):
    logger.info("starting : Replace shared markers on appeal events")

    replacements_mapping = {
        "renonciation": {
            "old": "Products.urban.interfaces.IAbandonEvent",
            "new": "Products.urban.interfaces.IAppealRenunciationEvent",
        },
        "affichage-du-recours": {
            "old": "Products.urban.interfaces.IDisplayingTheDecisionEvent",
            "new": "Products.urban.interfaces.IAppealDisplayEvent",
        },
        "avis-de-la-car-sur-recours": {
            "old": "Products.urban.interfaces.IOpinionRequestEvent",
            "new": "Products.urban.interfaces.IAppealOpinionEvent",
        },
        "depot-d2019un-recours": {
            "old": None,
            "new": "Products.urban.interfaces.IAppealDepositEvent",
        },
    }

    for id, values in replacements_mapping.items():
        brains = api.content.find(
            context=api.portal.get_tool("portal_urban"),
            id=id,
            portal_type="EventConfig",
        )
        for brain in brains:
            config = brain.getObject()
            utils.update_config_event_types(
                config,
                new_event_types=values["new"],
                old_event_types=values["old"],
            )
            logger.info("Update {0}".format(config.absolute_url()))

    logger.info("upgrade done!")


def set_key_date_on_appeal_events(context):
    # the decision of appeal configs of sites that already had them need the
    # same key date as the ones this version installs
    brains = find_appeal_event_configs(
        APPEAL_EVENT_IDS_WITHOUT_KEY_DATE + DECISION_OF_APPEAL_EVENT_IDS
    )
    for brain in brains:
        obj = brain.getObject()
        if tuple(obj.keyDates or ()):
            # keep the key dates that were already updated
            continue
        obj.keyDates = ("eventDate",)
        obj.reindexObject()
        logger.info("Update {0}".format(obj.absolute_url()))


def order_appeal_events(context):
    """Order the event configs of the appeal licence types"""
    directory_path = os.path.dirname(os.path.realpath(__file__))
    portal_urban = api.portal.get_tool("portal_urban")
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"

    for licence_type in APPEAL_LICENCE_TYPES:
        base_json_path = "./profiles/config/{0}/{1}/{1}_ordering.json".format(
            cfg_folder,
            licence_type,
        )
        ordering_json_path = os.path.normpath(
            os.path.join(directory_path, base_json_path)
        )
        if not os.path.isfile(ordering_json_path):
            logger.info("No ordering file for {0}".format(licence_type))
            continue
        if licence_type not in portal_urban.objectIds():
            logger.info("No {0} in portal_urban".format(licence_type))
            continue

        licence_config = portal_urban[licence_type]
        folder_ids = licence_config.objectIds()
        # the event configs of older sites live in a folder called "urbaneventtypes"
        if "urbaneventtypes" in folder_ids:
            config_folder_id = "urbaneventtypes"
        else:
            config_folder_id = "eventconfigs"
        if config_folder_id not in folder_ids:
            logger.info("No event configs for {0}".format(licence_type))
            continue

        utils.ordering_content(
            json_path=ordering_json_path,
            context="/".join(licence_config[config_folder_id].getPhysicalPath()),
            # the ordering files always reference the "eventconfigs" folder
            id_replacements=[("eventconfigs", config_folder_id)],
        )


def update_appeal_events(context):
    logger.info("starting : Set key dates on appeal events and order them")
    update_key_dates_on_appeal_display_event(context)
    set_key_date_on_appeal_events(context)
    order_appeal_events(context)
    logger.info("upgrade done!")
