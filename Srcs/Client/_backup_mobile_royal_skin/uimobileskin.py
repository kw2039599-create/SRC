#
# Mobile skin (Android / iOS only).
#
# While the mobile new look is on (uimobilelook.IsNewLook), every picture the interface loads is first looked
# up under data012/mobileui/skin/, with the same path as the original:
#
#	d:/ymir work/ui/pattern/board_base.tga   ->  mobileui/skin/ymirwork/ui/pattern/board_base.tga
#	d:/ymir work/ui/public/slot_base.sub     ->  mobileui/skin/ymirwork/ui/public/slot_base.tga
#	locale/ae/ui/...                         ->  mobileui/skin/locale/ae/ui/...
#
# When such a file exists it is used instead; otherwise the original is used. A replacement must have the same
# size as the original (a .sub is replaced by a .tga of the size of its cut-out). So to change a picture, put a
# file at its path in the skin folder; to take a change back, delete the file.
#
# The classic option switches the skin off (windows made after the switch show the original pictures; all
# windows do after the next login).
#

import app
import dbg

SKIN_ROOT = "mobileui/skin/"

_state = {"active" : False, "cache" : {}}


def _Target(fileName):
	name = fileName.replace("\\", "/").lower()
	if name.startswith("d:/ymir work/"):
		rel = "ymirwork/" + name[len("d:/ymir work/"):]
	elif name.startswith("locale/"):
		rel = name
	else:
		return None
	if rel.endswith(".sub"):
		rel = rel[:-4] + ".tga"
	return SKIN_ROOT + rel


def Remap(fileName):
	if not _state["active"] or not fileName:
		return fileName
	cache = _state["cache"]
	try:
		hit = cache[fileName]
	except KeyError:
		hit = None
		try:
			target = _Target(fileName)
			if target and app.IsExistFile(target):
				hit = target
		except Exception:
			hit = None
		cache[fileName] = hit
	if hit:
		return hit
	return fileName


def IsActive():
	return _state["active"]


def Install():
	"""Switches the skin on or off to match the mobile look. Called when the game interface is made and when
	the classic option changes."""
	try:
		import ui
		import uiMobileLook
		active = bool(uiMobileLook.IsNewLook())
		_state["active"] = active
		_state["cache"] = {}
		if hasattr(ui, "_MOBILE_SKIN"):
			ui._MOBILE_SKIN[0] = Remap if active else None
	except Exception as e:
		dbg.TraceError("uiMobileSkin.Install: %s" % str(e))
