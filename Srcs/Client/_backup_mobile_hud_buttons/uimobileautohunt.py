#
# Mobile page of the auto hunt (Android / iOS only, new look).
#
# The auto hunt window of the PC client is made for a mouse: skills and potions are dragged into small slots
# and the timers are typed. On a phone this page replaces its look:
#	- a large start / stop button and one switch per option (attack, stay in place, skills, potions, revive),
#	- the range of "stay in place" with - / + and a button that shows the circle on the ground,
#	- 12 skill slots and 12 potion slots: tap an empty slot and pick from your skills (or from the potions and
#	  capes in your inventory); tap a filled slot to change its timer with - / + or to remove it.
#
# All logic stays in uiautohunt.py (the bot reads slots_items and the timer lines as before). The board of
# the PC layout is hidden; the classic look shows it again (uimobilelook.IsNewLook).
#

import app
import ui
import wndMgr
import dbg
import math
import player
import item
import skill
import localeInfo
import uiMobileTheme
import uiMobileIntro

kit = uiMobileIntro
grp = uiMobileTheme.GRP

T_TITLE = "«·’Ìœ «· ·ﬁ«∆Ì"
T_START = " ‘€Ì·"
T_STOP = "≈Ìﬁ«›"
T_RUNNING = "«·’Ìœ «· ·ﬁ«∆Ì Ì⁄„·"
T_STOPPED = "«·’Ìœ «· ·ﬁ«∆Ì „ Êﬁ›"
T_ATTACK = "ÂÃÊ„  ·ﬁ«∆Ì"
T_FOCUS = "«·»ﬁ«¡ ›Ì «·„ﬂ«‰"
T_SKILLS = "«·„Â«—« "
T_POTIONS = "«·Ã—⁄«  Ê«·⁄»«¡« "
T_REVIVE = "«·≈ÕÌ«¡ «· ·ﬁ«∆Ì"
T_ON = " ‘€Ì·"
T_OFF = "≈Ìﬁ«›"
T_RANGE = "«·‰ÿ«ﬁ:"
T_SHOW = "≈ŸÂ«— «·‰ÿ«ﬁ ⁄·Ï «·√—÷"
T_SKILL_SLOTS = "«·„Â«—« "
T_POTION_SLOTS = "«·Ã—⁄«  Ê«·⁄»«¡« "
T_HINT = "«÷€ÿ Œ«‰… ›«—€… ·≈÷«›… „Â«—… √Ê Ã—⁄…"
T_REMOVE = "≈“«·…"
T_SAVE = "Õ›Ÿ"
T_CLEAR = "„”Õ «·ﬂ·"
T_PICK_SKILL = "«Œ — „Â«—…"
T_PICK_ITEM = "«Œ — Ã—⁄… √Ê ⁄»«¡…"
T_NONE_SKILL = "·«  ÊÃœ „Â«—«  ﬁ«»·… ··«” Œœ«„"
T_NONE_ITEM = "·«  ÊÃœ Ã—⁄«  √Ê ⁄»«¡«  ›Ì «·ÕﬁÌ»…"
T_CANCEL = "≈·€«¡"
T_EVERY = " ı” Œœ„ ﬂ·:"
T_SEC = "À"
T_BELOW = " ı” Œœ„ ⁄‰œ √ﬁ· „‰:"
T_SAVED = " „ Õ›Ÿ ≈⁄œ«œ«  «·’Ìœ «· ·ﬁ«∆Ì."

WIDTH = 660
HEIGHT = 456
HEADER_H = 40
LEFT_X = 12
LEFT_W = 236
RIGHT_X = 258
RIGHT_W = 390
TOP_Y = 48

TILE = 44			# one slot tile (the 32 x 32 slot sits in the middle)
GREEN = 0xFF6FD47E
RED = 0xFFE06A5A

# (state attribute of the bot, toggle button, handler, label)
OPTIONS = (
	("attack_on", "AutoAttackButton", "SetAttackState", T_ATTACK),
	("focus_on", "AutoFocusButton", "SetFocusState", T_FOCUS),
	("skills_on", "AutoSkillButton", "SetSkillState", T_SKILLS),
	("potions_on", "AutoPotionButton", "SetPotionsState", T_POTIONS),
	("resurrection_on", "AutoResurrectionButton", "SetResurrectionState", T_REVIVE),
)


def _Local(parent, window):
	(px, py) = parent.GetGlobalPosition()
	(gx, gy) = window.GetGlobalPosition()
	return (gx - px, gy - py)


