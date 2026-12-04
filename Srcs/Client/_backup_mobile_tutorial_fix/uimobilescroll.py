#
# Finger scrolling for mobile lists (Android / iOS only).
#
# TouchScroll keeps the scroll offset of a list in pixels: the list follows the finger, keeps
# moving for a moment after the finger lifts (inertia) and stops at its ends. It draws nothing;
# the list asks it for the offset and draws itself. Same feel as the option pages
# (uimobileoptpanel.py).
#
#	scroll = uiMobileScroll.TouchScroll()
#	scroll.SetRange(contentHeight, viewHeight)		every frame, before drawing
#	scroll.Down(my)									finger down inside the list
#	scroll.Update(my, touchIsDown)					every frame
#	if scroll.Up(): it was a drag, not a tap		finger up
#

import app

TAP_SLOP = 9				# pixels the finger may move and still count as a tap
MAX_VELOCITY = 4000.0		# pixels per second
FRICTION = 4.5
MIN_VELOCITY = 5.0


class TouchScroll(object):
	def __init__(self):
		self.offset = 0.0
		self.maxOffset = 0.0
		self.velocity = 0.0
		self.touch = None		# {"y0", "offset0", "lastY", "lastTime", "vel", "moved"}
		self.lastUpdate = 0.0
		self.movedUntil = 0.0	# the scroll indicator is shown until this time

	def SetRange(self, contentHeight, viewHeight):
		self.maxOffset = float(max(0, int(contentHeight) - int(viewHeight)))
		if self.offset > self.maxOffset:
			self.offset = self.maxOffset
			self.velocity = 0.0
		if self.offset < 0.0:
			self.offset = 0.0

	def Offset(self):
		return int(self.offset)

	def Fraction(self):
		if self.maxOffset <= 0.0:
			return 0.0
		return self.offset / self.maxOffset

	def SetFraction(self, fraction):
		self.velocity = 0.0
		self.offset = max(0.0, min(1.0, float(fraction))) * self.maxOffset
		self.movedUntil = app.GetTime() + 0.6

	def Reset(self):
		self.offset = 0.0
		self.velocity = 0.0
		self.touch = None

	def IsDragging(self):
		return self.touch is not None and self.touch["moved"]

	def IsTouched(self):
		return self.touch is not None

	def Down(self, y):
		now = app.GetTime()
		self.velocity = 0.0
		self.touch = {"y0" : y, "offset0" : self.offset, "lastY" : y, "lastTime" : now, "vel" : 0.0, "moved" : False}

	def __Move(self, y):
		touch = self.touch
		if not touch["moved"] and abs(y - touch["y0"]) > TAP_SLOP:
			touch["moved"] = True
		if touch["moved"]:
			self.offset = max(0.0, min(self.maxOffset, touch["offset0"] - (y - touch["y0"])))
		now = app.GetTime()
		dt = now - touch["lastTime"]
		if dt > 0.0:
			if y != touch["lastY"] or dt > 0.05:
				speed = -(y - touch["lastY"]) / max(dt, 0.004)
				touch["vel"] = touch["vel"] * 0.4 + speed * 0.6
				touch["lastY"] = y
				touch["lastTime"] = now
		if touch["moved"]:
			self.movedUntil = now + 0.6

	def Up(self):
		# returns True when the touch was a drag (the caller then does not treat it as a tap)
		touch = self.touch
		self.touch = None
		if not touch:
			return False
		if touch["moved"]:
			if app.GetTime() - touch["lastTime"] < 0.12:
				self.velocity = max(-MAX_VELOCITY, min(MAX_VELOCITY, touch["vel"]))
			else:
				self.velocity = 0.0
			return True
		self.velocity = 0.0
		return False

	def Cancel(self):
		self.touch = None
		self.velocity = 0.0

	def Wheel(self, pixels):
		self.velocity = 0.0
		self.offset = max(0.0, min(self.maxOffset, self.offset + pixels))
		self.movedUntil = app.GetTime() + 0.6

	def Update(self, y, touchDown):
		now = app.GetTime()
		dt = now - self.lastUpdate if self.lastUpdate else 0.0
		if dt < 0.0:
			dt = 0.0
		elif dt > 0.1:
			dt = 0.1
		self.lastUpdate = now
		if self.touch:
			if touchDown:
				self.__Move(y)
			else:
				# the finger was lifted somewhere else: end the drag here
				self.Up()
		elif abs(self.velocity) > MIN_VELOCITY:
			self.offset += self.velocity * dt
			if self.offset <= 0.0 or self.offset >= self.maxOffset:
				self.offset = max(0.0, min(self.maxOffset, self.offset))
				self.velocity = 0.0
			self.velocity *= max(0.0, 1.0 - FRICTION * dt)
			self.movedUntil = now + 0.6
		else:
			self.velocity = 0.0

	def IndicatorAlpha(self):
		# 1 while moving, fading out afterwards
		left = self.movedUntil - app.GetTime()
		if self.touch and self.touch["moved"]:
			return 1.0
		if left <= 0.0:
			return 0.0
		return min(1.0, left / 0.4)


def ClipBar(grp, x, y, w, h, top, bottom):
	# a bar cut to the rows top..bottom (colour already set)
	y0 = max(int(y), int(top))
	y1 = min(int(y + h), int(bottom))
	if y1 > y0 and w > 0:
		grp.RenderBar(int(x), y0, int(w), y1 - y0)

def ClipBox(grp, x, y, w, h, top, bottom):
	# a one pixel frame cut to the rows top..bottom (colour already set)
	x = int(x)
	y = int(y)
	w = int(w)
	h = int(h)
	if y >= top and y + h <= bottom:
		grp.RenderBox(x, y, w, h)
		return
	ClipBar(grp, x, y, w, 1, top, bottom)
	ClipBar(grp, x, y + h - 1, w, 1, top, bottom)
	ClipBar(grp, x, y + 1, 1, h - 2, top, bottom)
	ClipBar(grp, x + w - 1, y + 1, 1, h - 2, top, bottom)
