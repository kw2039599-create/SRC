#
# Item shop for phones (Android / iOS only, new look). The classic option and PC keep uiitemshopnew.py.
#
# Same data and server commands as uiitemshopnew.py (its item list, purchase log, sort order and the
# "/ishop ..." commands); only the page is new:
#	- a glass page over the game: categories in a column at the right, items as large cards with
#	  their picture, name, description and price, everything dragged with the finger;
#	- a tap on a card opens a sheet with the full description, the amount and the buy button
#	  (this sheet is also the purchase confirmation);
#	- search over all items, offers, purchase history.
# Left out on purpose (store rules): the voucher code button, every link that leaves the app to
# buy coins, the wheel, and the boxes category (loot boxes).
#

import app
import ui
import wndMgr
import dbg
import item
import net
import constInfo
import localeInfo
import uiMobileTheme
import uiMobileIntro
import uiMobileScroll
import uiItemShopNew as shop

try:
	import mobileInput
except ImportError:
	mobileInput = None

kit = uiMobileIntro
grp = uiMobileTheme.GRP

# categories that are not shown on phones: 7 = boxes (loot boxes are not allowed in the stores)
HIDDEN_CATEGORIES = (7,)
HIDDEN_WORDS = ("ÕäÇÏíÞ", "ÕäÏæÞ")

T_TITLE = "ãÊÌÑ ÇáÈäæÏ"
T_HOME = "ÇáããíÒÉ"
T_OFFERS = "ÇáÚÑæÖ"
T_LOG = "ãÔÊÑíÇÊí"
T_ALL = "Çáßá"
T_SEARCH = "ÇÈÍË Úä ÈäÏ..."
T_RESULTS = "äÊÇÆÌ ÇáÈÍË"
T_BUY = "ÔÑÇÁ"
T_CANCEL = "ÅáÛÇÁ"
T_STATS = "ÇáÎÕÇÆÕ"
T_COINS = "äÞæÏ ÇáÊäíä"
T_LOADING = "ÌÇÑí ÇáÊÍãíá..."
T_EMPTY = "áÇ ÊæÌÏ ÈäæÏ åäÇ"
T_NO_RESULT = "áÇ ÊæÌÏ äÊÇÆÌ"
T_NO_LOG = "áÇ ÊæÌÏ ãÔÊÑíÇÊ ÈÚÏ"
T_ENDED = "ÇäÊåì ÇáÚÑÖ"
T_SOLD_OUT = "äÝÏÊ ÇáßãíÉ"
T_LEFT = "ãÊÈÞí: %d"
T_ENDS = "íäÊåí ÎáÇá %s"
T_HOT = "ããíÒ"
T_NEW = "ÌÏíÏ"
T_AMOUNT = "ÇáßãíÉ"
T_TOTAL = "ÇáÅÌãÇáí"
T_NOT_ENOUGH = "ÑÕíÏß áÇ íßÝí áåÐÇ ÇáÔÑÇÁ"
T_NO_TRADE = "ÛíÑ ÞÇÈá ááãÊÇÌÑÉ"
T_DURATION = "ãÏÉ ÇáÕáÇÍíÉ: %s"
T_SENT = "Êã ÅÑÓÇá ØáÈ ÇáÔÑÇÁ"
T_LOG_DATE = "ÇáÊÇÑíÎ"
T_LOG_ITEM = "ÇáÈäÏ"
T_LOG_PRICE = "ÇáÓÚÑ"

GLASS = 0xD0131011
GLASS_SIDE = 0xD80D0B0B
GLASS_SHEET = 0xF4151213
EDGE = 0xFF0B0908
LINE = 0xFF524C49
LINE_LO = 0xFF37322F
CRIM_C = 0xFF8F1D12
CRIM_E = 0xFF420B06
WELL = 0xFF170D0B
GRID = 0xFF3A3431
CARD = 0xC41D1918
CARD_DOWN = 0xD82B2523
BTN_T = 0xFF625C59
BTN_B = 0xFF403B39
BTN_T_DOWN = 0xFF2F2B29
BTN_B_DOWN = 0xFF3D3836
BUY_T = 0xFF3F7A45
BUY_B = 0xFF27522D
BUY_LINE = 0xFF7BC47F
C_TEXT = 0xFFE9E3DC
C_DIM = 0xFFA39B94
C_FAINT = 0xFF6F6863
C_GOLD = 0xFFE8C36A
C_RED = 0xFFFF7B7B
C_GREEN = 0xFF93E48A
C_WHITE = 0xFFFFFFFF

HEADER_H = 52
SIDE_W = 204
SIDE_ROW = 46
CHIP_H = 34
CARD_H = 132
CARD_GAP = 10
LOG_ROW = 38
MAX_BUY = 20


def _Money(value):
	try:
		return format(int(value), ",")
	except Exception:
		return str(value)

def _Price(data, count = 1):
	price = data[shop.LIST_ITEM_PRICE] * count
	discount = data[shop.LIST_ITEM_DISCOUNT]
	if discount > 0:
		return int((float(price) / 100.0) * float(100 - discount))
	return int(price)

def _TimeLeft(seconds):
	seconds = max(0, int(seconds))
	(m, s) = divmod(seconds, 60)
	(h, m) = divmod(m, 60)
	(d, h) = divmod(h, 24)
	if d > 0:
		return "%d íæã %d Ó" % (d, h)
	if h > 0:
		return "%d Ó %d Ï" % (h, m)
	return "%d Ï %d Ë" % (m, s)

def _IsHidden(categoryIndex):
	if categoryIndex in HIDDEN_CATEGORIES:
		return True
	try:
		name = shop.itemShopCategoryData[categoryIndex]["name"]
	except Exception:
		return False
	for word in HIDDEN_WORDS:
		if word in name:
			return True
	return False

def _State(data):
	"""0 can be bought, 1 offer ended, 2 sold out"""
	endTime = data[shop.LIST_ITEM_TIME]
	if endTime != 0 and app.GetGlobalTimeStamp() > endTime:
		return 1
	if data[shop.LIST_ITEM_MAX_SELLING_COUNT] == 0:
		return 2
	return 0

_INFO = {}

