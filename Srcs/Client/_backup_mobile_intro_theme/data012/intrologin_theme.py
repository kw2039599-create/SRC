# intrologin_theme.py
# "Iron & Ember" widget kit for intrologin.py.
# Constructor signatures are unchanged. Keep this file ASCII.
# No grp.RenderLine (streaks in some builds). No SetOutline (blurry text).
# Input boxes draw only their background. The EditLine is positioned by the call site.

import time
import ui
import grp
import snd

CUT_TL_BR = ("tl", "br")

PAL = {
	"iron_top":  0xFF1D1A16,
	"iron_bot":  0xFF0A0908,
	"edge":      0xFF3A332A,
	"edge_hi":   0xFF6B5A44,
	"ember":     0xFFD9893A,
	"ember_hi":  0xFFF4C57E,
	"ember_lo":  0xFF7A4A1C,
	"text":      0xFFEDE6DA,
	"muted":     0xFF8C8377,
	"dim":       0xFF5E5850,
	"danger":    0xFFB5493F,
	"danger_hi": 0xFFE8A096,
	"ok":        0xFF7FC47A,
	"shadow":    0x8C000000,
	"ink_dark":  0xFF1A0E04,
}

# ---------------------------------------------------------------- helpers

def _Now():
	return time.time()

def _Alpha(col, a):
	return ((a & 0xFF) << 24) | (col & 0x00FFFFFF)

def _Lerp(c1, c2, t):
	if t <= 0.0:
		return c1
	if t >= 1.0:
		return c2
	out = 0
	for s in (24, 16, 8, 0):
		a = (c1 >> s) & 0xFF
		b = (c2 >> s) & 0xFF
		out |= int(a + (b - a) * t) << s
	return out

def _Ease(cur, lastT, target, speed):
	now = _Now()
	dt = (now - lastT) if lastT else 0.0
	dt = max(0.0, min(dt, 0.1))
	cur += (target - cur) * min(1.0, dt * speed)
	if abs(target - cur) < 0.01:
		cur = target
	return cur, now

def _Diag(x1, y1, x2, y2):
	# Stair-step 1px diagonal built only from RenderBar.
	steps = max(abs(x2 - x1), abs(y2 - y1))
	if steps == 0:
		grp.RenderBar(x1, y1, 1, 1)
		return
	for i in xrange(steps + 1):
		px = int(round(x1 + float(x2 - x1) * i / steps))
		py = int(round(y1 + float(y2 - y1) * i / steps))
		grp.RenderBar(px, py, 1, 1)

