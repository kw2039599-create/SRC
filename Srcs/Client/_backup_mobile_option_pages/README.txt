Backup made before the mobile update of 2026-12-04 (options: full mobile pages).
These are the files exactly as they were before. To undo, copy them back over
Client\pack\data012\ and delete the new file Client\pack\data012\uimobileoptpanel.py.

What changed (mobile only, app.ENABLE_OPENGL; the PC options window is unchanged):
 - uimobileoptpanel.py (new): the system, game, mobile interface and pick-up filter tabs as full
   mobile pages (cards in two columns, segmented choices, check chips, sliders, +/- steppers,
   finger scrolling). Each touch works the PC page's own control, so all settings logic is the
   same as before.
 - uigameoption.py: uses those pages; the drawer is wide (86 % of the screen) on the settings
   tabs and narrow on the account tab and while a list dialog is open; the music list opens above
   and beside the drawer. If a page fails, the old page view comes back on its own.
 - uimobileoptskin.py: button texts drawn above the new button pictures (the old view only).
