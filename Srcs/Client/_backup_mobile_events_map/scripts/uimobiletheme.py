#
# Mobile UI colour presets (Android / iOS only: every user of this module is behind app.ENABLE_OPENGL).
#
# The mobile screens are written in ONE palette - the warm gold one - and every colour goes through
# C() on its way to the screen. The "gold" preset shows the colours as written. The other presets
# turn them: the gold accents move to the preset's accent hue, and the warm blacks, browns and
# off-whites of panels, borders and texts move to the preset's cool tint. Colours that are not warm
# (red for danger, green, pure black / white / grey) stay as they are, so they keep their meaning.
#
#	uiMobileTheme.C(0xFFD6A34A)				colour for the chosen preset
#	uiMobileTheme.GRP							like the grp module, colours go through C()
#	uiMobileTheme.Paint(textLine, 0xFFE6DFD3)	text colour that follows the preset when it changes
#	uiMobileTheme.AssetPath("char")			picture folder of the chosen preset
#	uiMobileTheme.Set("blue")					choose a preset (saved, device wide)
#
# The choice is kept in UserData/mobile_theme.cfg, so the login screens can read it before any
# character is known.
#

import grp
import dbg

try:
	from _weakref import ref as _ref
except ImportError:
	_ref = None

NAMES = ("blue", "gold", "emerald")
DEFAULT = "blue"
CONFIG_FILE = "UserData/mobile_theme.cfg"

# cp1256: names shown in the options
LABELS = {
	"blue" : "\xc3\xd2\xd1\xde \xcf\xc7\xdf\xe4",
	"gold" : "\xd0\xe5\xc8\xed",
	"emerald" : "\xd2\xe3\xd1\xcf\xed",
}

# accentHue / neutralHue in degrees. accentSat / accentVal scale the written saturation / brightness.
# darkSat / lightSat: how much tint the darkest / the lightest neutral colours get.
_PRESETS = {
	"gold" : None,
	"blue" : {
		"accentHue" : 207.0, "accentSat" : 0.92, "accentVal" : 1.06,
		"neutralHue" : 216.0, "darkSat" : 0.46, "lightSat" : 0.07, "darkLift" : 1.15,
	},
	"emerald" : {
		"accentHue" : 158.0, "accentSat" : 0.90, "accentVal" : 0.92,
		"neutralHue" : 168.0, "darkSat" : 0.40, "lightSat" : 0.06, "darkLift" : 1.10,
	},
}

_ASSET_FOLDERS = {
	"char" : { "gold" : "mobileui/char/", "blue" : "mobileui/char_blue/", "emerald" : "mobileui/char_emerald/" },
}

WARM_HUE_MIN = 8.0		# below: red (kept)
WARM_HUE_MAX = 75.0		# above: green (kept)
ACCENT_MIN_SAT = 0.30	# warm colours with at least this saturation are accents, the others neutrals
CACHE_LIMIT = 4096

_state = {
	"name" : None,		# loaded on first use
	"generation" : 0,
	"cache" : {},
	"texts" : {},		# id(text line) -> (weak reference, written colour)
}


# ------------------------------------------------------------------ colour maths

def _RgbToHsv(r, g, b):
	mx = max(r, g, b)
	mn = min(r, g, b)
	v = mx
	d = mx - mn
	if mx <= 0.0 or d <= 0.0:
		return (0.0, 0.0, v)
	s = d / mx
	if mx == r:
		h = (g - b) / d
		if h < 0.0:
			h += 6.0
	elif mx == g:
		h = (b - r) / d + 2.0
	else:
		h = (r - g) / d + 4.0
	return (h * 60.0, s, v)

def _HsvToRgb(h, s, v):
	if s <= 0.0:
		return (v, v, v)
	h = (h % 360.0) / 60.0
	i = int(h)
	f = h - i
	p = v * (1.0 - s)
	q = v * (1.0 - s * f)
	t = v * (1.0 - s * (1.0 - f))
	if i == 0:
		return (v, t, p)
	if i == 1:
		return (q, v, p)
	if i == 2:
		return (p, v, t)
	if i == 3:
		return (p, q, v)
	if i == 4:
		return (t, p, v)
	return (v, p, q)

def _Unit(x):
	if x < 0.0:
		return 0.0
	if x > 1.0:
		return 1.0
	return x

