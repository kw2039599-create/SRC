#
# Mobile options: the controls inside the settings pages (Android / iOS only, used by uigameoption.py
# when app.ENABLE_OPENGL is set).
#
#  - buttons (normal, radio, toggle): dark glass with a gold frame, lit gold when chosen or pressed;
#  - sliders: a large knob;
#  - scroll bar: a wide gold thumb that can be dragged anywhere on its track;
#  - pick-up filter: new title strips, rows and check boxes.
#
# The game's widgets stay in place and keep working exactly as before (events, text, layout); only
# what they draw is replaced: their own pictures become a transparent picture and the new look is
# added as children that follow them. Pictures: data012/mobileui/opt/ (made for this client).
#
# Inside the scrolled pages only plain pictures of the exact size are used (the client cuts those
# off at the edge of the page; stretched pictures are not cut off). A button of a size there is no
# picture for keeps the game's look, and if the pictures are missing nothing is changed at all.
#

import app
import ui
import wndMgr
import dbg

try:
	import mobileInput
except:
	mobileInput = None

PATH = "mobileui/opt/"
BLANK = PATH + "blank.tga"

# Button pictures exist for: 43x21, 180x25, and 84 / 128 wide in every height from 18 to 30.
# Slider knob pictures exist for the heights 12 to 24.
KNOB_MIN_HEIGHT = 12
KNOB_MAX_HEIGHT = 24

_g_assetState = {}

def _CanLoad(fileName, width = 0):
	# is this picture in the pack (and as wide as expected)? remembered per file
	key = (fileName, width)
	if key in _g_assetState:
		return _g_assetState[key]
	ok = False
	try:
		probe = ui.ExpandedImageBox()
		probe.LoadImage(fileName)
		w = probe.GetWidth()
		ok = (w == width) if width else (w > 0)
		probe.Hide()
	except:
		ok = False
	_g_assetState[key] = ok
	return ok

def AssetsAvailable():
	if not getattr(app, "ENABLE_OPENGL", 0):
		return False
	return _CanLoad(BLANK, 4) and _CanLoad(PATH + "btn_idle_128x25.tga", 128) and _CanLoad(PATH + "scroll_track.tga", 14)

def LootImage(name, original):
	# pick-up filter pictures: the new one of the same size when it exists
	fileName = PATH + "loot_" + name + ".tga"
	if AssetsAvailable() and _CanLoad(fileName):
		return fileName
	return original

def _SetMask(widget, mask):
	if mask and getattr(app, "__BL_CLIP_MASK__", False) and hasattr(widget, "SetClippingMaskWindow"):
		try:
			widget.SetClippingMaskWindow(mask)
		except:
			pass

def _Plate(parent, fileName, width, mask):
	# a plain picture exactly as large as parent, cut off with the page (never takes touches)
	img = ui.ImageBox()
	img.SetParent(parent)
	img.AddFlag("not_pick")
	img.LoadImage(PATH + fileName)
	if img.GetWidth() != width:
		img.Hide()
		raise ValueError("no picture " + fileName)
	img.SetPosition(0, 0)
	_SetMask(img, mask)
	img.Show()
	return img

def _Piece(parent, fileName, width, height, x = 0, y = 0, mask = None):
	# a picture stretched to width x height inside parent (never takes touches); only outside the
	# scrolled pages, stretched pictures are not cut off at the page edge
	img = ui.ExpandedImageBox()
	img.SetParent(parent)
	img.AddFlag("not_pick")
	img.LoadImage(PATH + fileName)
	iw = img.GetWidth()
	ih = img.GetHeight()
	if iw <= 0 or ih <= 0:
		img.Hide()
		raise ValueError("missing picture " + fileName)
	img.SetScale(float(width) / float(iw), float(height) / float(ih))
	# the window gets the drawn size, so right-to-left layouts place it like any full-width child
	img.SetSize(int(width), int(height))
	img.SetPosition(int(x), int(y))
	_SetMask(img, mask)
	img.Show()
	return img

# ------------------------------------------------------------------ buttons

