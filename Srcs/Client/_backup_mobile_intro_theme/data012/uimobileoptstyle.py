#
# Mobile options drawer look (Android / iOS only, used by uigameoption.py when app.ENABLE_OPENGL is set).
#
# Everything is drawn with grp (no picture files): transparent dark glass, gold edges, a light that
# travels down the open edge, tab and card buttons that light up while they are pressed and flash
# when released, cards that slide in one after another and a tab marker that glides to the chosen tab.
# Same style as the mobile character window (uiMobileCharStage.py).
#

import app
import grp
import math

GOLD = (0.84, 0.64, 0.29)
GOLD_LIGHT = (1.0, 0.88, 0.51)
COLOR_GOLD = 0xFFD6A34A
COLOR_GOLD_DARK = 0xFF6B5630

PRESS_FLASH_SECONDS = 0.28			# light after a button was released
SLIDE_SECONDS = 0.32				# cards / page slide in after a tab change
SLIDE_STAGGER = 0.035				# each card a little later than the one above
SLIDE_DISTANCE = 38


_NATIVE_GRADIENT = hasattr(grp, "RenderGradationBar")

def Clamp01(v):
	if v < 0.0:
		return 0.0
	if v > 1.0:
		return 1.0
	return v

def EaseOut(t):
	t = Clamp01(t)
	return 1.0 - (1.0 - t) ** 3

def UnpackColor(packed, alpha = None):
	a = ((packed >> 24) & 0xff) / 255.0
	r = ((packed >> 16) & 0xff) / 255.0
	g = ((packed >> 8) & 0xff) / 255.0
	b = (packed & 0xff) / 255.0
	if alpha is not None:
		a = alpha
	return (r, g, b, a)

def Lighter(rgba, amount):
	return (rgba[0] + (1.0 - rgba[0]) * amount, rgba[1] + (1.0 - rgba[1]) * amount, rgba[2] + (1.0 - rgba[2]) * amount, rgba[3])

def SetColor(rgba):
	grp.SetColor(grp.GenerateColor(rgba[0], rgba[1], rgba[2], rgba[3]))

def GradientBar(x, y, width, height, top, bottom, steps = 8):
	# vertical gradient out of a few bars; top / bottom are (r, g, b, a) 0..1
	if width <= 0 or height <= 0:
		return
	if _NATIVE_GRADIENT:
		# one smooth draw call instead of a stack of bars
		grp.RenderGradationBar(int(x), int(y), int(width), int(height), grp.GenerateColor(top[0], top[1], top[2], top[3]), grp.GenerateColor(bottom[0], bottom[1], bottom[2], bottom[3]))
		return
	steps = max(1, min(int(steps), int(height)))
	stripHeight = float(height) / steps
	for i in xrange(steps):
		t = (i + 0.5) / steps
		grp.SetColor(grp.GenerateColor(
			top[0] + (bottom[0] - top[0]) * t, top[1] + (bottom[1] - top[1]) * t,
			top[2] + (bottom[2] - top[2]) * t, top[3] + (bottom[3] - top[3]) * t))
		y0 = int(y + i * stripHeight)
		y1 = int(y + (i + 1) * stripHeight)
		grp.RenderBar(int(x), y0, int(width), max(1, y1 - y0))

def GradientBarHorizontal(x, y, width, height, left, right, steps = 10):
	if width <= 0 or height <= 0:
		return
	steps = max(1, min(int(steps), int(width)))
	stripWidth = float(width) / steps
	for i in xrange(steps):
		t = (i + 0.5) / steps
		grp.SetColor(grp.GenerateColor(
			left[0] + (right[0] - left[0]) * t, left[1] + (right[1] - left[1]) * t,
			left[2] + (right[2] - left[2]) * t, left[3] + (right[3] - left[3]) * t))
		x0 = int(x + i * stripWidth)
		x1 = int(x + (i + 1) * stripWidth)
		grp.RenderBar(x0, int(y), max(1, x1 - x0), int(height))

