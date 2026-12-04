Backup made before the mobile update of 2026-12-03 (late evening):
snow in patches / performance / new option controls.
These are the files exactly as they were before. To undo, copy them back over:
  EterLib\*          -> ClientSrc\Srcs\Client\EterLib\
  GameLib\*          -> ClientSrc\Srcs\Client\GameLib\
  SpeedTreeLib\*     -> ClientSrc\Srcs\Client\SpeedTreeLib\
  data012\*.py       -> Client\pack\data012\
and delete the new files: Client\pack\data012\uimobileoptskin.py and the folder
Client\pack\data012\mobileui\opt\ (81 small pictures).

What changed (all mobile only; the PC build is unchanged):
 - GrpOpenGL.cpp/.h: four extra shader programs that mix a snow texture into the ground in
   patches (built from the normal shaders; the normal programs are untouched).
 - MapOutdoor*.cpp/.h: the snow cover uses those programs (one draw per ground layer, as without
   snow); snow pictures are loaded one every 6 frames and sent to the GPU one per frame.
 - SpeedTree*: the tree render loops no longer copy the instance list (11 places), and the leaf
   vertices are filled faster and only for the leaves that are drawn.
 - uigameoption.py + uimobileoptskin.py + mobileui\opt\: new buttons, slider knobs, scroll
   bar and pick-up filter pictures; the settings pages are drawn about 1.5 times larger.
 - uimobileoptstyle.py, uimobilecharstage.py: gradients drawn with one call instead of many bars.
