#
# One switch for the mobile look (Android / iOS only).
#
# IsNewLook() is True on mobile while the classic option is off. Every mobile redesign checks it, so the
# classic option brings back the original windows and pictures. On PC it is always False.
#

import app
import constInfo


def IsMobile():
	return bool(getattr(app, "ENABLE_OPENGL", 0))


def IsNewLook():
	if not getattr(app, "ENABLE_OPENGL", 0):
		return False
	try:
		if hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode():
			return False
	except Exception:
		pass
	return True