class ButtonSkin(object):
	def __init__(self, button, mask):
		w = button.GetWidth()
		h = button.GetHeight()
		# the new pictures first; the button's own pictures go only when these are in place
		self.idle = _Plate(button, "btn_idle_%dx%d.tga" % (w, h), w, mask)
		try:
			self.on = _Plate(button, "btn_on_%dx%d.tga" % (w, h), w, mask)
		except:
			self.idle.Hide()
			raise
		self.on.Hide()
		self.button = button
		button.SetUpVisual(BLANK)
		button.SetOverVisual(BLANK)
		button.SetDownVisual(BLANK)
		try:
			button.SetDisableVisual(BLANK)
		except:
			pass
		button.SetSize(w, h)		# the transparent picture is tiny: keep the touch area
		text = getattr(button, "ButtonText", None)
		if text:
			text.SetTop()
		self.down = False
		self.Update()

	def Update(self):
		# chosen (radio / toggle) or held down -> lit
		try:
			down = bool(self.button.IsDown())
		except:
			return
		if down == self.down:
			return
		self.down = down
		if down:
			self.on.Show()
			self.idle.Hide()
		else:
			self.idle.Show()
			self.on.Hide()

	def Destroy(self):
		self.button = None
		self.idle = None
		self.on = None

# ------------------------------------------------------------------ sliders

def _SkinSlider(slider, mask):
	background = getattr(slider, "backGroundImage", None)
	cursor = getattr(slider, "cursor", None)
	if not background or not cursor:
		return None
	w = background.GetWidth()
	h = background.GetHeight()
	if w < 40 or h <= 0:
		return None
	knobHeight = max(KNOB_MIN_HEIGHT, min(KNOB_MAX_HEIGHT, h))
	knobFile = PATH + "slider_knob_%d.tga" % knobHeight
	if not _CanLoad(knobFile):
		return None
	position = slider.GetSliderPos()
	cursor.SetUpVisual(knobFile)
	cursor.SetOverVisual(knobFile)
	cursor.SetDownVisual(knobFile)
	cursor.SetRestrictMovementArea(0, 0, w, 0)
	slider.pageSize = max(1, w - cursor.GetWidth())
	_SetMask(cursor, mask)
	cursor.SetTop()
	slider.SetSliderPos(position)
	return True

# ------------------------------------------------------------------ scroll bar