def _ItemInfo(vnum):
	info = _INFO.get(vnum)
	if info is None:
		info = {"name" : "", "desc" : "", "icon" : "", "h" : 1, "stack" : False, "extra" : []}
		try:
			item.SelectItem(vnum)
			info["name"] = item.GetItemName() or ""
			info["icon"] = item.GetIconImageFileName() or ""
			info["h"] = max(1, min(3, int(item.GetItemSize()[1])))
			info["stack"] = bool(item.IsFlag(item.ITEM_FLAG_STACKABLE))
			desc = ""
			try:
				desc = item.GetItemDescription() or ""
			except Exception:
				desc = ""
			if not desc.strip():
				try:
					desc = item.GetItemSummary() or ""
				except Exception:
					desc = ""
			info["desc"] = desc.replace("[ENTER]", " ").replace("\n", " ").strip()
			extra = []
			try:
				if item.IsAntiFlag(item.ITEM_ANTIFLAG_GIVE):
					extra.append((T_NO_TRADE, C_RED))
			except Exception:
				pass
			try:
				for i in xrange(2):
					(limitType, limitValue) = item.GetLimit(i)
					if limitType in (7, 8, 9) and limitValue > 0:
						extra.append((T_DURATION % _TimeLeft(limitValue), C_GREEN))
						break
			except Exception:
				pass
			info["extra"] = extra
		except Exception:
			pass
		_INFO[vnum] = info
	return info


