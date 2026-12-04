#
# Events panel of the mobile HUD (Android / iOS only).
#
# A button in the top bar (uitaskbar.py) opens a panel that slides in from the right and lists
# everything about events in one place:
#	- what is active right now (calendar events and the mini-game events the server announced),
#	- today's calendar with start and end times,
#	- the event games and activities (the entries the old banner dialog had).
# A small light on the button shows that something is active. The list is dragged with the finger.
# The old event banner is not shown on mobile any more (uiminigame.py).
#
# Colours follow the chosen colour preset (uimobiletheme.py). Texts are Arabic in cp1256.
#

import app
import ui
import grp as _grp
import wndMgr
import dbg
import snd
import time
import constInfo
import uiMobileTheme
import uiMobileIntro
import uiMobileScroll

try:
	import mobileInput
except ImportError:
	mobileInput = None

kit = uiMobileIntro

BUTTON_NORMAL = "mobileui/events/btn_events_norm.tga"
BUTTON_DOWN = "mobileui/events/btn_events_down.tga"

TEXT_TITLE = "ÇáÝÚÇáíÇÊ"
TEXT_ACTIVE = "äÔØÉ ÇáÂä"
TEXT_TODAY = "ÌÏæá Çáíæã"
TEXT_GAMES = "ÇáÃáÚÇÈ æÇáÃäÔØÉ"
TEXT_NOW = "äÔØÉ ÇáÂä"
TEXT_ENDS = "ÊäÊåí"
TEXT_STARTS = "ÊÈÏÃ"
TEXT_ENDED = "ÇäÊåÊ"
TEXT_NONE = "áÇ ÊæÌÏ ÝÚÇáíÉ äÔØÉ ÇáÂä"
TEXT_OPEN = "ÝÊÍ"
TEXT_REWARDS = "ÇÖÛØ áÚÑÖ ÇáÌæÇÆÒ"

GREEN = 0xFF7FE08A
GREEN_DARK = 0xFF2E6B3A

HEADER_H = 34
EVENT_H = 66
GAME_H = 54
ROW_GAP = 8
ANIM_SECONDS = 0.24
REFRESH_SECONDS = 1.0

_state = {"drawer" : None}


# ------------------------------------------------------------------ data

def _Interface():
	try:
		return constInfo.GetInterfaceInstance()
	except:
		return None

def _MiniGameWindow(create):
	# the window that owns the event games (uiminigame.py); made here like the minimap button does
	interface = _Interface()
	if not interface:
		return None
	wnd = getattr(interface, "wndMiniGame", None)
	if wnd or not create:
		return wnd
	try:
		import uiminigame
		wnd = uiminigame.MiniGameWindow()
		interface.wndMiniGame = wnd
		if app.ENABLE_FISH_EVENT:
			if getattr(interface, "tooltipItem", None):
				wnd.SetItemToolTip(interface.tooltipItem)
			if getattr(app, "WJ_ENABLE_TRADABLE_ICON", False):
				wnd.BindInterface(interface)
			if getattr(interface, "wndInventory", None):
				wnd.BindInventory(interface.wndInventory)
	except Exception as e:
		dbg.TraceError("uiMobileEvents: event games not available: %s" % str(e))
		return None
	return wnd

def _ActiveKeys():
	# the mini-game events the server announced as running, e.g. ["OKEY", "FISH"]
	wnd = _MiniGameWindow(False)
	keys = getattr(wnd, "currentActiveEvent", None) if wnd else None
	if not keys or keys == "NONE":
		return []
	return [k for k in str(keys).split(",") if k]

def _KeyName(key):
	try:
		import uiEventOverview
		data = uiEventOverview.EventOverviewWindow.EVENT_DATA.get(key)
		if data:
			return data["name"]
	except:
		pass
	return key

