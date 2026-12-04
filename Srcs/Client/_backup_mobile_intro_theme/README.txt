Backup made on 2026-12-04 before the changes "colour presets, login / character screens, rules page".

These are the files as they were BEFORE that change. To undo it, copy them back:

  data012\*.py          ->  Client\pack\data012\
  UserInterface\*.cpp   ->  ClientSrc\Srcs\Client\UserInterface\   (then rebuild the client)

and delete the files that the change added to Client\pack\data012\:

  uimobiletheme.py      colour presets (blue / gold / emerald)
  uimobilescroll.py     finger scrolling for lists
  uimobileintro.py      the character on the map + the look of the character screens
  uimobilerules.py      the rules page shown before the first account
  introviewpoint.py     table of the login background views
  mobileui\char_blue\   hero stage pictures, blue preset
  mobileui\char_emerald\  hero stage pictures, emerald preset

Files in this backup:

  data012\uicharacter.py, uimobilecharstage.py, uimobileoptpanel.py, uimobileoptstyle.py,
          uigameoption.py, intrologin.py, intrologin_theme.py, introselect.py, introcreate.py
  UserInterface\CRenderTarget.cpp, PythonBackgroundModule.cpp

The older backups (_backup_mobile_snow_cover, _backup_mobile_snow_patches,
_backup_mobile_option_pages) hold the states before the earlier changes.