class ScrollBar(ui.Window):
	# same interface as ui.ScrollBar for what the options window uses
	WIDTH = 14
	CAP = 8
	THUMB_MIN = 30

	def __init__(self):
		ui.Window.__init__(self)
		self.pos = 0.0
		self.step = 0.1
		self.middleRatio = 0.3
		self.event = None
		self.dragging = False
		self.grabOffset = 0
		self.height = 0
		self.track = None
		self.thumbTop = None
		self.thumbMid = None
		self.thumbBottom = None
		self.lastLayout = None

	def __del__(self):
		ui.Window.__del__(self)

	def SetScrollBarSize(self, height):
		self.height = max(self.THUMB_MIN + 4, int(height))
		self.SetSize(self.WIDTH, self.height)
		self.track = _Piece(self, "scroll_track.tga", self.WIDTH, self.height)
		self.thumbTop = _Piece(self, "scroll_thumb_top.tga", self.WIDTH, self.CAP)
		self.thumbMid = _Piece(self, "scroll_thumb_mid.tga", self.WIDTH, 8)
		self.thumbBottom = _Piece(self, "scroll_thumb_bottom.tga", self.WIDTH, self.CAP)
		self.lastLayout = None
		self.__Layout()

	def SetScrollStep(self, step):
		self.step = float(step)

	def SetScrollEvent(self, event):
		self.event = event

	def SetMiddleBarSize(self, ratio):
		ratio = max(0.05, min(1.0, float(ratio)))
		if abs(ratio - self.middleRatio) > 0.0005:
			self.middleRatio = ratio
			self.__Layout()

	def GetPos(self):
		return self.pos

	def SetPos(self, pos):
		self.pos = max(0.0, min(1.0, float(pos)))
		self.__Layout()

	def OnUp(self):
		self.SetPos(self.pos - self.step)
		self.__CallEvent()

	def OnDown(self):
		self.SetPos(self.pos + self.step)
		self.__CallEvent()

	def __CallEvent(self):
		if self.event:
			self.event()

	def __ThumbHeight(self):
		return max(self.THUMB_MIN, min(self.height, int(self.height * self.middleRatio)))

	def __Layout(self):
		if not self.thumbMid:
			return
		thumbHeight = self.__ThumbHeight()
		y = int((self.height - thumbHeight) * self.pos)
		layout = (thumbHeight, y)
		if layout == self.lastLayout:
			return
		self.lastLayout = layout
		midHeight = max(1, thumbHeight - self.CAP * 2)
		self.thumbTop.SetPosition(0, y)
		self.thumbMid.SetScale(1.0, midHeight / 8.0)
		self.thumbMid.SetSize(self.WIDTH, midHeight)
		self.thumbMid.SetPosition(0, y + self.CAP)
		self.thumbBottom.SetPosition(0, y + self.CAP + midHeight)

	def __LocalMouseY(self):
		(mouseX, mouseY) = wndMgr.GetMousePosition()
		(x, y) = self.GetGlobalPosition()
		return mouseY - y

	def OnMouseLeftButtonDown(self):
		thumbHeight = self.__ThumbHeight()
		y = int((self.height - thumbHeight) * self.pos)
		localY = self.__LocalMouseY()
		if y <= localY <= y + thumbHeight:
			self.grabOffset = localY - y			# keep the thumb under the finger where it was taken
		else:
			self.grabOffset = thumbHeight / 2		# a touch on the track brings the thumb there
		self.dragging = True
		self.__DragTo(localY)
		return True

	def OnMouseLeftButtonUp(self):
		self.dragging = False
		return True

	def __DragTo(self, localY):
		room = self.height - self.__ThumbHeight()
		if room <= 0:
			return
		pos = max(0.0, min(1.0, float(localY - self.grabOffset) / float(room)))
		if abs(pos - self.pos) > 0.0005:
			self.SetPos(pos)
			self.__CallEvent()

	def OnUpdate(self):
		if not self.dragging:
			return
		if mobileInput and hasattr(mobileInput, "IsUiTouchDown"):
			try:
				if not mobileInput.IsUiTouchDown():
					self.dragging = False
					return
			except:
				pass
		self.__DragTo(self.__LocalMouseY())

# ------------------------------------------------------------------ whole pages

class PageSkin(object):
	MAX_DEPTH = 8

	def __init__(self):
		self.buttons = {}		# page index -> [ButtonSkin]
		self.sliderCount = 0

	def Destroy(self):
		for skins in self.buttons.values():
			for skin in skins:
				skin.Destroy()
		self.buttons = {}

	def SkinPage(self, pageIndex, root, mask):
		skins = self.buttons.setdefault(pageIndex, [])
		seen = {}
		self.__Walk(root, mask, skins, seen, 0)
		return len(skins)

	def __Walk(self, widget, mask, skins, seen, depth):
		if depth > self.MAX_DEPTH or id(widget) in seen:
			return
		seen[id(widget)] = True
		for child in list(getattr(widget, "Children", []) or []):
			if child is None or id(child) in seen:
				continue
			try:
				descend = self.__SkinWidget(child, mask, skins)
			except Exception as e:
				descend = False
				dbg.TraceError("uiMobileOptSkin: a control keeps its old look: %s" % str(e))
			if descend:
				self.__Walk(child, mask, skins, seen, depth + 1)
			else:
				seen[id(child)] = True

	def __SkinWidget(self, widget, mask, skins):
		# returns True when the children of the widget should be looked at too
		if isinstance(widget, ScrollBar) or isinstance(widget, ui.ScrollBar):
			return False
		if isinstance(widget, ui.SliderBar):
			if _SkinSlider(widget, mask):
				self.sliderCount += 1
			return False
		if isinstance(widget, ui.DragButton):
			return False
		if isinstance(widget, ui.Button):
			w = widget.GetWidth()
			h = widget.GetHeight()
			# only sizes there is a picture for; every other button keeps the game's look
			if _CanLoad(PATH + "btn_idle_%dx%d.tga" % (w, h), w) and _CanLoad(PATH + "btn_on_%dx%d.tga" % (w, h), w):
				skins.append(ButtonSkin(widget, mask))
			return False
		return True

	def Update(self, pageIndex):
		for skin in self.buttons.get(pageIndex, ()):
			skin.Update()