def _Place(parent, window, x, y):
	"""Puts a child at (x, y) of its parent, also on a client that mirrors its layout (Arabic)."""
	x = int(x)
	y = int(y)
	window.SetPosition(x, y)
	try:
		(lx, ly) = _Local(parent, window)
		if abs(lx - x) <= 2:
			return
		for candidate in (lx, 2 * x - lx):
			window.SetPosition(int(candidate), y)
			if abs(_Local(parent, window)[0] - x) <= 2:
				return
		window.SetPosition(x, y)
	except Exception:
		pass


def _PlaceText(parent, line, x, y, align = "center"):
	"""kit.PlaceText for a window that is not at the screen origin (the text lines are centred)."""
	if not line:
		return
	x = int(x)
	if align != "center":
		try:
			(tw, th) = line.GetTextSize()
		except Exception:
			tw = 0
		if align == "left":
			x += tw / 2
		else:
			x -= tw / 2
	_Place(parent, line, x, y)


def _IsTimeItem(itemIndex):
	"""Capes and automatic potions use seconds, normal potions a percentage of HP / SP."""
	try:
		import uiautohunt
		if itemIndex in uiautohunt.CAPES:
			return True
	except Exception:
		pass
	try:
		item.SelectItem(itemIndex)
		return item.GetItemSubType() in (7, 8)
	except Exception:
		return True


def _SkillCandidates():
	out = []
	seen = set()
	for pos in xrange(1, 25):
		try:
			index = player.GetSkillIndex(pos)
			if not index or index in seen:
				continue
			if player.GetSkillLevel(pos) <= 0:
				continue
			if not skill.CanUseSkill(index):
				continue
			seen.add(index)
			out.append(pos)
		except Exception:
			continue
	return out


def _ItemCandidates():
	out = []
	try:
		import uiautohunt
		capes = uiautohunt.CAPES
	except Exception:
		capes = ()
	seen = set()
	try:
		total = player.INVENTORY_PAGE_SIZE * player.INVENTORY_PAGE_COUNT
	except Exception:
		total = 180
	for pos in xrange(total):
		try:
			index = player.GetItemIndex(pos)
			if not index or index in seen:
				continue
			item.SelectItem(index)
			if (item.GetItemType() == 3 and item.GetItemSubType() in (0, 7, 8, 11)) or index in capes:
				seen.add(index)
				out.append(pos)
		except Exception:
			continue
		if len(out) >= 24:
			break
	return out