def _ChamferFill(x, y, w, h, c, colTop, colBot, cuts=CUT_TL_BR):
	if w <= 0 or h <= 0:
		return
	c = min(c, w // 2, h // 2)
	for row in xrange(h):
		kTop = (c - row) if row < c else 0
		rowFromBot = h - 1 - row
		kBot = (c - rowFromBot) if rowFromBot < c else 0
		kL = max(kTop if "tl" in cuts else 0, kBot if "bl" in cuts else 0)
		kR = max(kTop if "tr" in cuts else 0, kBot if "br" in cuts else 0)
		grp.SetColor(_Lerp(colTop, colBot, row / float(max(1, h - 1))))
		grp.RenderBar(x + kL, y + row, max(0, w - kL - kR), 1)

def _ChamferEdge(x, y, w, h, c, col, cuts=CUT_TL_BR):
	if w <= 1 or h <= 1:
		return
	c = min(c, w // 2, h // 2)
	tl = c if "tl" in cuts else 0
	tr = c if "tr" in cuts else 0
	bl = c if "bl" in cuts else 0
	br = c if "br" in cuts else 0
	grp.SetColor(col)
	grp.RenderBar(x + tl, y, w - tl - tr, 1)
	grp.RenderBar(x + bl, y + h - 1, w - bl - br, 1)
	grp.RenderBar(x, y + tl, 1, h - tl - bl)
	grp.RenderBar(x + w - 1, y + tr, 1, h - tr - br)
	if tl:
		_Diag(x, y + tl, x + tl, y)
	if tr:
		_Diag(x + w - 1 - tr, y, x + w - 1, y + tr)
	if bl:
		_Diag(x, y + h - 1 - bl, x + bl, y + h - 1)
	if br:
		_Diag(x + w - 1 - br, y + h - 1, x + w - 1, y + h - 1 - br)

def _EmberRule(x, y, w, h=1):
	if w <= 0:
		return
	step = 3
	for i in xrange(0, w, step):
		t = 1.0 - abs((i + step / 2.0) / float(w) * 2.0 - 1.0)
		grp.SetColor(_Lerp(0xFF2A241C, PAL["ember"], t * t))
		grp.RenderBar(x + i, y, min(step, w - i), h)

def _Rivet(x, y):
	grp.SetColor(0xFF4A4034)
	grp.RenderBar(x, y, 3, 3)
	grp.SetColor(0xFF8C7650)
	grp.RenderBar(x, y, 2, 2)

def _FontName(size):
	# Bold variant of the game's UI font, e.g. "Tahoma:12b". None if unavailable.
	try:
		import localeInfo
		base = getattr(localeInfo, "UI_DEF_FONT", "Tahoma:12").split(":")[0]
		return base + ":" + size
	except:
		return None

class _TxtOld(object):
	# Retired. Kept only so nothing breaks while the edit is in place.
	pass

def _Txt(parent, x, y, text, color, shadowCol=None, align="center", font=None, outline=True):
	# x, y is the text centre, measured from the parent's top-left corner.
	# The text is anchored to the parent's centre, so the engine places it
	# the same way it places the splash labels.
	pw = parent.GetWidth()
	ph = parent.GetHeight()
	tl = ui.TextLine()
	tl.SetParent(parent)
	tl.SetWindowHorizontalAlignCenter()
	tl.SetWindowVerticalAlignCenter()
	tl.SetHorizontalAlignCenter()
	tl.SetVerticalAlignCenter()
	tl.SetPosition(x - pw // 2, y - ph // 2)
	if outline:
		tl.SetOutline()
	tl.SetPackedFontColor(color)
	tl.SetText(text)
	tl.AddFlag("not_pick")
	tl.Show()
	return tl

def _TxtUnused(parent, x, y, text, color, shadowCol=None, align="center", font=None):
	# Plain outlined label, the same style as the version you said looked better.
	# shadowCol and font are accepted for compatibility but ignored.
	tl = ui.TextLine()
	tl.SetParent(parent)
	tl.SetPosition(x, y)
	tl.SetHorizontalAlignCenter()
	tl.SetVerticalAlignCenter()
	tl.SetOutline()
	tl.SetPackedFontColor(color)
	tl.SetText(text)
	tl.AddFlag("not_pick")
	tl.Show()
	return tl
	# Crisp text: no outline, optional 1px drop shadow for legibility.
	# Mirrors the ui.TextLine methods the login code uses.
	def __init__(self, parent, x, y, text, color, shadowCol=0xCC000000,
				 align="center", font=None):
		self.shadow = None
		if shadowCol is not None:
			self.shadow = self.__Make(parent, x + 1, y + 1, shadowCol, align, font)
		self.main = self.__Make(parent, x, y, color, align, font)
		self.SetText(text)

	def __Make(self, parent, x, y, color, align, font):
		tl = ui.TextLine()
		tl.SetParent(parent)
		tl.SetPosition(x, y)
		if align == "center":
			tl.SetHorizontalAlignCenter()
		tl.SetVerticalAlignCenter()
		if font:
			fn = _FontName(font)
			if fn:
				tl.SetFontName(fn)
		tl.SetPackedFontColor(color)
		tl.AddFlag("not_pick")
		tl.Show()
		return tl

	def SetText(self, text):
		self.main.SetText(text)
		if self.shadow:
			self.shadow.SetText(text)

	def SetPackedFontColor(self, color):
		self.main.SetPackedFontColor(color)

	def SetPosition(self, x, y):
		# Move the main text, and keep the shadow one pixel below-right of it.
		self.main.SetPosition(x, y)
		if self.shadow:
			self.shadow.SetPosition(x + 1, y + 1)

	def __getattr__(self, name):
		# Any other ui.TextLine method (e.g. SetWindowHorizontalAlignCenter)
		# is forwarded to the main text line.
		if name in ("main", "shadow"):
			raise AttributeError(name)
		return getattr(self.main, name)

	def SetFontName(self, name):
		self.main.SetFontName(name)
		if self.shadow:
			self.shadow.SetFontName(name)

	def Show(self):
		self.main.Show()
		if self.shadow:
			self.shadow.Show()

	def Hide(self):
		self.main.Hide()
		if self.shadow:
			self.shadow.Hide()

# ---------------------------------------------------------------- panels

class MobileCardPanel(ui.Window):
	def __init__(self, parent, x, y, w, h, headerHeight=38, headerText=""):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.SetSize(w, h)
		self.SetPosition(x, y)
		self.headerHeight = headerHeight
		self.headerTitle = None
		if headerText:
			self.headerTitle = _Txt(self, w // 2, headerHeight // 2 - 1, headerText,
				PAL["ember_hi"], font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def SetHeaderText(self, text):
		if self.headerTitle:
			self.headerTitle.SetText(text)

	def OnRender(self):
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		if w <= 0 or h <= 0:
			return
		c = 12
		grp.SetColor(PAL["shadow"])
		grp.RenderBar(x - 2, y + 4, w + 4, h + 4)
		_ChamferFill(x, y, w, h, c, PAL["iron_top"], PAL["iron_bot"], ("tl", "br"))
		hh = self.headerHeight
		if 0 < hh < h:
			_ChamferFill(x + 1, y + 1, w - 2, hh - 1, c - 2, 0xFF12100D, 0xFF0A0908, ("tl",))
			_EmberRule(x + 14, y + hh, w - 28, 1)
		_ChamferEdge(x, y, w, h, c, PAL["edge"], ("tl", "br"))
		_ChamferEdge(x + 3, y + 3, w - 6, h - 6, c - 3, 0x18FFFFFF, ("tl", "br"))
		_Rivet(x + w - 9, y + 8)
		_Rivet(x + 8, y + h - 9)

class MobileHeaderBanner(ui.Window):
	def __init__(self, parent, x, y, w, h, titleText="", subText=""):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(x, y)
		self.SetSize(w, h)
		self.AddFlag("not_pick")
		self.titleLine = _Txt(self, w // 2, 12, titleText, 0xFFF4EDE2, font="24b")
		self.subLine = _Txt(self, w // 2, 42, subText, PAL["muted"], font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def OnRender(self):
		x, y = self.GetGlobalPosition()
		w = self.GetWidth()
		cy = y + 43
		cx = x + w // 2
		_EmberRule(x + 30, cy, w - 60, 1)
		grp.SetColor(PAL["ember"])
		for dy in xrange(-4, 5):
			half = 4 - abs(dy)
			grp.RenderBar(cx - half, cy + dy, half * 2 + 1, 1)

# ---------------------------------------------------------------- buttons

_BTN = {
	"PRIMARY": {
		"top": 0xFFE6A85E, "bot": 0xFFA45F26,
		"hTop": 0xFFF6CB86, "hBot": 0xFFC07A36,
		"text": PAL["ink_dark"], "shadow": 0x90FFE7B8, "edge": 0xFFF4C57E,
		"cuts": ("tl", "br"), "glow": True,
	},
	"CHANNEL_BTN": {
		"top": 0xFF2B1E10, "bot": 0xFF150E07,
		"hTop": 0xFF3D2A15, "hBot": 0xFF1F1509,
		"text": PAL["ember_hi"], "shadow": 0xCC000000, "edge": PAL["ember_lo"],
		"cuts": ("tr", "bl"), "glow": False,
	},
	"SECONDARY": {
		"top": 0xFF24221F, "bot": 0xFF11100F,
		"hTop": 0xFF2F2C27, "hBot": 0xFF1A1918,
		"text": PAL["text"], "shadow": 0xCC000000, "edge": PAL["edge"],
		"cuts": ("bl",), "glow": False,
	},
	"DANGER": {
		"top": 0xFF2A1311, "bot": 0xFF130707,
		"hTop": 0xFF3C1A17, "hBot": 0xFF1E0B0A,
		"text": PAL["danger_hi"], "shadow": 0xCC000000, "edge": PAL["danger"],
		"cuts": ("tl", "br"), "glow": False,
	},
	"DARK_ARROW": {
		"top": 0, "bot": 0, "hTop": 0, "hBot": 0,
		"text": PAL["muted"], "shadow": 0xCC000000, "edge": 0,
		"cuts": (), "glow": False,
	},
}

class MobileFlatButton(ui.Window):
	def __init__(self, parent, x, y, w, h, text, event=None, style="PRIMARY"):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.SetSize(w, h)
		self.SetPosition(x, y)
		self.event = event
		self.style = style if style in _BTN else "SECONDARY"
		self.isOver = False
		self.isDown = False
		self.enable = True
		self.toolTipText = ""
		self.hoverT = 0.0
		self.lastT = 0.0

		st = _BTN[self.style]
		self.textLine = _Txt(self, w // 2, h // 2 - 1, text, st["text"],
			shadowCol=None, font="12b", outline=(self.style != "PRIMARY"))
		self.ToolTipText = _Txt(self, w // 2, -18, "", PAL["text"], font="12b")
		self.ToolTipText.Hide()
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def SetText(self, text):
		if self.textLine:
			self.textLine.SetText(text)

	def SetEvent(self, func, *args):
		self.event = (lambda f=func, a=args: f(*a)) if func else None

	def SAFE_SetEvent(self, func, *args):
		self.SetEvent(ui.__mem_func__(func), *args)

	def SetToolTipText(self, text, x=0, y=-18):
		self.toolTipText = text
		if self.ToolTipText:
			self.ToolTipText.SetText(text)

	def Enable(self):
		self.enable = True

	def Disable(self):
		self.enable = False
		self.isDown = False
		self.isOver = False

	def SetUp(self):
		self.isDown = False

	def Down(self):
		self.isDown = True

	def OnMouseOverIn(self):
		if self.enable:
			self.isOver = True
			if self.toolTipText and self.ToolTipText:
				self.ToolTipText.Show()

	def OnMouseOverOut(self):
		self.isOver = False
		self.isDown = False
		if self.ToolTipText:
			self.ToolTipText.Hide()

	def OnMouseLeftButtonDown(self):
		if self.enable:
			self.isDown = True
		return True

	def OnMouseLeftButtonUp(self):
		if not self.enable:
			return True
		wasDown = self.isDown
		self.isDown = False
		if wasDown and self.event:
			snd.PlaySound("sound/ui/click.wav")
			self.event()
		return True

	def __DrawShimmer(self, x, y, w, h):
		period = 2.6
		pos = (_Now() % period) / period
		sx = x - 24 + int((w + 48) * pos)
		left = max(x + 9, sx)
		right = min(x + w - 9, sx + 14)
		if right > left:
			grp.SetColor(0x26FFF2D0)
			grp.RenderBar(left, y + 2, right - left, h - 4)

	def OnRender(self):
		self.hoverT, self.lastT = _Ease(self.hoverT, self.lastT,
			1.0 if (self.isOver and self.enable) else 0.0, 14.0)
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		st = _BTN[self.style]
		hv = self.hoverT
		pressed = self.isDown and self.enable

		if self.style == "DARK_ARROW":
			self.textLine.SetPackedFontColor(_Lerp(PAL["muted"], PAL["ember_hi"], hv))
			if hv > 0.02:
				span = int(w * 0.7 * hv)
				_EmberRule(x + (w - span) // 2, y + h - 1, span, 1)
			return

		top = _Lerp(st["top"], st["hTop"], hv)
		bot = _Lerp(st["bot"], st["hBot"], hv)
		edge = _Lerp(st["edge"], PAL["ember_hi"], hv * 0.8)
		textCol = st["text"]
		if pressed:
			top = _Lerp(top, 0xFF000000, 0.22)
			bot = _Lerp(bot, 0xFF000000, 0.22)
		if not self.enable:
			top = _Lerp(top, 0xFF0C0B0A, 0.55)
			bot = _Lerp(bot, 0xFF0C0B0A, 0.55)
			edge = PAL["dim"]
			textCol = PAL["dim"]
		self.textLine.SetPackedFontColor(textCol)

		oy = y + (1 if pressed else 0)
		cuts = st["cuts"]
		if st["glow"] and hv > 0.01:
			_ChamferEdge(x - 2, oy - 2, w + 4, h + 4, 11,
				_Alpha(PAL["ember"], int(0x40 * hv)), cuts)
		_ChamferFill(x, oy, w, h, 9, top, bot, cuts)
		grp.SetColor(0x18FFFFFF)
		grp.RenderBar(x + 10, oy + 2, w - 20, 1)
		if st["glow"] and hv > 0.5 and self.enable:
			self.__DrawShimmer(x, oy, w, h)
		_ChamferEdge(x, oy, w, h, 9, edge, cuts)

# ---------------------------------------------------------------- inputs

class MobileTouchInputBox(ui.Window):
	# Draws only the background and placeholder. The EditLine is parented and
	# positioned by the login layout code, so it is never moved here.
	def __init__(self, parent, x, y, w, h, placeholderText, onTapCallback, editLineRef=None, isPassword=False):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.SetPosition(x, y)
		self.SetSize(w, h)
		self.onTapCallback = onTapCallback
		self.editLineRef = editLineRef
		self.isPassword = bool(isPassword)
		self.isFocused = False
		self.focusT = 0.0
		self.lastT = 0.0
		# Left-aligned, 14px in, to match where the typed text starts.
		self.placeholder = _Txt(self, w // 2, h // 2 - 1, placeholderText, 0xFF6E685F,
			shadowCol=None, align="left", font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def SetEditLine(self, editLine):
		self.editLineRef = editLine

	def SetFocusedState(self, focused):
		self.isFocused = bool(focused)
		rawText = ""
		if self.editLineRef:
			try:
				rawText = self.editLineRef.GetText()
			except:
				rawText = ""
		if self.placeholder:
			if self.isFocused or len(rawText) > 0:
				self.placeholder.Hide()
			else:
				self.placeholder.Show()

	def OnMouseLeftButtonDown(self):
		if self.onTapCallback:
			self.onTapCallback()
		return True

	def OnRender(self):
		self.focusT, self.lastT = _Ease(self.focusT, self.lastT, 1.0 if self.isFocused else 0.0, 16.0)
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		fillTop = _Lerp(0xFF121115, 0xFF1C1A1F, self.focusT)
		edge = _Lerp(PAL["edge"], PAL["edge_hi"], self.focusT)
		_ChamferFill(x, y, w, h, 6, fillTop, 0xFF0C0B0E, ("tl",))
		_ChamferEdge(x, y, w, h, 6, edge, ("tl",))
		span = int(w * self.focusT)
		if span > 0:
			_EmberRule(x + (w - span) // 2, y + h - 1, span, 1)

# ---------------------------------------------------------------- checkbox

class MobileRememberCheckBox(ui.Window):
	def __init__(self, parent, x, y, w, h, labelText, isChecked=True, onToggle=None):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(x, y)
		self.SetSize(w, h)
		self.isChecked = bool(isChecked)
		self.onToggle = onToggle
		self.label = _Txt(self, 28 + (w - 28) // 2, h // 2 - 1, labelText, 0xFFBDB6AA,
			shadowCol=0xCC000000, font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def GetCheck(self):
		return self.isChecked

	def SetCheck(self, flag):
		self.isChecked = bool(flag)

	def OnMouseLeftButtonUp(self):
		self.isChecked = not self.isChecked
		snd.PlaySound("sound/ui/click.wav")
		if self.onToggle:
			self.onToggle(self.isChecked)
		return True

	def OnRender(self):
		x, y = self.GetGlobalPosition()
		boxSz = 18
		bx = x + 2
		by = y + (self.GetHeight() - boxSz) // 2
		_ChamferFill(bx, by, boxSz, boxSz, 5, 0xFF15140F, 0xFF0C0B09, ("tl",))
		_ChamferEdge(bx, by, boxSz, boxSz, 5,
			PAL["ember"] if self.isChecked else PAL["edge"], ("tl",))
		if self.isChecked:
			grp.SetColor(PAL["ember_hi"])
			for d in (0, 1):
				_Diag(bx + 4, by + 9 + d, bx + 8, by + 13 + d)
				_Diag(bx + 8, by + 13 + d, bx + 14, by + 5 + d)

# ---------------------------------------------------------------- top / side buttons

class MobileTopIconBtn(ui.Window):
	def __init__(self, parent, x, y, iconType, labelText, event):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(x, y)
		self.SetSize(56, 56)
		self.iconType = iconType
		self.event = event
		self.isDown = False
		self.isOver = False
		self.hoverT = 0.0
		self.lastT = 0.0
		self.label = _Txt(self, 28, 45, labelText, 0xFFB9B2A6, font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def OnMouseOverIn(self):
		self.isOver = True

	def OnMouseOverOut(self):
		self.isOver = False
		self.isDown = False

	def OnMouseLeftButtonDown(self):
		self.isDown = True
		return True

	def OnMouseLeftButtonUp(self):
		wasDown = self.isDown
		self.isDown = False
		if wasDown and self.event:
			snd.PlaySound("sound/ui/click.wav")
			self.event()
		return True

	def OnRender(self):
		self.hoverT, self.lastT = _Ease(self.hoverT, self.lastT, 1.0 if self.isOver else 0.0, 14.0)
		hv = self.hoverT
		x, y = self.GetGlobalPosition()
		bs = 36
		bx = x + 10
		by = y + 2 + (1 if self.isDown else 0)
		_ChamferFill(bx, by, bs, bs, 8, _Lerp(0xFF1B1A17, 0xFF2B2619, hv), 0xFF0B0A09, ("tl", "br"))
		_ChamferEdge(bx, by, bs, bs, 8, _Lerp(PAL["edge"], PAL["ember"], hv), ("tl", "br"))

		ink = _Lerp(0xFFA39B8E, PAL["ember_hi"], hv)
		cx = bx + bs // 2
		cy = by + bs // 2
		grp.SetColor(ink)
		if self.iconType == "NOTES":
			grp.RenderBox(cx - 7, cy - 9, 14, 18)
			for i in xrange(3):
				grp.RenderBar(cx - 4, cy - 5 + i * 4, 8 if i < 2 else 5, 1)
		elif self.iconType == "PRIVACY":
			for i in xrange(16):
				wdt = 16 if i < 5 else 16 - (i - 4) * 2
				if wdt <= 0:
					break
				grp.RenderBar(cx - wdt // 2, cy - 8 + i, wdt, 1)
		elif self.iconType == "EXIT":
			for d in (0, 1):
				_Diag(cx - 6, cy - 6 + d, cx + 6, cy + 6 + d)
				_Diag(cx + 6, cy - 6 + d, cx - 6, cy + 6 + d)

class MobileSocialButton(ui.Window):
	def __init__(self, parent, x, y, labelText, event):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(x, y)
		self.SetSize(130, 38)
		self.event = event
		self.isDown = False
		self.isOver = False
		self.hoverT = 0.0
		self.lastT = 0.0
		self.label = _Txt(self, 82, 19, labelText, PAL["text"], font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def OnMouseOverIn(self):
		self.isOver = True

	def OnMouseOverOut(self):
		self.isOver = False
		self.isDown = False

	def OnMouseLeftButtonDown(self):
		self.isDown = True
		return True

	def OnMouseLeftButtonUp(self):
		wasDown = self.isDown
		self.isDown = False
		if wasDown and self.event:
			snd.PlaySound("sound/ui/click.wav")
			self.event()
		return True

	def OnRender(self):
		self.hoverT, self.lastT = _Ease(self.hoverT, self.lastT, 1.0 if self.isOver else 0.0, 14.0)
		hv = self.hoverT
		x, y = self.GetGlobalPosition()
		y += 1 if self.isDown else 0
		_ChamferFill(x, y, 130, 38, 9, _Lerp(0xFF161512, 0xFF24221D, hv), 0xFF0B0A09, ("tl",))
		_ChamferEdge(x, y, 130, 38, 9, _Lerp(PAL["edge"], PAL["ember"], hv), ("tl",))
		grp.SetColor(_Lerp(0xFFA39B8E, PAL["ember_hi"], hv))
		grp.RenderBox(x + 12, y + 11, 18, 13)
		grp.RenderBar(x + 15, y + 24, 3, 3)
		grp.SetColor(0xFF0B0A09)
		grp.RenderBar(x + 16, y + 15, 3, 3)
		grp.RenderBar(x + 22, y + 15, 3, 3)

class MobileBottomDatePill(ui.Window):
	def __init__(self, parent, x, y, dateText, rightText, event=None):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.SetPosition(x, y)
		self.SetSize(164, 32)
		self.event = event
		self.leftLabel = _Txt(self, 52, 15, dateText, PAL["muted"], font="12b")
		self.rightLabel = _Txt(self, 134, 15, rightText, PAL["ember_hi"], font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def OnMouseLeftButtonUp(self):
		if self.event:
			snd.PlaySound("sound/ui/click.wav")
			self.event()
		return True

	def OnRender(self):
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		_ChamferFill(x, y, w, h, 7, 0xFF141310, 0xFF0A0908, ("tl", "br"))
		_ChamferEdge(x, y, w, h, 7, PAL["edge"], ("tl", "br"))
		grp.SetColor(PAL["ember_lo"])
		grp.RenderBar(x + 104, y + 6, 1, h - 12)

class MobileChannelRow(ui.Window):
	def __init__(self, parent, x, y, w, h):
		ui.Window.__init__(self)
		self.SetParent(parent)
		self.AddFlag("ltr")
		self.SetSize(w, h)
		self.SetPosition(x, y)
		self.AddFlag("not_pick")
		self.serverText = _Txt(self, 30 + (w - 30) // 2, h // 2 - 1, "", PAL["text"], font="12b")
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def SetServerText(self, text):
		if self.serverText:
			self.serverText.SetText(text)

	def OnRender(self):
		x, y = self.GetGlobalPosition()
		w, h = self.GetWidth(), self.GetHeight()
		_ChamferFill(x, y, w, h, 7, 0xFF141310, 0xFF0A0908, ("br",))
		_ChamferEdge(x, y, w, h, 7, PAL["edge"], ("br",))
		grp.SetColor(PAL["ember"])
		grp.RenderBar(x, y + 6, 2, h - 12)
		dx = x + 13
		dy = y + h // 2
		grp.SetColor(PAL["ok"])
		for d in xrange(-3, 4):
			half = 3 - abs(d)
			grp.RenderBar(dx - half, dy + d, half * 2 + 1, 1)