def _TodayEvents():
	# today's calendar events, the way the event calendar window picks them
	try:
		import uiEventCalendar as cal
		import datetime
	except:
		return (None, [])
	data = cal.server_event_data
	today = datetime.datetime.today()
	collected = {}
	try:
		if data.has_key(today.day):
			for (eventID, eventData) in data[today.day].items():
				if "1970" in str(eventData[cal.EVENT_END_TEXT]):
					continue
				collected[eventID] = eventData
		for (dayIndex, eventDict) in data.items():
			for (eventID, eventData) in eventDict.items():
				if eventID in collected or "1970" in str(eventData[cal.EVENT_END_TEXT]):
					continue
				start = eventData[cal.EVENT_START_TIME]
				if start > 0:
					try:
						if datetime.datetime.fromtimestamp(start).date() == today.date():
							collected[eventID] = eventData
					except:
						pass
				if eventData[cal.EVENT_IS_ACTIVE]:
					collected[eventID] = eventData
	except Exception as e:
		dbg.TraceError("uiMobileEvents: calendar not readable: %s" % str(e))
		return (cal, [])
	events = sorted(collected.values(), key = lambda x: (x[cal.EVENT_START_TIME], x[cal.EVENT_ID]))
	return (cal, events)

def _ClockText(cal, stamp, text):
	# "18:30" from a time stamp, or from the server's text when there is no stamp
	if stamp > 0:
		try:
			import datetime
			moment = datetime.datetime.fromtimestamp(stamp)
			if moment.year != 1970:
				if hasattr(cal, "FormatLocalClockTime"):
					return cal.FormatLocalClockTime(moment)
				return "%02d:%02d" % (moment.hour, moment.minute)
		except:
			pass
		return ""
	text = str(text or "")
	if "1970" in text:
		return ""
	if " " in text:
		return text.split(" ")[1]
	return text

def HasActive():
	# something is running right now (for the light on the button)
	if _ActiveKeys():
		return True
	(cal, events) = _TodayEvents()
	if cal:
		for eventData in events:
			if eventData[cal.EVENT_IS_ACTIVE]:
				return True
	return False


# ------------------------------------------------------------------ the light on the button

class ActiveBadge(ui.Window):
	def __init__(self, button):
		ui.Window.__init__(self)
		self.SetParent(button)
		self.AddFlag("not_pick")
		self.SetSize(14, 14)
		self.SetPosition(0, 0)
		self.active = False
		self.nextCheck = 0.0
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	def OnRender(self):
		now = app.GetTime()
		if now >= self.nextCheck:
			self.nextCheck = now + 2.0
			try:
				self.active = HasActive()
			except:
				self.active = False
		if not self.active:
			return
		(x, y) = self.GetGlobalPosition()
		pulse = 0.5 + 0.5 * abs(((now * 1.2) % 2.0) - 1.0)
		_grp.SetColor(kit.WithAlpha(0xFF7FE08A, 0.30 * pulse))
		_grp.RenderBar(x - 2, y - 2, 16, 16)
		_grp.SetColor(0xFF0C1A10)
		_grp.RenderBar(x, y, 12, 12)
		_grp.SetColor(kit.Lerp(0xFF3FA858, 0xFF9CFFB0, pulse))
		_grp.RenderBar(x + 2, y + 2, 8, 8)


# ------------------------------------------------------------------ the panel