class Picker(ui.Window):
	"""Icons to choose from, over the page."""

	COLS = 6
	STEP = 56

	def __init__(self, page):
		ui.Window.__init__(self)
		from _weakref import proxy
		self.page = proxy(page)
		self.AddFlag("ltr")
		# on the window itself (not on the page), so it is drawn over the slot windows of the page
		self.SetParent(page.owner)
		self.SetSize(WIDTH, HEIGHT)
		self.SetPosition(0, 0)
		self.kind = None
		self.target = -1
		self.candidates = []
		self.slots = ui.SlotWindow()
		self.slots.SetParent(self)
		self.slots.AddFlag("ltr")
		self.slots.SetSize(self.COLS * self.STEP, 4 * self.STEP)
		for i in xrange(24):
			self.slots.AppendSlot(i, (i % self.COLS) * self.STEP + 12, (i / self.COLS) * self.STEP + 6, 32, 32)
		try:
			self.slots.SetSlotBaseImage("d:/ymir work/ui/public/slot_base.sub", 1.0, 1.0, 1.0, 1.0)
		except Exception:
			pass
		self.slots.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnPick))
		self.slots.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnPick))
		self.slots.Show()
		self.title = kit.MakeText(self, "", kit.GOLD_LIGHT, True)
		self.empty = kit.MakeText(self, "", kit.TEXT_DIM)
		self.cancel = kit.MakeText(self, T_CANCEL, kit.TEXT_WHITE)
		self.names = []
		for i in xrange(24):
			self.names.append(kit.MakeText(self, "", kit.TEXT_DIM))
		self.pressed = False
		self.Hide()

	def __del__(self):
		ui.Window.__del__(self)

	def Panel(self):
		w = self.COLS * self.STEP + 40
		h = 4 * self.STEP + 120
		return ((WIDTH - w) / 2, (HEIGHT - h) / 2 + 6, w, h)

	def Open(self, kind, target):
		self.kind = kind
		self.target = target
		self.slots.ClearAllSlot()
		if kind == "skill":
			self.candidates = _SkillCandidates()
			self.title.SetText(T_PICK_SKILL)
		else:
			self.candidates = _ItemCandidates()
			self.title.SetText(T_PICK_ITEM)
		(px, py, pw, ph) = self.Panel()
		_Place(self, self.slots, px + 20, py + 52)
		for i in xrange(24):
			name = self.names[i]
			if i < len(self.candidates):
				pos = self.candidates[i]
				try:
					if kind == "skill":
						index = player.GetSkillIndex(pos)
						self.slots.SetSkillSlotNew(i, index, player.GetSkillGrade(pos), player.GetSkillLevel(pos))
						text = skill.GetSkillName(index)
					else:
						index = player.GetItemIndex(pos)
						self.slots.SetItemSlot(i, index, player.GetItemCount(pos))
						item.SelectItem(index)
						text = item.GetItemName()
				except Exception:
					text = ""
				if len(text) > 10:
					text = text[:9] + ".."
				name.SetText(text)
				cx = px + 20 + (i % self.COLS) * self.STEP + 28
				cy = py + 52 + (i / self.COLS) * self.STEP + 46
				_PlaceText(self, name, cx, cy)
				name.Show()
			else:
				name.Hide()
		self.slots.RefreshSlot()
		if self.candidates:
			self.empty.Hide()
		else:
			self.empty.SetText(T_NONE_SKILL if kind == "skill" else T_NONE_ITEM)
			_PlaceText(self, self.empty, px + pw / 2, py + ph / 2 - 10)
			self.empty.Show()
		_PlaceText(self, self.title, px + pw / 2, py + 22)
		_PlaceText(self, self.cancel, px + pw / 2, py + ph - 28)
		self.Show()
		self.SetTop()

	def __CancelRect(self):
		(px, py, pw, ph) = self.Panel()
		return (px + pw / 2 - 70, py + ph - 46, 140, 36)

	def __OnPick(self, slotIndex):
		if slotIndex < 0 or slotIndex >= len(self.candidates):
			return
		pos = self.candidates[slotIndex]
		self.Hide()
		try:
			self.page.Assign(self.kind, self.target, pos)
		except Exception as e:
			dbg.TraceError("uiMobileAutoHunt.Picker: %s" % str(e))

	def OnMouseLeftButtonDown(self):
		self.pressed = True
		return True

	def OnMouseLeftButtonUp(self):
		if not self.pressed:
			return True
		self.pressed = False
		(mx, my) = wndMgr.GetMousePosition()
		(gx, gy) = self.GetGlobalPosition()
		x = mx - gx
		y = my - gy
		(px, py, pw, ph) = self.Panel()
		(cx, cy, cw, ch) = self.__CancelRect()
		inside = (px <= x < px + pw and py <= y < py + ph)
		if not inside or (cx <= x < cx + cw and cy <= y < cy + ch):
			self.Hide()
		return True

	def OnRender(self):
		(gx, gy) = self.GetGlobalPosition()
		kit.Bar(gx, gy, WIDTH, HEIGHT, 0xA0000000)
		(px, py, pw, ph) = self.Panel()
		kit.Panel(gx + px, gy + py, pw, ph)
		kit.PanelTitleLine(gx + px + 30, gy + py + 40, pw - 60)
		(cx, cy, cw, ch) = self.__CancelRect()
		kit.Button(gx + cx, gy + cy, cw, ch, "SECONDARY", False)


