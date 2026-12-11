# -*- coding: utf-8 -*-

from plone import api
from plone.app.textfield.value import RichTextValue
from urban.events import utils

import logging
import os


logger = logging.getLogger("urban.events: migrations")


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
    logger.info(
        "starting : Import codt_uniquelicence, envclassone and envclasstwo events"
    )
    new_events = [
        "dossier-abandonne",
        "refus-tacite",
        "information",
        "cession",
    ]
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    for licence_type in ["envclassone", "codt_uniquelicence", "envclasstwo"]:
        # only import the new events to not override existing event configs
        for event_id in new_events:
            utils.import_all_config(
                base_json_path="./profiles/config/{0}/{1}".format(
                    cfg_folder,
                    licence_type,
                ),
                handle_existing_content=utils.ExistingContent.SKIP,
                match_filename="{0}.json".format(event_id),
            )
    logger.info("upgrade done!")


def import_acknowledgment_of_transfer_event(context):
    logger.info("starting : Import acknowledgment of transfer event")
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    for licence_type in [
        "codt_uniquelicence",
        "envclassone",
        "envclasstwo",
    ]:
        utils.import_all_config(
            base_json_path="./profiles/config/{0}/{1}".format(
                cfg_folder,
                licence_type,
            ),
            match_filename="prise-de-connaissance-de-la-cession.json",
            handle_existing_content=utils.ExistingContent.SKIP,
        )

    logger.info("upgrade done!")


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
    logger.info("starting : Import abandon register modification event")
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    for licence_type in [
        "codt_uniquelicence",
        "codt_uniqueborderinglicence",
        "envclassone",
        "envclasstwo",
    ]:
        utils.import_all_config(
            base_json_path="./profiles/config/{0}/{1}".format(
                cfg_folder,
                licence_type,
            ),
            match_filename="abandon-register-modification.json",
            handle_existing_content=utils.ExistingContent.SKIP,
        )

    logger.info("upgrade done!")


def import_decision_register_of_modification_event(context):
    logger.info("starting : Import decision register of modification event")
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    for licence_type in [
        "codt_uniquelicence",
        "codt_uniqueborderinglicence",
        "envclassone",
        "envclasstwo",
    ]:
        utils.import_all_config(
            base_json_path="./profiles/config/{0}/{1}".format(
                cfg_folder,
                licence_type,
            ),
            match_filename="decision_registre_modifications.json",
            handle_existing_content=utils.ExistingContent.SKIP,
        )

    logger.info("upgrade done!")


def install_provision_of_security_event(context):
    logger.info("starting : Import provision of security event")
    if "liege" in utils.get_configs():
        cfg_folder = "liege"
    else:
        cfg_folder = "standard"
    for licence_type in [
        "codt_uniquelicence",
        "codt_uniqueborderinglicence",
        "envclassone",
        "envclasstwo",
    ]:
        utils.import_all_config(
            base_json_path="./profiles/config/{0}/{1}".format(
                cfg_folder,
                licence_type,
            ),
            match_filename="constitution_surete.json",
            handle_existing_content=utils.ExistingContent.SKIP,
        )

    logger.info("upgrade done!")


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


def reorder_article_65_events(context):
    logger.info("starting : Reorder article 65 events")

    directory_path = os.path.dirname(os.path.realpath(__file__))
    root_site = api.portal.get()
    config_folder_name = "liege" if "liege" in utils.get_configs() else "standard"
    ordering_json_path = os.path.normpath(
        os.path.join(
            directory_path,
            "profiles/config",
            config_folder_name,
            "article65/article65_ordering.json",
        )
    )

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