def _Convert(color, preset):
	color = color & 0xFFFFFFFF
	r = ((color >> 16) & 0xff) / 255.0
	g = ((color >> 8) & 0xff) / 255.0
	b = (color & 0xff) / 255.0
	(h, s, v) = _RgbToHsv(r, g, b)
	if s <= 0.0 or h < WARM_HUE_MIN or h > WARM_HUE_MAX:
		return color

	if s >= ACCENT_MIN_SAT:
		h2 = preset["accentHue"]
		s2 = _Unit(s * preset["accentSat"])
		v2 = _Unit(v * preset["accentVal"])
	else:
		# neutral: the darker the colour, the more of the tint it takes (panels), light text almost none
		t = _Unit((v - 0.12) / 0.70)
		tint = preset["darkSat"] + (preset["lightSat"] - preset["darkSat"]) * t
		h2 = preset["neutralHue"]
		s2 = _Unit(tint * (0.75 + s))
		v2 = _Unit(v * (preset["darkLift"] + (1.0 - preset["darkLift"]) * t))

	(r2, g2, b2) = _HsvToRgb(h2, s2, v2)
	return (color & 0xFF000000) | (int(r2 * 255.0 + 0.5) << 16) | (int(g2 * 255.0 + 0.5) << 8) | int(b2 * 255.0 + 0.5)


# ------------------------------------------------------------------ the chosen preset

def __Load():
	name = DEFAULT
	try:
		f = open(CONFIG_FILE, "r")
		text = f.read()
		f.close()
		text = text.strip().lower()
		if text in NAMES:
			name = text
	except:
		pass
	_state["name"] = name
	return name

def Current():
	name = _state["name"]
	if name is None:
		name = __Load()
	return name

def Generation():
	# changes whenever another preset is chosen (users compare it to rebuild what they cached)
	return _state["generation"]

def Label(name):
	return LABELS.get(name, name)

def Set(name, save = True):
	if name not in NAMES:
		return False
	if name == Current():
		return True
	_state["name"] = name
	_state["generation"] += 1
	_state["cache"] = {}
	if save:
		try:
			import os
			if not os.path.exists("UserData"):
				os.makedirs("UserData")
		except:
			pass
		try:
			f = open(CONFIG_FILE, "w")
			f.write(name)
			f.close()
		except:
			dbg.TraceError("uiMobileTheme.Set: cannot write %s" % CONFIG_FILE)
	__RepaintTexts()
	return True

def C(color):
	name = _state["name"]
	if name is None:
		name = __Load()
	preset = _PRESETS.get(name)
	if preset is None:
		return color
	cache = _state["cache"]
	try:
		return cache[color]
	except KeyError:
		pass
	if len(cache) > CACHE_LIMIT:
		cache.clear()
	out = _Convert(color, preset)
	cache[color] = out
	return out

def AssetPath(kind):
	folders = _ASSET_FOLDERS.get(kind)
	if not folders:
		return ""
	return folders.get(Current(), folders["gold"])


# ------------------------------------------------------------------ texts

def __Forget(key):
	def onDead(reference):
		try:
			del _state["texts"][key]
		except:
			pass
	return onDead

def Paint(textLine, color):
	# sets the text colour for the chosen preset and keeps it right when the preset changes
	try:
		textLine.SetPackedFontColor(C(color))
	except:
		return
	if _ref is None:
		return
	key = id(textLine)
	entry = _state["texts"].get(key)
	if entry is not None and entry[0]() is textLine:
		_state["texts"][key] = (entry[0], color)
		return
	try:
		_state["texts"][key] = (_ref(textLine, __Forget(key)), color)
	except:
		pass

def __RepaintTexts():
	for (key, entry) in _state["texts"].items():
		line = entry[0]()
		if line is None:
			try:
				del _state["texts"][key]
			except:
				pass
			continue
		try:
			line.SetPackedFontColor(C(entry[1]))
		except:
			pass


# ------------------------------------------------------------------ grp with preset colours

class _ThemedGrp(object):
	# Stands in for the grp module inside mobile drawing code:
	#	grp = uiMobileTheme.GRP
	# Everything is grp's own function, only the colours go through C() first.
	def __init__(self):
		for name in dir(grp):
			if name.startswith("_") or name in ("SetColor", "RenderGradationBar"):
				continue
			try:
				setattr(self, name, getattr(grp, name))
			except:
				pass
		self.hasGradation = hasattr(grp, "RenderGradationBar")

	def SetColor(self, color):
		grp.SetColor(C(color))

	def RenderGradationBar(self, x, y, width, height, color0, color1):
		grp.RenderGradationBar(x, y, width, height, C(color0), C(color1))

GRP = _ThemedGrp()
