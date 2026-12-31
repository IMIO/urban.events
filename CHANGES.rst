Changelog
=========

.. You should *NOT* be adding new change log entries to this file.
   You should create a file in the news directory instead.
   For helpful instructions, please see:
   https://github.com/plone/plone.releaser/blob/master/ADD-A-NEWS-ITEM.rst

.. towncrier release notes start

1.0.7 (2026-12-31)
------------------

New features:


- Add the decision of appeal event config for all appeal licence types
  Set missing key dates on appeal event configs
  Order appeal event configs
  [WBoudabous] (URB-3870)


Bug fixes:


- Give appeal event configs dedicated markers, so the NOTICe import can no longer pick the wrong event config: `IAbandonEvent` replaced by `IRenunciationEvent` on `renonciation`, `IDisplayingTheDecisionEvent` by `IAppealDisplayEvent` on `affichage-du-recours`, `IOpinionRequestEvent` by `IAppealOpinionEvent` on `avis-de-la-car-sur-recours`, and `IAppealDepositEvent` added on `depot-d2019un-recours`
  [WBoudabous] (URB-3870)


1.0.6 (2026-12-17)
------------------

New features:


- Import Misc Demand Environment events
  [daggelpop] (URB-3670)
- Add ordering for event configs for Article 65
  [daggelpop] (URB-3779)
- Add function to fix description null value in JSON
  [jchandelle] (URB-3805)
- Add here/mayAddTransferOfLicenceEvent TAL condition on cession event configs
  and add the missing codt_uniquelicence event configs in the Liege profile
  [WBoudabous] (URB-3826)
- Refactor event config import in upgrade steps into a shared install_event_configs method
  Add appeal event configs (depot, accuse de reception, affichage, analyse, avis de la CAR, renonciation) for all CODT and environmental licences, and set the decision of appeal marker on recourse decision events
  [WBoudabous] (URB-3874)


Bug fixes:


- Replace null description in event configs
  [daggelpop] (URB-3767)
- Change `description` value to empty string
  Fix event import function
  [jchandelle] (URB-3805)
- Translate the abandon register modification event config title 
  [WBoudabous] (URB-3914)


1.0.5 (2026-11-26)
------------------

New features:


- Fix empty RichText description on imported event configs and add an upgrade step to fix existing ones
  [WBoudabous] (URB-3568)
- Add the modification registry decision event config for unique, unique bordering and environmental (class 1 and 2) licences, used by the DECISION_REGISTRE_COMMUNE notice notification
  [WBoudabous] (URB-3674)
- Add abandon register modification event config 
  [WBoudabous] (URB-3676)
- Add the provision of security event config for unique, unique bordering and environmental (class 1 and 2) licences
  [WBoudabous] (URB-3678)
- Add event configs for Article 65
  [daggelpop] (URB-3779)


1.0.4 (2026-10-17)
------------------

New features:


- Add the Prise de connaissance de la cession event config for unique and environmental (class 1 and 2) licences
  [WBoudabous] (URB-3636)
- Add special conditions revision events (deposit, project, decision), tacit refusal, information, abandon and cession events
  [wboudabous] (URB-3669)


1.0.3 (2026-08-12)
------------------

New features:


- Import event config for free notification
  [daggelpop] (URB-3561)


1.0.2 (2026-05-12)
------------------

New features:


- Add events for EnvClassBordering and CODT_UniqueBorderingLicence
  [daggelpop] (URB-3470)


1.0.1 (2026-01-22)
------------------

Bug fixes:


- Fix python requirement
  [mpeeters] (URB-3482)


1.0.0 (2026-01-22)
------------------

New features:


- Add event config and upgrade step for roaddecree and housing
  [jchandelle] (URBBDC-3142)


1.0.0a5 (2024-06-27)
--------------------

New features:


- URB-3005: Add `recepisse-de-plans-modificatifs` to standard config
  [daggelpop]
  URB-3005: Move `recepisse-de-plans-modificatifs` config to appropriate package
  [daggelpop] (URB-3005)


1.0.0a4 (2024-03-23)
--------------------

New features:


- Update or fix TAL Condition on CODT 2024 new events.
  Fix `eventType` attribute on Urban classic.
  [mpeeters] (URB-3006)


1.0.0a3 (2024-03-18)
--------------------

Bug fixes:


- Fix an error with event config on Urban Classic
  [mpeeters] (URB-3006)


1.0.0a2 (2024-03-14)
--------------------

Bug fixes:


- Fix enum dependency
  [jchandelle] (URB-3006)


1.0.0a1 (2024-03-13)
--------------------

New features:


- Add function to import event config and create
  new CODT reform events at profile import.
  Split configuration files between urban classic and liege.
  [jchandelle, daggelpop, mpeeters] (URB-3006)


Bug fixes:


- Avoid an error between liege and main urban branch
  Fix existing content handling
  [mpeeters, jchandelle] (URB-3006)