class Page(ui.Window):

	def __init__(self, owner):
		ui.Window.__init__(self)
		from _weakref import proxy
		self.owner = proxy(owner)
		self.AddFlag("ltr")
		self.SetParent(owner)
		self.SetSize(WIDTH, HEIGHT)
		self.SetPosition(0, 0)
		self.texts = {}
		self.controls = []
		self.pressed = None
		self.selected = -1
		self.showRange = False
		self.errorShown = False
		self.nextRefresh = 0.0

		try:
			owner.GetChild("board").Hide()
		except Exception as e:
			dbg.TraceError("uiMobileAutoHunt: board not hidden: %s" % str(e))
		owner.SetSize(WIDTH, HEIGHT)

		self.skillSlots = self.__MakeSlots(0)
		self.itemSlots = self.__MakeSlots(12)
		self.picker = None

		self.__Text("title", T_TITLE, kit.GOLD_LIGHT, True)
		self.__Text("start", "", kit.TEXT_WHITE, True)
		self.__Text("state", "", kit.TEXT_DIM)
		for (attr, button, handler, label) in OPTIONS:
			self.__Text("opt_" + attr, label, kit.TEXT)
			self.__Text("val_" + attr, "", kit.TEXT_WHITE)
		self.__Text("range", "", kit.TEXT)
		self.__Text("show", T_SHOW, kit.TEXT)
		self.__Text("skillTitle", T_SKILL_SLOTS, kit.GOLD_LIGHT)
		self.__Text("itemTitle", T_POTION_SLOTS, kit.GOLD_LIGHT)
		for i in xrange(24):
			self.__Text("t%d" % i, "", kit.TEXT_DIM)
		self.__Text("detail", T_HINT, kit.TEXT_DIM)
		self.__Text("value", "", kit.TEXT_WHITE, True)
		self.__Text("remove", T_REMOVE, kit.TEXT_WHITE)
		self.__Text("save", T_SAVE, kit.TEXT_WHITE)
		self.__Text("clear", T_CLEAR, kit.TEXT_WHITE)
		self.__Text("minus1", "-", kit.TEXT_WHITE, True)
		self.__Text("plus1", "+", kit.TEXT_WHITE, True)
		self.__Text("minus2", "-", kit.TEXT_WHITE, True)
		self.__Text("plus2", "+", kit.TEXT_WHITE, True)
		self.Layout()
		self.Show()

	def __del__(self):
		ui.Window.__del__(self)

	# ------------------------------------------------------------------ set-up

	def __Text(self, key, text, color, large = False):
		line = kit.MakeText(self, text, color, large)
		self.texts[key] = line
		return line

	def __MakeSlots(self, start):
		slots = ui.SlotWindow()
		slots.SetParent(self.owner)
		slots.AddFlag("ltr")
		slots.SetSize(6 * TILE, 2 * TILE)
		for i in xrange(12):
			slots.AppendSlot(start + i, (i % 6) * TILE + 6, (i / 6) * (TILE + 14) + 6, 32, 32)
		try:
			slots.SetSlotBaseImage("d:/ymir work/ui/public/slot_base.sub", 1.0, 1.0, 1.0, 1.0)
		except Exception:
			pass
		slots.SetSelectEmptySlotEvent(ui.__mem_func__(self.__OnEmptySlot))
		slots.SetSelectItemSlotEvent(ui.__mem_func__(self.__OnFilledSlot))
		slots.SetUnselectItemSlotEvent(ui.__mem_func__(self.__OnFilledSlot))
		slots.Show()
		return slots

	def __SlotOrigin(self, start):
		if start == 0:
			return (RIGHT_X + (RIGHT_W - 6 * TILE) / 2, TOP_Y + 34)
		return (RIGHT_X + (RIGHT_W - 6 * TILE) / 2, TOP_Y + 34 + 2 * (TILE + 14) + 30)

	def Layout(self):
		owner = self.owner
		try:
			screenW = wndMgr.GetScreenWidth()
			screenH = wndMgr.GetScreenHeight()
			x = (screenW - WIDTH) / 2
			y = max(0, (screenH - HEIGHT) / 2 - 6)
			owner.SetPosition(x, y)
			(gx, gy) = owner.GetGlobalPosition()
			if abs(gx - x) > 2:
				owner.SetPosition(int(gx), y)
				if abs(owner.GetGlobalPosition()[0] - x) > 2:
					owner.SetPosition(x, y)
		except Exception:
			pass
		_Place(owner, self, 0, 0)
		(sx, sy) = self.__SlotOrigin(0)
		_Place(owner, self.skillSlots, sx, sy)
		(ix, iy) = self.__SlotOrigin(12)
		_Place(owner, self.itemSlots, ix, iy)

		c = []
		self.__PlaceText("title", WIDTH / 2, HEADER_H / 2 + 1)
		c.append(("close", 0, (WIDTH - 46, 4, 40, 32)))

		# left: start / stop, options, range
		start = (LEFT_X + 10, TOP_Y + 10, LEFT_W - 20, 48)
		c.append(("start", 0, start))
		self.__PlaceText("start", start[0] + start[2] / 2, start[1] + 20)
		self.__PlaceText("state", start[0] + start[2] / 2, start[1] + 62)
		y = TOP_Y + 92
		for (attr, button, handler, label) in OPTIONS:
			rect = (LEFT_X + 10, y, LEFT_W - 20, 34)
			c.append(("option", attr, rect))
			self.__PlaceText("opt_" + attr, rect[0] + rect[2] - 10, rect[1] + 17, "right")
			self.__PlaceText("val_" + attr, rect[0] + 32, rect[1] + 17)
			y += 40
		ry = y + 6
		c.append(("rangeMinus", 0, (LEFT_X + 10, ry, 36, 32)))
		c.append(("rangePlus", 0, (LEFT_X + 52, ry, 36, 32)))
		self.__PlaceText("minus1", LEFT_X + 28, ry + 15)
		self.__PlaceText("plus1", LEFT_X + 70, ry + 15)
		self.__PlaceText("range", LEFT_X + LEFT_W - 12, ry + 16, "right")
		c.append(("showRange", 0, (LEFT_X + 10, ry + 40, LEFT_W - 20, 30)))
		self.__PlaceText("show", LEFT_X + LEFT_W / 2, ry + 55)

		# right: slot titles, timers under the slots
		self.__PlaceText("skillTitle", RIGHT_X + RIGHT_W - 16, TOP_Y + 18, "right")
		self.__PlaceText("itemTitle", RIGHT_X + RIGHT_W - 16, self.__SlotOrigin(12)[1] - 16, "right")
		for i in xrange(24):
			(ox, oy) = self.__SlotOrigin(0 if i < 12 else 12)
			k = i % 12
			self.__PlaceText("t%d" % i, ox + (k % 6) * TILE + 22, oy + (k / 6) * (TILE + 14) + 46)

		# detail bar of the chosen slot
		by = HEIGHT - 96
		self.detailY = by
		self.__PlaceText("detail", RIGHT_X + RIGHT_W - 16, by + 16, "right")
		c.append(("valueMinus", 0, (RIGHT_X + 12, by + 2, 36, 30)))
		c.append(("valuePlus", 0, (RIGHT_X + 112, by + 2, 36, 30)))
		self.__PlaceText("minus2", RIGHT_X + 30, by + 16)
		self.__PlaceText("plus2", RIGHT_X + 130, by + 16)
		self.__PlaceText("value", RIGHT_X + 80, by + 16)
		c.append(("remove", 0, (RIGHT_X + 156, by + 2, 76, 30)))
		self.__PlaceText("remove", RIGHT_X + 194, by + 16)

		# bottom buttons
		bw = (RIGHT_W - 36) / 2
		save = (RIGHT_X + 12, HEIGHT - 50, bw, 38)
		clear = (RIGHT_X + 24 + bw, HEIGHT - 50, bw, 38)
		c.append(("save", 0, save))
		c.append(("clear", 0, clear))
		self.__PlaceText("save", save[0] + bw / 2, save[1] + 18)
		self.__PlaceText("clear", clear[0] + bw / 2, clear[1] + 18)
		self.controls = c

	def __PlaceText(self, key, x, y, align = "center"):
		line = self.texts.get(key)
		if line:
			_PlaceText(self, line, x, y, align)

	def OnOwnerShow(self):
		self.Layout()
		self.pressed = None
		self.Refresh()

	def Destroy(self):
		self.Hide()
		for slots in (self.skillSlots, self.itemSlots):
			try:
				slots.Hide()
			except Exception:
				pass
		self.skillSlots = None
		self.itemSlots = None
		self.picker = None
		self.texts = {}
		self.controls = []
		self.owner = None

	# ------------------------------------------------------------------ slots

	def Refresh(self):
		owner = self.owner
		data = owner.slots_items
		for i in xrange(12):
			pos = data[i][0]
			try:
				if pos != -1 and player.GetSkillIndex(pos):
					index = player.GetSkillIndex(pos)
					grade = player.GetSkillGrade(pos)
					level = player.GetSkillLevel(pos)
					self.skillSlots.SetSkillSlotNew(i, index, grade, level)
					self.skillSlots.SetSlotCountNew(i, grade, level)
				else:
					self.skillSlots.ClearSlot(i)
			except Exception:
				self.skillSlots.ClearSlot(i)
		for i in xrange(12, 24):
			pos = data[i][0]
			try:
				index = player.GetItemIndex(pos) if pos != -1 else 0
				if index:
					self.itemSlots.SetItemSlot(i, index, player.GetItemCount(pos))
				else:
					self.itemSlots.ClearSlot(i)
			except Exception:
				self.itemSlots.ClearSlot(i)
		self.skillSlots.RefreshSlot()
		self.itemSlots.RefreshSlot()
		if self.selected >= 0 and data[self.selected][0] == -1:
			self.selected = -1

	def __OnEmptySlot(self, slotIndex):
		self.selected = -1
		if not self.picker:
			self.picker = Picker(self)
		self.picker.Open("skill" if slotIndex < 12 else "item", slotIndex)

	def __OnFilledSlot(self, slotIndex):
		self.selected = slotIndex

	def Assign(self, kind, target, pos):
		owner = self.owner
		if kind == "skill":
			owner.AddSkillSlot(target, pos)
		else:
			index = player.GetItemIndex(pos)
			owner.AddItemSlot(target, pos, 5 if _IsTimeItem(index) else 50)
		owner.SaveSettings()
		self.selected = target
		self.Refresh()

	def __Value(self, i):
		try:
			return int(self.owner.editlines[i].GetText())
		except Exception:
			return 0

	def __SetValue(self, i, value):
		self.owner.editlines[i].SetText(str(int(value)))

	def __Step(self, direction):
		i = self.selected
		if i < 0:
			return
		value = self.__Value(i)
		if i < 12:
			value = max(1, min(999, value + direction))
		else:
			index = player.GetItemIndex(self.owner.slots_items[i][0])
			if _IsTimeItem(index):
				value = max(1, min(999, value + direction))
			else:
				value = max(5, min(95, value + 5 * direction))
		self.__SetValue(i, value)

	def __ValueText(self, i):
		value = self.__Value(i)
		if i < 12:
			return "%d%s" % (value, T_SEC)
		index = player.GetItemIndex(self.owner.slots_items[i][0])
		if _IsTimeItem(index):
			return "%d%s" % (value, T_SEC)
		return "%d%%" % value

	# ------------------------------------------------------------------ touch

	def __ControlAt(self):
		(mx, my) = wndMgr.GetMousePosition()
		(gx, gy) = self.GetGlobalPosition()
		x = mx - gx
		y = my - gy
		for (kind, index, (cx, cy, cw, ch)) in self.controls:
			if x >= cx - 2 and x < cx + cw + 2 and y >= cy - 3 and y < cy + ch + 3:
				return (kind, index)
		return None

	def OnMouseLeftButtonDown(self):
		self.pressed = self.__ControlAt()
		return True

	def OnMouseLeftButtonUp(self):
		pressed = self.pressed
		self.pressed = None
		if pressed is None or pressed != self.__ControlAt():
			return True
		try:
			self.__Do(pressed[0], pressed[1])
		except Exception as e:
			dbg.TraceError("uiMobileAutoHunt: %s: %s" % (pressed[0], str(e)))
		return True

	def __Do(self, kind, index):
		owner = self.owner
		if kind == "close":
			owner.Close()
		elif kind == "start":
			if owner.is_on:
				owner.SetBotState(0)
			else:
				owner.SetBotState(1)
		elif kind == "option":
			for (attr, button, handler, label) in OPTIONS:
				if attr != index:
					continue
				on = bool(getattr(owner, attr, 0))
				widget = getattr(owner, button, None)
				if widget:
					if on:
						widget.SetUp()
					else:
						widget.Down()
				getattr(owner, handler)(0 if on else 1)
		elif kind in ("rangeMinus", "rangePlus"):
			radius = int(getattr(owner, "focus_radius", 30)) + (-1 if kind == "rangeMinus" else 1)
			radius = max(1, min(50, radius))
			# half a step more, so the bot's int(pos * 49) gives exactly this radius
			owner.RangeSlider.SetSliderPos(min(1.0, (radius - 0.5) / 49.0))
			owner.OnRangeUpdate()
		elif kind == "showRange":
			self.showRange = not self.showRange
			player.SetAutoHuntRadius(float(getattr(owner, "focus_radius", 30)))
			player.SetAutoHuntVisualizer(1 if self.showRange else 0)
		elif kind == "valueMinus":
			self.__Step(-1)
		elif kind == "valuePlus":
			self.__Step(1)
		elif kind == "remove":
			i = self.selected
			if i >= 0:
				owner.slots_items[i][0] = -1
				owner.editlines[i].SetText("")
				owner.RefreshSlots()
				owner.SaveSettings()
				self.selected = -1
				self.Refresh()
		elif kind == "save":
			owner.SaveSettings()
			try:
				import chat
				chat.AppendChat(chat.CHAT_TYPE_INFO, T_SAVED)
			except Exception:
				pass
		elif kind == "clear":
			owner.ClearAllSlots()
			self.selected = -1
			self.Refresh()

	# ------------------------------------------------------------------ drawing

	def OnUpdate(self):
		now = app.GetTime()
		if now >= self.nextRefresh:
			self.nextRefresh = now + 0.5
			try:
				self.Refresh()
			except Exception:
				pass

	def OnRender(self):
		try:
			self.__Render()
		except Exception as e:
			if not self.errorShown:
				self.errorShown = True
				dbg.TraceError("uiMobileAutoHunt.OnRender: %s" % str(e))

	def __SetText(self, key, text, color = None):
		line = self.texts.get(key)
		if not line:
			return
		if line.GetText() != text:
			line.SetText(text)
		if color is not None and getattr(line, "_mobileColor", None) != color:
			line._mobileColor = color
			kit.Paint(line, color)

	def __Rect(self, kind, index = 0):
		for (k, i, rect) in self.controls:
			if k == kind and i == index:
				return rect
		return (0, 0, 0, 0)

	def __Render(self):
		owner = self.owner
		(gx, gy) = self.GetGlobalPosition()
		now = app.GetTime()
		pressed = self.pressed
		running = bool(owner.is_on)

		kit.Panel(gx, gy, WIDTH, HEIGHT)
		kit.PanelTitleLine(gx + 80, gy + HEADER_H - 3, WIDTH - 160)
		cx = gx + WIDTH - 26
		cy = gy + 20
		down = (pressed == ("close", 0))
		kit.RoundRect(cx - 13, cy - 13, 26, 26, 0xC02A2418 if down else 0xA0171512)
		kit.Box(cx - 13, cy - 13, 26, 26, kit.GOLD if down else 0xFF4A4133)
		grp.SetColor(kit.GOLD_LIGHT if down else 0xFFB8AE9C)
		for o in (0, 1):
			grp.RenderLine(cx - 6 + o, cy - 6, 12, 12)
			grp.RenderLine(cx - 6 + o, cy + 6, 12, -12)

		# left card
		kit.Card(gx + LEFT_X, gy + TOP_Y, LEFT_W, HEIGHT - TOP_Y - 12, False)
		(x, y, w, h) = self.__Rect("start")
		down = (pressed == ("start", 0))
		if running:
			pulse = 0.5 + 0.5 * math.sin(now * 3.0)
			kit_plain(gx + x - 2, gy + y - 2, w + 4, h + 4, kit.WithAlpha(GREEN, 0.15 + 0.2 * pulse))
			kit_gradient(gx + x, gy + y, w, h, 0xFF3A2A12 if not down else 0xFF4A3618, 0xFF1C140A)
			kit_box(gx + x, gy + y, w, h, RED)
			self.__SetText("start", T_STOP, kit.TEXT_WHITE)
			self.__SetText("state", T_RUNNING, GREEN)
		else:
			kit.Button(gx + x, gy + y, w, h, "PRIMARY", down, True)
			self.__SetText("start", T_START, kit.TEXT_WHITE)
			self.__SetText("state", T_STOPPED, kit.TEXT_DIM)

		for (attr, button, handler, label) in OPTIONS:
			(x, y, w, h) = self.__Rect("option", attr)
			on = bool(getattr(owner, attr, 0))
			kit.Card(gx + x, gy + y, w, h, False, 1.0 if pressed == ("option", attr) else 0.0)
			# switch
			sx = gx + x + 10
			sy = gy + y + 8
			if on:
				kit_plain(sx, sy, 44, 18, 0xFF2E6B3A)
				kit_box(sx, sy, 44, 18, GREEN)
				kit_plain(sx + 27, sy + 2, 15, 14, 0xFFEAF7EC)
			else:
				kit.Bar(sx, sy, 44, 18, 0xFF15130F)
				kit.Box(sx, sy, 44, 18, 0xFF4A4133)
				kit.Bar(sx + 2, sy + 2, 15, 14, 0xFF7A7266)
			self.__SetText("val_" + attr, "", None)
			self.__SetText("opt_" + attr, label, kit.TEXT_WHITE if on else kit.TEXT)

		for kind in ("rangeMinus", "rangePlus"):
			(x, y, w, h) = self.__Rect(kind)
			kit.Button(gx + x, gy + y, w, h, "SECONDARY", pressed == (kind, 0))
		self.__SetText("range", "%s %dm" % (T_RANGE, int(getattr(owner, "focus_radius", 30))), kit.TEXT)
		(x, y, w, h) = self.__Rect("showRange")
		if self.showRange:
			kit.SelectedButton(gx + x, gy + y, w, h)
		else:
			kit.Button(gx + x, gy + y, w, h, "SECONDARY", pressed == ("showRange", 0))

		# right card: slots
		kit.Card(gx + RIGHT_X, gy + TOP_Y, RIGHT_W, HEIGHT - TOP_Y - 12, False)
		for start in (0, 12):
			(ox, oy) = self.__SlotOrigin(start)
			for k in xrange(12):
				i = start + k
				tx = gx + ox + (k % 6) * TILE
				ty = gy + oy + (k / 6) * (TILE + 14)
				filled = (owner.slots_items[i][0] != -1)
				if i == self.selected:
					kit_plain(tx - 1, ty - 1, TILE + 2, TILE + 2, kit.WithAlpha(kit.GOLD_LIGHT, 0.35))
					kit.Box(tx, ty, TILE, TILE, kit.GOLD_LIGHT)
				else:
					kit.Box(tx, ty, TILE, TILE, kit.GOLD_DARK if filled else 0xFF2E2820)
				if filled:
					self.__SetText("t%d" % i, self.__ValueText(i), kit.TEXT)
				else:
					self.__SetText("t%d" % i, "+", 0xFF6B6255)
		kit.GradientH(gx + RIGHT_X + 20, gy + self.__SlotOrigin(12)[1] - 30, RIGHT_W - 40, 1, 0x004A4133, 0xFF4A4133, 6)

		# detail bar
		by = gy + self.detailY
		kit.Bar(gx + RIGHT_X + 8, by - 4, RIGHT_W - 16, 40, 0xC00A0908)
		i = self.selected
		show = (i >= 0)
		for key in ("minus2", "plus2", "value", "remove"):
			line = self.texts.get(key)
			if line:
				if show:
					line.Show()
				else:
					line.Hide()
		if show:
			for kind in ("valueMinus", "valuePlus"):
				(x, y, w, h) = self.__Rect(kind)
				kit.Button(gx + x, gy + y, w, h, "SECONDARY", pressed == (kind, 0))
			(x, y, w, h) = self.__Rect("remove")
			kit.Button(gx + x, gy + y, w, h, "DANGER", pressed == ("remove", 0))
			self.__SetText("value", self.__ValueText(i), kit.TEXT_WHITE)
			if i < 12:
				detail = T_EVERY
			else:
				index = player.GetItemIndex(owner.slots_items[i][0])
				detail = T_EVERY if _IsTimeItem(index) else T_BELOW
			self.__SetText("detail", detail, kit.TEXT)
		else:
			self.__SetText("detail", T_HINT, kit.TEXT_DIM)

		for kind in ("save", "clear"):
			(x, y, w, h) = self.__Rect(kind)
			kit.Button(gx + x, gy + y, w, h, "PRIMARY" if kind == "save" else "SECONDARY", pressed == (kind, 0))


import grp as _rawGrp

def kit_plain(x, y, w, h, color):
	if w <= 0 or h <= 0:
		return
	_rawGrp.SetColor(color)
	_rawGrp.RenderBar(int(x), int(y), int(w), int(h))

def kit_box(x, y, w, h, color):
	_rawGrp.SetColor(color)
	_rawGrp.RenderBox(int(x), int(y), int(w), int(h))

def kit_gradient(x, y, w, h, top, bottom):
	if hasattr(_rawGrp, "RenderGradationBar"):
		_rawGrp.RenderGradationBar(int(x), int(y), int(w), int(h), top, bottom)
	else:
		kit_plain(x, y, w, h, top)


def Attach(owner):
	"""Called at the end of AutoHunt.LoadWindow in the mobile new look. None when it could not be built (then
	the window keeps its PC layout)."""
	board = None
	size = None
	try:
		board = owner.GetChild("board")
		size = (owner.GetWidth(), owner.GetHeight())
		return Page(owner)
	except Exception as e:
		dbg.TraceError("uiMobileAutoHunt.Attach: %s" % str(e))
		try:
			if board:
				board.Show()
			if size:
				owner.SetSize(size[0], size[1])
		except Exception:
			pass
		return None