class EventsDrawer(ui.Window):
	def __init__(self):
		ui.Window.__init__(self, "TOP_MOST")
		self.SetWindowName("MobileEventsDrawer")
		self.AddFlag("ltr")
		self.SetPosition(0, 0)
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.scroll = uiMobileScroll.TouchScroll()
		self.rows = []
		self.contentHeight = 0
		self.progress = 0.0
		self.startProgress = 0.0
		self.target = 0.0
		self.animStart = 0.0
		self.nextRefresh = 0.0
		self.pressedRow = None
		self.pressedClose = False
		self.titleText = kit.MakeText(self, TEXT_TITLE, 0xFFFFE08A, True)
		self.clockText = kit.MakeText(self, "", 0xFFA8A296)
		self.pool = []
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	def Destroy(self):
		self.rows = []
		self.pool = []
		self.titleText = None
		self.clockText = None
		self.Hide()

	# ---- open / close

	def IsOpen(self):
		return self.IsShow() and self.target > 0.0

	def Open(self):
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.scroll.Reset()
		self.pressedRow = None
		self.__Rebuild(True)
		self.__Animate(1.0)
		self.Show()
		self.SetTop()

	def Close(self):
		if not self.IsShow():
			return
		self.scroll.Cancel()
		self.__Animate(0.0)

	def Toggle(self):
		if self.IsOpen():
			self.Close()
		else:
			self.Open()

	def __Animate(self, target):
		self.startProgress = self.progress
		self.target = target
		self.animStart = app.GetTime()

	# ---- rows

	def __Rebuild(self, withGames):
		rows = []
		now = time.time()
		(cal, events) = _TodayEvents()
		active = []
		later = []
		for key in _ActiveKeys():
			active.append({"kind" : "event", "title" : _KeyName(key), "info" : TEXT_REWARDS, "status" : TEXT_NOW, "on" : True, "action" : ("overview", None)})
		if cal:
			for eventData in events:
				index = eventData[cal.EVENT_INDEX]
				entry = cal.events_default_data.get(index)
				name = entry[1] if entry else str(index)
				start = _ClockText(cal, eventData[cal.EVENT_START_TIME], eventData[cal.EVENT_START_TEXT])
				end = _ClockText(cal, eventData[cal.EVENT_END_TIME], eventData[cal.EVENT_END_TEXT])
				span = start
				if start and end:
					span = "%s - %s" % (start, end)
				if eventData[cal.EVENT_IS_ACTIVE]:
					status = TEXT_NOW
					if end:
						status = "%s %s" % (TEXT_ENDS, end)
					active.append({"kind" : "event", "title" : name, "info" : span, "status" : status, "on" : True, "action" : ("calendar", None)})
				else:
					startStamp = eventData[cal.EVENT_START_TIME]
					if startStamp > now and start:
						status = "%s %s" % (TEXT_STARTS, start)
						dim = False
					else:
						status = TEXT_ENDED
						dim = True
					later.append({"kind" : "event", "title" : name, "info" : span, "status" : status, "on" : False, "dim" : dim, "action" : ("calendar", None)})
		rows.append({"kind" : "header", "title" : TEXT_ACTIVE})
		if active:
			rows.extend(active)
		else:
			rows.append({"kind" : "empty", "title" : TEXT_NONE})
		if later:
			rows.append({"kind" : "header", "title" : TEXT_TODAY})
			rows.extend(later)
		games = self.__Games(withGames)
		if games:
			rows.append({"kind" : "header", "title" : TEXT_GAMES})
			rows.extend(games)
		y = 0
		for row in rows:
			row["y"] = y
			row["h"] = {"header" : HEADER_H, "event" : EVENT_H, "game" : GAME_H, "empty" : GAME_H}[row["kind"]]
			y += row["h"] + ROW_GAP
		self.rows = rows
		self.contentHeight = y

	def __Games(self, build):
		# the entries of the event games dialog, in its order
		wnd = _MiniGameWindow(build)
		if not wnd or not getattr(wnd, "miniGameDialog", None):
			return []
		try:
			if build and hasattr(wnd, "BuildMiniGameDialog"):
				wnd.BuildMiniGameDialog()
			buttons = sorted(wnd.miniGameDialog.buttonDict.items(), key = lambda item: item[1].GetLocalPosition()[1])
		except Exception as e:
			dbg.TraceError("uiMobileEvents: event games list: %s" % str(e))
			return []
		return [{"kind" : "game", "title" : name, "info" : TEXT_OPEN, "action" : ("button", button)} for (name, button) in buttons if name]

	def __Do(self, action):
		(what, arg) = action
		snd.PlaySound("sound/ui/click.wav")
		self.Close()
		try:
			if what == "button":
				arg.CallEvent()
			elif what == "calendar":
				interface = _Interface()
				if interface and hasattr(interface, "OpenEventCalendar"):
					interface.OpenEventCalendar()
			elif what == "overview":
				wnd = _MiniGameWindow(True)
				if wnd:
					wnd._MiniGameWindow__ClickIntegrationEventBannerButton()
		except Exception as e:
			dbg.TraceError("uiMobileEvents: %s failed: %s" % (what, str(e)))

	# ---- geometry

	def __Panel(self):
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		width = max(360, min(500, int(sw * 0.34)))
		t = self.progress
		ease = 1.0 - (1.0 - t) ** 3
		x = sw - int(width * ease)
		return (x, 0, width, sh)

	def __View(self):
		(px, py, pw, ph) = self.__Panel()
		return (px + 14, 66, pw - 28, ph - 66 - 14)

	def __RowAt(self, mx, my):
		(vx, vy, vw, vh) = self.__View()
		if not (vx <= mx <= vx + vw and vy <= my <= vy + vh):
			return None
		pos = my - vy + self.scroll.Offset()
		for row in self.rows:
			if row["y"] <= pos <= row["y"] + row["h"]:
				if row.get("action"):
					return row
				return None
		return None

	# ---- touches

	def OnMouseLeftButtonDown(self):
		(mx, my) = wndMgr.GetMousePosition()
		(px, py, pw, ph) = self.__Panel()
		self.pressedRow = None
		self.pressedClose = False
		if mx < px:
			self.pressedClose = True
			return True
		if my < 60:
			self.pressedClose = (mx <= px + 60)
			return True
		self.scroll.Down(my)
		self.pressedRow = self.__RowAt(mx, my)
		return True

	def OnMouseLeftButtonUp(self):
		(mx, my) = wndMgr.GetMousePosition()
		(px, py, pw, ph) = self.__Panel()
		row = self.pressedRow
		self.pressedRow = None
		if self.pressedClose:
			self.pressedClose = False
			if mx < px or (my < 60 and mx <= px + 60):
				self.Close()
			return True
		if self.scroll.Up():
			return True
		if row is not None and row is self.__RowAt(mx, my):
			self.__Do(row["action"])
		return True

	def OnMouseWheel(self, length):
		self.scroll.Wheel(80 if length < 0 else -80)
		return True

	def OnPressEscapeKey(self):
		self.Close()
		return True

	# ---- drawing

	def OnRender(self):
		try:
			self.__Render()
		except Exception as e:
			if not getattr(self, "_renderFailed", False):
				self._renderFailed = True
				dbg.TraceError("uiMobileEvents: %s" % str(e))
			self.Hide()

	def __Text(self, index, text, color, large = False):
		while len(self.pool) <= index:
			line = kit.MakeText(self, "", 0xFFFFFFFF)
			line._shown = None
			line._color = None
			self.pool.append(line)
		line = self.pool[index]
		if line._shown != text:
			line._shown = text
			line.SetText(text)
			line.Show()
		if line._color != color:
			line._color = color
			kit.Paint(line, color)
		return line

	def __Render(self):
		now = app.GetTime()
		t = min(1.0, max(0.0, (now - self.animStart) / ANIM_SECONDS))
		self.progress = self.startProgress + (self.target - self.startProgress) * t
		if self.target <= 0.0 and t >= 1.0:
			self.rows = []
			self.Hide()
			return
		if now >= self.nextRefresh:
			self.nextRefresh = now + REFRESH_SECONDS
			self.__Rebuild(False)
			try:
				self.clockText.SetText(time.strftime("%H:%M"))
			except:
				pass

		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		(px, py, pw, ph) = self.__Panel()
		(vx, vy, vw, vh) = self.__View()

		touchDown = False
		if mobileInput and hasattr(mobileInput, "IsUiTouchDown"):
			try:
				touchDown = bool(mobileInput.IsUiTouchDown())
			except:
				touchDown = False
		(mx, my) = wndMgr.GetMousePosition()
		self.scroll.SetRange(self.contentHeight, vh)
		self.scroll.Update(my, touchDown)
		if not touchDown:
			self.pressedRow = None
		elif self.scroll.IsDragging():
			self.pressedRow = None

		# backdrop and panel
		kit.Bar(0, 0, sw, sh, kit.WithAlpha(0xFF000000, 0.45 * self.progress))
		kit.Bar(px, 0, pw, ph, 0xF00F0E0C)
		kit.Gradient(px, 0, pw, 120, 0x22FFF0D0, 0x00FFF0D0)
		kit.GradientH(px - 26, 0, 26, ph, 0x00000000, 0x70000000, 6)
		kit.Bar(px, 0, 1, ph, kit.GOLD)
		kit.Bar(px + 1, 0, 1, ph, kit.GOLD_DARK)
		# header: close mark, title, clock
		cx = px + 30
		grp = uiMobileTheme.GRP
		grp.SetColor(0xFFE6DFD3)
		grp.RenderLine(cx - 7, 23, 14, 14)
		grp.RenderLine(cx - 7, 37, 14, -14)
		grp.RenderLine(cx - 6, 23, 14, 14)
		grp.RenderLine(cx - 6, 37, 14, -14)
		kit.PlaceText(self.titleText, px + pw / 2, 24)
		kit.PlaceText(self.clockText, px + pw - 40, 26)
		kit.PanelTitleLine(px + 24, 50, pw - 48)

		# rows
		offset = self.scroll.Offset()
		used = 0
		right = vx + vw
		for row in self.rows:
			top = vy + row["y"] - offset
			h = row["h"]
			if top + h < vy or top > vy + vh:
				continue
			whole = (top >= vy and top + h <= vy + vh)
			mid = top + h / 2
			kind = row["kind"]
			pressed = (row is self.pressedRow)
			if kind == "header":
				if whole:
					line = self.__Text(used, row["title"], 0xFFFFE08A)
					used += 1
					kit.PlaceText(line, right - 8, mid + 2, "right")
					kit.Bar(right - 3, mid - 7, 3, 16, kit.GOLD)
					kit.GradientH(vx, top + h - 2, vw - 12, 1, 0x00D6A34A, 0x90D6A34A, 6)
				continue
			if not whole:
				continue		# cards are drawn when fully inside the list
			if kind == "event":
				on = row.get("on", False)
				if on:
					pulse = 0.5 + 0.5 * abs(((now * 1.1) % 2.0) - 1.0)
					kit.RoundRect(vx - 1, top - 1, vw + 2, h + 2, kit.WithAlpha(GREEN, 0.10 + 0.14 * pulse))
					kit.Gradient(vx, top, vw, h, 0xF0183020, 0xF00E1A12)
					kit.Box(vx, top, vw, h, kit.Lerp(GREEN_DARK, GREEN, 0.4 + 0.6 * pulse))
					kit.Bar(right - 4, top + 6, 3, h - 12, GREEN)
				else:
					kit.Card(vx, top, vw, h, False, 1.0 if pressed else 0.0)
					kit.Bar(right - 4, top + 6, 3, h - 12, kit.GOLD_DARK if row.get("dim") else kit.GOLD)
				line = self.__Text(used, row["title"], 0xFFFFFFFF if not row.get("dim") else 0xFFA8A296)
				used += 1
				kit.PlaceText(line, right - 16, top + 22, "right")
				line = self.__Text(used, row.get("info", ""), 0xFFA8A296)
				used += 1
				kit.PlaceText(line, right - 16, top + 45, "right")
				line = self.__Text(used, row.get("status", ""), GREEN if on else (0xFF7A766E if row.get("dim") else 0xFFFFE08A))
				used += 1
				kit.PlaceText(line, vx + 14, top + 45, "left")
			elif kind == "game":
				kit.Card(vx, top, vw, h, False, 1.0 if pressed else 0.0)
				line = self.__Text(used, row["title"], 0xFFE6DFD3)
				used += 1
				kit.PlaceText(line, right - 16, mid, "right")
				# an arrow that points into the game
				grp.SetColor(0xFFD6A34A)
				grp.RenderLine(vx + 22, mid - 6, -6, 6)
				grp.RenderLine(vx + 16, mid, 6, 6)
				grp.RenderLine(vx + 23, mid - 6, -6, 6)
				grp.RenderLine(vx + 17, mid, 6, 6)
			else:
				kit.RoundRect(vx, top, vw, h, 0x80121110)
				kit.Box(vx, top, vw, h, 0xFF2E2820)
				line = self.__Text(used, row["title"], 0xFFA8A296)
				used += 1
				kit.PlaceText(line, vx + vw / 2, mid)
		for line in self.pool[used:]:
			if line._shown is not None:
				line._shown = None
				line.Hide()

		# scroll mark
		if self.scroll.maxOffset > 0.0:
			barH = max(36, int(vh * float(vh) / float(max(1, self.contentHeight))))
			barY = vy + int((vh - barH) * self.scroll.Fraction())
			kit.Bar(px + 5, barY, 3, barH, kit.GOLD)


def GetDrawer():
	drawer = _state["drawer"]
	if drawer is None:
		drawer = EventsDrawer()
		_state["drawer"] = drawer
	return drawer

def Toggle():
	try:
		GetDrawer().Toggle()
	except Exception as e:
		dbg.TraceError("uiMobileEvents.Toggle: %s" % str(e))

def Close():
	drawer = _state["drawer"]
	if drawer is not None:
		drawer.Close()

def Destroy():
	# leaving the game: the panel goes with the HUD
	drawer = _state["drawer"]
	_state["drawer"] = None
	if drawer is not None:
		drawer.Destroy()
