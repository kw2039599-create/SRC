Backup of 2026-12-04 (second round): dark red picture skin, auto hunt page, exception lists, fixes
===================================================================================================

These are the files as they were BEFORE this round. To undo a change, copy the file back over the current
one in Client\pack\data012\.

scripts\
    ui.py                  (picture skin hook; does nothing on PC or in the classic look)
    interfacemodule.py     (switches the skin on; no floating event picture on mobile)
    uitaskbar.py           (party match and combat zone buttons in the top bar; skin follows the classic option)
    uiminimap.py           (small event / party match / combat zone buttons under the minimap hidden on mobile)
    uimobileevents.py      (event pictures and values in the events panel)
    introviewpoint.py      (login background back to Cape Dragon Head only)
    uiinventory.py         (tapping yang / cheque no longer opens a dialog on mobile)
    uiautohunt.py          (mobile auto hunt page)
    uipickupfilter.py      (mobile exception / block list page)
    intrologin.py          (patch note v1.4.1)

New files of this round (delete them to remove the feature):
    data012\uimobilelook.py, uimobileskin.py, uimobileautohunt.py, uimobilelists.py
    data012\mobileui\topbar\btn_party_*.tga, btn_combat_*.tga
    data012\mobileui\skin\          (the whole folder: the dark red pictures)

Quick ways to undo without restoring files:
    - The classic option (mobile interface settings) turns all of it off in the game.
    - Deleting data012\mobileui\skin\ removes the dark red pictures only.
    - Deleting one picture in mobileui\skin\ brings back the original of that one picture.
