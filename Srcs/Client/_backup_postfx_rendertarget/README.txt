Backup of the files as they were before the "mobile light shafts / bloom / cinematic colours + render target on mobile" change.
To undo the change: copy each file back to its place (drop the folder prefix and the .orig ending),
delete EterLib/GrpMobilePostFX.h and EterLib/GrpMobilePostFX.cpp, then rebuild.

  EterLib_<name>.orig          -> EterLib/<name>
  UserInterface_<name>.orig    -> UserInterface/<name>
  CMakeLists.txt.orig          -> CMakeLists.txt
  data012_uigameoption.py.orig -> Client/pack/data012/uigameoption.py
