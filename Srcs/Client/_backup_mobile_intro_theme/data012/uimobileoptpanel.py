#
# Mobile options: the settings tabs as full mobile pages (Android / iOS only, used by uigameoption.py
# when app.ENABLE_OPENGL is set).
#
# The PC pages (system, game, mobile interface, pick-up filter) stay loaded and keep all their logic,
# but they are not shown on mobile. This page reads them and shows every setting again in its own
# layout: cards over the whole content area (two columns on wide screens), large segmented choices,
# check chips, full-width sliders, +/- steppers and a scroll list that is dragged with the finger.
# A touch here works the PC page's own control (the same button press, slider move or filter call),
# and what the PC page shows is read back several times a second, so both always agree.
#
# Everything is drawn with grp and text lines (no picture files).
#

import app
import ui
import grp
import wndMgr
import dbg

GOLD = 0xFFD6A34A
GOLD_LIGHT = 0xFFFFE08A
GOLD_DARK = 0xFF6B5630
TEXT = 0xFFE6DFD3
TEXT_DIM = 0xFFA8A296
TEXT_ON = 0xFF20160A

CARD_GAP = 14
CARD_PAD = 14
TITLE_H = 38
ROW_GAP = 10
CONTROL_H = 40
SLIDER_H = 60
LABEL_H = 24
COLUMN_MIN_WIDTH = 340
CHIP_MIN_WIDTH = 132
SEGMENT_MIN_WIDTH = 64
SYNC_SECONDS = 0.12
SLIDER_APPLY_SECONDS = 0.08		# a dragged slider tells its page at most this often (and once at the end)
TAP_SLOP = 9
PRESS_FLASH_SECONDS = 0.25
SLIDE_SECONDS = 0.30
SLIDE_DISTANCE = 34
HEADER_MIN_WIDTH = 200			# a picture this wide with a text on it is a section title
SCROLL_GUTTER = 12				# room on the left for the scroll indicator


def _Clamp(v, lo, hi):
	if v < lo:
		return lo
	if v > hi:
		return hi
	return v

def _EaseOut(t):
	t = _Clamp(t, 0.0, 1.0)
	return 1.0 - (1.0 - t) ** 3

def _Lerp(c0, c1, t):
	# packed 0xAARRGGBB colours
	t = _Clamp(t, 0.0, 1.0)
	out = 0
	for shift in (24, 16, 8, 0):
		a = (c0 >> shift) & 0xff
		b = (c1 >> shift) & 0xff
		out |= (int(a + (b - a) * t + 0.5) & 0xff) << shift
	return out

def _WithAlpha(color, alpha):
	return (int(_Clamp(alpha, 0.0, 1.0) * 255.0) << 24) | (color & 0x00ffffff)

def _GetText(widget):
	try:
		return widget.GetText() or ""
	except:
		return ""

def _IsShown(widget):
	try:
		return bool(widget.IsShow())
	except:
		return False

def _IsDown(widget):
	try:
		return bool(widget.IsDown())
	except:
		return False

def ClickWidget(widget, mode):
	# exactly what a click on the PC page does (PythonWindow.cpp CButton / CRadioButton / CToggleButton)
	if mode == "radio":
		if not widget.IsDown():
			widget.Down()
			widget.CallEvent()
	elif mode == "toggle":
		if widget.IsDown():
			widget.SetUp()
			widget.OnToggleUp()
		else:
			widget.Down()
			widget.OnToggleDown()
	else:
		widget.CallEvent()

# ------------------------------------------------------------------ text

class _Text(object):
	def __init__(self, panel, text, color = TEXT, source = None):
		self.panel = panel
		self.source = source		# a text line of the PC page whose text this one follows
		self.text = text
		self.color = color
		self.pos = None
		self.shown = False
		self.width = 0
		line = ui.TextLine()
		line.SetParent(panel.parent)
		line.AddFlag("ltr")
		line.AddFlag("not_pick")
		line.SetOutline()
		line.SetHorizontalAlignCenter()
		line.SetVerticalAlignCenter()
		line.SetPackedFontColor(color)
		line.SetText(text)
		line.Hide()
		if panel.maskWnd:
			try:
				line.SetClippingMaskWindow(panel.maskWnd)
			except:
				pass
		self.line = line
		self.__Measure()

	def __Measure(self):
		try:
			(w, h) = self.line.GetTextSize()
			self.width = int(w)
		except:
			self.width = len(self.text) * 6

	def SetText(self, text):
		if text == self.text:
			return False
		self.text = text
		self.line.SetText(text)
		self.__Measure()
		return True

	def SetColor(self, color):
		if color != self.color:
			self.color = color
			self.line.SetPackedFontColor(color)

	def Sync(self):
		if self.source is not None:
			return self.SetText(_GetText(self.source))
		return False

	def Place(self, sx, sy):
		# centre of the text on the screen
		sx = int(sx)
		sy = int(sy)
		if not self.shown:
			self.line.Show()
			self.shown = True
		if self.pos == (sx, sy):
			return
		self.pos = (sx, sy)
		self.line.SetPosition(sx, sy)
		(gx, gy) = self.line.GetGlobalPosition()
		if abs(gx - sx) > 2:
			# right-to-left layout mirrors the position: put it where it belongs
			self.line.SetPosition(int(2 * sx - gx), sy)

	def Hide(self):
		if self.shown:
			self.line.Hide()
			self.shown = False

	def Destroy(self):
		try:
			self.line.Hide()
		except:
			pass
		self.line = None
		self.source = None

# ------------------------------------------------------------------ rows

class _Row(object):
	# a line of a card; geometry in content coordinates (x, y, w, h)
	def __init__(self):
		self.rect = (0, 0, 0, 0)
		self.label = None

	def Texts(self):
		return [self.label] if self.label else []

	def Measure(self, width):
		return CONTROL_H

	def Place(self, x, y, w):
		self.rect = (x, y, w, self.Measure(w))

	def HitTest(self, cx, cy):
		return None

	def Draw(self, panel, ox, oy):
		pass

	def Sync(self):
		pass

	def _LabelLayout(self, width, controlMin):
		# label on the right of the control when both fit, else the label above it
		if not self.label:
			return (False, 0)
		labelW = self.label.width + 24
		if width - labelW >= controlMin:
			return (True, min(labelW, int(width * 0.5)))
		return (False, 0)