def FadedLine(x, y, width, rgb, alpha):
	# a thin line that fades out at both ends
	half = int(width / 2)
	GradientBarHorizontal(x, y, half, 1, rgb + (0.0,), rgb + (alpha,), 4)
	GradientBarHorizontal(x + half, y, width - half, 1, rgb + (alpha,), rgb + (0.0,), 4)

def Diamond(cx, cy, r, rgba):
	SetColor(rgba)
	for i in xrange(r + 1):
		w = (r - i) * 2 + 1
		grp.RenderBar(int(cx - (r - i)), int(cy - i), w, 1)
		if i:
			grp.RenderBar(int(cx - (r - i)), int(cy + i), w, 1)

# ------------------------------------------------------------------ press feedback

class PressTracker(object):
	# which element is held now, which one was released last (for the release flash)
	def __init__(self):
		self.held = None
		self.heldSince = 0.0
		self.flash = None
		self.flashTime = -100.0

	def Press(self, key):
		self.held = key
		self.heldSince = app.GetTime()

	def Release(self, triggered):
		if self.held is not None and triggered:
			self.flash = self.held
			self.flashTime = app.GetTime()
		self.held = None

	def Cancel(self):
		self.held = None

	def Amount(self, key):
		# 0 .. 1: how much this element lights up now
		if key is None:
			return 0.0
		if self.held == key:
			return 1.0
		if self.flash == key:
			t = app.GetTime() - self.flashTime
			if 0.0 <= t < PRESS_FLASH_SECONDS:
				return 0.8 * (1.0 - t / PRESS_FLASH_SECONDS)
		return 0.0

# ------------------------------------------------------------------ drawer parts

def DrawBackdrop(sw, sh, progress):
	grp.SetColor(grp.GenerateColor(0.0, 0.0, 0.0, 0.42 * Clamp01(progress)))
	grp.RenderBar(0, 0, sw, sh)

def DrawPanel(x, w, sh, sidebarW, headerH):
	mainX = x + sidebarW
	mainW = w - sidebarW
	# glass body (the game stays visible behind it)
	grp.SetColor(0xC0100E0C)
	grp.RenderBar(x, 0, w, sh)
	grp.SetColor(0x700A0908)
	grp.RenderBar(x, 0, sidebarW, sh)
	# light from above, shade at the bottom
	GradientBar(x, 0, w, 150, (1.0, 0.93, 0.8, 0.07), (1.0, 0.93, 0.8, 0.0), 6)
	GradientBar(x, sh - 170, w, 170, (0.0, 0.0, 0.0, 0.0), (0.0, 0.0, 0.0, 0.30), 6)
	# header band of the content area
	GradientBarHorizontal(mainX + 1, 0, mainW - 3, headerH, (GOLD[0], GOLD[1], GOLD[2], 0.0), GOLD + (0.15,), 12)
	FadedLine(mainX + 10, headerH, mainW - 20, GOLD, 0.75)
	# sidebar / content separator: gold, fading out at the ends
	GradientBar(mainX, 0, 1, sh / 2, GOLD + (0.0,), GOLD + (0.45,), 5)
	GradientBar(mainX, sh / 2, 1, sh - sh / 2, GOLD + (0.45,), GOLD + (0.0,), 5)

def DrawOpenEdge(x, w, sh):
	# gold edge on the open side with a light travelling down it
	edge = x + w
	GradientBarHorizontal(edge - 26, 0, 24, sh, GOLD + (0.0,), GOLD + (0.10,), 4)
	grp.SetColor(COLOR_GOLD)
	grp.RenderBar(edge - 2, 0, 1, sh)
	grp.SetColor(COLOR_GOLD_DARK)
	grp.RenderBar(edge - 1, 0, 1, sh)
	lightY = int(((app.GetTime() * 0.18) % 1.0) * (sh + 240)) - 240
	GradientBar(edge - 3, lightY, 3, 120, (1.0, 0.9, 0.6, 0.0), (1.0, 0.9, 0.6, 0.85), 6)
	GradientBar(edge - 3, lightY + 120, 3, 120, (1.0, 0.9, 0.6, 0.85), (1.0, 0.9, 0.6, 0.0), 6)

