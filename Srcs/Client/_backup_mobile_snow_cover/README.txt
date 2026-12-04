Backup made before the mobile update of 2026-12-03 (snow cover / hero stage fix / options drawer look).
These are the files exactly as they were before. To undo, copy them back over:
  GameLib\*.cpp/.h            -> ClientSrc\Srcs\Client\GameLib\
  UserInterface\*.cpp/.h      -> ClientSrc\Srcs\Client\UserInterface\
  data012\*.py                -> Client\pack\data012\
and delete Client\pack\data012\uimobileoptstyle.py (new file).

What changed (all mobile only: #ifdef __ANDROID__ / app.ENABLE_OPENGL; the PC build is unchanged):
 - CRenderTarget.cpp: the preview model is pinned to its spot after each update, so dash / charge
   skills no longer walk it out of the hero stage.
 - MapOutdoor*.cpp/.h: snow cover - the map's snow texture set is loaded beside the normal one and
   the ground is drawn as a mix of both (normal * (1 - cover) + snow * cover).
 - PythonBackground*.cpp/.h: background.MobileWeatherSetSnowCover / MobileWeatherGetSnowCover; the
   cover changes slowly every frame.
 - uiweathercycle.py: works out how much snow lies (falls while it snows, melts after) and sends it;
   the game's own all-or-nothing snow texture option is kept off on mobile.
 - uigameoption.py + uimobileoptstyle.py: new look and touch feedback for the mobile options drawer.