class ChoiceRow(_Row):
	# radio buttons -> a segmented control; toggles / plain buttons -> chips
	def __init__(self, panel, label, choices):
		_Row.__init__(self)
		self.label = _Text(panel, label, TEXT) if label else None
		self.choices = []
		for (text, widget, mode) in choices:
			self.choices.append({"text" : _Text(panel, text, TEXT), "widget" : widget, "mode" : mode, "on" : _IsDown(widget), "rect" : (0, 0, 0, 0)})
		self.segmented = all(c["mode"] == "radio" for c in self.choices)
		self.mergeable = False
		self.inline = False
		self.labelW = 0
		self.layout = None

	def AddChoices(self, panel, choices):
		for (text, widget, mode) in choices:
			self.choices.append({"text" : _Text(panel, text, TEXT), "widget" : widget, "mode" : mode, "on" : _IsDown(widget), "rect" : (0, 0, 0, 0)})

	def Texts(self):
		return _Row.Texts(self) + [c["text"] for c in self.choices]

	def __ControlLayout(self, width):
		count = len(self.choices)
		if self.segmented and count * SEGMENT_MIN_WIDTH <= width:
			textW = max(c["text"].width for c in self.choices) + 22
			if textW * count <= width or count <= 2:
				return ("segments", 1, 1)
		columns = max(1, min(count, width // CHIP_MIN_WIDTH))
		rows = (count + columns - 1) // columns
		return ("chips", columns, rows)

	def Measure(self, width):
		(self.inline, self.labelW) = self._LabelLayout(width, 160)
		controlW = width - self.labelW if self.inline else width
		layout = self.__ControlLayout(controlW)
		height = CONTROL_H if layout[0] == "segments" else layout[2] * CONTROL_H + (layout[2] - 1) * 8
		if self.label and not self.inline:
			height += LABEL_H
		return height

	def Place(self, x, y, w):
		h = self.Measure(w)
		self.rect = (x, y, w, h)
		controlX = x
		controlY = y
		controlW = w
		if self.label:
			if self.inline:
				controlW = w - self.labelW
			else:
				controlY = y + LABEL_H
		self.layout = self.__ControlLayout(controlW)
		count = len(self.choices)
		if self.layout[0] == "segments":
			segW = float(controlW) / count
			for i, c in enumerate(self.choices):
				x0 = int(controlX + segW * i)
				x1 = int(controlX + segW * (i + 1))
				c["rect"] = (x0, controlY, x1 - x0, CONTROL_H)
		else:
			columns = self.layout[1]
			chipW = float(controlW - (columns - 1) * 8) / columns
			for i, c in enumerate(self.choices):
				row = i // columns
				col = i % columns
				x0 = int(controlX + col * (chipW + 8))
				c["rect"] = (x0, controlY + row * (CONTROL_H + 8), int(chipW), CONTROL_H)
		self.controlRect = (controlX, controlY, controlW, h - (controlY - y))

	def HitTest(self, cx, cy):
		for i, c in enumerate(self.choices):
			(x, y, w, h) = c["rect"]
			if x <= cx < x + w and y <= cy < y + h:
				return ("choice", self, i)
		return None

	def Activate(self, index):
		c = self.choices[index]
		ClickWidget(c["widget"], c["mode"])
		self.Sync()

	def Sync(self):
		for c in self.choices:
			c["on"] = _IsDown(c["widget"])

	def Draw(self, panel, ox, oy):
		(x, y, w, h) = self.rect
		if self.label:
			if self.inline:
				panel.PlaceText(self.label, ox + x + w - self.labelW / 2, oy + y + CONTROL_H / 2)
			else:
				panel.PlaceText(self.label, ox + x + w - self.label.width / 2 - 4, oy + y + LABEL_H / 2 - 2)
		if self.layout[0] == "segments":
			(cx, cy, cw, ch) = self.choices[0]["rect"]
			last = self.choices[-1]["rect"]
			trackX = ox + cx
			trackW = last[0] + last[2] - cx
			panel.RoundRect(trackX, oy + cy, trackW, CONTROL_H, 0xE00B0A09)
			panel.Box(trackX, oy + cy, trackW, CONTROL_H, 0xFF3D3428)
			for i, c in enumerate(self.choices):
				(sx, sy, sw, sh) = c["rect"]
				sx += ox
				sy += oy
				press = panel.PressAmount(("choice", self, i))
				if c["on"]:
					panel.Grad(sx + 2, sy + 2, sw - 4, sh - 4, _Lerp(0xFFC99A3C, 0xFFFFE6A8, press * 0.6), _Lerp(0xFF7C5A1C, 0xFFB8892F, press * 0.6))
					panel.Bar(sx + 4, sy + 2, sw - 8, 1, 0xFFFFF0C8)
					c["text"].SetColor(TEXT_ON)
				else:
					if press > 0.0:
						panel.Bar(sx + 2, sy + 2, sw - 4, sh - 4, _WithAlpha(0xFFD6A34A, 0.22 * press))
					c["text"].SetColor(TEXT if press <= 0.0 else GOLD_LIGHT)
				if i > 0 and not c["on"] and not self.choices[i - 1]["on"]:
					panel.Bar(sx, sy + 9, 1, sh - 18, 0x60D6A34A)
				panel.PlaceText(c["text"], sx + sw / 2, sy + sh / 2)
		else:
			for i, c in enumerate(self.choices):
				(sx, sy, sw, sh) = c["rect"]
				sx += ox
				sy += oy
				press = panel.PressAmount(("choice", self, i))
				panel.DrawChip(sx, sy, sw, sh, c["on"], press, c["mode"] != "button")
				c["text"].SetColor(GOLD_LIGHT if c["on"] else (TEXT if press <= 0.0 else GOLD_LIGHT))
				textX = sx + sw / 2 + (10 if c["mode"] != "button" else 0)
				panel.PlaceText(c["text"], textX, sy + sh / 2)


class ActionRow(_Row):
	# plain buttons (open a list, edit the layout, ...) and the value texts next to them
	def __init__(self, panel, label, infos, buttons):
		_Row.__init__(self)
		self.label = _Text(panel, label, TEXT) if label else None
		self.infos = [_Text(panel, _GetText(src), GOLD_LIGHT, src) for src in infos]
		self.buttons = [{"text" : _Text(panel, text, GOLD_LIGHT), "widget" : widget, "rect" : (0, 0, 0, 0)} for (text, widget) in buttons]
		self.infoRect = None

	def Texts(self):
		return _Row.Texts(self) + self.infos + [b["text"] for b in self.buttons]

	def Measure(self, width):
		h = CONTROL_H
		if self.label:
			h += LABEL_H
		return h

	def Place(self, x, y, w):
		h = self.Measure(w)
		self.rect = (x, y, w, h)
		cy = y + (LABEL_H if self.label else 0)
		count = len(self.buttons)
		if self.infos:
			buttonsW = min(int(w * 0.42), count * 170)
			self.infoRect = (x + buttonsW + 10, cy, w - buttonsW - 10, CONTROL_H)
		else:
			buttonsW = w
			self.infoRect = None
		bw = float(buttonsW - (count - 1) * 8) / max(1, count)
		for i, b in enumerate(self.buttons):
			b["rect"] = (int(x + i * (bw + 8)), cy, int(bw), CONTROL_H)

	def HitTest(self, cx, cy):
		for i, b in enumerate(self.buttons):
			(x, y, w, h) = b["rect"]
			if x <= cx < x + w and y <= cy < y + h:
				return ("action", self, i)
		return None

	def Activate(self, index):
		ClickWidget(self.buttons[index]["widget"], "button")

	def Sync(self):
		for t in self.infos:
			t.Sync()

	def Draw(self, panel, ox, oy):
		(x, y, w, h) = self.rect
		if self.label:
			panel.PlaceText(self.label, ox + x + w - self.label.width / 2 - 4, oy + y + LABEL_H / 2 - 2)
		if self.infoRect:
			(ix, iy, iw, ih) = self.infoRect
			panel.RoundRect(ox + ix, oy + iy, iw, ih, 0xE00A0908)
			panel.Box(ox + ix, oy + iy, iw, ih, 0xFF3D3428)
			for n, t in enumerate(self.infos):
				panel.PlaceText(t, ox + ix + iw / 2, oy + iy + ih / 2 + (n - (len(self.infos) - 1) / 2.0) * 16)
		for i, b in enumerate(self.buttons):
			(bx, by, bw, bh) = b["rect"]
			panel.DrawButton(ox + bx, oy + by, bw, bh, panel.PressAmount(("action", self, i)))
			panel.PlaceText(b["text"], ox + bx + bw / 2, oy + by + bh / 2)


class SliderRow(_Row):
	KNOB = 26

	def __init__(self, panel, label, valueSource, slider):
		_Row.__init__(self)
		self.label = _Text(panel, label, TEXT) if label else None
		self.slider = slider
		self.valueSource = valueSource
		self.value = _Text(panel, "", GOLD_LIGHT, valueSource)
		self.pos = self.__ReadPos()
		self.dragging = False
		self.lastApply = 0.0
		self.pending = None
		self.trackRect = (0, 0, 0, 0)
		self.__UpdateValueText()

	def __ReadPos(self):
		try:
			return _Clamp(float(self.slider.GetSliderPos()), 0.0, 1.0)
		except:
			return 0.0

	def __UpdateValueText(self):
		if self.valueSource is not None:
			self.value.Sync()
		else:
			self.value.SetText("%d%%" % int(round(self.pos * 100.0)))

	def Texts(self):
		return _Row.Texts(self) + [self.value]

	def Measure(self, width):
		return SLIDER_H

	def Place(self, x, y, w):
		self.rect = (x, y, w, SLIDER_H)
		self.trackRect = (x + self.KNOB / 2, y + LABEL_H + 6, w - self.KNOB, 24)

	def HitTest(self, cx, cy):
		(x, y, w, h) = self.rect
		if x <= cx < x + w and y + LABEL_H - 6 <= cy < y + h:
			return ("slider", self, 0)
		return None

	def PosAt(self, cx):
		(tx, ty, tw, th) = self.trackRect
		if tw <= 0:
			return self.pos
		return _Clamp(float(cx - tx) / float(tw), 0.0, 1.0)

	def Drag(self, cx, final):
		self.dragging = not final
		self.pos = self.PosAt(cx)
		self.pending = self.pos
		now = app.GetTime()
		if final or now - self.lastApply >= SLIDER_APPLY_SECONDS:
			self.__Apply()
			self.lastApply = now

	def __Apply(self):
		if self.pending is None:
			return
		pos = self.pending
		self.pending = None
		self.slider.SetSliderPos(pos)
		event = getattr(self.slider, "eventChange", None)
		if event:
			event()
		self.__UpdateValueText()

	def Sync(self):
		if self.dragging:
			return
		if self.pending is not None:
			self.__Apply()
		self.pos = self.__ReadPos()
		self.__UpdateValueText()

	def Draw(self, panel, ox, oy):
		(x, y, w, h) = self.rect
		if self.label:
			panel.PlaceText(self.label, ox + x + w - self.label.width / 2 - 4, oy + y + LABEL_H / 2)
		panel.PlaceText(self.value, ox + x + self.value.width / 2 + 6, oy + y + LABEL_H / 2)
		(tx, ty, tw, th) = self.trackRect
		tx += ox
		ty += oy
		midY = ty + th / 2
		knobX = int(tx + tw * self.pos)
		press = panel.PressAmount(("slider", self, 0))
		panel.RoundRect(tx - 3, midY - 4, tw + 6, 8, 0xF00A0908)
		panel.Box(tx - 3, midY - 4, tw + 6, 8, 0xFF3D3428)
		if knobX - tx > 0:
			panel.Grad(tx - 2, midY - 3, knobX - tx + 2, 6, 0xFFE8B860, 0xFF8A6420)
		k = self.KNOB + (2 if (press > 0.0 or self.dragging) else 0)
		kx = knobX - k / 2
		ky = midY - k / 2
		if press > 0.0 or self.dragging:
			panel.RoundRect(kx - 4, ky - 4, k + 8, k + 8, 0x40D6A34A)
		panel.RoundRect(kx, ky, k, k, 0xFF1C1813)
		panel.Grad(kx + 3, ky + 3, k - 6, k - 6, 0xFFF2C870, 0xFF9A7228)
		panel.Box(kx, ky, k, k, GOLD_LIGHT)


class InfoRow(_Row):
	def __init__(self, panel, sources):
		_Row.__init__(self)
		self.infos = [_Text(panel, _GetText(src), TEXT_DIM, src) for src in sources]

	def Texts(self):
		return list(self.infos)

	def Measure(self, width):
		return 22 * max(1, len(self.infos))

	def Sync(self):
		for t in self.infos:
			t.Sync()

	def Draw(self, panel, ox, oy):
		(x, y, w, h) = self.rect
		for n, t in enumerate(self.infos):
			panel.PlaceText(t, ox + x + w - t.width / 2 - 4, oy + y + 11 + n * 22)


class CheckRow(_Row):
	# pick-up filter options: (title, is checked, click)
	def __init__(self, panel, label, options):
		_Row.__init__(self)
		self.label = _Text(panel, label, GOLD) if label else None
		self.options = []
		for (text, getter, clicker) in options:
			self.options.append({"text" : _Text(panel, text, TEXT), "get" : getter, "click" : clicker, "on" : False, "rect" : (0, 0, 0, 0)})
		self.Sync()
		self.columns = 1

	def Texts(self):
		return _Row.Texts(self) + [o["text"] for o in self.options]

	def Measure(self, width):
		self.columns = max(1, min(4, width // 150))
		rows = (len(self.options) + self.columns - 1) // self.columns
		h = rows * CONTROL_H + max(0, rows - 1) * 8
		if self.label:
			h += LABEL_H + 2
		return h

	def Place(self, x, y, w):
		h = self.Measure(w)
		self.rect = (x, y, w, h)
		top = y + (LABEL_H + 2 if self.label else 0)
		chipW = float(w - (self.columns - 1) * 8) / self.columns
		for i, o in enumerate(self.options):
			# first option on the right (right-to-left reading)
			col = self.columns - 1 - (i % self.columns)
			row = i // self.columns
			o["rect"] = (int(x + col * (chipW + 8)), top + row * (CONTROL_H + 8), int(chipW), CONTROL_H)

	def HitTest(self, cx, cy):
		for i, o in enumerate(self.options):
			(x, y, w, h) = o["rect"]
			if x <= cx < x + w and y <= cy < y + h:
				return ("check", self, i)
		return None

	def Activate(self, index):
		self.options[index]["click"]()
		self.Sync()

	def Sync(self):
		for o in self.options:
			try:
				o["on"] = bool(o["get"]())
			except:
				o["on"] = False

	def Draw(self, panel, ox, oy):
		(x, y, w, h) = self.rect
		if self.label:
			panel.PlaceText(self.label, ox + x + w - self.label.width / 2 - 4, oy + y + LABEL_H / 2)
		for i, o in enumerate(self.options):
			(cx, cy, cw, ch) = o["rect"]
			press = panel.PressAmount(("check", self, i))
			panel.DrawChip(ox + cx, oy + cy, cw, ch, o["on"], press, True)
			o["text"].SetColor(GOLD_LIGHT if o["on"] else TEXT)
			panel.PlaceText(o["text"], ox + cx + cw / 2 + 10, oy + cy + ch / 2)


class RangeRow(_Row):
	# pick-up filter ranges: [-] from [+]   [-] to [+]
	STEP_W = 42

	def __init__(self, panel, label, minValue, maxValue, getter, setter):
		_Row.__init__(self)
		self.label = _Text(panel, label, GOLD) if label else None
		self.minValue = int(minValue)
		self.maxValue = int(maxValue)
		self.getter = getter
		self.setter = setter
		self.values = [self.minValue, self.maxValue]
		self.pending = False
		self.lastCommit = 0.0
		self.valueTexts = [_Text(panel, "", GOLD_LIGHT), _Text(panel, "", GOLD_LIGHT)]
		self.signs = [_Text(panel, "-", TEXT), _Text(panel, "+", TEXT), _Text(panel, "-", TEXT), _Text(panel, "+", TEXT)]
		self.dash = _Text(panel, "~", TEXT_DIM)
		self.rects = []
		self.Sync()

	def Texts(self):
		return _Row.Texts(self) + self.valueTexts + self.signs + [self.dash]

	def Measure(self, width):
		return CONTROL_H + (LABEL_H + 2 if self.label else 0)

	def Place(self, x, y, w):
		h = self.Measure(w)
		self.rect = (x, y, w, h)
		top = y + (LABEL_H + 2 if self.label else 0)
		half = (w - 30) / 2
		self.rects = []
		# right group: from, left group: to (right-to-left reading)
		for (gx, which) in ((x + w - half, 0), (x, 1)):
			self.rects.append((which, -1, (gx, top, self.STEP_W, CONTROL_H)))
			self.rects.append((which, 1, (gx + half - self.STEP_W, top, self.STEP_W, CONTROL_H)))
			self.rects.append((which, 0, (gx + self.STEP_W, top, half - 2 * self.STEP_W, CONTROL_H)))

	def HitTest(self, cx, cy):
		for (which, delta, (x, y, w, h)) in self.rects:
			if delta != 0 and x <= cx < x + w and y <= cy < y + h:
				return ("step", self, (which, delta))
		return None

	def Step(self, which, delta, amount):
		value = self.values[which] + delta * amount
		if which == 0:
			value = _Clamp(value, self.minValue, self.values[1])
		else:
			value = _Clamp(value, self.values[0], self.maxValue)
		if value != self.values[which]:
			self.values[which] = int(value)
			self.pending = True
		self.__UpdateTexts()

	def Commit(self, force):
		if not self.pending:
			return
		now = app.GetTime()
		if not force and now - self.lastCommit < 0.4:
			return
		self.lastCommit = now
		self.pending = False
		self.setter(int(self.values[0]), int(self.values[1]))

	def __UpdateTexts(self):
		self.valueTexts[0].SetText(str(self.values[0]))
		self.valueTexts[1].SetText(str(self.values[1]))

	def Sync(self):
		if self.pending:
			return
		try:
			(lo, hi) = self.getter()
			self.values = [int(lo), int(hi)]
		except:
			pass
		self.__UpdateTexts()

	def Draw(self, panel, ox, oy):
		(x, y, w, h) = self.rect
		if self.label:
			panel.PlaceText(self.label, ox + x + w - self.label.width / 2 - 4, oy + y + LABEL_H / 2)
		n = 0
		for (which, delta, (rx, ry, rw, rh)) in self.rects:
			rx += ox
			ry += oy
			if delta == 0:
				panel.RoundRect(rx, ry, rw, rh, 0xE00A0908)
				panel.Box(rx, ry, rw, rh, 0xFF3D3428)
				panel.PlaceText(self.valueTexts[which], rx + rw / 2, ry + rh / 2)
			else:
				panel.DrawButton(rx, ry, rw, rh, panel.PressAmount(("step", self, (which, delta))))
				panel.PlaceText(self.signs[n], rx + rw / 2, ry + rh / 2)
				n += 1
		top = y + (LABEL_H + 2 if self.label else 0)
		panel.PlaceText(self.dash, ox + x + w / 2, oy + top + CONTROL_H / 2)

# ------------------------------------------------------------------ cards

class Card(object):
	def __init__(self, panel, title):
		self.title = _Text(panel, title, GOLD_LIGHT) if title else None
		self.rows = []
		self.rect = (0, 0, 0, 0)

	def Texts(self):
		texts = [self.title] if self.title else []
		for row in self.rows:
			texts.extend(row.Texts())
		return texts

	def Measure(self, width):
		inner = width - CARD_PAD * 2
		h = CARD_PAD + (TITLE_H if self.title else 0)
		for i, row in enumerate(self.rows):
			if i:
				h += ROW_GAP
			h += row.Measure(inner)
		return h + CARD_PAD

	def Place(self, x, y, w):
		h = self.Measure(w)
		self.rect = (x, y, w, h)
		inner = w - CARD_PAD * 2
		cy = y + CARD_PAD + (TITLE_H if self.title else 0)
		for i, row in enumerate(self.rows):
			if i:
				cy += ROW_GAP
			row.Place(x + CARD_PAD, cy, inner)
			cy += row.rect[3]
		return h

# ------------------------------------------------------------------ the page

class SettingsPanel(object):
	def __init__(self, parent):
		self.parent = parent
		self.cards = []
		self.texts = []
		self.scroll = 0.0
		self.velocity = 0.0
		self.contentH = 0
		self.viewRect = (0, 0, 0, 0)
		self.layoutKey = None
		self.touch = None
		self.flash = None
		self.flashTime = -100.0
		self.lastSync = 0.0
		self.lastUpdate = 0.0
		self.openTime = 0.0
		self.scrollShowUntil = 0.0
		self.vy0 = 0
		self.vy1 = 0
		self.maskPos = None
		self.__visible = set()
		self.maskWnd = None
		if getattr(app, "__BL_CLIP_MASK__", False):
			try:
				mask = ui.Window()
				mask.SetParent(parent)
				mask.AddFlag("ltr")
				mask.AddFlag("not_pick")
				mask.SetSize(1, 1)
				mask.Show()
				# the text is cut at this window: only use it when it lands where it is put
				if self.__PlaceWindow(mask, 100, 10):
					self.maskWnd = mask
				else:
					mask.Hide()
			except:
				self.maskWnd = None

	def __PlaceWindow(self, window, x, y):
		# position relative to the parent, corrected like the texts when the layout is mirrored;
		# True when the window ends up at that spot
		(px, py) = self.parent.GetGlobalPosition()
		window.SetPosition(x, y)
		(gx, gy) = window.GetGlobalPosition()
		if abs(gx - (px + x)) > 2:
			window.SetPosition(int(2 * x - (gx - px)), y)
			(gx, gy) = window.GetGlobalPosition()
		return abs(gx - (px + x)) <= 2 and abs(gy - (py + y)) <= 2

	def Destroy(self):
		for t in self.texts:
			t.Destroy()
		self.texts = []
		self.cards = []
		self.touch = None
		if self.maskWnd:
			try:
				self.maskWnd.Hide()
			except:
				pass
		self.maskWnd = None
		self.parent = None

	def AddCard(self, card):
		if card.rows:
			self.cards.append(card)
			self.texts.extend(card.Texts())

	def IsEmpty(self):
		return not self.cards

	# --------------------------------------------------------------- show / hide

	def Open(self):
		self.openTime = app.GetTime()
		self.touch = None
		self.velocity = 0.0
		self.SyncAll()

	def HideTexts(self):
		for t in self.texts:
			t.Hide()

	# --------------------------------------------------------------- layout

	def Layout(self, x, y, w, h):
		x = int(x)
		y = int(y)
		w = int(w)
		h = int(h)
		self.viewRect = (x, y, w, h)
		self.vy0 = y
		self.vy1 = y + h
		if self.maskWnd and self.maskPos != (x, y, w, h):
			self.maskPos = (x, y, w, h)
			self.maskWnd.SetSize(w, h)
			self.__PlaceWindow(self.maskWnd, x, y)
		key = (w, h)
		if key == self.layoutKey:
			return
		self.layoutKey = key
		usable = w - SCROLL_GUTTER
		columns = 2 if usable >= COLUMN_MIN_WIDTH * 2 + CARD_GAP else 1
		colW = (usable - (columns - 1) * CARD_GAP) / columns
		heights = [0] * columns
		for card in self.cards:
			# the shorter column; the right one first (right-to-left reading)
			col = 0
			for c in xrange(columns):
				if heights[c] < heights[col]:
					col = c
			cx = w - (col + 1) * colW - col * CARD_GAP
			cardH = card.Place(cx, heights[col], colW)
			heights[col] += cardH + CARD_GAP
		self.contentH = max(heights) if heights else 0
		self.scroll = _Clamp(self.scroll, 0.0, self.MaxScroll())
		for t in self.texts:
			t.pos = None

	def MaxScroll(self):
		return max(0.0, float(self.contentH - CARD_GAP + 24 - self.viewRect[3]))

	# --------------------------------------------------------------- touch

	def __ContentPoint(self, mx, my):
		(vx, vy, vw, vh) = self.viewRect
		return (mx - vx, my - vy + self.scroll)

	def HitTest(self, mx, my):
		(vx, vy, vw, vh) = self.viewRect
		if not (vx <= mx < vx + vw and vy <= my < vy + vh):
			return None
		(cx, cy) = self.__ContentPoint(mx, my)
		for card in self.cards:
			(x, y, w, h) = card.rect
			if not (x <= cx < x + w and y <= cy < y + h):
				continue
			for row in card.rows:
				(rx, ry, rw, rh) = row.rect
				if ry - 4 <= cy < ry + rh + 4:
					hit = row.HitTest(cx, cy)
					if hit:
						return hit
		return None

	def Contains(self, mx, my):
		(vx, vy, vw, vh) = self.viewRect
		return vx <= mx < vx + vw and vy <= my < vy + vh

	def TouchDown(self, mx, my):
		now = app.GetTime()
		self.velocity = 0.0
		self.touch = {
			"x0" : mx, "y0" : my, "x" : mx, "y" : my, "el" : self.HitTest(mx, my), "mode" : None,
			"scroll0" : self.scroll, "lastY" : my, "lastT" : now, "vel" : 0.0, "t0" : now,
			"repeatAt" : now + 0.45, "repeats" : 0,
		}

	def __Move(self, mx, my):
		touch = self.touch
		now = app.GetTime()
		dx = mx - touch["x0"]
		dy = my - touch["y0"]
		el = touch["el"]
		if touch["mode"] is None:
			if el and el[0] == "slider" and abs(dx) > 6 and abs(dx) >= abs(dy):
				touch["mode"] = "slider"
			elif abs(dy) > TAP_SLOP:
				touch["mode"] = "scroll"
				touch["el"] = None
				self.scrollShowUntil = now + 1.0
			elif abs(dx) > TAP_SLOP * 2:
				touch["mode"] = "cancel"
				touch["el"] = None
		if touch["mode"] == "scroll":
			self.scroll = _Clamp(touch["scroll0"] - dy, 0.0, self.MaxScroll())
			dt = now - touch["lastT"]
			if dt > 0.0:
				v = -(my - touch["lastY"]) / dt
				touch["vel"] = touch["vel"] * 0.6 + v * 0.4
			touch["lastY"] = my
			touch["lastT"] = now
			self.scrollShowUntil = now + 1.0
		elif touch["mode"] == "slider":
			(cx, cy) = self.__ContentPoint(mx, my)
			el[1].Drag(cx, False)
		elif touch["mode"] is None and el and el[0] == "step" and now >= touch["repeatAt"]:
			# held + / - : repeats, faster and in larger steps the longer it is held
			(which, delta) = el[2]
			held = now - touch["t0"]
			amount = 1
			span = el[1].maxValue - el[1].minValue
			if held > 1.6 and span >= 100:
				amount = 10
			elif held > 1.0 and span >= 30:
				amount = 5
			el[1].Step(which, delta, amount)
			el[1].Commit(False)
			touch["repeats"] += 1
			touch["repeatAt"] = now + 0.08
		touch["x"] = mx
		touch["y"] = my

	def TouchUp(self, mx, my):
		touch = self.touch
		if not touch:
			return
		self.__Move(mx, my)
		self.touch = None
		el = touch["el"]
		mode = touch["mode"]
		if mode == "scroll":
			self.velocity = _Clamp(touch["vel"], -4000.0, 4000.0)
			return
		if mode == "slider":
			(cx, cy) = self.__ContentPoint(mx, my)
			el[1].Drag(cx, True)
			return
		if mode is not None or not el:
			return
		if self.HitTest(mx, my) != el:
			return
		self.flash = el
		self.flashTime = app.GetTime()
		kind = el[0]
		try:
			if kind == "choice" or kind == "action" or kind == "check":
				el[1].Activate(el[2])
			elif kind == "slider":
				(cx, cy) = self.__ContentPoint(mx, my)
				el[1].Drag(cx, True)
			elif kind == "step":
				if touch["repeats"] == 0:
					(which, delta) = el[2]
					el[1].Step(which, delta, 1)
				el[1].Commit(True)
		except Exception as e:
			dbg.TraceError("uiMobileOptPanel: %s" % str(e))
		self.lastSync = 0.0

	def CancelTouch(self):
		touch = self.touch
		self.touch = None
		if touch and touch["el"]:
			el = touch["el"]
			try:
				if el[0] == "slider":
					el[1].Drag(touch["x"] - self.viewRect[0], True)
				elif el[0] == "step":
					el[1].Commit(True)
			except:
				pass

	def Wheel(self, delta):
		self.scroll = _Clamp(self.scroll - delta, 0.0, self.MaxScroll())
		self.velocity = 0.0
		self.scrollShowUntil = app.GetTime() + 1.0

	def PressAmount(self, key):
		if self.touch and self.touch["mode"] is None and self.touch["el"] == key:
			return 1.0
		if self.touch and self.touch["mode"] == "slider" and self.touch["el"] == key:
			return 1.0
		if self.flash == key:
			t = app.GetTime() - self.flashTime
			if 0.0 <= t < PRESS_FLASH_SECONDS:
				return 0.8 * (1.0 - t / PRESS_FLASH_SECONDS)
		return 0.0

	# --------------------------------------------------------------- frame

	def SyncAll(self):
		self.lastSync = app.GetTime()
		for card in self.cards:
			for row in card.rows:
				try:
					row.Sync()
				except:
					pass

	def Update(self, mx, my, touchDown):
		now = app.GetTime()
		dt = _Clamp(now - self.lastUpdate, 0.0, 0.1) if self.lastUpdate else 0.0
		self.lastUpdate = now
		if self.touch:
			if touchDown:
				self.__Move(mx, my)
			else:
				# the release went elsewhere: end it here
				self.TouchUp(self.touch["x"], self.touch["y"])
		elif abs(self.velocity) > 5.0:
			self.scroll += self.velocity * dt
			maxScroll = self.MaxScroll()
			if self.scroll <= 0.0 or self.scroll >= maxScroll:
				self.scroll = _Clamp(self.scroll, 0.0, maxScroll)
				self.velocity = 0.0
			self.velocity *= max(0.0, 1.0 - 4.5 * dt)
			self.scrollShowUntil = now + 0.6
		else:
			self.velocity = 0.0
		if now - self.lastSync >= SYNC_SECONDS:
			self.SyncAll()

	def Render(self, slideOffset = 0):
		(vx, vy, vw, vh) = self.viewRect
		if vw <= 0 or vh <= 0:
			return
		ox = vx + int(slideOffset)
		oy = vy - int(self.scroll)
		visibleTexts = set()
		self.__visible = visibleTexts
		for card in self.cards:
			(x, y, w, h) = card.rect
			top = oy + y
			if top > self.vy1 or top + h < self.vy0:
				for t in card.Texts():
					t.Hide()
				continue
			self.__DrawCard(card, ox, oy)
		for t in self.texts:
			if id(t) not in visibleTexts:
				t.Hide()
		self.__DrawScrollIndicator()

	def __DrawCard(self, card, ox, oy):
		(x, y, w, h) = card.rect
		x += ox
		y += oy
		self.RoundRect(x, y, w, h, 0xC0121110)
		self.Grad(x + 1, y + 1, w - 2, min(70, h - 2), 0x14FFF0D0, 0x00FFF0D0)
		self.Box(x, y, w, h, 0xFF2E2820)
		if card.title:
			self.Bar(x + w - 4, y + 12, 3, TITLE_H - 16, GOLD)
			self.PlaceText(card.title, x + w - CARD_PAD - 6 - card.title.width / 2, y + CARD_PAD + TITLE_H / 2 - 8)
			lineY = y + CARD_PAD + TITLE_H - 10
			half = (w - CARD_PAD * 2) / 2
			self.GradH(x + CARD_PAD, lineY, half, 1, 0x00D6A34A, 0xC0D6A34A)
			self.GradH(x + CARD_PAD + half, lineY, w - CARD_PAD * 2 - half, 1, 0xC0D6A34A, 0xFFE8BE6A)
		for row in card.rows:
			(rx, ry, rw, rh) = row.rect
			if oy + ry > self.vy1 or oy + ry + rh < self.vy0:
				for t in row.Texts():
					t.Hide()
				continue
			row.Draw(self, ox, oy)

	def __DrawScrollIndicator(self):
		maxScroll = self.MaxScroll()
		if maxScroll <= 0.0:
			return
		(vx, vy, vw, vh) = self.viewRect
		alpha = 0.35
		now = app.GetTime()
		if now < self.scrollShowUntil:
			alpha = 0.35 + 0.55 * _Clamp((self.scrollShowUntil - now) / 0.4, 0.0, 1.0)
		thumbH = max(36, int(vh * vh / float(vh + maxScroll)))
		ty = vy + int((vh - thumbH) * (self.scroll / maxScroll))
		self.Bar(vx + 2, vy, 2, vh, _WithAlpha(0xFF3D3428, alpha))
		self.Bar(vx + 1, ty, 4, thumbH, _WithAlpha(GOLD, alpha + 0.1))

	# --------------------------------------------------------------- drawing helpers (cut at the view)

	def PlaceText(self, text, sx, sy):
		if sy < self.vy0 - 10 or sy > self.vy1 + 10:
			text.Hide()
			return
		if not self.maskWnd and (sy < self.vy0 + 7 or sy > self.vy1 - 7):
			text.Hide()		# no clipping available: only lines that are inside the view
			return
		text.Place(sx, sy)
		self.__visible.add(id(text))

	def Bar(self, x, y, w, h, color):
		y0 = max(int(y), self.vy0)
		y1 = min(int(y + h), self.vy1)
		if y1 <= y0 or w <= 0:
			return
		grp.SetColor(color)
		grp.RenderBar(int(x), y0, int(w), y1 - y0)

	def Box(self, x, y, w, h, color):
		x = int(x)
		y = int(y)
		w = int(w)
		h = int(h)
		if y >= self.vy0 and y + h <= self.vy1:
			grp.SetColor(color)		# fully inside the view: one call
			grp.RenderBox(x, y, w, h)
			return
		self.Bar(x, y, w, 1, color)
		self.Bar(x, y + h - 1, w, 1, color)
		self.Bar(x, y + 1, 1, h - 2, color)
		self.Bar(x + w - 1, y + 1, 1, h - 2, color)

	def RoundRect(self, x, y, w, h, color):
		x = int(x)
		y = int(y)
		w = int(w)
		h = int(h)
		if w < 4 or h < 4:
			self.Bar(x, y, w, h, color)
			return
		# corners cut by one pixel: three bars
		self.Bar(x + 1, y, w - 2, 1, color)
		self.Bar(x, y + 1, w, h - 2, color)
		self.Bar(x + 1, y + h - 1, w - 2, 1, color)

	def Grad(self, x, y, w, h, top, bottom):
		x = int(x)
		y = int(y)
		w = int(w)
		h = int(h)
		if w <= 0 or h <= 0:
			return
		y0 = max(y, self.vy0)
		y1 = min(y + h, self.vy1)
		if y1 <= y0:
			return
		c0 = _Lerp(top, bottom, float(y0 - y) / h)
		c1 = _Lerp(top, bottom, float(y1 - y) / h)
		if hasattr(grp, "RenderGradationBar"):
			grp.RenderGradationBar(x, y0, w, y1 - y0, c0, c1)
		else:
			steps = max(1, min(6, (y1 - y0) / 4))
			for i in xrange(steps):
				a = y0 + (y1 - y0) * i / steps
				b = y0 + (y1 - y0) * (i + 1) / steps
				grp.SetColor(_Lerp(c0, c1, (i + 0.5) / steps))
				grp.RenderBar(x, a, w, max(1, b - a))

	def GradH(self, x, y, w, h, left, right):
		steps = 3
		for i in xrange(steps):
			a = x + w * i / steps
			b = x + w * (i + 1) / steps
			self.Bar(a, y, max(1, b - a), h, _Lerp(left, right, (i + 0.5) / steps))

	def Check(self, x, y, color):
		# a check mark, 10 x 8, only when fully inside the view
		if y < self.vy0 or y + 9 > self.vy1:
			return
		grp.SetColor(color)
		grp.RenderLine(int(x), int(y + 4), 3, 3)
		grp.RenderLine(int(x + 3), int(y + 7), 6, -7)
		grp.RenderLine(int(x + 1), int(y + 4), 3, 3)
		grp.RenderLine(int(x + 4), int(y + 7), 6, -7)

	def DrawChip(self, x, y, w, h, on, press, withCheck):
		if on:
			self.RoundRect(x, y, w, h, _Lerp(0xF0302410, 0xF0483618, press))
			self.Grad(x + 2, y + 2, w - 4, h / 2, 0x40FFE6A8, 0x00FFE6A8)
			self.Box(x, y, w, h, _Lerp(GOLD, GOLD_LIGHT, press))
		else:
			self.RoundRect(x, y, w, h, _Lerp(0xE0161412, 0xE02A2418, press))
			self.Box(x, y, w, h, _Lerp(0xFF3D3428, GOLD, press))
		if withCheck:
			bx = x + w - 28
			by = y + h / 2 - 8
			if on:
				self.Bar(bx, by, 16, 16, 0xFFC99A3C)
				self.Check(bx + 3, by + 4, 0xFF1A1206)
			else:
				self.Bar(bx, by, 16, 16, 0xFF0B0A09)
			self.Box(bx, by, 16, 16, GOLD_LIGHT if on else 0xFF6B5630)

	def DrawButton(self, x, y, w, h, press):
		self.RoundRect(x, y, w, h, 0xF01A1714)
		self.Grad(x + 2, y + 2, w - 4, h - 4, _Lerp(0xFF3A3122, 0xFF6A5124, press), _Lerp(0xFF1C1914, 0xFF3A2C14, press))
		self.Box(x, y, w, h, _Lerp(0xFF8A6A30, GOLD_LIGHT, press))

# ------------------------------------------------------------------ building the pages

def _Children(widget):
	try:
		return list(getattr(widget, "Children", None) or [])
	except:
		return []

def _TextHeight(textLine):
	try:
		return int(textLine.GetTextSize()[1]) or 14
	except:
		return 14

def _CollectItems(root):
	# every visible control of a PC page: (centre y, x, kind, widget, extra) in screen positions
	items = []
	skip = set()
	for name in ("scrollBar", ):
		w = getattr(root, name, None)
		if w is not None:
			skip.add(id(w))

	def Walk(widget, depth):
		if depth > 10:
			return
		for child in _Children(widget):
			if child is None or id(child) in skip or not _IsShown(child):
				continue
			try:
				(gx, gy) = child.GetGlobalPosition()
				height = child.GetHeight()
			except:
				continue
			if child.__class__.__name__ == "ScrollBar":
				continue
			if isinstance(child, ui.SliderBar):
				items.append((gy + height / 2.0, gx, "slider", child, None))
			elif isinstance(child, ui.DragButton):
				continue
			elif isinstance(child, ui.Button):
				text = _GetText(getattr(child, "ButtonText", None)) if getattr(child, "ButtonText", None) else ""
				mode = "button"
				if isinstance(child, ui.RadioButton):
					mode = "radio"
				elif isinstance(child, ui.ToggleButton):
					mode = "toggle"
				items.append((gy + height / 2.0, gx, "button", child, (text, mode)))
			elif isinstance(child, ui.TextLine):
				text = _GetText(child)
				if text.strip():
					items.append((gy + _TextHeight(child) / 2.0, gx, "text", child, None))
			elif isinstance(child, ui.ImageBox) or isinstance(child, ui.ExpandedImageBox):
				texts = [t for t in _Children(child) if isinstance(t, ui.TextLine) and _IsShown(t) and _GetText(t).strip()]
				if texts and child.GetWidth() >= HEADER_MIN_WIDTH:
					items.append((gy + height / 2.0, gx, "header", child, _GetText(texts[0])))
				else:
					Walk(child, depth + 1)
			else:
				Walk(child, depth + 1)

	Walk(root, 0)
	items.sort(key = lambda item: (item[0], item[1]))
	return items

def _GroupRows(items):
	rows = []
	for item in items:
		if rows and item[0] - rows[-1][0][0] <= 9.0:
			rows[-1].append(item)
		else:
			rows.append([item])
	for row in rows:
		row.sort(key = lambda item: item[1])
	return rows

def BuildFromScriptPage(parent, page):
	# system / game / mobile interface pages: sections and rows from what the page shows
	panel = SettingsPanel(parent)
	rows = _GroupRows(_CollectItems(page))
	cards = []
	current = None
	pendingLabels = []

	def FlushLabels():
		if pendingLabels and current is not None:
			current.rows.append(InfoRow(panel, list(pendingLabels)))
		del pendingLabels[:]

	for row in rows:
		headers = [it for it in row if it[2] == "header"]
		if headers:
			FlushLabels()
			current = Card(panel, headers[0][4])
			cards.append(current)
			row = [it for it in row if it[2] != "header"]
			if not row:
				continue
		if current is None:
			current = Card(panel, "")
			cards.append(current)
		texts = [it[3] for it in row if it[2] == "text"]
		buttons = [it for it in row if it[2] == "button"]
		sliders = [it for it in row if it[2] == "slider"]

		if sliders:
			label = " ".join(_GetText(t) for t in pendingLabels).strip()
			del pendingLabels[:]
			for n, it in enumerate(sliders):
				valueSource = texts[0] if (texts and n == 0) else None
				current.rows.append(SliderRow(panel, label if n == 0 else "", valueSource, it[3]))
			continue

		if buttons:
			labelSources = list(pendingLabels) + texts
			del pendingLabels[:]
			plain = [it for it in buttons if it[4][1] == "button"]
			choices = [it for it in buttons if it[4][1] != "button"]
			if choices:
				label = " ".join(_GetText(t) for t in labelSources).strip()
				entries = [(it[4][0], it[3], it[4][1]) for it in choices]
				last = current.rows[-1] if current.rows else None
				if not label and isinstance(last, ChoiceRow) and last.mergeable and \
						all(e[2] == last.choices[0]["mode"] for e in entries):
					# a group the PC page split over two lines (four fight modes, six blocks): one control
					last.AddChoices(panel, entries)
				else:
					row = ChoiceRow(panel, label, entries)
					row.mergeable = not label and len(set(e[2] for e in entries)) == 1
					current.rows.append(row)
				labelSources = []
			if plain:
				# a text beside plain buttons is a value (the music name), not a title
				current.rows.append(ActionRow(panel, "", labelSources, [(it[4][0], it[3]) for it in plain]))
			continue

		if texts:
			FlushLabels()
			pendingLabels.extend(texts)

	FlushLabels()
	for card in cards:
		panel.AddCard(card)
	return panel

def BuildFromLootingPage(parent, page):
	# pick-up filter: built from its own lists (topics -> categories -> options / ranges)
	panel = SettingsPanel(parent)
	for topic in getattr(page, "topic_list", []):
		card = Card(panel, _GetText(getattr(topic, "title_text", None)))
		for category in getattr(topic, "category_list", []):
			label = _GetText(getattr(category, "title_text", None))
			options = []
			for option in getattr(category, "option_list", []):
				def Getter(o = option):
					return o.get_cb(o.arg)
				def Clicker(o = option):
					o.option_title.CallEvent()
				options.append((_GetText(getattr(option.option_title, "ButtonText", None)), Getter, Clicker))
			if options:
				card.rows.append(CheckRow(panel, label, options))
				label = ""
			for r in getattr(category, "range_list", []):
				def Setter(lo, hi, r = r):
					r.set_cb(lo, hi)
					r.Refresh()
				rangeLabel = _GetText(getattr(r, "desc_title_text", None)) or label
				card.rows.append(RangeRow(panel, rangeLabel, r.min_val, r.max_val, r.get_cb, Setter))
				label = ""
		panel.AddCard(card)
	return panel