def DrawSidebarTitleOrnament(x, sidebarW, y):
	FadedLine(x + 10, y, sidebarW - 20, GOLD, 0.8)
	Diamond(x + sidebarW / 2, y, 3, GOLD_LIGHT + (1.0,))

def DrawTab(ix, iy, iw, ih, press):
	# resting tab: dark glass with a faint frame
	grp.SetColor(0x9A151310)
	grp.RenderBar(ix, iy, iw, ih)
	grp.SetColor(0xFF2B2620)
	grp.RenderBox(ix, iy, iw, ih)
	if press > 0.0:
		GradientBarHorizontal(ix, iy, iw, ih, (1.0, 0.86, 0.5, 0.22 * press), (1.0, 0.86, 0.5, 0.04 * press), 5)
		SetColor(GOLD_LIGHT + (0.7 * press,))
		grp.RenderBox(ix, iy, iw, ih)

class TabMarker(object):
	# the chosen tab's marker glides over from the tab chosen before and pulses softly
	def __init__(self):
		self.y = None
		self.time = 0.0

	def Draw(self, ix, iy, iw, ih, press):
		now = app.GetTime()
		if self.y is None or abs(self.y - iy) > 400:
			self.y = float(iy)
		self.y += (iy - self.y) * min(1.0, max(0.0, now - self.time) * 14.0)
		if abs(self.y - iy) < 0.5:
			self.y = float(iy)
		self.time = now
		y = int(self.y)
		pulse = 0.5 + 0.5 * math.sin(now * 3.0)
		grp.SetColor(0xE021242B)
		grp.RenderBar(ix, y, iw, ih)
		GradientBarHorizontal(ix, y, iw, ih, GOLD + (0.32 + 0.10 * pulse + 0.2 * press,), GOLD + (0.0,), 10)
		grp.SetColor(0xFFFFE082)
		grp.RenderBar(ix, y + 4, 3, ih - 8)
		SetColor(GOLD + (0.55 + 0.35 * pulse,))
		grp.RenderBox(ix, y, iw, ih)
		return y

def DrawTabIcon(kind, cx, cy, rgba):
	# small vector emblems for the sidebar tabs
	SetColor(rgba)
	cx = int(cx)
	cy = int(cy)
	if kind == 0:		# account: person
		grp.RenderBox(cx - 3, cy - 7, 7, 6)
		grp.RenderBar(cx - 6, cy + 1, 13, 2)
		grp.RenderBar(cx - 6, cy + 3, 2, 4)
		grp.RenderBar(cx + 5, cy + 3, 2, 4)
	elif kind == 1:		# system and weather: sun behind a cloud
		grp.RenderBox(cx - 6, cy - 7, 7, 7)
		grp.RenderBar(cx - 3, cy - 10, 1, 2)
		grp.RenderBar(cx - 9, cy - 4, 2, 1)
		grp.RenderBar(cx - 4, cy, 12, 5)
		grp.RenderBar(cx - 1, cy - 2, 6, 2)
	elif kind == 2:		# game options: sword
		grp.RenderLine(cx - 6, cy + 6, 11, -11)
		grp.RenderLine(cx - 5, cy + 6, 11, -11)
		grp.RenderLine(cx - 7, cy + 2, 5, 5)
		grp.RenderBar(cx - 8, cy + 6, 2, 2)
	elif kind == 3:		# mobile interface: phone
		grp.RenderBox(cx - 4, cy - 8, 9, 16)
		grp.RenderBar(cx - 1, cy + 5, 3, 1)
		grp.RenderBar(cx - 2, cy - 6, 5, 1)
	else:				# pick-up filter: funnel
		grp.RenderBar(cx - 7, cy - 6, 15, 2)
		grp.RenderBar(cx - 5, cy - 4, 11, 2)
		grp.RenderBar(cx - 3, cy - 2, 7, 2)
		grp.RenderBar(cx - 1, cy, 3, 7)

