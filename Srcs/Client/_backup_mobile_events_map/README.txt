Backup of 2026-12-04: events panel, map hold view, tap-to-walk, dragon soul window, patch notes
===========================================================================================

These are the files as they were BEFORE the changes of 2026-12-04. To undo a change, copy the file
back over the current one.

scripts\            ->  Client\pack\data012\
    introcreate.py, introselect.py      (creation screen showed no character)
    uimobiletheme.py                    (gold is the default again, darker blue / emerald)
    uitaskbar.py, uiminigame.py         (events button in the top bar, event banner hidden on mobile)
    uiminimap.py                        (hold view, tap-to-walk, greater-map button hidden on mobile)
    uidragonsoul.py, interfacemodule.py (mobile dragon soul window, opens before the quest on mobile)
    intrologin.py                       (patch notes list and finger scrolling)

UserInterface\      ->  ClientSrc\Srcs\Client\UserInterface\
    PythonPlayer.cpp, PythonPlayerModule.cpp, PythonPlayerInput.cpp   (tap-to-walk)
    PythonMiniMap.cpp, PythonMiniMap.h, PythonMiniMapModule.cpp       (atlas zoom, point <-> map position)

New files of that day (delete them to remove the feature; the scripts above check for them):
    data012\uimobileevents.py, data012\mobileui\events\btn_events_norm.tga, btn_events_down.tga
    data012\uimobilemap.py
    data012\uimobiledragonsoul.py, data012\mobileui\char*\ds_ring.tga

Not in this backup: the pictures in data012\mobileui\char_blue\ and char_emerald\ were replaced by
darker ones. They are made from the gold pictures in mobileui\char\ with the colour rule of
uimobiletheme.py, so the earlier ones come back by restoring uimobiletheme.py and making them again.

All C++ changes are inside #ifdef __ANDROID__ (Android and iOS). The PC build compiles the same
code as before. The scripts work with a client built before these changes: the hold view then shows
the atlas in its own size and a tap on the atlas does what it did before.