class _Canvas(ui.Window):
	"""A full-screen window that draws with grp and keeps its texts and pictures in pools."""

	def __init__(self):
		ui.Window.__init__(self, "TOP_MOST")
		self.AddFlag("ltr")
		self.SetPosition(0, 0)
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self._texts = {False : [], True : []}
		self._used = {False : 0, True : 0}
		self._icons = []
		self._iconsUsed = 0
		self._measure = {}
		self._wrapCache = {}
		self._errorShown = False

	def __del__(self):
		ui.Window.__del__(self)

	def _ClearPools(self):
		self._texts = {False : [], True : []}
		self._icons = []
		self._measure = {}
		self._wrapCache = {}

	def _Begin(self):
		self._used = {False : 0, True : 0}
		self._iconsUsed = 0

	def _End(self):
		for large in (False, True):
			pool = self._texts[large]
			for i in xrange(self._used[large], len(pool)):
				line = pool[i]
				if line._on:
					line._on = False
					line.Hide()
		for i in xrange(self._iconsUsed, len(self._icons)):
			image = self._icons[i]
			if image._on:
				image._on = False
				image.Hide()

	def _Text(self, text, color, x, y, align = "center", large = False):
		pool = self._texts[large]
		index = self._used[large]
		self._used[large] = index + 1
		while len(pool) <= index:
			line = kit.MakeText(self, "", color, large)
			line._shown = None
			line._color = color
			line._on = True
			pool.append(line)
		line = pool[index]
		if line._color != color:
			line._color = color
			kit.Paint(line, color)
		if line._shown != text:
			line._shown = text
			line.SetText(text)
		if not line._on:
			line._on = True
			line.Show()
		kit.PlaceText(line, x, y, align)
		return line

	def _Width(self, text, large = False):
		line = self._measure.get(large)
		if line is None:
			line = kit.MakeText(self, "", C_TEXT, large)
			line.Hide()
			self._measure[large] = line
		width = 0
		try:
			line.SetText(text)
			width = int(line.GetTextSize()[0])
		except Exception:
			width = 0
		if width <= 0:
			width = len(text) * (8 if large else 7)
		return width

	def _Fit(self, text, width, large = False):
		key = ("fit", text, int(width), large)
		got = self._wrapCache.get(key)
		if got is None:
			got = text
			if self._Width(got, large) > width:
				while len(got) > 3 and self._Width(got + "..", large) > width:
					got = got[:-2]
				got = got.rstrip() + ".."
			self._wrapCache[key] = got
		return got

	def _Wrap(self, text, width, maxLines, large = False):
		key = ("wrap", text, int(width), maxLines, large)
		got = self._wrapCache.get(key)
		if got is None:
			got = []
			current = ""
			words = text.split(" ")
			cut = False
			for word in words:
				if not word:
					continue
				trial = word if not current else current + " " + word
				if current and self._Width(trial, large) > width:
					got.append(current)
					current = word
					if len(got) >= maxLines:
						cut = True
						break
				else:
					current = trial
			if not cut and current:
				got.append(current)
			elif cut and got:
				got[-1] = self._Fit(got[-1] + " ..", width, large)
			if len(self._wrapCache) > 600:
				self._wrapCache = {}
			self._wrapCache[key] = got
		return got

	def _Icon(self, fileName, cx, cy, maxW, maxH, top, bottom, maxScale = 2.0):
		"""A picture centred on (cx, cy), enlarged to fit; hidden when it would cross top / bottom."""
		index = self._iconsUsed
		self._iconsUsed = index + 1
		while len(self._icons) <= index:
			image = ui.ExpandedImageBox()
			image.SetParent(self)
			image.AddFlag("ltr")
			image.AddFlag("not_pick")
			image._file = None
			image._max = None
			image._scale = 1.0
			image._size = (32, 32)
			image._on = False
			self._icons.append(image)
		image = self._icons[index]
		if image._file != fileName or image._max != (maxW, maxH):
			image._file = fileName
			image._max = (maxW, maxH)
			try:
				image.SetScale(1.0, 1.0)
				image.LoadImage(fileName)
				w = max(1, image.GetWidth())
				h = max(1, image.GetHeight())
				image._size = (w, h)
				image._scale = min(float(maxScale), float(maxW) / float(w), float(maxH) / float(h))
				image.SetScale(image._scale, image._scale)
			except Exception:
				image._file = ""
		if not image._file:
			if image._on:
				image._on = False
				image.Hide()
			return
		w = int(image._size[0] * image._scale)
		h = int(image._size[1] * image._scale)
		x = int(cx - w // 2)
		y = int(cy - h // 2)
		if y < top or y + h > bottom:
			if image._on:
				image._on = False
				image.Hide()
			return
		image.SetPosition(x, y)
		try:
			(gx, gy) = image.GetGlobalPosition()
			if abs(gx - x) > 2:
				image.SetPosition(int(2 * x - gx), y)
		except Exception:
			pass
		if not image._on:
			image._on = True
			image.Show()

	# ---- drawing pieces of the royal look

	def _Button(self, x, y, w, h, down, kind = "GREY", enabled = True):
		if not enabled:
			kit.Bar(x, y, w, h, 0xC0221E1D)
			kit.Box(x, y, w, h, LINE_LO)
			return
		if kind == "BUY":
			kit.Gradient(x, y, w, h, BUY_B if down else BUY_T, BUY_T if down else BUY_B)
			kit.Box(x, y, w, h, EDGE)
			kit.Bar(x + 1, y + 1, w - 2, 1, 0xFF2A5730 if down else BUY_LINE)
		else:
			kit.Gradient(x, y, w, h, BTN_T_DOWN if down else BTN_T, BTN_B_DOWN if down else BTN_B)
			kit.Box(x, y, w, h, EDGE)
			kit.Bar(x + 1, y + 1, w - 2, 1, 0xFF1F1C1B if down else 0xFF7D7672)

	def _Crimson(self, x, y, w, h):
		half = w // 2
		kit.GradientH(x, y, half, h, CRIM_E, CRIM_C, 10)
		kit.GradientH(x + half, y, w - half, h, CRIM_C, CRIM_E, 10)
		kit.Gradient(x, y, w, h, 0x18FFFFFF, 0x50000000)
		kit.Bar(x, y + h - 1, w, 1, 0xFF1A0503)

	def _Cross(self, cx, cy, size, color):
		grp.SetColor(color)
		for o in (-1, 0, 1):
			grp.RenderLine(int(cx - size + o), int(cy - size), int(2 * size), int(2 * size))
			grp.RenderLine(int(cx - size + o), int(cy + size), int(2 * size), int(-2 * size))

	def _Coin(self, x, y):
		kit.RoundRect(x, y, 12, 12, 0xFF8A6A22)
		kit.RoundRect(x + 1, y + 1, 10, 10, C_GOLD)
		kit.Bar(x + 4, y + 4, 4, 4, 0xFFB08A34)

	def _TouchDown(self):
		if mobileInput and hasattr(mobileInput, "IsUiTouchDown"):
			try:
				return bool(mobileInput.IsUiTouchDown())
			except Exception:
				return False
		return False


class _Sheet(_Canvas):
	"""One item: description, amount, total, buy. Also the purchase confirmation."""

	def __init__(self, owner):
		_Canvas.__init__(self)
		from _weakref import proxy
		self.owner = proxy(owner)
		self.data = None
		self.count = 1
		self.pressed = None
		self.Hide()

	def Open(self, data):
		self.data = data
		self.count = 1
		self.pressed = None
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.Show()
		self.SetTop()

	def Close(self):
		self.__HideToolTip()
		self.data = None
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def __Panel(self):
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		w = min(600, sw - 40)
		h = min(400, sh - 24)
		return ((sw - w) // 2, (sh - h) // 2, w, h)

	def __Rects(self):
		(px, py, pw, ph) = self.__Panel()
		rects = {}
		rects["close"] = (px + pw - 46, py + 4, 40, 40)
		rects["well"] = (px + pw - 150, py + 60, 130, ph - 60 - 76)
		by = py + ph - 62
		rects["buy"] = (px + 20, by, 190, 46)
		rects["cancel"] = (px + 220, by, 110, 46)
		rects["stats"] = (px + pw - 150, by, 130, 46)
		rects["minus"] = (px + 20, by - 56, 46, 42)
		rects["plus"] = (px + 132, by - 56, 46, 42)
		return rects

	def __Hit(self):
		(mx, my) = wndMgr.GetMousePosition()
		(px, py, pw, ph) = self.__Panel()
		if not (px <= mx < px + pw and py <= my < py + ph):
			return "outside"
		rects = self.__Rects()
		info = _ItemInfo(self.data[shop.LIST_ITEM_VNUM]) if self.data else None
		for name in ("close", "buy", "cancel", "stats", "minus", "plus"):
			if name in ("minus", "plus") and not (info and info["stack"]):
				continue
			(x, y, w, h) = rects[name]
			if x <= mx < x + w and y <= my < y + h:
				return name
		return "panel"

	def __CanBuy(self):
		if not self.data or _State(self.data) != 0:
			return False
		coins = self.owner.coins
		if coins is not None and _Price(self.data, self.count) > coins:
			return False
		return True

	def __HideToolTip(self):
		try:
			interface = constInfo.GetInterfaceInstance()
			if interface and interface.tooltipItem:
				interface.tooltipItem.HideToolTip()
		except Exception:
			pass

	def __ShowToolTip(self):
		try:
			interface = constInfo.GetInterfaceInstance()
			tooltip = interface.tooltipItem if interface else None
			if not tooltip:
				return
			vnum = self.data[shop.LIST_ITEM_VNUM]
			tooltip.ItemShopSpecialText = True
			tooltip.SkipBottomStrings = True
			tooltip.SetItemToolTip(vnum)
			shop.AppendCustomItemInfo(tooltip, vnum)
			tooltip.SkipBottomStrings = False
			if getattr(app, "ENABLE_RENDER_TARGET", False) and hasattr(tooltip, "AppendRenderTarget"):
				tooltip.AppendRenderTarget(vnum)
			tooltip.ShowToolTip()
			tooltip.ItemShopSpecialText = False
			tooltip.SetTop()
		except Exception as e:
			dbg.TraceError("uiMobileItemShop tooltip: %s" % str(e))

	def OnMouseLeftButtonDown(self):
		self.__HideToolTip()
		self.pressed = self.__Hit()
		return True

	def OnMouseLeftButtonUp(self):
		pressed = self.pressed
		self.pressed = None
		if pressed is None or not self.data:
			return True
		hit = self.__Hit()
		if hit != pressed:
			return True
		try:
			if hit in ("outside", "close", "cancel"):
				self.Close()
			elif hit == "minus":
				self.count = max(1, self.count - 1)
			elif hit == "plus":
				self.count = min(MAX_BUY, self.count + 1)
			elif hit == "stats":
				self.__ShowToolTip()
			elif hit == "buy":
				if self.__CanBuy():
					net.SendChatPacket("/ishop buy %d %d" % (self.data[shop.LIST_ITEM_ID], self.count))
					self.owner.Toast(T_SENT)
					self.Close()
		except Exception as e:
			dbg.TraceError("uiMobileItemShop sheet: %s" % str(e))
		return True

	def OnRender(self):
		try:
			self._Begin()
			if self.data:
				self.__Render()
			self._End()
		except Exception as e:
			if not self._errorShown:
				self._errorShown = True
				dbg.TraceError("uiMobileItemShop.Sheet: %s" % str(e))

	def __Render(self):
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		data = self.data
		vnum = data[shop.LIST_ITEM_VNUM]
		info = _ItemInfo(vnum)
		(px, py, pw, ph) = self.__Panel()
		rects = self.__Rects()
		pressed = self.pressed
		state = _State(data)

		kit.Bar(0, 0, sw, sh, 0xA0000000)
		kit.Bar(px, py, pw, ph, GLASS_SHEET)
		kit.Box(px - 1, py - 1, pw + 2, ph + 2, EDGE)
		kit.Box(px, py, pw, ph, LINE)
		self._Crimson(px + 1, py + 1, pw - 2, 46)
		self._Text(self._Fit(info["name"], pw - 140, True), C_WHITE, px + pw // 2, py + 24, "center", True)
		(x, y, w, h) = rects["close"]
		self._Button(x, y, w, h, pressed == "close")
		self._Cross(x + w // 2, y + h // 2, 8, C_TEXT)

		# picture
		(wx, wy, ww, wh) = rects["well"]
		kit.Bar(wx, wy, ww, wh, WELL)
		kit.Box(wx, wy, ww, wh, GRID)
		kit.Gradient(wx + 1, wy + 1, ww - 2, wh // 2, 0x30B02A1E, 0x00B02A1E)
		self._Icon(info["icon"], wx + ww // 2, wy + wh // 2, ww - 24, wh - 24, wy, wy + wh, 3.0)

		# description
		right = wx - 16
		left = px + 20
		ty = py + 70
		lines = self._Wrap(info["desc"], right - left, 6)
		for text in lines:
			self._Text(text, C_TEXT, right, ty, "right")
			ty += 20
		if lines:
			ty += 6
		for (text, color) in info["extra"]:
			self._Text(text, color, right, ty, "right")
			ty += 20
		notes = []
		endTime = data[shop.LIST_ITEM_TIME]
		if state == 1:
			notes.append(T_ENDED)
		elif endTime != 0:
			notes.append(T_ENDS % _TimeLeft(endTime - app.GetGlobalTimeStamp()))
		maxCount = data[shop.LIST_ITEM_MAX_SELLING_COUNT]
		if state == 2:
			notes.append(T_SOLD_OUT)
		elif maxCount > 0:
			notes.append(T_LEFT % maxCount)
		if notes:
			self._Text("  |  ".join(notes), C_RED, right, ty, "right")

		# amount and total
		(bx, by, bw, bh) = rects["buy"]
		rowY = by - 56
		if info["stack"]:
			(x, y, w, h) = rects["minus"]
			self._Button(x, y, w, h, pressed == "minus", "GREY", self.count > 1)
			self._Text("-", C_WHITE, x + w // 2, y + h // 2, "center", True)
			kit.Bar(x + w + 4, y, 58, h, WELL)
			kit.Box(x + w + 4, y, 58, h, GRID)
			self._Text(str(self.count), C_WHITE, x + w + 4 + 29, y + h // 2, "center", True)
			(x, y, w, h) = rects["plus"]
			self._Button(x, y, w, h, pressed == "plus", "GREY", self.count < MAX_BUY)
			self._Text("+", C_WHITE, x + w // 2, y + h // 2, "center", True)
			self._Text(T_AMOUNT, C_DIM, x + w + 12, y + h // 2, "left")
		total = _Price(data, self.count)
		self._Text(T_TOTAL, C_DIM, right, rowY + 12, "right")
		line = self._Text(_Money(total), C_GOLD, right - 18, rowY + 32, "right", True)
		self._Coin(right - 12, rowY + 26)
		if data[shop.LIST_ITEM_DISCOUNT] > 0:
			old = _Money(data[shop.LIST_ITEM_PRICE] * self.count)
			tw = self._Width(_Money(total), True)
			ow = self._Width(old)
			ox = right - 18 - tw - 14
			self._Text(old, C_FAINT, ox, rowY + 33, "right")
			kit.Bar(ox - ow - 2, rowY + 33, ow + 4, 1, C_RED)
			self._Text("-%d%%" % data[shop.LIST_ITEM_DISCOUNT], C_RED, ox - ow - 12, rowY + 33, "right")

		# buttons
		canBuy = self.__CanBuy()
		self._Button(bx, by, bw, bh, pressed == "buy", "BUY", canBuy)
		label = T_BUY
		if state == 1:
			label = T_ENDED
		elif state == 2:
			label = T_SOLD_OUT
		self._Text(label, C_WHITE if canBuy else C_FAINT, bx + bw // 2, by + bh // 2, "center", True)
		(x, y, w, h) = rects["cancel"]
		self._Button(x, y, w, h, pressed == "cancel")
		self._Text(T_CANCEL, C_TEXT, x + w // 2, y + h // 2)
		(x, y, w, h) = rects["stats"]
		self._Button(x, y, w, h, pressed == "stats")
		self._Text(T_STATS, C_TEXT, x + w // 2, y + h // 2)
		if state == 0 and not canBuy:
			self._Text(T_NOT_ENOUGH, C_RED, bx, by - 12, "left")


class MobileItemShop(_Canvas):

	def __init__(self):
		_Canvas.__init__(self)
		self.coins = None
		self.loading = False
		self.sentData = False
		self.sentLog = False
		self.view = "home"			# home, offers, cat, log
		self.categoryIndex = -1
		self.subIndex = -1
		self.searchText = ""
		self.items = []
		self.itemsKey = None
		self.gridScroll = uiMobileScroll.TouchScroll()
		self.sideScroll = uiMobileScroll.TouchScroll()
		self.sideScroll.tapSlop = 14
		self.gridScroll.tapSlop = 14
		self.touchArea = None
		self.pressed = None
		self.toastText = ""
		self.toastUntil = 0.0

		edit = ui.EditLine()
		edit.SetParent(self)
		edit.SetMax(30)
		edit.SetSize(200, 18)
		try:
			edit.SetPackedFontColor(C_TEXT)
		except Exception:
			pass
		edit.SetEscapeEvent(ui.__mem_func__(self.Close))
		edit.SetReturnEvent(ui.__mem_func__(self.__OnSearchReturn))
		edit.SetUpdateEvent(ui.__mem_func__(self.__OnSearchInput))
		edit.Show()
		self.edit = edit
		self.sheet = _Sheet(self)
		self.Hide()

	def __del__(self):
		_Canvas.__del__(self)

	# ------------------------------------------------------------------ what interfacemodule calls

	def Open(self):
		if not self.sentData:
			self.sentData = True
			self.loading = True
			net.SendChatPacket("/ishop data %d" % shop.UPDATE_TIME)
		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())
		self.__PlaceEdit()
		self.Show()
		self.SetTop()

	def Close(self):
		try:
			self.edit.KillFocus()
		except Exception:
			pass
		if self.sheet:
			self.sheet.Close()
		self.pressed = None
		self.touchArea = None
		self.Hide()

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def Destroy(self):
		self.Close()
		if self.sheet:
			self.sheet._ClearPools()
			self.sheet = None
		self.edit = None
		self._ClearPools()
		self.items = []

	def LoadFirstOpening(self):
		self.__SetView("home")

	def CloseLoading(self):
		self.loading = False
		self.itemsKey = None

	def OpenPurchasesWindow(self):
		self.loading = False
		if not self.sentLog:
			self.sentLog = True
			self.loading = True
			net.SendChatPacket("/ishop log")
		self.__SetView("log")

	def RefreshPurchasesWindow(self):
		self.loading = False

	def UpdateItem(self, itemID, itemMaxSellingCount):
		for (key, subs) in shop.itemshopData.items():
			for sub in subs:
				for data in sub:
					if data[shop.LIST_ITEM_ID] == itemID:
						data[shop.LIST_ITEM_MAX_SELLING_COUNT] = itemMaxSellingCount
		self.itemsKey = None

	def SetDragonCoin(self, dragonCoinValue):
		self.coins = dragonCoinValue

	# the wheel is not part of the phone shop
	def SetWheelItemData(self, data):
		pass

	def OnSetWhell(self, giftIndex):
		pass

	def GetWheelGiftData(self, itemVnum, itemCount):
		pass

	def Toast(self, text):
		self.toastText = text
		self.toastUntil = app.GetTime() + 2.2

	# ------------------------------------------------------------------ data

	def __Categories(self):
		result = []
		keys = shop.itemShopCategoryData.keys()
		keys = sorted(keys)
		for key in keys:
			if _IsHidden(key):
				continue
			data = shop.itemShopCategoryData[key]
			subs = []
			for (i, name) in enumerate(data.get("subCategory", [])):
				if name and name.strip():
					subs.append((i, name.strip()))
			result.append((key, data.get("name", ""), subs))
		return result

	def __SideRows(self):
		rows = [("home", -1, T_HOME), ("offers", -1, T_OFFERS)]
		for (key, name, subs) in self.__Categories():
			rows.append(("cat", key, name))
		rows.append(("log", -1, T_LOG))
		return rows

	def __Subs(self):
		if self.view != "cat" or self.searchText:
			return []
		for (key, name, subs) in self.__Categories():
			if key == self.categoryIndex:
				if len(subs) >= 2:
					return [(-1, T_ALL)] + subs
				return []
		return []

	def __AllItems(self):
		result = []
		for (key, subs) in shop.itemshopData.items():
			if _IsHidden(key):
				continue
			for sub in subs:
				result.extend(sub)
		return result

	def __DataSize(self):
		total = 0
		for (key, subs) in shop.itemshopData.items():
			for sub in subs:
				total += len(sub)
		return total

	def __Items(self):
		key = (self.view, self.categoryIndex, self.subIndex, self.searchText, shop.UPDATE_TIME, self.__DataSize())
		if key == self.itemsKey:
			return self.items
		self.itemsKey = key
		now = app.GetGlobalTimeStamp()
		found = []
		if self.searchText:
			needle = self.searchText.lower()
			for data in self.__AllItems():
				if needle in _ItemInfo(data[shop.LIST_ITEM_VNUM])["name"].lower():
					found.append(data)
		elif self.view == "cat":
			subs = shop.itemshopData.get(self.categoryIndex, [])
			if not _IsHidden(self.categoryIndex):
				if self.subIndex == -1:
					for sub in subs:
						found.extend(sub)
				elif self.subIndex < len(subs):
					found.extend(subs[self.subIndex])
		elif self.view == "offers":
			for data in self.__AllItems():
				if data[shop.LIST_ITEM_DISCOUNT] > 0 or data[shop.LIST_ITEM_TIME] > 0:
					found.append(data)
		elif self.view == "home":
			everything = self.__AllItems()
			for data in everything:
				hot = 0 <= data[shop.LIST_ITEM_TOP_SELLING_INDEX] <= 10
				offer = data[shop.LIST_ITEM_DISCOUNT] > 0 or data[shop.LIST_ITEM_TIME] > 0
				new = data[shop.LIST_ITEM_ADDED_TIME] > now - 60 * 60 * 24 * 3
				if hot or offer or new:
					found.append(data)
			if not found:
				found = everything
		try:
			wrapped = [shop.SortClass(data) for data in found]
			wrapped.sort()
			found = [w.arg for w in wrapped]
		except Exception:
			pass
		self.items = found
		return found

	def __Log(self):
		try:
			wrapped = [shop.SortClass(entry, True) for entry in shop.playerLog]
			wrapped.sort()
			return [w.arg for w in wrapped]
		except Exception:
			return list(shop.playerLog)

	def __SetView(self, view, categoryIndex = -1):
		self.view = view
		self.categoryIndex = categoryIndex
		self.subIndex = -1
		self.itemsKey = None
		self.gridScroll.Reset()
		if self.searchText and self.edit:
			self.searchText = ""
			try:
				self.edit.SetText("")
				self.edit.KillFocus()
			except Exception:
				pass

	def __OnSearchInput(self, *args):
		text = self.edit.GetText().strip()
		if len(text) < 2:
			text = ""
		if text != self.searchText:
			self.searchText = text
			self.itemsKey = None
			self.gridScroll.Reset()

	def __OnSearchReturn(self, *args):
		try:
			self.edit.KillFocus()
		except Exception:
			pass

	# ------------------------------------------------------------------ geometry

	def __L(self):
		sw = wndMgr.GetScreenWidth()
		sh = wndMgr.GetScreenHeight()
		L = {"sw" : sw, "sh" : sh}
		px = 18
		py = 12
		pw = sw - 36
		ph = sh - 24
		L["panel"] = (px, py, pw, ph)
		L["close"] = (px + pw - 48, py + 6, 40, 40)
		L["search"] = (px + 230, py + 8, min(300, max(180, pw - 230 - SIDE_W - 220)), 36)
		L["side"] = (px + pw - SIDE_W, py + HEADER_H, SIDE_W, ph - HEADER_H)
		cx = px + 12
		cw = pw - SIDE_W - 24
		top = py + HEADER_H + 10
		subs = self.__Subs()
		L["subs"] = subs
		L["chips"] = (cx, top, cw, CHIP_H)
		if subs or self.searchText:
			top += CHIP_H + 8
		L["grid"] = (cx, top, cw, py + ph - 10 - top)
		cols = max(1, min(4, cw // 340))
		L["cols"] = cols
		L["cardW"] = (cw - (cols - 1) * CARD_GAP) // cols
		return L

	def __PlaceEdit(self):
		if not self.edit:
			return
		(x, y, w, h) = self.__L()["search"]
		self.edit.SetSize(w - 56, 18)
		self.edit.SetPosition(x + 12, y + 10)
		try:
			(gx, gy) = self.edit.GetGlobalPosition()
			if abs(gx - (x + 12)) > 2:
				self.edit.SetPosition(int(2 * (x + 12) - gx), y + 10)
		except Exception:
			pass

	def __ChipRects(self, L):
		subs = L["subs"]
		(cx, cy, cw, ch) = L["chips"]
		rects = []
		if not subs:
			return rects
		gap = 6
		w = min(150, (cw - (len(subs) - 1) * gap) // len(subs))
		x = cx + cw
		for i in xrange(len(subs)):
			x -= w
			rects.append((x, cy, w, ch))
			x -= gap
		return rects

	def __CardRect(self, L, index):
		(gx, gy, gw, gh) = L["grid"]
		cols = L["cols"]
		w = L["cardW"]
		col = index % cols
		row = index // cols
		x = gx + gw - (col + 1) * w - col * CARD_GAP
		y = gy + row * (CARD_H + CARD_GAP) - self.gridScroll.Offset()
		return (x, y, w, CARD_H)

	# ------------------------------------------------------------------ touch

	def __Hit(self):
		(mx, my) = wndMgr.GetMousePosition()
		L = self.__L()
		(px, py, pw, ph) = L["panel"]
		if not (px <= mx < px + pw and py <= my < py + ph):
			return ("outside", None)
		(x, y, w, h) = L["close"]
		if x - 4 <= mx < x + w + 4 and y - 4 <= my < y + h + 4:
			return ("close", None)
		(x, y, w, h) = L["search"]
		if x <= mx < x + w and y <= my < y + h:
			if mx < x + 40 and self.edit and self.edit.GetText():
				return ("clear", None)
			return ("search", None)
		(sx, sy, sw_, sh_) = L["side"]
		if sx <= mx < sx + sw_ and sy <= my < sy + sh_:
			index = (my - sy - 8 + self.sideScroll.Offset()) // SIDE_ROW
			rows = self.__SideRows()
			if 0 <= index < len(rows) and my >= sy + 8:
				return ("side", int(index))
			return ("sidearea", None)
		for (i, (x, y, w, h)) in enumerate(self.__ChipRects(L)):
			if x <= mx < x + w and y <= my < y + h:
				return ("chip", i)
		(gx, gy, gw, gh) = L["grid"]
		if gx <= mx < gx + gw and gy <= my < gy + gh:
			if self.view != "log" or self.searchText:
				items = self.__Items()
				for i in xrange(len(items)):
					(x, y, w, h) = self.__CardRect(L, i)
					if y > gy + gh:
						break
					if x <= mx < x + w and y <= my < y + h:
						return ("card", i)
			return ("grid", None)
		return ("panel", None)

	def OnMouseLeftButtonDown(self):
		self.pressed = self.__Hit()
		my = wndMgr.GetMousePosition()[1]
		kind = self.pressed[0]
		if kind in ("card", "grid"):
			self.gridScroll.Down(my)
			self.touchArea = "grid"
		elif kind in ("side", "sidearea"):
			self.sideScroll.Down(my)
			self.touchArea = "side"
		return True

	def OnMouseLeftButtonUp(self):
		pressed = self.pressed
		self.pressed = None
		wasDrag = False
		if self.touchArea == "grid":
			wasDrag = self.gridScroll.Up()
		elif self.touchArea == "side":
			wasDrag = self.sideScroll.Up()
		self.touchArea = None
		if pressed is None or wasDrag:
			return True
		hit = self.__Hit()
		if hit != pressed:
			return True
		try:
			kind = hit[0]
			if kind in ("outside", "close"):
				self.Close()
			elif kind == "search":
				self.edit.SetFocus()
			elif kind == "clear":
				self.edit.SetText("")
				self.__OnSearchInput()
			elif kind == "side":
				rows = self.__SideRows()
				if hit[1] < len(rows):
					(view, key, name) = rows[hit[1]]
					if view == "log":
						self.OpenPurchasesWindow()
					else:
						self.__SetView(view, key)
			elif kind == "chip":
				subs = self.__L()["subs"]
				if hit[1] < len(subs):
					self.subIndex = subs[hit[1]][0]
					self.itemsKey = None
					self.gridScroll.Reset()
			elif kind == "card":
				items = self.__Items()
				if hit[1] < len(items):
					try:
						self.edit.KillFocus()
					except Exception:
						pass
					self.sheet.Open(items[hit[1]])
		except Exception as e:
			dbg.TraceError("uiMobileItemShop: %s" % str(e))
		return True

	def OnMouseWheel(self, nLen):
		(mx, my) = wndMgr.GetMousePosition()
		(sx, sy, sw_, sh_) = self.__L()["side"]
		scroll = self.sideScroll if mx >= sx else self.gridScroll
		scroll.Wheel(90 if nLen < 0 else -90)
		return True

	# ------------------------------------------------------------------ drawing

	def OnRender(self):
		try:
			self._Begin()
			self.__Render()
			self._End()
		except Exception as e:
			if not self._errorShown:
				self._errorShown = True
				dbg.TraceError("uiMobileItemShop.OnRender: %s" % str(e))

	def __Render(self):
		L = self.__L()
		sw = L["sw"]
		sh = L["sh"]
		(px, py, pw, ph) = L["panel"]
		pressed = self.pressed
		sheetOpen = bool(self.sheet and self.sheet.IsShow())

		touchDown = self._TouchDown()
		if self.touchArea and not touchDown:
			if self.touchArea == "grid":
				self.gridScroll.Up()
			else:
				self.sideScroll.Up()
			self.touchArea = None
		my = wndMgr.GetMousePosition()[1]
		if self.gridScroll.IsDragging() or self.sideScroll.IsDragging():
			pressed = None

		# the page: glass over the game
		kit.Bar(0, 0, sw, sh, 0x58000000)
		kit.Bar(px, py, pw, ph, GLASS)
		kit.Box(px - 1, py - 1, pw + 2, ph + 2, EDGE)
		kit.Box(px, py, pw, ph, LINE)

		# header
		self._Crimson(px + 1, py + 1, pw - 2, HEADER_H - 1)
		(x, y, w, h) = L["close"]
		self._Button(x, y, w, h, pressed is not None and pressed[0] == "close")
		self._Cross(x + w // 2, y + h // 2, 8, C_TEXT)
		self._Text(T_TITLE, C_WHITE, px + pw - 62, py + HEADER_H // 2, "right", True)
		# coins
		kit.Bar(px + 12, py + 8, 204, 36, 0xB0100808)
		kit.Box(px + 12, py + 8, 204, 36, 0xFF2A0907)
		self._Coin(px + 22, py + 20)
		coins = "..." if self.coins is None else _Money(self.coins)
		self._Text(coins, C_GOLD, px + 42, py + 26, "left", True)
		self._Text(T_COINS, C_DIM, px + 206, py + 26, "right")
		# search
		(x, y, w, h) = L["search"]
		focused = False
		try:
			focused = bool(self.edit.IsFocus())
		except Exception:
			focused = False
		kit.Bar(x, y, w, h, 0xE00B0908)
		kit.Box(x, y, w, h, C_GOLD if focused else 0xFF2A0907)
		typed = self.edit.GetText() if self.edit else ""
		if typed:
			self._Cross(x + 20, y + h // 2, 5, C_DIM)
		else:
			self._Text(T_SEARCH, C_FAINT, x + w - 12, y + h // 2, "right")

		# categories
		(sx, sy, sw_, sh_) = L["side"]
		kit.Bar(sx, sy, sw_, sh_ - 1, GLASS_SIDE)
		kit.Bar(sx, sy, 1, sh_ - 1, LINE_LO)
		rows = self.__SideRows()
		self.sideScroll.SetRange(len(rows) * SIDE_ROW + 16, sh_)
		self.sideScroll.Update(my, self.touchArea == "side")
		top = sy + 1
		bottom = sy + sh_ - 2
		offset = self.sideScroll.Offset()
		for (i, (view, key, name)) in enumerate(rows):
			ry = sy + 8 + i * SIDE_ROW - offset
			if ry + SIDE_ROW < top or ry > bottom:
				continue
			selected = (not self.searchText) and view == self.view and (view != "cat" or key == self.categoryIndex)
			down = pressed == ("side", i)
			rh = SIDE_ROW - 6
			if selected:
				grp.SetColor(0xFF4A4441)
				uiMobileScroll.ClipBar(grp, sx + 8, ry, sw_ - 16, rh, top, bottom)
				grp.SetColor(CRIM_C)
				uiMobileScroll.ClipBar(grp, sx + sw_ - 12, ry, 4, rh, top, bottom)
				grp.SetColor(0xFF7D7672)
				uiMobileScroll.ClipBox(grp, sx + 8, ry, sw_ - 16, rh, top, bottom)
			else:
				grp.SetColor(0xD0322D2B if down else 0x90221E1D)
				uiMobileScroll.ClipBar(grp, sx + 8, ry, sw_ - 16, rh, top, bottom)
				grp.SetColor(LINE if down else LINE_LO)
				uiMobileScroll.ClipBox(grp, sx + 8, ry, sw_ - 16, rh, top, bottom)
			ty = ry + rh // 2
			if top + 8 <= ty <= bottom - 8:
				color = C_WHITE if selected else (C_GOLD if view in ("offers", "log") else C_TEXT)
				self._Text(self._Fit(name, sw_ - 44), color, sx + sw_ - 24, ty, "right")

		# sub categories or the search heading
		if self.searchText:
			(cx, cy, cw, ch) = L["chips"]
			self._Text("%s: %s" % (T_RESULTS, self.searchText), C_GOLD, cx + cw - 4, cy + ch // 2, "right")
		else:
			subs = L["subs"]
			for (i, (x, y, w, h)) in enumerate(self.__ChipRects(L)):
				chosen = subs[i][0] == self.subIndex
				if chosen:
					kit.Gradient(x, y, w, h, 0xFF7C746F, 0xFF58514E)
					kit.Box(x, y, w, h, EDGE)
					kit.Bar(x + 1, y + 1, w - 2, 1, 0xFFA59C96)
				else:
					kit.Bar(x, y, w, h, 0xD02B2725 if pressed == ("chip", i) else 0xA01E1A19)
					kit.Box(x, y, w, h, LINE_LO)
				self._Text(self._Fit(subs[i][1], w - 12), C_WHITE if chosen else C_DIM, x + w // 2, y + h // 2)

		# items or the purchase history
		(gx, gy, gw, gh) = L["grid"]
		gridPressed = None if sheetOpen else pressed
		if self.view == "log" and not self.searchText:
			self.__RenderLog(L, my)
		else:
			self.__RenderGrid(L, my, gridPressed)

		# a short notice at the bottom
		if self.toastText and app.GetTime() < self.toastUntil:
			tw = self._Width(self.toastText) + 40
			tx = gx + (gw - tw) // 2
			ty = py + ph - 54
			kit.Bar(tx, ty, tw, 34, 0xF0102412)
			kit.Box(tx, ty, tw, 34, BUY_LINE)
			self._Text(self.toastText, C_WHITE, tx + tw // 2, ty + 17)

	def __RenderGrid(self, L, my, pressed):
		(gx, gy, gw, gh) = L["grid"]
		items = self.__Items()
		cols = L["cols"]
		rowsCount = (len(items) + cols - 1) // cols
		self.gridScroll.SetRange(rowsCount * (CARD_H + CARD_GAP), gh)
		self.gridScroll.Update(my, self.touchArea == "grid")
		top = gy
		bottom = gy + gh
		ClipBar = uiMobileScroll.ClipBar
		ClipBox = uiMobileScroll.ClipBox
		if not items:
			text = T_LOADING if self.loading else (T_NO_RESULT if self.searchText else T_EMPTY)
			self._Text(text, C_DIM, gx + gw // 2, gy + min(120, gh // 2), "center", True)
			return
		now = app.GetGlobalTimeStamp()

		def inside(y):
			return top + 8 <= y <= bottom - 8

		for i in xrange(len(items)):
			(x, y, w, h) = self.__CardRect(L, i)
			if y + h < top:
				continue
			if y > bottom:
				break
			data = items[i]
			info = _ItemInfo(data[shop.LIST_ITEM_VNUM])
			state = _State(data)
			down = pressed == ("card", i)
			grp.SetColor(CARD_DOWN if down else CARD)
			ClipBar(grp, x, y, w, h, top, bottom)
			grp.SetColor(LINE if down else LINE_LO)
			ClipBox(grp, x, y, w, h, top, bottom)

			# picture in a dark red well
			wellW = 84
			wx = x + w - wellW - 8
			wy = y + 8
			wh = h - 16
			grp.SetColor(WELL)
			ClipBar(grp, wx, wy, wellW, wh, top, bottom)
			grp.SetColor(GRID)
			ClipBox(grp, wx, wy, wellW, wh, top, bottom)
			self._Icon(info["icon"], wx + wellW // 2, wy + wh // 2, wellW - 12, wh - 10, top, bottom, 2.0)

			right = wx - 12
			left = x + 12
			# badges at the left of the first line
			bx = left
			discount = data[shop.LIST_ITEM_DISCOUNT]
			badges = []
			if discount > 0:
				badges.append(("-%d%%" % discount, 0xFF8F1D12, C_WHITE))
			if 0 <= data[shop.LIST_ITEM_TOP_SELLING_INDEX] <= 10:
				badges.append((T_HOT, 0xFF7A5A14, C_WHITE))
			elif data[shop.LIST_ITEM_ADDED_TIME] > now - 60 * 60 * 24 * 3:
				badges.append((T_NEW, 0xFF245A2C, C_WHITE))
			for (label, fill, color) in badges:
				grp.SetColor(fill)
				ClipBar(grp, bx, y + 10, 50, 20, top, bottom)
				if inside(y + 20):
					self._Text(label, color, bx + 25, y + 20)
				bx += 54
			if inside(y + 20):
				self._Text(self._Fit(info["name"], right - bx - 6, True), C_WHITE if state == 0 else C_DIM, right, y + 20, "right", True)
			# description, two lines
			dy = y + 46
			for text in self._Wrap(info["desc"], right - left, 2):
				if inside(dy):
					self._Text(text, C_DIM, right, dy, "right")
				dy += 18
			# offer time and stock
			notes = []
			endTime = data[shop.LIST_ITEM_TIME]
			if state == 1:
				notes.append(T_ENDED)
			elif endTime != 0:
				notes.append(T_ENDS % _TimeLeft(endTime - now))
			maxCount = data[shop.LIST_ITEM_MAX_SELLING_COUNT]
			if state == 2:
				notes.append(T_SOLD_OUT)
			elif maxCount > 0:
				notes.append(T_LEFT % maxCount)
			if notes and inside(y + 86):
				self._Text("  |  ".join(notes), C_RED, right, y + 86, "right")
			# price
			py_ = y + h - 22
			if inside(py_):
				price = _Money(_Price(data))
				self._Text(price, C_GOLD if state == 0 else C_FAINT, right - 18, py_, "right", True)
				self._Coin(right - 12, py_ - 6)
				if discount > 0:
					old = _Money(data[shop.LIST_ITEM_PRICE])
					ox = right - 18 - self._Width(price, True) - 12
					ow = self._Width(old)
					self._Text(old, C_FAINT, ox, py_ + 1, "right")
					kit.Bar(ox - ow - 2, py_ + 1, ow + 4, 1, C_RED)
			# buy button (the whole card opens the sheet)
			bw = 92
			bh = 32
			by = y + h - bh - 10
			if by >= top and by + bh <= bottom:
				self._Button(left, by, bw, bh, down, "BUY", state == 0)
				label = T_BUY if state == 0 else (T_ENDED if state == 1 else T_SOLD_OUT)
				self._Text(self._Fit(label, bw - 8), C_WHITE if state == 0 else C_FAINT, left + bw // 2, by + bh // 2)

		# scroll mark
		alpha = self.gridScroll.IndicatorAlpha()
		if alpha > 0.02 and self.gridScroll.maxOffset > 0:
			barH = max(30, int(gh * gh / float(rowsCount * (CARD_H + CARD_GAP))))
			barY = gy + int((gh - barH) * self.gridScroll.Fraction())
			kit.Bar(gx - 7, barY, 3, barH, kit.WithAlpha(0xFFB8AEA6, alpha * 0.8))

	def __RenderLog(self, L, my):
		(gx, gy, gw, gh) = L["grid"]
		entries = self.__Log()
		headH = 34
		kit.Bar(gx, gy, gw, headH, 0xC0221E1D)
		kit.Box(gx, gy, gw, headH, LINE_LO)
		self._Text(T_LOG_ITEM, C_GOLD, gx + gw - 16, gy + headH // 2, "right")
		self._Text(T_LOG_PRICE, C_GOLD, gx + 230, gy + headH // 2, "left")
		self._Text(T_LOG_DATE, C_GOLD, gx + 16, gy + headH // 2, "left")
		top = gy + headH + 6
		bottom = gy + gh
		self.gridScroll.SetRange(len(entries) * LOG_ROW, bottom - top)
		self.gridScroll.Update(my, self.touchArea == "grid")
		if not entries:
			self._Text(T_LOADING if self.loading else T_NO_LOG, C_DIM, gx + gw // 2, top + 60, "center", True)
			return
		offset = self.gridScroll.Offset()
		for (i, entry) in enumerate(entries):
			y = top + i * LOG_ROW - offset
			if y + LOG_ROW < top:
				continue
			if y > bottom:
				break
			grp.SetColor(0x901D1918 if i % 2 == 0 else 0x60161312)
			uiMobileScroll.ClipBar(grp, gx, y, gw, LOG_ROW - 4, top, bottom)
			ty = y + (LOG_ROW - 4) // 2
			if not (top + 8 <= ty <= bottom - 8):
				continue
			name = _ItemInfo(entry[shop.LOG_ITEM])["name"]
			count = entry[shop.LOG_COUNT]
			if count > 1:
				name = "%s  x%d" % (name, count)
			self._Text(self._Fit(name, gw - 420), C_TEXT, gx + gw - 16, ty, "right")
			self._Text(_Money(entry[shop.LOG_PRICE]), C_GOLD, gx + 248, ty, "left")
			self._Coin(gx + 230, ty - 6)
			self._Text(str(entry[shop.LOG_DATE_TEXT]), C_DIM, gx + 16, ty, "left")