def DrawGlassButton(x, y, w, h, fill, border, press, accent = None):
	# a flat glass button: gradient body, frame, light while pressed and a short flash after
	inset = 1 if press > 0.6 else 0
	x += inset
	y += inset
	w -= inset * 2
	h -= inset * 2
	body = UnpackColor(fill)
	GradientBar(x, y, w, h, Lighter(body, 0.10 + 0.25 * press), body, 4)
	GradientBar(x + 1, y + 1, w - 2, max(1, h / 2 - 1), (1.0, 1.0, 1.0, 0.05 + 0.08 * press), (1.0, 1.0, 1.0, 0.0), 2)
	grp.SetColor(border)
	grp.RenderBox(x, y, w, h)
	if press > 0.0:
		SetColor(UnpackColor(border, 0.6 * press))
		grp.RenderBox(x - 1, y - 1, w + 2, h + 2)
	if accent is not None:
		grp.SetColor(accent)
		grp.RenderBar(x + w - 4, y + 4, 3, h - 8)

def DrawSectionHeader(x, y, w, h, rgb):
	# a light strip that fades to both sides with small diamonds at the ends of the title
	half = int(w / 2)
	GradientBarHorizontal(x, y, half, h, rgb + (0.0,), rgb + (0.22,), 4)
	GradientBarHorizontal(x + half, y, w - half, h, rgb + (0.22,), rgb + (0.0,), 4)
	SetColor(rgb + (0.55,))
	grp.RenderBar(int(x + w / 6), int(y + h - 1), int(w - w / 3), 1)
	Diamond(x + 10, y + h / 2, 1, rgb + (0.9,))
	Diamond(x + w - 11, y + h / 2, 1, rgb + (0.9,))

def DrawCard(x, y, w, h, bgCol, brdCol, accCol, press):
	DrawGlassButton(x, y, w, h, bgCol, brdCol, press, accCol)
	grp.SetColor(0x800E0C0A)
	grp.RenderBox(x + 1, y + 1, w - 2, h - 2)

def DrawIconBadge(x, y, size, brdCol, press):
	grp.SetColor(0xE0100E0C)
	grp.RenderBar(x, y, size, size)
	if press > 0.0:
		SetColor((1.0, 1.0, 1.0, 0.12 * press))
		grp.RenderBar(x + 1, y + 1, size - 2, size / 2)
	grp.SetColor(brdCol)
	grp.RenderBox(x, y, size, size)

def DrawContentFrame(x, y, w, h):
	# soft gold glow and corner marks around a settings page (drawn behind it)
	pulse = 0.5 + 0.5 * math.sin(app.GetTime() * 1.6)
	for i, a in ((6, 0.05), (4, 0.09), (2, 0.16)):
		SetColor(GOLD + (a + 0.04 * pulse,))
		grp.RenderBox(x - i, y - i, w + i * 2, h + i * 2)
	SetColor(GOLD_LIGHT + (0.9,))
	for (cx, cy, dx, dy) in ((x - 3, y - 3, 1, 1), (x + w + 2, y - 3, -1, 1), (x - 3, y + h + 2, 1, -1), (x + w + 2, y + h + 2, -1, -1)):
		grp.RenderBar(min(cx, cx + dx * 14), cy, 15, 1)
		grp.RenderBar(cx, min(cy, cy + dy * 14), 1, 15)

def SlideOffset(startTime, index):
	# x offset of a card / page that slides in after a tab change
	t = (app.GetTime() - startTime - index * SLIDE_STAGGER) / SLIDE_SECONDS
	return int(SLIDE_DISTANCE * (1.0 - EaseOut(t)))
