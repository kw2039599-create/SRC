import ui
import player
import mouseModule
import net
import app
import snd
import item
import player
import chat
import grp
import uiScriptLocale
import uiRefine
import uiAttachMetin
import uiPickMoney
import uiCommon
import uiPrivateShopBuilder
import localeInfo
import constInfo
import ime
import wndMgr
import dbg
import shop
import exchange
if app.ENABLE_IKASHOP_RENEWAL:
	import ikashop
if app.ENABLE_CHEQUE_SYSTEM:
	import uiToolTip
	import uiPickETC
if app.BL_67_ATTR:
    import uiAttr67Add
if app.ENABLE_ACCE_COSTUME_SYSTEM:
	import acce
from _weakref import proxy

ITEM_MALL_BUTTON_ENABLE = True

ITEM_FLAG_APPLICABLE = 1 << 14

if getattr(app, "ENABLE_OPENGL", 0):
	class MobileTaskbarStyleButton(ui.Window):
		"""Matches the MiniMap / Top-Right Taskbar White-on-Obsidian & Brushed-Gold aesthetic."""
		def __init__(self, parent, width, height, text, callback):
			ui.Window.__init__(self)
			self.SetParent(parent)
			self.SetSize(width, height)
			self.callback = callback
			self.isActive = False

			self.bg = ui.Bar()
			self.bg.SetParent(self)
			self.bg.AddFlag("not_pick")
			self.bg.SetSize(width, height)
			self.bg.SetColor(0xE010141D)
			self.bg.Show()

			self.bTop = ui.Bar()
			self.bTop.SetParent(self)
			self.bTop.AddFlag("not_pick")
			self.bTop.SetPosition(0, 0)
			self.bTop.SetSize(width, 1)
			self.bTop.SetColor(0xFFD6CFCE)
			self.bTop.Show()

			self.bBot = ui.Bar()
			self.bBot.SetParent(self)
			self.bBot.AddFlag("not_pick")
			self.bBot.SetPosition(0, height - 1)
			self.bBot.SetSize(width, 1)
			self.bBot.SetColor(0xFF5A6270)
			self.bBot.Show()

			self.bLeft = ui.Bar()
			self.bLeft.SetParent(self)
			self.bLeft.AddFlag("not_pick")
			self.bLeft.SetPosition(0, 0)
			self.bLeft.SetSize(1, height)
			self.bLeft.SetColor(0xFFD6CFCE)
			self.bLeft.Show()

			self.bRight = ui.Bar()
			self.bRight.SetParent(self)
			self.bRight.AddFlag("not_pick")
			self.bRight.SetPosition(width - 1, 0)
			self.bRight.SetSize(1, height)
			self.bRight.SetColor(0xFF5A6270)
			self.bRight.Show()

			self.label = ui.TextLine()
			self.label.SetParent(self)
			self.label.AddFlag("not_pick")
			self.label.SetPosition(width / 2, (height - 14) / 2)
			self.label.SetHorizontalAlignCenter()
			self.label.SetOutline()
			self.label.SetPackedFontColor(0xFFFFFFFF)
			self.label.SetText(text)
			self.label.Show()

		def __del__(self):
			ui.Window.__del__(self)

		def SetActive(self, active):
			self.isActive = active
			if active:
				self.bg.SetColor(0xF024344C)
				for b in (self.bTop, self.bBot, self.bLeft, self.bRight):
					b.SetColor(0xFFDAA520)
				self.label.SetPackedFontColor(0xFFFFE082)
			else:
				self.bg.SetColor(0xE010141D)
				self.bTop.SetColor(0xFFD6CFCE)
				self.bLeft.SetColor(0xFFD6CFCE)
				self.bBot.SetColor(0xFF5A6270)
				self.bRight.SetColor(0xFF5A6270)
				self.label.SetPackedFontColor(0xFFFFFFFF)

		def OnMouseLeftButtonDown(self):
			if self.callback:
				self.callback()
			return True

	def ApplyMiniMapFrameTheme(wnd, width, height):
		"""Draws a non-blocking Brushed-Gold & Obsidian frame around a native window matching the MiniMap."""
		topRim = ui.Bar()
		topRim.SetParent(wnd)
		topRim.AddFlag("not_pick")
		topRim.SetPosition(0, 0)
		topRim.SetSize(width, 2)
		topRim.SetColor(0xFFDAA520)
		topRim.Show()

		botRim = ui.Bar()
		botRim.SetParent(wnd)
		botRim.AddFlag("not_pick")
		botRim.SetPosition(0, height - 2)
		botRim.SetSize(width, 2)
		botRim.SetColor(0xFF8B6914)
		botRim.Show()

		leftRim = ui.Bar()
		leftRim.SetParent(wnd)
		leftRim.AddFlag("not_pick")
		leftRim.SetPosition(0, 0)
		leftRim.SetSize(2, height)
		leftRim.SetColor(0xFFDAA520)
		leftRim.Show()

		rightRim = ui.Bar()
		rightRim.SetParent(wnd)
		rightRim.SetPosition(width - 2, 0)
		rightRim.AddFlag("not_pick")
		rightRim.SetSize(2, height)
		rightRim.SetColor(0xFF8B6914)
		rightRim.Show()
		wnd._mobileThemeRims = (topRim, botRim, leftRim, rightRim)

# =========================================================================
# SMART INVENTORY & SPECIAL STORAGE VNUM CLASSIFIERS + GREEN HIGHLIGHTER
# =========================================================================
_UPGRADE_EXCLUDED_VNUMS = set([
	30179, 30613, 71095, 71130, 71174, 71175, 71201, 72342, 76019,
	30324, 30325, 70407, 70408, 50926, 31147,
] + range(31160, 31172) + range(31180, 31192))

_UPGRADE_INCLUDED_VNUMS = set([
	51001, 70028, 70023, 70036, 70021, 27992, 27993, 27994,
] + range(90010, 90018))

_BOOK_STANDALONE_VNUMS = set([50600, 70037, 76044, 71094, 71001, 70102])


def IsSpecialUpgradeItem(vnum):
	if vnum <= 0 or vnum in _UPGRADE_EXCLUDED_VNUMS:
		return False
	if vnum in _UPGRADE_INCLUDED_VNUMS:
		return True
	try:
		item.SelectItem(vnum)
		return (item.GetItemType() == item.ITEM_TYPE_MATERIAL and item.GetItemSubType() == getattr(item, "MATERIAL_LEATHER", 0))
	except:
		return False


def IsSpecialBookItem(vnum):
	if vnum <= 0:
		return False
	if (50300 <= vnum <= 50343) or (50401 <= vnum <= 50421) or (50431 <= vnum <= 50451) or \
	   (50461 <= vnum <= 50481) or (50491 <= vnum <= 50535) or (50560 <= vnum <= 50576) or \
	   (55003 <= vnum <= 55007) or (55010 <= vnum <= 55038) or (50060 <= vnum <= 50062):
		return True
	return vnum in _BOOK_STANDALONE_VNUMS


def IsSpecialStoneItem(vnum):
	if vnum <= 0:
		return False
	if vnum == 50926 or (50601 <= vnum <= 50619) or (50641 <= vnum <= 50644):
		return True
	try:
		item.SelectItem(vnum)
		return (item.GetItemType() == item.ITEM_TYPE_METIN and item.GetItemSubType() == getattr(item, "METIN_NORMAL", 0))
	except:
		return False


def IsSpecialChestItem(vnum):
	if vnum <= 0:
		return False
	if (50187 <= vnum <= 50196) or vnum in (50212, 50213):
		return False
	if (25111 <= vnum <= 25113) or (54700 <= vnum <= 54705) or vnum in (27987, 31238):
		return True
	try:
		item.SelectItem(vnum)
		t = item.GetItemType()
		return t in (
			getattr(item, "ITEM_TYPE_TREASURE_BOX", 20),
			item.ITEM_TYPE_GIFTBOX,
			getattr(item, "ITEM_TYPE_TREASURE_KEY", 21),
		)
	except:
		return False


def GetSpecialStorageCategoryForVnum(vnum):
	"""Returns 0 (Upgrade), 1 (Book), 2 (Stone), 3 (Chest), or -1 if it only belongs to Main Inventory."""
	if IsSpecialUpgradeItem(vnum):
		return 0
	if IsSpecialBookItem(vnum):
		return 1
	if IsSpecialStoneItem(vnum):
		return 2
	if IsSpecialChestItem(vnum):
		return 3
	return -1


def CanItemGoToSpecialStorageCat(vnum, catIdx):
	if catIdx == 0:
		return IsSpecialUpgradeItem(vnum)
	elif catIdx == 1:
		return IsSpecialBookItem(vnum)
	elif catIdx == 2:
		return IsSpecialStoneItem(vnum)
	elif catIdx == 3:
		return IsSpecialChestItem(vnum)
	return False


class CostumeWindow(ui.ScriptWindow):

	def __init__(self, wndInventory):
		import exception

		if not app.ENABLE_COSTUME_SYSTEM:
			exception.Abort("What do you do?")
			return

		if not wndInventory:
			exception.Abort("wndInventory parameter must be set to InventoryWindow")
			return

		ui.ScriptWindow.__init__(self)

		self.isLoaded = 0
		self.wndInventory = wndInventory;
		if app.ENABLE_HIDE_COSTUME_SYSTEM:
			self.visibleButtonList = []
		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	@ui.WindowDestroy
	def Destroy(self):
		self.ClearDictionary()
		self.wndInventory = None

	def Show(self):
		self.__LoadWindow()
		self.RefreshCostumeSlot()

		ui.ScriptWindow.Show(self)
		if getattr(app, "ENABLE_OPENGL", 0) and self.wndInventory:
			sc = float(getattr(self.wndInventory, "_mobileRenderScale", 1.65))
			self._mobileRenderScale = sc
			self.wndInventory._InventoryWindow__EnsureMobileScaleEndHook(self, "_mobileRenderScale")
			anchorWnd = getattr(self.wndInventory, "wndMobileEquip", None) or self.wndInventory
			ax, ay = anchorWnd.GetGlobalPosition()
			scaledCostW = int(self.GetWidth() * sc)
			targetX = max(4, ax - scaledCostW - 4)
			self.SetPosition(targetX, max(46, ay))
		self.SetTop()

	def Close(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			try:
				import mobileInput
				mobileInput.SetWindowScale(self.hWnd, 1.0)
			except:
				pass
		self.Hide()

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/CostumeWindow.py")
		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.LoadObject")

		try:
			wndEquip = self.GetChild("CostumeSlot")
			if app.ENABLE_HIDE_COSTUME_SYSTEM:
				self.visibleButtonList.append(self.GetChild("BodyToolTipButton"))
				self.visibleButtonList.append(self.GetChild("HairToolTipButton"))
				self.visibleButtonList.append(self.GetChild("AcceToolTipButton"))
				self.visibleButtonList.append(self.GetChild("WeaponToolTipButton"))
			self.GetChild("TitleBar").SetCloseEvent(ui.__mem_func__(self.Close))

		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.BindObject")

		## Equipment
		wndEquip.SetOverInItemEvent(ui.__mem_func__(self.wndInventory.OverInItem))
		wndEquip.SetOverOutItemEvent(ui.__mem_func__(self.wndInventory.OverOutItem))
		wndEquip.SetUnselectItemSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndEquip.SetUseSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndEquip.SetSelectEmptySlotEvent(ui.__mem_func__(self.wndInventory.SelectEmptySlot))
		wndEquip.SetSelectItemSlotEvent(ui.__mem_func__(self.wndInventory.SelectItemSlot))

		self.wndEquip = wndEquip

	def RefreshCostumeSlot(self):
		if app.ENABLE_HIDE_COSTUME_SYSTEM:
			self.visibleButtonList[0].SetToggleUpEvent(ui.__mem_func__(self.VisibleCostume), 1, 0)
			self.visibleButtonList[1].SetToggleUpEvent(ui.__mem_func__(self.VisibleCostume), 2, 0)
			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				self.visibleButtonList[2].SetToggleUpEvent(ui.__mem_func__(self.VisibleCostume), 3, 0)
			if app.ENABLE_WEAPON_COSTUME_SYSTEM:
				self.visibleButtonList[3].SetToggleUpEvent(ui.__mem_func__(self.VisibleCostume), 4, 0)

			self.visibleButtonList[0].SetToggleDownEvent(ui.__mem_func__(self.VisibleCostume), 1, 1)
			self.visibleButtonList[1].SetToggleDownEvent(ui.__mem_func__(self.VisibleCostume), 2, 1)
			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				self.visibleButtonList[2].SetToggleDownEvent(ui.__mem_func__(self.VisibleCostume), 3, 1)
			if app.ENABLE_WEAPON_COSTUME_SYSTEM:
				self.visibleButtonList[3].SetToggleDownEvent(ui.__mem_func__(self.VisibleCostume), 4, 1)
		getItemVNum=player.GetItemIndex

		for i in xrange(item.COSTUME_SLOT_COUNT):
			slotNumber = item.COSTUME_SLOT_START + i
			self.wndEquip.SetItemSlot(slotNumber, getItemVNum(slotNumber), 0)
			if app.BL_TRANSMUTATION_SYSTEM:
				if not player.GetChangeLookVnum(player.EQUIPMENT, slotNumber) == 0:
					self.wndEquip.SetSlotCoverImage(slotNumber,"icon/item/ingame_convert_Mark.tga")
				else:
					self.wndEquip.EnableSlotCoverImage(slotNumber,False)
		if app.ENABLE_WEAPON_COSTUME_SYSTEM:
			self.wndEquip.SetItemSlot(item.COSTUME_SLOT_WEAPON, getItemVNum(item.COSTUME_SLOT_WEAPON), 0)
		if app.ENABLE_AURA_SYSTEM:
			self.wndEquip.SetItemSlot(item.COSTUME_SLOT_AURA, getItemVNum(item.COSTUME_SLOT_AURA), 0)
		self.wndEquip.RefreshSlot()
	if app.ENABLE_HIDE_COSTUME_SYSTEM:
		def RefreshVisibleCostume(self):
			body = constInfo.HIDDEN_BODY_COSTUME
			hair = constInfo.HIDDEN_HAIR_COSTUME
			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				acce = constInfo.HIDDEN_ACCE_COSTUME
			if app.ENABLE_WEAPON_COSTUME_SYSTEM:
				weapon = constInfo.HIDDEN_WEAPON_COSTUME

			if body == 1:
				self.visibleButtonList[0].SetToolTipText(localeInfo.SHOW_COSTUME)
				self.visibleButtonList[0].Down()
			else:
				self.visibleButtonList[0].SetToolTipText(localeInfo.HIDE_COSTUME)
				self.visibleButtonList[0].SetUp()

			if hair == 1:
				self.visibleButtonList[1].SetToolTipText(localeInfo.SHOW_COSTUME)
				self.visibleButtonList[1].Down()
			else:
				self.visibleButtonList[1].SetToolTipText(localeInfo.HIDE_COSTUME)
				self.visibleButtonList[1].SetUp()

			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				if acce == 1:
					self.visibleButtonList[2].SetToolTipText(localeInfo.SHOW_COSTUME)
					self.visibleButtonList[2].Down()
				else:
					self.visibleButtonList[2].SetToolTipText(localeInfo.HIDE_COSTUME)
					self.visibleButtonList[2].SetUp()

			if app.ENABLE_WEAPON_COSTUME_SYSTEM:
				if weapon == 1:
					self.visibleButtonList[3].SetToolTipText(localeInfo.SHOW_COSTUME)
					self.visibleButtonList[3].Down()
				else:
					self.visibleButtonList[3].SetToolTipText(localeInfo.HIDE_COSTUME)
					self.visibleButtonList[3].SetUp()

		def VisibleCostume(self, part, hidden):
			net.SendChatPacket("/hide_costume %d %d" % (part, hidden))

class BeltInventoryWindow(ui.ScriptWindow):

	def __init__(self, wndInventory):
		import exception

		if not app.ENABLE_NEW_EQUIPMENT_SYSTEM:
			exception.Abort("What do you do?")
			return

		if not wndInventory:
			exception.Abort("wndInventory parameter must be set to InventoryWindow")
			return

		ui.ScriptWindow.__init__(self)

		self.isLoaded = 0
		self.wndInventory = wndInventory

		self.wndBeltInventoryLayer = None
		self.wndBeltInventorySlot = None
		self.expandBtn = None
		self.minBtn = None

		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	@ui.WindowDestroy
	def Destroy(self):
		self.wndInventory = None

	def Show(self, openBeltSlot = False):
		if getattr(app, "ENABLE_OPENGL", 0):
			self.Hide()
			return
		self.__LoadWindow()
		self.RefreshSlot()

		ui.ScriptWindow.Show(self)

		if openBeltSlot:
			self.OpenInventory()
		else:
			self.CloseInventory()
		self.AdjustPositionAndSize()

	def Close(self):
		self.Hide()

	def IsOpeningInventory(self):
		if self.wndBeltInventoryLayer:
			return self.wndBeltInventoryLayer.IsShow()
		return False

	def OpenInventory(self):
		self.wndBeltInventoryLayer.Show()
		self.expandBtn.Hide()
		if getattr(app, "ENABLE_OPENGL", 0) or localeInfo.IsARABIC() == 0:
			self.AdjustPositionAndSize()

	def CloseInventory(self):
		self.wndBeltInventoryLayer.Hide()
		self.expandBtn.Show()
		if getattr(app, "ENABLE_OPENGL", 0) or localeInfo.IsARABIC() == 0:
			self.AdjustPositionAndSize()

	def GetBasePosition(self):
		if getattr(app, "ENABLE_OPENGL", 0) and self.wndInventory:
			eqWnd = getattr(self.wndInventory, "wndMobileEquip", None)
			sc = float(getattr(self.wndInventory, "_mobileRenderScale", 1.65))
			if eqWnd:
				ex, ey = eqWnd.GetGlobalPosition()
				return ex + int((172 - 148) * sc), ey + int(206 * sc)
			ix, iy = self.wndInventory.GetGlobalPosition()
			return ix - int(148 * sc), iy + int(206 * sc)
		x, y = self.wndInventory.GetGlobalPosition()
		return x - 148, y + 241

	def AdjustPositionAndSize(self):
		bx, by = self.GetBasePosition()

		if getattr(app, "ENABLE_OPENGL", 0):
			if self.IsOpeningInventory():
				self.SetPosition(bx, by)
				self.SetSize(self.ORIGINAL_WIDTH, self.GetHeight())
			else:
				self.SetPosition(bx + 138, by)
				self.SetSize(10, self.GetHeight())
			return

		if self.IsOpeningInventory():
			self.SetPosition(bx, by)
			self.SetSize(self.ORIGINAL_WIDTH, self.GetHeight())
		else:
			self.SetPosition(bx + 138, by)
			self.SetSize(10, self.GetHeight())

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/BeltInventoryWindow.py")
		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.LoadObject")

		try:
			self.ORIGINAL_WIDTH = self.GetWidth()
			wndBeltInventorySlot = self.GetChild("BeltInventorySlot")
			self.wndBeltInventoryLayer = self.GetChild("BeltInventoryLayer")
			self.expandBtn = self.GetChild("ExpandBtn")
			self.minBtn = self.GetChild("MinimizeBtn")

			self.expandBtn.SetEvent(ui.__mem_func__(self.OpenInventory))
			self.minBtn.SetEvent(ui.__mem_func__(self.CloseInventory))

			if localeInfo.IsARABIC() :
				self.expandBtn.SetPosition(self.expandBtn.GetWidth() - 2, 15)
				self.wndBeltInventoryLayer.SetPosition(self.wndBeltInventoryLayer.GetWidth() - 5, 0)
				self.minBtn.SetPosition(self.minBtn.GetWidth() + 3, 15)

			for i in xrange(item.BELT_INVENTORY_SLOT_COUNT):
				slotNumber = item.BELT_INVENTORY_SLOT_START + i
				wndBeltInventorySlot.SetCoverButton(slotNumber,	"d:/ymir work/ui/game/quest/slot_button_01.sub",\
												"d:/ymir work/ui/game/quest/slot_button_01.sub",\
												"d:/ymir work/ui/game/quest/slot_button_01.sub",\
												"d:/ymir work/ui/game/belt_inventory/slot_disabled.tga", False, False)

		except:
			import exception
			exception.Abort("CostumeWindow.LoadWindow.BindObject")

		## Equipment
		wndBeltInventorySlot.SetOverInItemEvent(ui.__mem_func__(self.wndInventory.OverInItem))
		wndBeltInventorySlot.SetOverOutItemEvent(ui.__mem_func__(self.wndInventory.OverOutItem))
		wndBeltInventorySlot.SetUnselectItemSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndBeltInventorySlot.SetUseSlotEvent(ui.__mem_func__(self.wndInventory.UseItemSlot))
		wndBeltInventorySlot.SetSelectEmptySlotEvent(ui.__mem_func__(self.wndInventory.SelectEmptySlot))
		wndBeltInventorySlot.SetSelectItemSlotEvent(ui.__mem_func__(self.wndInventory.SelectItemSlot))

		self.wndBeltInventorySlot = wndBeltInventorySlot

	def RefreshSlot(self):
		getItemVNum=player.GetItemIndex

		for i in xrange(item.BELT_INVENTORY_SLOT_COUNT):
			slotNumber = item.BELT_INVENTORY_SLOT_START + i
			self.wndBeltInventorySlot.SetItemSlot(slotNumber, getItemVNum(slotNumber), player.GetItemCount(slotNumber))
			self.wndBeltInventorySlot.SetAlwaysRenderCoverButton(slotNumber, True)

			avail = "0"

			if player.IsAvailableBeltInventoryCell(slotNumber):
				self.wndBeltInventorySlot.EnableCoverButton(slotNumber)
			else:
				self.wndBeltInventorySlot.DisableCoverButton(slotNumber)

		self.wndBeltInventorySlot.RefreshSlot()


class InventoryWindow(ui.ScriptWindow):

	USE_TYPE_TUPLE = ("USE_CLEAN_SOCKET", "USE_CHANGE_ATTRIBUTE", "USE_ADD_ATTRIBUTE", "USE_ADD_ATTRIBUTE2", "USE_ADD_ACCESSORY_SOCKET", "USE_PUT_INTO_ACCESSORY_SOCKET", "USE_PUT_INTO_BELT_SOCKET", "USE_PUT_INTO_RING_SOCKET", "USE_CHANGE_COSTUME_ATTR", "USE_RESET_COSTUME_ATTR")

	if app.ELEMENT_SPELL_WORLDARD:
		spell_elements = list(USE_TYPE_TUPLE)
		spell_elements.append("USE_ELEMENT_UPGRADE")
		spell_elements.append("USE_ELEMENT_DOWNGRADE")
		spell_elements.append("USE_ELEMENT_CHANGE")
		USE_TYPE_TUPLE = tuple(spell_elements)
	if app.ENABLE_AURA_SYSTEM:
		USE_TYPE_TUPLE += ("USE_PUT_INTO_AURA_SOCKET",)
	questionDialog = None
	tooltipItem = None
	wndCostume = None
	wndBelt = None
	dlgPickMoney = None
	interface = None
	if app.WJ_ENABLE_TRADABLE_ICON:
		bindWnds = []
	if app.ENABLE_CHEQUE_SYSTEM:
		dlgPickETC = None

	sellingSlotNumber = -1
	isLoaded = 0
	isOpenedCostumeWindowWhenClosingInventory = 0
	isOpenedBeltWindowWhenClosingInventory = 0

	if app.ENABLE_HIGHLIGHT_NEW_ITEM:
		liHighlightedItems = []

	def __init__(self):
		import constInfo
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			self.wndExpandedMoneyBar = None
			self.wndGem = None
		ui.ScriptWindow.__init__(self)
		constInfo.wndInventory = self
		self.isOpenedBeltWindowWhenClosingInventory = 0
		self.inventoryPageIndex = 0

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.wndAcceCombine = None
			self.wndAcceAbsorption = None

		self.mobileReady = False

		self.__LoadWindow()

	def __del__(self):
		ui.ScriptWindow.__del__(self)
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			self.wndExpandedMoneyBar = None
			self.wndGem = None

	def Show(self):
		self.__LoadWindow()

		ui.ScriptWindow.Show(self)

		if getattr(app, "ENABLE_OPENGL", 0):
			sc = 1.65
			if hasattr(constInfo, "LoadMobileUIConfig"):
				sc = float(constInfo.LoadMobileUIConfig().get("invenScale", 1.65))
			self._mobileRenderScale = self.__ClampMobileInvenScale(sc)
			self.__SetupMobileHorizontalLayout()
			self.ApplyMobileInventoryScale(self._mobileRenderScale)
			self.SetTop()
			if getattr(self, "wndMobileEquip", None):
				self.wndMobileEquip.SetTop()

		if getattr(app, "ENABLE_OPENGL", 0) and app.ENABLE_HIGHLIGHT_NEW_ITEM:
			seen = getattr(self, "_mobileSeenHighlights", None)
			if seen is None:
				self._mobileSeenHighlights = set()
				seen = self._mobileSeenHighlights
			if seen:
				for s in list(seen):
					if s in self.liHighlightedItems:
						self.liHighlightedItems.remove(s)
				seen.clear()
			for s in self.liHighlightedItems:
				seen.add(s)
			self.RefreshBagSlotWindow()

		if self.wndBelt:
			if getattr(app, "ENABLE_OPENGL", 0):
				self.wndBelt.Hide()
			else:
				self.wndBelt.Show(self.isOpenedBeltWindowWhenClosingInventory)
		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR and not getattr(app, "ENABLE_OPENGL", 0):
			if self.wndExpandedMoneyBar:
				self.wndExpandedMoneyBar.Show()
	def BindInterfaceClass(self, interface):
		self.interface = interface
		if app.ENABLE_WON_EXCHANGE_WINDOW and self.interface and self.wndChequeSlot:
			self.wndChequeSlot.SetEvent(ui.__mem_func__(self.__OnClickChequeSlot))

	def __OnClickChequeSlot(self):
		# Mobile (new look): no won exchange from the inventory; the quick access menu has it
		try:
			import uiMobileLook
			if uiMobileLook.IsNewLook():
				if mouseModule.mouseController.isAttached():
					mouseModule.mouseController.DeattachObject()
				return
		except Exception:
			pass
		if self.interface:
			self.interface.ToggleWonExchangeWindow()

	if app.WJ_ENABLE_TRADABLE_ICON:
		def BindWindow(self, wnd):
			self.bindWnds.append(wnd)

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()

			if app.ENABLE_EXTEND_INVEN_SYSTEM:
				if not localeInfo.IsARABIC():
					pyScrLoader.LoadScriptFile(self, "UIScript/InventoryWindowEx.py")
				else:
					pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "InventoryWindow.py")
			else:
				pyScrLoader.LoadScriptFile(self, "UIScript/InventoryWindow.py")
		except:
			import exception
			exception.Abort("InventoryWindow.LoadWindow.LoadObject")

		try:
			wndItem = self.GetChild("ItemSlot")
			#if app.ENABLE_OFFLINESHOP_SYSTEM:
				#self.OffButton = self.GetChild2("OffButton")
				#self.OffButton.SetEvent(ui.__mem_func__(self.ClickOfflineShopButton))
			#else:
				#self.GetChild2("OffButton").Hide()
			wndEquip = self.GetChild("EquipmentSlot")
			self.GetChild("TitleBar").SetCloseEvent(ui.__mem_func__(self.Close))
			self.wndMoney = self.GetChild("Money")
			self.wndMoneySlot = self.GetChild("Money_Slot")
			self.mallButton = self.GetChild2("MallButton")
			self.DSSButton = self.GetChild2("DSSButton")
			self.costumeButton = self.GetChild2("CostumeButton")

			#if app.ENABLE_SPECIAL_STORAGE:
			#	self.SpecialStorageButton = self.GetChild2("SpecialStorageButton")

			if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
				# Hide standard inventory slots since they are displayed on the external taskbar
				self.wndMoneyIcon = self.GetChild("Money_Icon")
				self.wndMoneySlot = self.GetChild("Money_Slot")
				self.wndMoneyIcon.Hide()
				self.wndMoneySlot.Hide()

				if app.ENABLE_CHEQUE_SYSTEM:
					self.wndCheque = self.GetChild("Cheque")
					self.wndChequeSlot = self.GetChild("Cheque_Slot")
					self.wndChequeIcon = self.GetChild("Cheque_Icon")
					self.wndChequeIcon.Hide()
					self.wndChequeSlot.Hide()

				if app.ENABLE_GEM_SYSTEM:
					wndGemIcon = self.GetChild2("Gem_Icon")
					if wndGemIcon:
						wndGemIcon.Hide()
					wndGemSlot = self.GetChild2("Gem_Slot")
					if wndGemSlot:
						wndGemSlot.Hide()

				# Shrink inventory window height for expanded taskbar
				height = self.GetHeight()
				width = self.GetWidth()
				self.SetSize(width, height - 22)
				self.GetChild("board").SetSize(width, height - 22)

			else:
				# Normal Inventory layout with hover tooltips
				self.wndMoneyIcon = self.GetChild("Money_Icon")
				self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 0)
				self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 0)

				if app.ENABLE_CHEQUE_SYSTEM:
					self.wndCheque = self.GetChild("Cheque")
					self.wndChequeSlot = self.GetChild("Cheque_Slot")
					self.wndChequeIcon = self.GetChild("Cheque_Icon")
					self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 1)
					self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 1)

				if app.ENABLE_GEM_SYSTEM:
					self.wndGemIcon = self.GetChild2("Gem_Icon")
					if self.wndGemIcon:
						self.wndGemIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 2)
						self.wndGemIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 2)

				self.toolTip = uiToolTip.ToolTip()
				self.toolTip.ClearToolTip()



				self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 0)
				self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 1)

				self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 0)
				self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 1)

				self.toolTip = uiToolTip.ToolTip()
				self.toolTip.ClearToolTip()


			self.inventoryTab = []
			for i in xrange(player.INVENTORY_PAGE_COUNT):
				self.inventoryTab.append(self.GetChild("Inventory_Tab_%02d" % (i+1)))

			self.equipmentTab = []
			if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
				self.wndExpandedMoneyBar = None
			self.equipmentTab.append(self.GetChild("Equipment_Tab_01"))
			self.equipmentTab.append(self.GetChild("Equipment_Tab_02"))
			if app.BL_TRANSMUTATION_SYSTEM:
				self.dlgQuestion = uiCommon.QuestionDialog2()
				self.dlgQuestion.Close()
				self.listHighlightedChangeLookSlot = []
			if app.ENABLE_SORT_INVEN:
				self.yenilebutton = self.GetChild2("YenileButton")
				self.yenilebutton.SetEvent(ui.__mem_func__(self.ClickYenileButton))
				self.tooltipI = uiToolTip.ToolTip()
				self.tooltipI.Hide()
				self.tooltipInfo = [self.tooltipI]*4
				self.InformationText = [localeInfo.YENILE_BUTTON_TITLE,
										localeInfo.YENILE_BUTTON,
										localeInfo.YENILE_BUTTON2,
										localeInfo.YENILE_BUTTON3
				]
				for i in xrange(len(self.tooltipInfo)):
					self.tooltipInfo[i].SetFollow(True)
					self.tooltipInfo[i].AlignHorizonalCenter()
					if i == 0:
						self.tooltipInfo[i].AppendTextLine(self.InformationText[i], 0xffffff00)
					else:
						self.tooltipInfo[i].AppendTextLine(self.InformationText[i])
					self.tooltipInfo[i].Hide()

			if self.costumeButton and not app.ENABLE_COSTUME_SYSTEM:
				self.costumeButton.Hide()
				self.costumeButton.Destroy()
				self.costumeButton = 0

			# Belt Inventory Window
			self.wndBelt = None

			if app.ENABLE_NEW_EQUIPMENT_SYSTEM:
				self.wndBelt = BeltInventoryWindow(self)

		except:
			import exception
			exception.Abort("InventoryWindow.LoadWindow.BindObject")

		## Item
		wndItem.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptySlot))
		wndItem.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectItemSlot))
		wndItem.SetUnselectItemSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndItem.SetUseSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndItem.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
		wndItem.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))

		## Equipment
		wndEquip.SetSelectEmptySlotEvent(ui.__mem_func__(self.SelectEmptySlot))
		wndEquip.SetSelectItemSlotEvent(ui.__mem_func__(self.SelectItemSlot))
		wndEquip.SetUnselectItemSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndEquip.SetUseSlotEvent(ui.__mem_func__(self.UseItemSlot))
		wndEquip.SetOverInItemEvent(ui.__mem_func__(self.OverInItem))
		wndEquip.SetOverOutItemEvent(ui.__mem_func__(self.OverOutItem))

		## PickMoneyDialog
		dlgPickMoney = uiPickMoney.PickMoneyDialog()
		dlgPickMoney.LoadDialog()
		dlgPickMoney.Hide()

		## PickETCDialog
		if app.ENABLE_CHEQUE_SYSTEM:
			dlgPickETC = uiPickETC.PickETCDialog()
			dlgPickETC.LoadDialog()
			dlgPickETC.Hide()

		## RefineDialog
		self.refineDialog = uiRefine.RefineDialog()
		self.refineDialog.Hide()

		## AttachMetinDialog
		if app.WJ_ENABLE_TRADABLE_ICON:  
			self.attachMetinDialog = uiAttachMetin.AttachMetinDialog(self)
			self.BindWindow(self.attachMetinDialog)
		else:
			self.attachMetinDialog = uiAttachMetin.AttachMetinDialog()
		self.attachMetinDialog.Hide()

		## MoneySlot
		if app.ENABLE_CHEQUE_SYSTEM:
			self.wndChequeSlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog), 1)
			self.wndMoneySlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog), 0)
		else:
			self.wndMoneySlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog))

		for i in xrange(player.INVENTORY_PAGE_COUNT):
			self.inventoryTab[i].SAFE_SetEvent(self.SetInventoryPage, i)
		self.inventoryTab[0].Down()

		self.equipmentTab[0].SAFE_SetEvent(self.SetEquipmentPage, 0)
		self.equipmentTab[1].SAFE_SetEvent(self.SetEquipmentPage, 1)
		self.equipmentTab[0].Down()
		self.equipmentTab[0].Hide()
		self.equipmentTab[1].Hide()

		self.wndItem = wndItem
		self.wndEquip = wndEquip
		self.dlgPickMoney = dlgPickMoney

		if app.ENABLE_CHEQUE_SYSTEM:
			self.dlgPickETC = dlgPickETC

		# MallButton
		if self.mallButton:
			self.mallButton.SetEvent(ui.__mem_func__(self.ClickMallButton))

		if self.DSSButton:
			self.DSSButton.SetEvent(ui.__mem_func__(self.ClickDSSButton))

		#if app.ENABLE_SPECIAL_STORAGE:
		#	if self.SpecialStorageButton:
		#		self.SpecialStorageButton.SetEvent(ui.__mem_func__(self.ClickSpecialStorage))

		# Costume Button
		if self.costumeButton:
			self.costumeButton.SetEvent(ui.__mem_func__(self.ClickCostumeButton))

		self.wndCostume = None

 		#####
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.listAttachedAcces = []

		## Refresh
		self.SetInventoryPage(0)
		self.SetEquipmentPage(0)
		self.RefreshItemSlot()
		self.RefreshStatus()

	@ui.WindowDestroy
	def Destroy(self):
		self.Hide()
		self.isLoaded = 0
		if getattr(constInfo, "wndInventory", None) is self:
			constInfo.wndInventory = None

		self.OnRender = None
		if getattr(self, "_mobileScaleEndChild", None):
			self._mobileScaleEndChild.OnRender = None
			self._mobileScaleEndChild.Hide()
			self._mobileScaleEndChild = None

		for tab in getattr(self, "inventoryTab", []):
			if tab:
				tab.SetEvent(None)
				tab.Hide()
		for tab in getattr(self, "equipmentTab", []):
			if tab:
				tab.SetEvent(None)
				tab.Hide()

		self.ClearDictionary()

		if self.dlgPickMoney:
			self.dlgPickMoney.Destroy()
			self.dlgPickMoney = 0

		if self.refineDialog:
			self.refineDialog.Destroy()
			self.refineDialog = 0

		if getattr(self, "_mobileDetachedGhost", None):
			self._mobileDetachedGhost.Hide()
			self._mobileDetachedGhost = None
		if getattr(self, "wndMobileEquip", None):
			self.wndMobileEquip.OnMoveWindow = None
			self.wndMobileEquip.OnRender = None
			if getattr(self.wndMobileEquip, "_mobileScaleEndChild", None):
				self.wndMobileEquip._mobileScaleEndChild.OnRender = None
				self.wndMobileEquip._mobileScaleEndChild.Hide()
				self.wndMobileEquip._mobileScaleEndChild = None
			self.wndMobileEquip.Hide()
			self.wndMobileEquip = None

		if app.ENABLE_CHEQUE_SYSTEM and self.dlgPickETC:
			self.dlgPickETC.Destroy()
			self.dlgPickETC = 0

		if self.attachMetinDialog:
			self.attachMetinDialog.Destroy()
			self.attachMetinDialog = 0

		self.tooltipItem = None
		self.wndItem = 0
		if app.ENABLE_OFFLINESHOP_SYSTEM:
			self.OffButton = None
		self.wndEquip = 0
		self.dlgPickMoney = 0
		self.wndMoney = 0
		self.wndMoneySlot = 0
		if app.ENABLE_CHEQUE_SYSTEM:
			self.wndCheque = 0
			self.wndChequeSlot = 0
			self.dlgPickETC = 0
		self.questionDialog = None
		self.mallButton = None
		self.DSSButton = None
		self.costumeButton = None
		self.wndDragonSoulRefine = None
		self.interface = None
		if app.ENABLE_SPECIAL_STORAGE:
			self.SpecialStorageButton = None
		if app.WJ_ENABLE_TRADABLE_ICON:
			self.bindWnds = []

		if self.wndCostume:
			self.wndCostume.Destroy()
			self.wndCostume = None

		if self.wndBelt:
			self.wndBelt.Destroy()
			self.wndBelt = None

		if app.BL_TRANSMUTATION_SYSTEM:
			self.dlgQuestion = None

		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			self.wndAcceCombine = None
			self.wndAcceAbsorption = None


		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyBar:
				self.wndExpandedMoneyBar.Destroy()
				self.wndExpandedMoneyBar = None

		self.inventoryTab = []
		self.equipmentTab = []

	def Hide(self):
		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS():
			self.OnCloseQuestionDialog()
			return
		if None != self.tooltipItem:
			self.tooltipItem.HideToolTip()

		if self.wndCostume:
			self.isOpenedCostumeWindowWhenClosingInventory = self.wndCostume.IsShow()
			self.wndCostume.Close()

		if self.wndBelt:
			self.isOpenedBeltWindowWhenClosingInventory = self.wndBelt.IsOpeningInventory()
			self.wndBelt.Close()

		if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
			if self.wndExpandedMoneyBar:
				self.wndExpandedMoneyBar.Close()

		if self.dlgPickMoney:
			self.dlgPickMoney.Close()

		if app.ENABLE_CHEQUE_SYSTEM:
			if self.dlgPickETC:
				self.dlgPickETC.Close()

		if getattr(app, "ENABLE_OPENGL", 0):
			try:
				import mobileInput
				mobileInput.SetWindowScale(self.hWnd, 1.0)
				if getattr(self, "wndMobileEquip", None):
					mobileInput.SetWindowScale(self.wndMobileEquip.hWnd, 1.0)
			except:
				pass
		if getattr(self, "wndMobileEquip", None):
			self.wndMobileEquip.Hide()
		wndMgr.Hide(self.hWnd)

	def Close(self):
		self.Hide()

	if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR:
		def SetExpandedMoneyBar(self, wndBar):
			self.wndExpandedMoneyBar = wndBar
			if self.wndExpandedMoneyBar:
				self.wndMoneySlot = self.wndExpandedMoneyBar.GetMoneySlot()
				self.wndMoney = self.wndExpandedMoneyBar.GetMoney()
				if app.ENABLE_CHEQUE_SYSTEM:
					## Yang Icon
					self.wndMoneyIcon = self.wndExpandedMoneyBar.GetMoneyIcon()
					if self.wndMoneyIcon:
						self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 0)
						self.wndMoneyIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 0)
					if self.wndMoneySlot:
						self.wndMoneySlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog), 0)
					## Cheque / Won Icon
					self.wndChequeIcon = self.wndExpandedMoneyBar.GetChequeIcon()
					if self.wndChequeIcon:
						self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 1)
						self.wndChequeIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 1)
					self.wndChequeSlot = self.wndExpandedMoneyBar.GetChequeSlot() 
					if self.wndChequeSlot:
						if app.ENABLE_WON_EXCHANGE_WINDOW and self.interface:
							self.wndChequeSlot.SetEvent(ui.__mem_func__(self.interface.ToggleWonExchangeWindow))
						else:
							self.wndChequeSlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog), 1)
					self.wndCheque = self.wndExpandedMoneyBar.GetCheque()
					## Gem Icon
					self.wndGemIcon = self.wndExpandedMoneyBar.GetGemIcon()
					if self.wndGemIcon:
						self.wndGemIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_in", 2)
						self.wndGemIcon.SetEvent(ui.__mem_func__(self.EventProgress), "mouse_over_out", 2)
					self.wndGem = self.wndExpandedMoneyBar.GetGem()
					self.toolTip = uiToolTip.ToolTip()
					self.toolTip.ClearToolTip()
				else:
					if self.wndMoneySlot:
						self.wndMoneySlot.SetEvent(ui.__mem_func__(self.OpenPickMoneyDialog))

	if app.ENABLE_SORT_INVEN:
		def ClickYenileButton(self):
			if app.IsPressed(app.DIK_LALT):
				net.SortInven(player.INVENTORY, 2)
			elif app.IsPressed(app.DIK_LCONTROL):
				net.SortInven(player.INVENTORY, 3)
			else:
				net.SortInven(player.INVENTORY, 1)

	if app.ENABLE_OFFLINESHOP_SYSTEM:
		def ClickOfflineShopButton(self):
			if self.interface:
				if self.interface.dlgOfflineShopPanel:
					if self.interface.dlgOfflineShopPanel.IsShow():
						self.interface.dlgOfflineShopPanel.CloseReal()
						return
				if self.interface.offlineShopBuilder:
					if self.interface.offlineShopBuilder.IsShow():
						self.interface.offlineShopBuilder.CloseReal()
						return
				net.SendOfflineShopButton()

	def OnUpdate(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			self.__UpdateMobilePressAndHoldDetach()
			return
		if app.ENABLE_SORT_INVEN and self.tooltipInfo:
			for i in xrange(len(self.tooltipInfo)):
				if self.yenilebutton and self.yenilebutton.IsIn():
					self.tooltipInfo[i].Show()
				else:
					self.tooltipInfo[i].Hide()

	def __UpdateMobilePressAndHoldDetach(self):
		"""1-Tap shows tooltip; holding finger >= 180ms or dragging >= 10px detaches item onto native Metin2 mouseController!"""
		try:
			import mobileInput
			touchDown = bool(mobileInput.IsUiTouchDown())
		except:
			touchDown = False

		pend = getattr(self, "_mobilePendingHoldSlot", None)
		if pend:
			if not touchDown:
				# Finger released quickly -> It was a 1-Click Tap! Keep Tooltip open and do NOT detach.
				self._mobilePendingHoldSlot = None
			else:
				mx, my = wndMgr.GetMousePosition()
				dx = mx - pend["x"]
				dy = my - pend["y"]
				heldTime = app.GetTime() - pend["time"]
				if heldTime >= 0.15 or (dx * dx + dy * dy) >= 64:
					# Finger held or dragged -> Detach using NATIVE Metin2 mouseController!
					gSlot = pend["slot"]
					vnum = pend["vnum"]
					cnt = pend["count"]
					self._mobilePendingHoldSlot = None
					self._mobileDetachTime = app.GetTime()
					if self.tooltipItem:
						self.tooltipItem.HideToolTip()
					mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_INVENTORY, gSlot, vnum, cnt)
					usable = self.__IsUsableItemToItem(vnum, gSlot)
					self.wndItem.SetUseMode(usable)
					if getattr(self, "wndEquip", None):
						self.wndEquip.SetUseMode(usable)
					snd.PlaySound("sound/ui/pick.wav")

	def __ClampMobileInvenScale(self, scale):
		sh = max(720, wndMgr.GetScreenHeight())
		compactH = 352 if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR else 386
		maxFitScale = float(sh - 24) / float(compactH)
		return max(0.85, min(maxFitScale, float(scale)))

	def __GetMobileEquipGap(self):
		sc = float(getattr(self, "_mobileRenderScale", 1.65))
		return int(174.0 * sc + 0.5)

	def __SetLocalPosRTL(self, widget, parent, targetX, targetY):
		if not widget or not parent:
			return
		widget.SetPosition(targetX, targetY)
		actualX = widget.GetGlobalPosition()[0] - parent.GetGlobalPosition()[0]
		if abs(actualX - targetX) > 2:
			widget.SetPosition(targetX + (actualX - targetX), targetY)

	def __SetupMobileHorizontalLayout(self):
		board = self.GetChild2("board") or self
		if not getattr(self, "mobileHorizReady", False):
			self.mobileHorizReady = True

			natW = 176
			compactH = 352 if constInfo.ENABLE_EXPANDED_MONEY_TASKBAR else 386
			if self.__WantRoyalInventoryBar():
				# room for the row of buttons under the slots (sort, equipment)
				self._royalBarY = compactH - 2
				compactH += 28
			self.SetSize(natW, compactH)
			if board is not self:
				board.SetSize(natW, compactH)

			origAr = getattr(localeInfo, "IsARABIC", None)
			try:
				if origAr:
					localeInfo.IsARABIC = lambda: False
				eqWnd = ui.ScriptWindow()
				eqWnd.SetWindowName("MobileEquipWindow")
				eqWnd.AddFlag("movable")
				eqWnd.AddFlag("float")
				eqWnd.SetSize(172, 204)

				eqBoard = ui.Board()
				eqBoard.SetParent(eqWnd)
				eqBoard.AddFlag("attach")
				eqBoard.SetPosition(0, 0)
				eqBoard.SetSize(172, 204)
				eqBoard.Show()
				eqWnd.eqBoard = eqBoard
			finally:
				if origAr:
					localeInfo.IsARABIC = origAr

			def _OnMoveEquipWnd(ex, ey):
				if getattr(self, "_syncingMobileEquipPos", False):
					return
				self._syncingMobileEquipPos = True
				gap = self.__GetMobileEquipGap()
				self.SetPosition(ex + gap, ey)
				self.__AlignMobileChildren(board)
				if self.wndBelt:
					self.wndBelt.AdjustPositionAndSize()
				if self.interface and getattr(self.interface, "wndSpecialStorage", None) and self.interface.wndSpecialStorage.IsShow():
					self.interface.wndSpecialStorage.AdjustPosition()
				self._syncingMobileEquipPos = False

			eqWnd.OnMoveWindow = _OnMoveEquipWnd
			self.wndMobileEquip = eqWnd

		if not getattr(self, "_mobilePosInitialized", False):
			self._mobilePosInitialized = True
			sw = wndMgr.GetScreenWidth()
			sh = wndMgr.GetScreenHeight()
			sc = float(getattr(self, "_mobileRenderScale", 1.65))
			scaledW = int(self.GetWidth() * sc)
			scaledH = int(self.GetHeight() * sc)
			posX = max(320, sw - scaledW - 148)
			posY = max(12, (sh - scaledH) / 2)
			self.SetPosition(posX, posY)

		if getattr(self, "wndMobileEquip", None):
			ix, iy = self.GetGlobalPosition()
			gap = self.__GetMobileEquipGap()
			self._syncingMobileEquipPos = True
			self.wndMobileEquip.SetPosition(max(4, ix - gap), iy)
			self._syncingMobileEquipPos = False
			if self.IsShow() and not getattr(self, "_mobileEquipHidden", False):
				self.wndMobileEquip.Show()
				self.wndMobileEquip.SetTop()
			else:
				self.wndMobileEquip.Hide()

		self.__AlignMobileChildren(board)

		if self.wndBelt and self.IsShow():
			self.wndBelt.AdjustPositionAndSize()

	def __AlignMobileChildren(self, board):
		eqBase = self.GetChild2("Equipment_Base")
		if eqBase and getattr(self, "wndMobileEquip", None):
			eqBoard = self.wndMobileEquip.eqBoard
			eqBoard.SetPosition(0, 0)
			firstReparent = (getattr(eqBase, "_mobileReparented", False) is False)
			if firstReparent:
				eqBase._mobileReparented = True
				eqBase.SetParent(eqBoard)
			self.__SetLocalPosRTL(eqBase, eqBoard, 10, 10)
			eqBase.Show()

			if firstReparent:
				eqBase.OnMouseLeftButtonDown = ui.__mem_func__(self.__OnDropItemOnMobileEquipWindow)
				eqBoard.OnMouseLeftButtonDown = ui.__mem_func__(self.__OnDropItemOnMobileEquipWindow)
				# Refresh C++ hit-rects for eqBase's new Y=10 offset ONCE while keeping PythonScriptLoader's exact RTL positions
				for w in (self.wndEquip, self.costumeButton, self.DSSButton, self.mallButton):
					if w:
						lx, ly = w.GetLocalPosition()
						w.SetPosition(lx, ly + 1)
						w.SetPosition(lx, ly)
			for btn in (self.costumeButton, self.DSSButton, self.mallButton):
				if btn:
					btn.SetTop()

		# Original Inventory_Tab_01..05 radio buttons across top of Bag Board
		tabCount = max(1, len(self.inventoryTab))
		tabStep = 31 if tabCount <= 5 else (155 / tabCount)
		for i, tab in enumerate(self.inventoryTab):
			self.__SetLocalPosRTL(tab, board, 10 + i * tabStep, 33)
			tab.Show()

		# Original 5x9 ItemSlot grid inside Bag Board
		if self.wndItem:
			self.__SetLocalPosRTL(self.wndItem, board, 8, 56)

		self.__SetupRoyalInventoryBar(board)

		if getattr(self, "_mobileScaleEndChild", None):
			self._mobileScaleEndChild.SetTop()
		if getattr(self, "wndMobileEquip", None) and getattr(self.wndMobileEquip, "_mobileScaleEndChild", None):
			self.wndMobileEquip._mobileScaleEndChild.SetTop()

	def __WantRoyalInventoryBar(self):
		# Mobile new look only (the classic option and PC keep the original layout).
		want = getattr(self, "_royalBarWanted", None)
		if want is None:
			want = False
			try:
				import uiMobileLook
				want = bool(uiMobileLook.IsNewLook()) and bool(app.IsExistFile("mobileui/royal/inv/btn_sort_01.tga"))
			except Exception:
				want = False
			self._royalBarWanted = want
		return want

	def __SetupRoyalInventoryBar(self, board):
		# Title over the full width, and under the slots a row with the sort button and a button that
		# shows / hides the equipment window.
		if not self.__WantRoyalInventoryBar() or not getattr(self, "_royalBarY", 0):
			return
		try:
			if not getattr(self, "_royalBarReady", False):
				self._royalBarReady = True
				self._royalBarOk = False
				title = self.GetChild2("TitleBar")
				if not title:
					return
				sortBtn = getattr(self, "yenilebutton", None)
				if sortBtn:
					sortBtn.SetParent(board)
					sortBtn.SetUpVisual("mobileui/royal/inv/btn_sort_01.tga")
					sortBtn.SetOverVisual("mobileui/royal/inv/btn_sort_02.tga")
					sortBtn.SetDownVisual("mobileui/royal/inv/btn_sort_03.tga")
					sortBtn.Show()
				frame = self.GetChild2("YenileButtonn")
				if frame:
					frame.Hide()
				title.SetWidth(160)
				titleName = self.GetChild2("TitleName")
				if titleName:
					titleName.SetPosition(80, 3)
				eqBtn = ui.Button()
				eqBtn.SetParent(board)
				eqBtn.SetUpVisual("mobileui/royal/inv/btn_equip_01.tga")
				eqBtn.SetOverVisual("mobileui/royal/inv/btn_equip_02.tga")
				eqBtn.SetDownVisual("mobileui/royal/inv/btn_equip_03.tga")
				eqBtn.SetEvent(ui.__mem_func__(self.__OnClickMobileEquipToggle))
				eqBtn.Show()
				self._royalTitle = title
				self._royalSortBtn = sortBtn
				self._royalEquipBtn = eqBtn
				self._royalBarOk = True
			if not getattr(self, "_royalBarOk", False):
				return
			y = int(self._royalBarY)
			self.__SetLocalPosRTL(self._royalTitle, board, 8, 7)
			x = 176 - 8 - 28
			if self._royalSortBtn:
				self.__SetLocalPosRTL(self._royalSortBtn, board, x, y)
				self._royalSortBtn.SetTop()
				x -= 32
			self.__SetLocalPosRTL(self._royalEquipBtn, board, x, y)
			self._royalEquipBtn.SetTop()
		except Exception:
			pass

	def __OnClickMobileEquipToggle(self):
		self._mobileEquipHidden = not getattr(self, "_mobileEquipHidden", False)
		wnd = getattr(self, "wndMobileEquip", None)
		if not wnd:
			return
		if self._mobileEquipHidden:
			wnd.Hide()
		else:
			wnd.Show()
			wnd.SetTop()

	def __OnDropItemOnMobileEquipWindow(self):
		if mouseModule.mouseController.isAttached():
			attachedSlotType = mouseModule.mouseController.GetAttachedType()
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			if player.SLOT_TYPE_INVENTORY == attachedSlotType and not player.IsEquipmentSlot(attachedSlotPos):
				self.__UseItem(attachedSlotPos)
				mouseModule.mouseController.DeattachObject()
				self.wndItem.SetUseMode(False)
				if self.tooltipItem:
					self.tooltipItem.HideToolTip()
				return True
		return False

	def __EnsureMobileScaleEndHook(self, wnd, scaleAttr):
		if not getattr(wnd, "_mobileScaleEndChild", None):
			endChild = ui.Window()
			endChild.SetParent(wnd)
			endChild.AddFlag("not_pick")
			endChild.AddFlag("float")
			endChild.SetSize(1, 1)
			endChild.SetPosition(0, 0)
			def _OnEndScale():
				try:
					import mobileInput
					mobileInput.EndWindowScale()
				except:
					pass
			endChild.OnRender = _OnEndScale
			endChild.Show()
			endChild.SetTop()
			wnd._mobileScaleEndChild = endChild

			def _OnBeginScale():
				sc = float(getattr(wnd, scaleAttr, 1.0))
				try:
					import mobileInput
					gx, gy = wnd.GetGlobalPosition()
					try:
						mobileInput.SetWindowScale(wnd.hWnd, int(gx), int(gy), int(wnd.GetWidth()), int(wnd.GetHeight()), sc)
					except:
						mobileInput.SetWindowScale(wnd.hWnd, sc)
					if abs(sc - 1.0) > 0.01:
						mobileInput.BeginWindowScale(int(gx), int(gy), sc)
				except:
					pass
			wnd.OnRender = _OnBeginScale
		else:
			wnd._mobileScaleEndChild.SetTop()

	def ApplyMobileInventoryScale(self, scale=1.65):
		if not getattr(app, "ENABLE_OPENGL", 0):
			return
		sc = self.__ClampMobileInvenScale(scale)
		self._mobileRenderScale = sc
		if hasattr(constInfo, "MOBILE_UI_CFG") and isinstance(constInfo.MOBILE_UI_CFG, dict):
			constInfo.MOBILE_UI_CFG["invenScale"] = round(float(sc), 2)
		if not self.IsShow():
			if getattr(self, "wndMobileEquip", None):
				self.wndMobileEquip.Hide()
			return
		self.__SetupMobileHorizontalLayout()
		self.__EnsureMobileScaleEndHook(self, "_mobileRenderScale")
		try:
			import mobileInput
			mobileInput.SetWindowScale(self.hWnd, sc)
		except:
			pass
		if getattr(self, "wndMobileEquip", None):
			self.wndMobileEquip._mobileRenderScale = sc
			self.__EnsureMobileScaleEndHook(self.wndMobileEquip, "_mobileRenderScale")
			ix, iy = self.GetGlobalPosition()
			gap = self.__GetMobileEquipGap()
			self._syncingMobileEquipPos = True
			self.wndMobileEquip.SetPosition(max(4, ix - gap), iy)
			self._syncingMobileEquipPos = False
			try:
				import mobileInput
				mobileInput.SetWindowScale(self.wndMobileEquip.hWnd, sc)
			except:
				pass
		board = self.GetChild2("board") or self
		self.__AlignMobileChildren(board)
		if self.wndBelt and self.IsShow():
			self.wndBelt.AdjustPositionAndSize()
		if self.interface and getattr(self.interface, "wndSpecialStorage", None) and self.interface.wndSpecialStorage.IsShow():
			self.interface.wndSpecialStorage.AdjustPosition()

	def __OnMobileToggleSpecialStorage(self):
		if self.interface and hasattr(self.interface, "ToggleSpecialStorageWindow"):
			self.interface.ToggleSpecialStorageWindow()

	def MobileDirectUseGlobalSlot(self, globalSlotPos):
		isEquip = (player.IsEquipmentSlot(globalSlotPos) or player.IsCostumeSlot(globalSlotPos))
		if isEquip:
			self.__SendUseItemPacket(globalSlotPos)
			mouseModule.mouseController.DeattachObject()
			if self.tooltipItem:
				self.tooltipItem.HideToolTip()
			return
		if self.interface and getattr(self.interface, "wndSafebox", None) and self.interface.wndSafebox.IsShow() and not isEquip:
			self.__MoveItemToSafebox(globalSlotPos)
			return
		if app.ENABLE_IKASHOP_RENEWAL and not isEquip:
			board = ikashop.GetBusinessBoard()
			if board:
				item.SelectItem(player.GetItemIndex(player.INVENTORY, globalSlotPos))
				if not item.IsAntiFlag(item.ANTIFLAG_GIVE) and not item.IsAntiFlag(item.ANTIFLAG_MYSHOP):
					if board.IsCreatingAuction():
						ikashop.AddItemOnAuction(player.INVENTORY, globalSlotPos)
						return
					elif board.IsShow():
						ikashop.AddItemOnShop(player.INVENTORY, globalSlotPos)
						return
		if app.ENABLE_DRAGON_SOUL_SYSTEM and getattr(self, "wndDragonSoulRefine", None) and self.wndDragonSoulRefine.IsShow() and not isEquip:
			self.wndDragonSoulRefine.AutoSetItem((player.INVENTORY, globalSlotPos), 1)
			return
		if app.ENABLE_ACCE_COSTUME_SYSTEM and self.isShowAcceWindow() and not isEquip:
			acce.Add(player.INVENTORY, globalSlotPos, 255)
			return
		self.__UseItem(globalSlotPos)
		mouseModule.mouseController.DeattachObject()
		self.OverOutItem()

	def MobileOpenSplitGlobalSlot(self, globalSlotPos):
		itemCount = player.GetItemCount(globalSlotPos)
		if itemCount <= 1:
			return
		if app.ENABLE_CHEQUE_SYSTEM and self.dlgPickETC:
			self.dlgPickETC.SetTitleName(localeInfo.PICK_ITEM_TITLE)
			self.dlgPickETC.SetAcceptEvent(ui.__mem_func__(self.OnPickItem))
			self.dlgPickETC.Open(itemCount)
			self.dlgPickETC.itemGlobalSlotIndex = globalSlotPos
		elif self.dlgPickMoney:
			self.dlgPickMoney.SetTitleName(localeInfo.PICK_ITEM_TITLE)
			self.dlgPickMoney.SetAcceptEvent(ui.__mem_func__(self.OnPickItem))
			self.dlgPickMoney.Open(itemCount)
			self.dlgPickMoney.itemGlobalSlotIndex = globalSlotPos

	def SetInventoryPage(self, page):
		self.inventoryPageIndex = page
		for i in xrange(player.INVENTORY_PAGE_COUNT):
			if i!=page:
				self.inventoryTab[i].SetUp()
		self.RefreshBagSlotWindow()

	def SetEquipmentPage(self, page):
		self.equipmentPageIndex = page
		self.equipmentTab[1-page].SetUp()
		self.RefreshEquipSlotWindow()

	def ClickMallButton(self):
		print "click_mall_button"
		net.SendChatPacket("/click_mall")

	# DSSButton
	def ClickDSSButton(self):
		print "click_dss_button"
		self.interface.ToggleDragonSoulWindow()

	def ClickCostumeButton(self):
		print "Click Costume Button"
		if self.wndCostume:
			if self.wndCostume.IsShow():
				self.wndCostume.Hide()
			else:
				self.wndCostume.Show()
		else:
			self.wndCostume = CostumeWindow(self)
			self.wndCostume.Show()

	def OpenPickMoneyDialog(self, focus_idx = 0):
		if mouseModule.mouseController.isAttached():
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			if player.SLOT_TYPE_SAFEBOX == mouseModule.mouseController.GetAttachedType():
				if player.ITEM_MONEY == mouseModule.mouseController.GetAttachedItemIndex():
					net.SendSafeboxWithdrawMoneyPacket(mouseModule.mouseController.GetAttachedItemCount())
					snd.PlaySound("sound/ui/money.wav")

			mouseModule.mouseController.DeattachObject()

		else:
			# Mobile (new look): no amount dialog from the inventory; the quick access menu has it
			try:
				import uiMobileLook
				if uiMobileLook.IsNewLook():
					return
			except Exception:
				pass
			curMoney = player.GetElk()
			if app.ENABLE_CHEQUE_SYSTEM:
				curCheque = player.GetCheque()
				if curMoney <= 0 and curCheque <= 0:
					return
			else:
				curCheque = 1 # default money value
				if curMoney <= 0:
					return

			self.dlgPickMoney.SetTitleName(localeInfo.PICK_MONEY_TITLE)
			self.dlgPickMoney.SetAcceptEvent(ui.__mem_func__(self.OnPickMoney))
			self.dlgPickMoney.Open(curMoney, curCheque)
			if app.ENABLE_CHEQUE_SYSTEM:
				if focus_idx==0:
					self.dlgPickMoney.SetMaxCheque(3)
					self.dlgPickMoney.SetMax(9)
				else:
					self.dlgPickMoney.SetMax(9)
					self.dlgPickMoney.SetMaxCheque(3)
				self.dlgPickMoney.SetFocus(focus_idx)
			else:
				self.dlgPickMoney.SetMax(9)

	def OnPickMoney(self, money, cheque=0):
		mouseModule.mouseController.AttachMoney(self, player.SLOT_TYPE_INVENTORY, money, cheque)

	def OnPickItem(self, count):
		if app.ENABLE_CHEQUE_SYSTEM:
			itemSlotIndex = self.dlgPickETC.itemGlobalSlotIndex
		else:
			itemSlotIndex = self.dlgPickMoney.itemGlobalSlotIndex
		selectedItemVNum = player.GetItemIndex(itemSlotIndex)
		mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_INVENTORY, itemSlotIndex, selectedItemVNum, count)

	def __InventoryLocalSlotPosToGlobalSlotPos(self, local):
		if player.IsEquipmentSlot(local) or player.IsCostumeSlot(local) or (app.ENABLE_NEW_EQUIPMENT_SYSTEM and player.IsBeltInventorySlot(local)):
			return local

		return self.inventoryPageIndex*player.INVENTORY_PAGE_SIZE + local

	def GetInventoryPageIndex(self):
		return self.inventoryPageIndex

	if app.WJ_ENABLE_TRADABLE_ICON:
		def RefreshMarkSlots(self, localIndex=None):
			if not self.interface:
				return

			import constInfo
			import wndMgr
			onTopWnd = self.interface.GetOnTopWindow()

			if app.ENABLE_IKASHOP_RENEWAL:
				board = ikashop.GetBusinessBoard()
				if not board or not board.IsShow():
					if onTopWnd == player.ON_TOP_WND_PRIVATE_SHOP:
						onTopWnd = player.ON_TOP_WND_NONE

			if localIndex is not None:
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(localIndex)
				
				if hasattr(constInfo, "pet_feed_items") and slotNumber in constInfo.pet_feed_items:
					self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					return

				if onTopWnd == player.ON_TOP_WND_NONE:
					self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SELL):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_EXCHANGE:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_GIVE):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_PRIVATE_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ITEM_ANTIFLAG_MYSHOP):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif onTopWnd == player.ON_TOP_WND_SAFEBOX:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SAFEBOX):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif app.BL_MOVE_COSTUME_ATTR and onTopWnd == player.ON_TOP_WND_ITEM_COMB:
					if self.interface.MarkUnusableInvenSlotMoveCostumeAttr(onTopWnd, slotNumber):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)

				elif app.BL_MAILBOX and onTopWnd == player.ON_TOP_WND_MAILBOX:
					if self.interface.MarkUnusableDSInvenSlotOnTopWnd(onTopWnd, slotNumber, player.INVENTORY):
						self.wndItem.SetUnusableSlotOnTopWnd(localIndex)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(localIndex)
				return

			for i in xrange(player.INVENTORY_PAGE_SIZE):
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)

				if hasattr(constInfo, "pet_feed_items") and slotNumber in constInfo.pet_feed_items:
					self.wndItem.SetUnusableSlotOnTopWnd(i)
					continue

				if onTopWnd == player.ON_TOP_WND_NONE:
					self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SELL):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_EXCHANGE:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_GIVE):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_PRIVATE_SHOP:
					if player.IsAntiFlagBySlot(slotNumber, item.ITEM_ANTIFLAG_MYSHOP):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif onTopWnd == player.ON_TOP_WND_SAFEBOX:
					if player.IsAntiFlagBySlot(slotNumber, item.ANTIFLAG_SAFEBOX):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif app.BL_MOVE_COSTUME_ATTR and onTopWnd == player.ON_TOP_WND_ITEM_COMB:
					if self.interface.MarkUnusableInvenSlotMoveCostumeAttr(onTopWnd, slotNumber):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

				elif app.BL_MAILBOX and onTopWnd == player.ON_TOP_WND_MAILBOX:
					if self.interface.MarkUnusableDSInvenSlotOnTopWnd(onTopWnd, slotNumber, player.INVENTORY):
						self.wndItem.SetUnusableSlotOnTopWnd(i)
					else:
						self.wndItem.SetUsableSlotOnTopWnd(i)

			if hasattr(self, "wndItem") and hasattr(self.wndItem, "hWnd"):
				wndMgr.RefreshSlot(self.wndItem.hWnd)

	def RefreshBagSlotWindow(self):
		getItemVNum = player.GetItemIndex
		getItemCount = player.GetItemCount
		setItemVNum = self.wndItem.SetItemSlot

		attached_acce_slots = []
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			for j in xrange(acce.WINDOW_MAX_MATERIALS):
				isHere, iCell = acce.GetAttachedItem(j)
				if isHere:
					attached_acce_slots.append(iCell)

		for i in xrange(player.INVENTORY_PAGE_SIZE):
			slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)

			itemCount = getItemCount(slotNumber)
			if 0 == itemCount:
				self.wndItem.ClearSlot(i)
				continue
			elif 1 == itemCount:
				itemCount = 0

			itemVnum = getItemVNum(slotNumber)
			setItemVNum(i, itemVnum, itemCount)

			if constInfo.IS_AUTO_POTION(itemVnum):
				metinSocket = [player.GetItemMetinSocket(slotNumber, j) for j in xrange(player.METIN_SOCKET_MAX_NUM)]
				isActivated = 0 != metinSocket[0]

				if isActivated:
					self.wndItem.ActivateSlot(i)
					potionType = 0
					if constInfo.IS_AUTO_POTION_HP(itemVnum):
						potionType = player.AUTO_POTION_TYPE_HP
					elif constInfo.IS_AUTO_POTION_SP(itemVnum):
						potionType = player.AUTO_POTION_TYPE_SP

					usedAmount = int(metinSocket[1])
					totalAmount = int(metinSocket[2])
					player.SetAutoPotionInfo(potionType, isActivated, (totalAmount - usedAmount), totalAmount, self.__InventoryLocalSlotPosToGlobalSlotPos(i))
				else:
					self.wndItem.DeactivateSlot(i)

			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				slotNumberChecked = 0
				if not constInfo.IS_AUTO_POTION(itemVnum):
					if app.ENABLE_HIGHLIGHT_NEW_ITEM:
						if not slotNumber in self.liHighlightedItems:
							self.wndItem.DeactivateSlot(i)
					else:
						self.wndItem.DeactivateSlot(i)

				if slotNumber in attached_acce_slots:
					self.wndItem.ActivateSlot(i, (36.00 / 255.0), (222.00 / 255.0), (3.00 / 255.0), 1.0)
					if not slotNumber in self.listAttachedAcces:
						self.listAttachedAcces.append(slotNumber)
					slotNumberChecked = 1
				else:
					if slotNumber in self.listAttachedAcces and not slotNumberChecked:
						self.wndItem.DeactivateSlot(i)
						self.listAttachedAcces.remove(slotNumber)

			elif app.ENABLE_HIGHLIGHT_NEW_ITEM and not constInfo.IS_AUTO_POTION(itemVnum):
				if not slotNumber in self.liHighlightedItems:
					self.wndItem.DeactivateSlot(i)

			if constInfo.ENABLE_ACTIVE_PET_SEAL_EFFECT and constInfo.IS_PET_SEAL(itemVnum):
				metinSocket = [player.GetItemMetinSocket(slotNumber, j) for j in xrange(player.METIN_SOCKET_MAX_NUM)]
				isActivated = 0 != metinSocket[2]
				if isActivated:
					self.wndItem.ActivateSlot(i)
				else:
					self.wndItem.DeactivateSlot(i)
			
			if app.BL_TRANSMUTATION_SYSTEM:
				if not player.GetChangeLookVnum(player.INVENTORY, slotNumber) == 0:
					self.wndItem.SetSlotCoverImage(i, "icon/item/ingame_convert_Mark.tga")
				else:
					self.wndItem.EnableSlotCoverImage(i, False)
		
		self.wndItem.RefreshSlot()
		
		if app.ENABLE_HIGHLIGHT_NEW_ITEM:
			self.__RefreshHighlights()

		if self.wndBelt:
			self.wndBelt.RefreshSlot()

		if app.WJ_ENABLE_TRADABLE_ICON:
			self.RefreshMarkSlots()
			map(lambda wnd: wnd.RefreshLockedSlot(), self.bindWnds)


	if app.ENABLE_HIGHLIGHT_NEW_ITEM:
		def HighlightSlot(self, slot):
			if not slot in self.liHighlightedItems:
				self.liHighlightedItems.append(slot)
			if getattr(app, "ENABLE_OPENGL", 0) and self.IsShow():
				if not hasattr(self, "_mobileSeenHighlights"):
					self._mobileSeenHighlights = set()
				self._mobileSeenHighlights.add(slot)

		def __RefreshHighlights(self):
			for i in xrange(player.INVENTORY_PAGE_SIZE):
				slotNumber = self.__InventoryLocalSlotPosToGlobalSlotPos(i)
				if slotNumber in self.liHighlightedItems:
					self.wndItem.ActivateSlot(i)


	def SetItemSlotVnum(self, slotNumber):
		getItemVNum=player.GetItemIndex
		getItemCount=player.GetItemCount
		setItemVNum=self.wndEquip.SetItemSlot
		itemCount = getItemCount(slotNumber)
		if itemCount <= 1:
			itemCount = 0
		setItemVNum(slotNumber, getItemVNum(slotNumber), itemCount)
		if app.BL_TRANSMUTATION_SYSTEM:
			if not player.GetChangeLookVnum(player.EQUIPMENT, slotNumber) == 0:
				self.wndEquip.SetSlotCoverImage(slotNumber,"icon/item/ingame_convert_Mark.tga")
			else:
				self.wndEquip.EnableSlotCoverImage(slotNumber,False)
		return

	def RefreshEquipSlotWindow(self):
		SetItemSlotVnum = self.SetItemSlotVnum
		for i in xrange(player.EQUIPMENT_PAGE_COUNT):
			SetItemSlotVnum(player.EQUIPMENT_SLOT_START + i)

		if app.ENABLE_NEW_EQUIPMENT_SYSTEM:
			SetItemSlotVnum(item.EQUIPMENT_BELT)
		if app.ENABLE_PENDANT_SYSTEM:
			SetItemSlotVnum(item.EQUIPMENT_PENDANT)
		if app.ENABLE_GLOVE_SYSTEM:
			SetItemSlotVnum(item.EQUIPMENT_GLOVE)

		self.wndEquip.RefreshSlot()

		if self.wndCostume:
			self.wndCostume.RefreshCostumeSlot()

	def RefreshItemSlot(self):
		self.RefreshBagSlotWindow()
		self.RefreshEquipSlotWindow()

	def RefreshStatus(self):
		money = player.GetElk()
		moneyText = localeInfo.NumberToString(money) if app.ENABLE_CHEQUE_SYSTEM else localeInfo.NumberToMoneyString(money)
		self.wndMoney.SetText(moneyText)
		if getattr(self, "mobileYangText", None):
			self.mobileYangText.SetText(moneyText)
		if app.ENABLE_CHEQUE_SYSTEM:
			cheque = player.GetCheque()
			self.wndCheque.SetText(localeInfo.NumberToGoldNotText(cheque))
		if app.ENABLE_GEM_SYSTEM:
			if self.wndGem:
				self.wndGem.SetText(str(player.GetGem()))
	def SetItemToolTip(self, tooltipItem):
		self.tooltipItem = tooltipItem
	if app.BL_TRANSMUTATION_SYSTEM:
		def IsDlgQuestionShow(self):
			if self.dlgQuestion.IsShow():
				return True
			else:
				return False
		
		def CancelDlgQuestion(self):
			self.__Cancel()
		
		def __OpenQuestionDialog(self, srcItemPos, dstItemPos):
			if self.interface.IsShowDlgQuestionWindow():
				self.interface.CloseDlgQuestionWindow()
				
			getItemVNum=player.GetItemIndex
			self.srcItemPos = srcItemPos
			self.dstItemPos = dstItemPos
			
			self.dlgQuestion.SetAcceptEvent(ui.__mem_func__(self.__Accept))
			self.dlgQuestion.SetCancelEvent(ui.__mem_func__(self.__Cancel))

			self.dlgQuestion.SetText1("%s" % item.GetItemName(getItemVNum(srcItemPos)) )
			self.dlgQuestion.SetText2(localeInfo.INVENTORY_REALLY_USE_ITEM)

			self.dlgQuestion.Open()
			
		def __Accept(self):
			self.dlgQuestion.Close()
			self.__SendUseItemToItemPacket(self.srcItemPos, self.dstItemPos)
			self.srcItemPos = (0, 0)
			self.dstItemPos = (0, 0)

		def __Cancel(self):
			self.srcItemPos = (0, 0)
			self.dstItemPos = (0, 0)
			self.dlgQuestion.Close()
	def SellItem(self):
		# Save the checkbox state to ConstInfo before closing the dialog!
		if self.questionDialog and hasattr(self.questionDialog, "GetChecked"):
			if self.questionDialog.GetChecked():
				constInfo.IS_SELL_WITHOUT_CONFIRM = True

		if self.sellingSlotitemIndex == player.GetItemIndex(self.sellingSlotNumber):
			if self.sellingSlotitemCount == player.GetItemCount(self.sellingSlotNumber):
				# Fallback if count isn't in questionDialog (because we skipped the dialog)
				sell_count = self.questionDialog.count if self.questionDialog else self.sellingSlotitemCount
				net.SendShopSellPacketNew(self.sellingSlotNumber, sell_count, player.INVENTORY)
				snd.PlaySound("sound/ui/money.wav")
		self.OnCloseQuestionDialog()

	def __SellItem(self, itemSlotPos):
		if not player.IsEquipmentSlot(itemSlotPos):
			self.sellingSlotNumber = itemSlotPos
			itemIndex = player.GetItemIndex(itemSlotPos)
			itemCount = player.GetItemCount(itemSlotPos)

			self.sellingSlotitemIndex = itemIndex
			self.sellingSlotitemCount = itemCount

			item.SelectItem(itemIndex)
			## 20140220
			if item.IsAntiFlag(item.ANTIFLAG_SELL):
				popup = uiCommon.PopupDialog()
				popup.SetText(localeInfo.SHOP_CANNOT_SELL_ITEM)
				popup.SetAcceptEvent(self.__OnClosePopupDialog)
				popup.Open()
				self.popup = popup
				return

			itemPrice = item.GetISellItemPrice()

			if item.Is1GoldItem():
				itemPrice = itemCount / itemPrice
			else:
				itemPrice = itemPrice * itemCount

			if not app.ENABLE_NO_SELL_PRICE_DIVIDED_BY_5:
				itemPrice /= 5

			# --- INSTANT SELL CHECK ---
			if getattr(constInfo, "IS_SELL_WITHOUT_CONFIRM", False):
				self.SellItem()
				return

			item.GetItemName(itemIndex)
			itemName = item.GetItemName()

			# Spawn the new Checkbox Dialog
			self.questionDialog = uiCommon.QuestionDialogWithCheckbox()
			self.questionDialog.SetText(localeInfo.DO_YOU_SELL_ITEM(itemName, itemCount, itemPrice))
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.SellItem))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnCloseQuestionDialog))
			self.questionDialog.Open()
			self.questionDialog.count = itemCount

			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)

	def OnDetachMetinFromItem(self):
		if None == self.questionDialog:
			return

		#net.SendItemUseToItemPacket(self.questionDialog.sourcePos, self.questionDialog.targetPos)
		self.__SendUseItemToItemPacket(self.questionDialog.sourcePos, self.questionDialog.targetPos)
		self.OnCloseQuestionDialog()

	def OnCloseQuestionDialog(self):
		if not self.questionDialog:
			return

		self.questionDialog.Close()
		self.questionDialog = None
		constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

	## Slot Event
	## Slot Event
	## Slot Event
	def SelectEmptySlot(self, selectedSlotPos):
		self._mobilePendingHoldSlot = None
		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS() == 1:
			return
		if app.BL_TRANSMUTATION_SYSTEM:
			if player.GetChangeLookWindowOpen() == 1:
				return
		if app.ENABLE_AURA_SYSTEM:
			if player.IsAuraRefineWindowOpen():
				return
		selectedSlotPos = self.__InventoryLocalSlotPosToGlobalSlotPos(selectedSlotPos)

		if mouseModule.mouseController.isAttached():

			attachedSlotType = mouseModule.mouseController.GetAttachedType()
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			attachedItemCount = mouseModule.mouseController.GetAttachedItemCount()
			attachedItemIndex = mouseModule.mouseController.GetAttachedItemIndex()

			if player.SLOT_TYPE_INVENTORY == attachedSlotType:
				#@fixme011 BEGIN (block ds equip)
				attachedInvenType = player.SlotTypeToInvenType(attachedSlotType)
				if player.IsDSEquipmentSlot(attachedInvenType, attachedSlotPos):
					mouseModule.mouseController.DeattachObject()
					return
				#@fixme011 END

				if getattr(app, "ENABLE_OPENGL", 0) and (player.IsEquipmentSlot(selectedSlotPos) or player.IsCostumeSlot(selectedSlotPos) or player.IsEquipmentSlot(attachedSlotPos) or player.IsCostumeSlot(attachedSlotPos)):
					self.__UseItem(attachedSlotPos)
				else:
					itemCount = player.GetItemCount(attachedSlotPos)
					attachedCount = mouseModule.mouseController.GetAttachedItemCount()
					self.__SendMoveItemPacket(attachedSlotPos, selectedSlotPos, attachedCount)

				if item.IsRefineScroll(attachedItemIndex):
					self.wndItem.SetUseMode(False)

			elif player.SLOT_TYPE_PRIVATE_SHOP == attachedSlotType:
				mouseModule.mouseController.RunCallBack("INVENTORY")

			elif player.SLOT_TYPE_SHOP == attachedSlotType:
				net.SendShopBuyPacket(attachedSlotPos)

			elif player.SLOT_TYPE_SAFEBOX == attachedSlotType:

				if player.ITEM_MONEY == attachedItemIndex:
					net.SendSafeboxWithdrawMoneyPacket(mouseModule.mouseController.GetAttachedItemCount())
					snd.PlaySound("sound/ui/money.wav")

				else:
					net.SendSafeboxCheckoutPacket(attachedSlotPos, selectedSlotPos)

			elif player.SLOT_TYPE_MALL == attachedSlotType:
				net.SendMallCheckoutPacket(attachedSlotPos, selectedSlotPos)

			elif app.ENABLE_SWITCHBOT and player.SLOT_TYPE_SWITCHBOT == attachedSlotType:
				attachedCount = mouseModule.mouseController.GetAttachedItemCount()
				net.SendItemMovePacket(player.SWITCHBOT, attachedSlotPos, player.INVENTORY, selectedSlotPos, attachedCount)

			elif app.ENABLE_SPECIAL_STORAGE and attachedSlotType in (player.SLOT_TYPE_UPGRADE_INVENTORY, player.SLOT_TYPE_BOOK_INVENTORY, player.SLOT_TYPE_STONE_INVENTORY, player.SLOT_TYPE_CHEST_INVENTORY):
				attachedCount = mouseModule.mouseController.GetAttachedItemCount()
				net.SendItemMovePacket(player.SlotTypeToInvenType(attachedSlotType), attachedSlotPos, player.INVENTORY, selectedSlotPos, attachedCount)
			elif app.ENABLE_AURA_SYSTEM and player.SLOT_TYPE_AURA == attachedSlotType:
				net.SendAuraRefineCheckOut(attachedSlotPos, player.GetAuraRefineWindowType())
			mouseModule.mouseController.DeattachObject()
			if getattr(app, "ENABLE_OPENGL", 0) and self.tooltipItem:
				self.tooltipItem.HideToolTip()

#	def IsChanger(self, itemVnum):
#		changerList = [71084] #Jezeli masz wiecej zmianek to po przecinku dopisz.
#		if itemVnum in changerList:
#			return True
		
#		return False

	def SelectItemSlot(self, itemSlotIndex):
		if getattr(app, "ENABLE_OPENGL", 0):
			self._mobilePendingHoldSlot = None
			if self.DirectPetFeedRouter(itemSlotIndex):
				return
			if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS() == 1:
				return

			globalSlotPos = self.__InventoryLocalSlotPosToGlobalSlotPos(itemSlotIndex)
			isEquipSlot = (player.IsEquipmentSlot(globalSlotPos) or player.IsCostumeSlot(globalSlotPos))
			if app.ENABLE_HIGHLIGHT_NEW_ITEM and globalSlotPos in self.liHighlightedItems:
				self.liHighlightedItems.remove(globalSlotPos)
				if hasattr(self, "_mobileSeenHighlights"):
					self._mobileSeenHighlights.discard(globalSlotPos)
				if not isEquipSlot:
					self.wndItem.DeactivateSlot(itemSlotIndex)

			if mouseModule.mouseController.isAttached():
				attachedSlotType = mouseModule.mouseController.GetAttachedType()
				attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
				attachedItemVID = mouseModule.mouseController.GetAttachedItemIndex()
				attachedCount = mouseModule.mouseController.GetAttachedItemCount()

				# Tapping the SAME slot again while holding it -> Use / Equip immediately!
				if attachedSlotType == player.SLOT_TYPE_INVENTORY and attachedSlotPos == globalSlotPos:
					mouseModule.mouseController.DeattachObject()
					self.wndItem.SetUseMode(False)
					if self.tooltipItem:
						self.tooltipItem.HideToolTip()
					self.MobileDirectUseGlobalSlot(globalSlotPos)
					return

				if player.SLOT_TYPE_INVENTORY == attachedSlotType or (app.ENABLE_SPECIAL_STORAGE and player.SLOT_TYPE_STONE_INVENTORY == attachedSlotType):
					self.__DropSrcItemToDestItemInInventory(attachedItemVID, attachedSlotPos, globalSlotPos, attachedSlotType)
				elif app.ENABLE_SPECIAL_STORAGE and attachedSlotType in (player.SLOT_TYPE_UPGRADE_INVENTORY, player.SLOT_TYPE_BOOK_INVENTORY, player.SLOT_TYPE_CHEST_INVENTORY):
					net.SendItemMovePacket(player.SlotTypeToInvenType(attachedSlotType), attachedSlotPos, player.INVENTORY, globalSlotPos, attachedCount)

				mouseModule.mouseController.DeattachObject()
				self.wndItem.SetUseMode(False)
				if getattr(self, "wndEquip", None):
					self.wndEquip.SetUseMode(False)
				if self.tooltipItem:
					self.tooltipItem.HideToolTip()
				return

			selectedItemVNum = player.GetItemIndex(globalSlotPos)
			itemCount = max(1, player.GetItemCount(globalSlotPos))
			if selectedItemVNum <= 0:
				return

			# Equipment / Costume slot: 2nd quick tap while tooltip is open unequips immediately
			if isEquipSlot:
				now = app.GetTime()
				if (getattr(self, "_lastMobileEquipTapSlot", -1) == globalSlotPos and
					(now - getattr(self, "_lastMobileEquipTapTime", 0.0)) < 2.5 and
					self.tooltipItem and self.tooltipItem.IsShow()):
					self._lastMobileEquipTapSlot = -1
					self.tooltipItem.HideToolTip()
					self.MobileDirectUseGlobalSlot(globalSlotPos)
					return
				self._lastMobileEquipTapSlot = globalSlotPos
				self._lastMobileEquipTapTime = now
			else:
				self._lastMobileEquipTapSlot = -1

			# Both Inventory Bag AND Equipment/Costume items:
			# 1. Immediate tap shows Tooltip.
			# 2. Holding finger >= 150ms or dragging detaches the ghost item onto mouseController!
			mx, my = wndMgr.GetMousePosition()
			self._mobilePendingHoldSlot = {
				"slot": globalSlotPos,
				"vnum": selectedItemVNum,
				"count": itemCount,
				"time": app.GetTime(),
				"x": mx,
				"y": my,
			}
			self.ShowToolTip(globalSlotPos)
			return

		# --- PC BUILD LOGIC ---
		if self.DirectPetFeedRouter(itemSlotIndex):
			return
		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS() == 1:
			return
		if app.BL_TRANSMUTATION_SYSTEM:
			if player.GetChangeLookWindowOpen() == 1:
				return
		if app.ENABLE_AURA_SYSTEM:
			if player.IsAuraRefineWindowOpen():
				return

		itemSlotIndex = self.__InventoryLocalSlotPosToGlobalSlotPos(itemSlotIndex)

		if mouseModule.mouseController.isAttached():
			attachedSlotType = mouseModule.mouseController.GetAttachedType()
			attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			attachedItemVID = mouseModule.mouseController.GetAttachedItemIndex()

			if app.ENABLE_SPECIAL_STORAGE:
				if player.SLOT_TYPE_INVENTORY == attachedSlotType or player.SLOT_TYPE_STONE_INVENTORY == attachedSlotType:
					self.__DropSrcItemToDestItemInInventory(attachedItemVID, attachedSlotPos, itemSlotIndex, attachedSlotType)
				elif attachedSlotType in (player.SLOT_TYPE_UPGRADE_INVENTORY, player.SLOT_TYPE_BOOK_INVENTORY, player.SLOT_TYPE_CHEST_INVENTORY):
					attachedCount = mouseModule.mouseController.GetAttachedItemCount()
					net.SendItemMovePacket(player.SlotTypeToInvenType(attachedSlotType), attachedSlotPos, player.INVENTORY, itemSlotIndex, attachedCount)
			else:
				if player.SLOT_TYPE_INVENTORY == attachedSlotType:
					self.__DropSrcItemToDestItemInInventory(attachedItemVID, attachedSlotPos, itemSlotIndex)

			mouseModule.mouseController.DeattachObject()
		else:
			curCursorNum = app.GetCursor()
			if app.SELL == curCursorNum:
				self.__SellItem(itemSlotIndex)

			elif app.BUY == curCursorNum:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.SHOP_BUY_INFO)

			elif app.IsPressed(app.DIK_LALT):
				link = player.GetItemLink(itemSlotIndex)
				ime.PasteString(link)

			elif app.IsPressed(app.DIK_LSHIFT):
				itemCount = player.GetItemCount(itemSlotIndex)
				if itemCount > 1:
					if app.ENABLE_CHEQUE_SYSTEM and self.dlgPickETC:
						self.dlgPickETC.SetTitleName(localeInfo.PICK_ITEM_TITLE)
						self.dlgPickETC.SetAcceptEvent(ui.__mem_func__(self.OnPickItem))
						self.dlgPickETC.Open(itemCount)
						self.dlgPickETC.itemGlobalSlotIndex = itemSlotIndex
					elif self.dlgPickMoney:
						self.dlgPickMoney.SetTitleName(localeInfo.PICK_ITEM_TITLE)
						self.dlgPickMoney.SetAcceptEvent(ui.__mem_func__(self.OnPickItem))
						self.dlgPickMoney.Open(itemCount)
						self.dlgPickMoney.itemGlobalSlotIndex = itemSlotIndex

			elif app.IsPressed(app.DIK_LCONTROL):
				itemIndex = player.GetItemIndex(itemSlotIndex)
				if True == item.CanAddToQuickSlotItem(itemIndex):
					player.RequestAddToEmptyLocalQuickSlot(player.SLOT_TYPE_INVENTORY, itemSlotIndex)
				else:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.QUICKSLOT_REGISTER_DISABLE_ITEM)

			else:
				selectedItemVNum = player.GetItemIndex(itemSlotIndex)
				itemCount = player.GetItemCount(itemSlotIndex)
				mouseModule.mouseController.AttachObject(self, player.SLOT_TYPE_INVENTORY, itemSlotIndex, selectedItemVNum, itemCount)

				if self.__IsUsableItemToItem(selectedItemVNum, itemSlotIndex):
					self.wndItem.SetUseMode(True)
				else:
					self.wndItem.SetUseMode(False)

				snd.PlaySound("sound/ui/pick.wav")

	def DirectPetFeedRouter(self, slotIndex):
		"""Safely routes inventory right-clicks directly to the pet feed window"""
		# If the window isn't active globally, don't bother checking
		if constInfo.FEEDWIND <= 0:
			return False
			
		if hasattr(constInfo, "FEEDWIND_INSTANCE") and constInfo.FEEDWIND_INSTANCE:
			if constInfo.FEEDWIND_INSTANCE.IsShow():
				global_slot = self.__InventoryLocalSlotPosToGlobalSlotPos(slotIndex)
				constInfo.FEEDWIND_INSTANCE.DirectAddFeedItem(global_slot)
				return True
				
		return False

	def UseTransportBox(self):
		self.__SendUseItemToItemPacket(self.questionDialog.src, self.questionDialog.dst)
		self.OnCloseQuestionDialog()
	
	def UseProtein(self):
		self.__SendUseItemToItemPacket(self.questionDialog.src, self.questionDialog.dst)
		self.OnCloseQuestionDialog()

	if app.ENABLE_CHEQUE_SYSTEM:
		def OverInToolTip(self, arg):
			arglen = len(str(arg))
			pos_x, pos_y = wndMgr.GetMousePosition()

			self.toolTip.ClearToolTip()
			self.toolTip.SetThinBoardSize(11 * arglen)
			self.toolTip.SetToolTipPosition(pos_x + 5, pos_y - 5)
			self.toolTip.AppendTextLine(arg, 0xffffff00)
			self.toolTip.Show()

		def OverOutToolTip(self):
			self.toolTip.Hide()

		def EventProgress(self, event_type, idx):
			if "mouse_over_in" == str(event_type):
				if idx == 0:
					self.OverInToolTip(localeInfo.CHEQUE_SYSTEM_UNIT_YANG)
				elif idx == 1:
					self.OverInToolTip(localeInfo.CHEQUE_SYSTEM_UNIT_WON)
				elif app.ENABLE_GEM_SYSTEM and idx == 2:
					self.OverInToolTip(localeInfo.GEM_SYSTEM_NAME)
				else:
					return
			elif "mouse_over_out" == str(event_type):
				self.OverOutToolTip()
			else:
				return

	def __DropSrcItemToDestItemInInventory(self, srcItemVID, srcItemSlotPos, dstItemSlotPos, srcSlotType=player.SLOT_TYPE_INVENTORY):
		if app.ENABLE_SPECIAL_STORAGE:
			if srcItemSlotPos == dstItemSlotPos and not item.IsMetin(srcItemVID):
				return
		else:
			if srcItemSlotPos == dstItemSlotPos:
				return
		if app.ENABLE_AURA_SYSTEM and player.IsAuraRefineWindowOpen():
			return
		if srcItemVID >= 55701 and srcItemVID <= 55712 and player.GetItemIndex(dstItemSlotPos) == 55002:
			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText(" åá ÊÑÛÈ Ýí æÖÚ ÇáÑÝíÞ Ýí ÞÝÕ ÇáäÞá¿ ")
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.UseTransportBox))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnCloseQuestionDialog))
			self.questionDialog.Open()
			self.questionDialog.src = srcItemSlotPos
			self.questionDialog.dst = dstItemSlotPos
			
		if srcItemVID == 55001 and player.GetItemIndex(dstItemSlotPos) >= 55701 and player.GetItemIndex(dstItemSlotPos) <= 55712:
			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText(" åá ÊÑÛÈ ÈÊãÏíÏ ãÏÉ ÇáÑÝíÞ¿ ")
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.UseProtein))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnCloseQuestionDialog))
			self.questionDialog.Open()
			self.questionDialog.src = srcItemSlotPos
			self.questionDialog.dst = dstItemSlotPos

		if app.BL_TRANSMUTATION_SYSTEM:
			if player.GetChangeLookWindowOpen() == 1:
				return

		# cyh itemseal 2013 11 08
		if app.ENABLE_SOULBIND_SYSTEM and (item.IsSealScroll(srcItemVID) or item.IsUnSealScroll(srcItemVID)):
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif item.IsRefineScroll(srcItemVID):
			if constInfo.ENABLE_SELF_STACK_SCROLLS and player.GetItemIndex(srcItemSlotPos) == player.GetItemIndex(dstItemSlotPos):
				self.__SendMoveItemPacket(srcItemSlotPos, dstItemSlotPos, 0)
			else:
				self.RefineItem(srcItemSlotPos, dstItemSlotPos)
				self.wndItem.SetUseMode(False)

		elif srcItemVID == 72351 or srcItemVID == 72346:
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif item.IsMetin(srcItemVID):
			self.AttachMetinToItem(srcItemSlotPos, dstItemSlotPos, srcSlotType)

		elif item.IsDetachScroll(srcItemVID):
			self.DetachMetinFromItem(srcItemSlotPos, dstItemSlotPos)

		elif app.ELEMENT_SPELL_WORLDARD and item.IsElement(srcItemVID):
			self.ElementItem(srcItemSlotPos, dstItemSlotPos)

# Custom Keys Bypass (Packet Sender)
		elif srcItemVID in (83062, 83064, 83058, 83060, 83056, 83066, 83054, 50043, 70448, 70449, 50008, 50014, 50009, 50015, 50150, 50151, 50152, 50153, 50154, 50155, 50221):
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif item.IsKey(srcItemVID):
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif (player.GetItemFlags(srcItemSlotPos) & ITEM_FLAG_APPLICABLE) == ITEM_FLAG_APPLICABLE:
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif item.GetUseType(srcItemVID) in self.USE_TYPE_TUPLE:
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		elif constInfo.ENABLE_SELF_STACK_SCROLLS and srcItemVID in (71052, 71051, 71084, 71085):
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)


		elif srcItemVID == 39046:
			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

		else:
			#snd.PlaySound("sound/ui/drop.wav")
			if app.BL_TRANSMUTATION_SYSTEM:
				if item.IsChangeLookClearScroll(srcItemVID):
					if player.CanChangeLookClearItem(srcItemVID, player.INVENTORY, dstItemSlotPos):
						self.__OpenQuestionDialog(srcItemSlotPos, dstItemSlotPos)
						return

			if player.IsEquipmentSlot(dstItemSlotPos):
				if item.IsEquipmentVID(srcItemVID):
					self.__UseItem(srcItemSlotPos)
			else:
				self.__SendMoveItemPacket(srcItemSlotPos, dstItemSlotPos, 0)
				#net.SendItemMovePacket(srcItemSlotPos, dstItemSlotPos, 0)


	def __OnClosePopupDialog(self):
		self.pop = None

	if app.ELEMENT_SPELL_WORLDARD:
		def ElementItem(self, srcItemSlotPos,dstItemSlotPos):
			itemElement = player.GetItemIndex(srcItemSlotPos)

			if player.ELEMENT_UPGRADE_CANT_ADD == player.GetElements(itemElement,dstItemSlotPos) or\
				player.ELEMENT_DOWNGRADE_CANT_ADD == player.GetElements(itemElement,dstItemSlotPos) or\
				player.ELEMENT_CANT_WORLDARD == player.GetElements(itemElement,dstItemSlotPos) or\
				player.ELEMENT_CHANGE_CANT_ADD == player.GetElements(itemElement,dstItemSlotPos):
				chat.AppendChat(chat.CHAT_TYPE_INFO, " áÇ íãßäß ÅÖÇÝÉ ÇáÊÍÓíä Úáì åÐÇ ÇáÈäÏ. ")
				return

			self.__SendUseItemToItemPacket(srcItemSlotPos, dstItemSlotPos)

	def RefineItem(self, scrollSlotPos, targetSlotPos):

		scrollIndex = player.GetItemIndex(scrollSlotPos)
		targetIndex = player.GetItemIndex(targetSlotPos)

		if player.REFINE_OK != player.CanRefine(scrollIndex, targetSlotPos):
			return

		###########################################################
		self.__SendUseItemToItemPacket(scrollSlotPos, targetSlotPos)
		#net.SendItemUseToItemPacket(scrollSlotPos, targetSlotPos)
		return

	def DetachMetinFromItem(self, scrollSlotPos, targetSlotPos):
		scrollIndex = player.GetItemIndex(scrollSlotPos)
		targetIndex = player.GetItemIndex(targetSlotPos)

		if not player.CanDetach(scrollIndex, targetSlotPos):
			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				item.SelectItem(scrollIndex)
				if item.GetValue(0) == acce.CLEAN_ATTR_VALUE0:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.ACCE_FAILURE_CLEAN)
				else:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_METIN_INSEPARABLE_ITEM)
			else:
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_METIN_INSEPARABLE_ITEM)
			return

		self.questionDialog = uiCommon.QuestionDialog()
		self.questionDialog.SetText(localeInfo.REFINE_DO_YOU_SEPARATE_METIN)
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			item.SelectItem(targetIndex)
			if item.GetItemType() == item.ITEM_TYPE_COSTUME and item.GetItemSubType() == item.COSTUME_TYPE_ACCE:
				item.SelectItem(scrollIndex)
				if item.GetValue(0) == acce.CLEAN_ATTR_VALUE0:
					self.questionDialog.SetText(localeInfo.ACCE_DO_YOU_CLEAN)

		self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.OnDetachMetinFromItem))
		self.questionDialog.SetCancelEvent(ui.__mem_func__(self.OnCloseQuestionDialog))
		self.questionDialog.Open()
		self.questionDialog.sourcePos = scrollSlotPos
		self.questionDialog.targetPos = targetSlotPos

	def AttachMetinToItem(self, metinSlotPos, targetSlotPos, srcSlotType=player.SLOT_TYPE_INVENTORY):
		if app.ENABLE_SPECIAL_STORAGE:
			if srcSlotType == player.SLOT_TYPE_STONE_INVENTORY:
				metinIndex = player.GetItemIndex(player.STONE_INVENTORY, metinSlotPos)
			else:
				metinIndex = player.GetItemIndex(metinSlotPos)
		else:
			metinIndex = player.GetItemIndex(metinSlotPos)
			
		targetIndex = player.GetItemIndex(targetSlotPos)

		item.SelectItem(metinIndex)
		itemName = item.GetItemName()

		result = player.CanAttachMetin(metinIndex, targetSlotPos)

		if player.ATTACH_METIN_NOT_MATCHABLE_ITEM == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_CAN_NOT_ATTACH(itemName))

		if player.ATTACH_METIN_NO_MATCHABLE_SOCKET == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_NO_SOCKET(itemName))

		elif player.ATTACH_METIN_NOT_EXIST_GOLD_SOCKET == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_NO_GOLD_SOCKET(itemName))

		elif player.ATTACH_METIN_CANT_ATTACH_TO_EQUIPMENT == result:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.REFINE_FAILURE_EQUIP_ITEM)

		if player.ATTACH_METIN_OK != result:
			return

		if app.ENABLE_SPECIAL_STORAGE:
			self.attachMetinDialog.Open(metinSlotPos, targetSlotPos, srcSlotType)
		else:
			self.attachMetinDialog.Open(metinSlotPos, targetSlotPos)

	def OverOutItem(self):
		self.wndItem.SetUsableItem(False)
		if getattr(self, "wndEquip", None):
			self.wndEquip.SetUsableItem(False)
		if getattr(app, "ENABLE_OPENGL", 0):
			return
		if None != self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def OverInItem(self, overSlotPos):
		if getattr(app, "ENABLE_OPENGL", 0):
			overSlotPosGlobal = self.__InventoryLocalSlotPosToGlobalSlotPos(overSlotPos)
			self.wndItem.SetUsableItem(False)
			if getattr(self, "wndEquip", None):
				self.wndEquip.SetUsableItem(False)
			if app.ENABLE_HIGHLIGHT_NEW_ITEM and overSlotPosGlobal in self.liHighlightedItems:
				self.liHighlightedItems.remove(overSlotPosGlobal)
				self.wndItem.DeactivateSlot(overSlotPos)
			if mouseModule.mouseController.isAttached():
				attachedItemType = mouseModule.mouseController.GetAttachedType()
				validTypes = (player.SLOT_TYPE_INVENTORY, player.SLOT_TYPE_STONE_INVENTORY) if app.ENABLE_SPECIAL_STORAGE else (player.SLOT_TYPE_INVENTORY,)
				if attachedItemType in validTypes:
					attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
					attachedItemVNum = mouseModule.mouseController.GetAttachedItemIndex()
					if attachedItemVNum != player.ITEM_MONEY and self.__CanUseSrcItemToDstItem(attachedItemVNum, attachedSlotPos, overSlotPosGlobal):
						self.wndItem.SetUsableItem(True)
						self.wndItem.SetUseMode(True)
						if getattr(self, "wndEquip", None):
							self.wndEquip.SetUsableItem(True)
							self.wndEquip.SetUseMode(True)
			return
		overSlotPosGlobal = self.__InventoryLocalSlotPosToGlobalSlotPos(overSlotPos)
		self.wndItem.SetUsableItem(False)


		if app.ENABLE_HIGHLIGHT_NEW_ITEM and overSlotPosGlobal in self.liHighlightedItems:
			self.liHighlightedItems.remove(overSlotPosGlobal)
			self.wndItem.DeactivateSlot(overSlotPos)


		if mouseModule.mouseController.isAttached():
			attachedItemType = mouseModule.mouseController.GetAttachedType()
			if app.ENABLE_SPECIAL_STORAGE:
				if player.SLOT_TYPE_INVENTORY == attachedItemType or player.SLOT_TYPE_STONE_INVENTORY == attachedItemType:

					attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
					attachedItemVNum = mouseModule.mouseController.GetAttachedItemIndex()

					if attachedItemVNum==player.ITEM_MONEY: # @fixme005
						pass
					elif self.__CanUseSrcItemToDstItem(attachedItemVNum, attachedSlotPos, overSlotPosGlobal):
						self.wndItem.SetUsableItem(True)
						self.wndItem.SetUseMode(True)
						self.ShowToolTip(overSlotPosGlobal)
						return
			else:
				if player.SLOT_TYPE_INVENTORY == attachedItemType:

					attachedSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
					attachedItemVNum = mouseModule.mouseController.GetAttachedItemIndex()

					if attachedItemVNum==player.ITEM_MONEY: # @fixme005
						pass
					elif self.__CanUseSrcItemToDstItem(attachedItemVNum, attachedSlotPos, overSlotPosGlobal):
						self.wndItem.SetUsableItem(True)
						self.ShowToolTip(overSlotPosGlobal)
						return

		self.ShowToolTip(overSlotPosGlobal)


	def __IsUsableItemToItem(self, srcItemVNum, srcSlotPos):
		if srcItemVNum >= 55701 and srcItemVNum <= 55712:
			return True
		
		if srcItemVNum == 55001:
			return True

		if item.IsRefineScroll(srcItemVNum):
			return True

		elif app.ENABLE_SOULBIND_SYSTEM and (item.IsSealScroll(srcItemVNum) or item.IsUnSealScroll(srcItemVNum)):
			return True

		elif item.IsMetin(srcItemVNum):
			return True

		elif srcItemVNum == 72351 or srcItemVNum == 72346:
			return True

		elif item.IsDetachScroll(srcItemVNum):
			return True

		elif item.IsKey(srcItemVNum):
			return True

# Custom Keys Bypass
		elif srcItemVNum in (83062, 83064, 83058, 83060, 83056, 83066, 83054, 50043, 70448, 70449, 50008, 50014, 50009, 50015, 50150, 50151, 50152, 50153, 50154, 50155, 50221):
			return True

		elif app.ELEMENT_SPELL_WORLDARD and item.IsElement(srcItemVNum):
			return True

		elif (player.GetItemFlags(srcSlotPos) & ITEM_FLAG_APPLICABLE) == ITEM_FLAG_APPLICABLE:
			return True

		elif app.BL_TRANSMUTATION_SYSTEM and item.IsChangeLookClearScroll(srcItemVNum):
			return True

		elif constInfo.ENABLE_SELF_STACK_SCROLLS and srcItemVNum in (71052, 71051, 71084, 71085):
			return True


		elif srcItemVNum == 39046:
			return True

		else:
			if item.GetUseType(srcItemVNum) in self.USE_TYPE_TUPLE:
				return True

		return False

	def __CanUseSrcItemToDstItem(self, srcItemVNum, srcSlotPos, dstSlotPos):
		if app.ENABLE_SPECIAL_STORAGE:
			if srcSlotPos == dstSlotPos and not item.IsMetin(srcItemVNum):
				return False
		else:
			if srcSlotPos == dstSlotPos:
				return False

		if srcItemVNum >= 55701 and srcItemVNum <= 55712 and player.GetItemIndex(dstSlotPos) == 55002:			
			return True		
		
		if srcItemVNum == 55001 and player.GetItemIndex(dstSlotPos) >= 55712 and player.GetItemIndex(dstSlotPos) <= 55704:			
			return True

		if item.IsRefineScroll(srcItemVNum):
			if player.REFINE_OK == player.CanRefine(srcItemVNum, dstSlotPos):
				return True
			elif constInfo.ENABLE_SELF_STACK_SCROLLS and player.GetItemIndex(dstSlotPos) == srcItemVNum:
				return True

		elif app.ENABLE_SOULBIND_SYSTEM and (item.IsSealScroll(srcItemVNum) or item.IsUnSealScroll(srcItemVNum)):
			if (item.IsSealScroll(srcItemVNum) and player.CanSealItem(dstSlotPos)) or (item.IsUnSealScroll(srcItemVNum) and player.CanUnSealItem(dstSlotPos)):
				return True

		elif item.IsMetin(srcItemVNum):
			if player.ATTACH_METIN_OK == player.CanAttachMetin(srcItemVNum, dstSlotPos):
				return True

		elif item.IsDetachScroll(srcItemVNum):
			if player.DETACH_METIN_OK == player.CanDetach(srcItemVNum, dstSlotPos):
				return True

# Custom Key-to-Chest Mapping Bypass
		custom_key_map = {
			83062: [83061], 83064: [83063], 83058: [83057], 83060: [83059], 
			83056: [83055], 83066: [83065], 83054: [83051, 83052, 83053, 83067],
			50043: [83032], 70448: [70446], 70449: [70447], 
			50008: [50006], 50014: [50012], 50009: [50007], 50015: [50013], 
			50150: [50132], 50151: [50127, 50133], 50152: [50128, 50134], 
			50153: [50129, 50135], 50154: [50136], 50155: [50131, 50137], 
			50221: [50218, 50219, 50220]
		}

		if srcItemVNum in custom_key_map:
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum in custom_key_map[srcItemVNum]:
				return True

		elif item.IsKey(srcItemVNum):
			if player.CanUnlock(srcItemVNum, dstSlotPos):
				return True

		elif srcItemVNum == 72351 or srcItemVNum == 72346:
			return True

		elif app.ELEMENT_SPELL_WORLDARD and item.IsElement(srcItemVNum):
			if player.ELEMENT_UPGRADE_ADD == player.GetElements(srcItemVNum, dstSlotPos) or\
				player.ELEMENT_DOWNGRADE_ADD == player.GetElements(srcItemVNum, dstSlotPos) or\
				player.ELEMENT_CHANGE_ADD == player.GetElements(srcItemVNum, dstSlotPos):
				return True

		elif (player.GetItemFlags(srcSlotPos) & ITEM_FLAG_APPLICABLE) == ITEM_FLAG_APPLICABLE:
			return True

		elif app.BL_TRANSMUTATION_SYSTEM and item.IsChangeLookClearScroll(srcItemVNum):
			if player.CanChangeLookClearItem(srcItemVNum, player.INVENTORY, dstSlotPos):
				return True

		elif constInfo.ENABLE_SELF_STACK_SCROLLS and srcItemVNum in (71052, 71051, 71084, 71085):
			return True


		elif srcItemVNum == 39046:
			return True

		else:
			useType = item.GetUseType(srcItemVNum)

			if "USE_CLEAN_SOCKET" == useType:
				if self.__CanCleanBrokenMetinStone(dstSlotPos):
					return True
			elif "USE_CHANGE_ATTRIBUTE" == useType:
				if self.__CanChangeItemAttrList(dstSlotPos):
					return True
			elif "USE_ADD_ATTRIBUTE" == useType:
				if self.__CanAddItemAttr(dstSlotPos):
					return True
			elif "USE_ADD_ATTRIBUTE2" == useType:
				if self.__CanAddItemAttr(dstSlotPos):
					return True
			elif 72346 == srcItemVNum or 72351 == srcItemVNum:
				return True
			elif "USE_ADD_ACCESSORY_SOCKET" == useType:
				if self.__CanAddAccessorySocket(dstSlotPos):
					return True
			elif app.BL_MOVE_COSTUME_ATTR and "USE_CHANGE_COSTUME_ATTR" == useType:
				if self.__CanChangeCostumeAttrList(dstSlotPos):
					return True
			elif app.BL_MOVE_COSTUME_ATTR and "USE_RESET_COSTUME_ATTR" == useType:
				if self.__CanResetCostumeAttr(dstSlotPos):
					return True
			elif "USE_PUT_INTO_ACCESSORY_SOCKET" == useType:
				if self.__CanPutAccessorySocket(dstSlotPos, srcItemVNum):
					return True
			elif "USE_PUT_INTO_BELT_SOCKET" == useType:
				dstItemVNum = player.GetItemIndex(dstSlotPos)
				print "USE_PUT_INTO_BELT_SOCKET", srcItemVNum, dstItemVNum

				item.SelectItem(dstItemVNum)

				if item.ITEM_TYPE_BELT == item.GetItemType():
					return True
			elif app.ENABLE_USE_COSTUME_ATTR and "USE_CHANGE_COSTUME_ATTR" == useType:
				if self.__CanChangeCostumeAttrList(dstSlotPos):
					return True
			elif app.ENABLE_USE_COSTUME_ATTR and "USE_RESET_COSTUME_ATTR" == useType:
				if self.__CanResetCostumeAttr(dstSlotPos):
					return True
			elif app.ENABLE_AURA_SYSTEM:
				if "USE_PUT_INTO_AURA_SOCKET" == useType:
					if app.ENABLE_EXTEND_INVEN_SYSTEM:
						if item.ITEM_TYPE_COSTUME == player.GetItemTypeBySlot(player.INVENTORY, dstSlotPos) and item.COSTUME_TYPE_AURA == player.GetItemSubTypeBySlot(player.INVENTORY, dstSlotPos):
							if player.GetItemMetinSocket(player.INVENTORY, dstSlotPos, player.ITEM_SOCKET_AURA_BOOST) == 0:
								return True
					else:
						dstItemVnum = player.GetItemIndex(dstSlotPos)
						item.SelectItem(dstItemVnum)
						if item.ITEM_TYPE_COSTUME == item.GetItemType() and item.COSTUME_TYPE_AURA == item.GetItemSubType():
							if player.GetItemMetinSocket(dstSlotPos, player.ITEM_SOCKET_AURA_BOOST) == 0:
								return True
		return False

	def __CanCleanBrokenMetinStone(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if item.ITEM_TYPE_WEAPON != item.GetItemType():
			return False

		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			if player.GetItemMetinSocket(dstSlotPos, i) == constInfo.ERROR_METIN_STONE:
				return True

		return False

	def __CanChangeItemAttrList(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
			return False

		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
				return True

		return False

	if app.BL_67_ATTR:
		def __CanChangeItemAttrList2(self, dstSlotPos):
			return uiAttr67Add.Attr67AddWindow.CantAttachToAttrSlot(dstSlotPos, False)

	if app.ENABLE_USE_COSTUME_ATTR:
		def __CanChangeCostumeAttrList(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum == 0:
				return False

			item.SelectItem(dstItemVNum)

			if item.GetItemType() != item.ITEM_TYPE_COSTUME:
				return False

			for i in xrange(player.METIN_SOCKET_MAX_NUM):
				if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
					return True

			return False

		def __CanResetCostumeAttr(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum == 0:
				return False

			item.SelectItem(dstItemVNum)

			if item.GetItemType() != item.ITEM_TYPE_COSTUME:
				return False

			for i in xrange(player.METIN_SOCKET_MAX_NUM):
				if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
					return True

			return False

	def __CanPutAccessorySocket(self, dstSlotPos, mtrlVnum):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if item.GetItemType() != item.ITEM_TYPE_ARMOR:
			return False

		if not item.GetItemSubType() in (item.ARMOR_WRIST, item.ARMOR_NECK, item.ARMOR_EAR):
			return False

		curCount = player.GetItemMetinSocket(dstSlotPos, 0)
		maxCount = player.GetItemMetinSocket(dstSlotPos, 1)

		if mtrlVnum != constInfo.GET_ACCESSORY_MATERIAL_VNUM(dstItemVNum, item.GetItemSubType()):
			return False

		if curCount>=maxCount:
			return False

		return True

	def __CanAddAccessorySocket(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if item.GetItemType() != item.ITEM_TYPE_ARMOR:
			return False

		if not item.GetItemSubType() in (item.ARMOR_WRIST, item.ARMOR_NECK, item.ARMOR_EAR):
			return False

		curCount = player.GetItemMetinSocket(dstSlotPos, 0)
		maxCount = player.GetItemMetinSocket(dstSlotPos, 1)

		ACCESSORY_SOCKET_MAX_SIZE = 3
		if maxCount >= ACCESSORY_SOCKET_MAX_SIZE:
			return False

		return True

	def __CanAddItemAttr(self, dstSlotPos):
		dstItemVNum = player.GetItemIndex(dstSlotPos)
		if dstItemVNum == 0:
			return False

		item.SelectItem(dstItemVNum)

		if not item.GetItemType() in (item.ITEM_TYPE_WEAPON, item.ITEM_TYPE_ARMOR):
			return False

		attrCount = 0
		for i in xrange(player.METIN_SOCKET_MAX_NUM):
			if player.GetItemAttribute(dstSlotPos, i)[0] != 0:
				attrCount += 1

		if attrCount<4:
			return True

		return False

	def __AttachMobileTooltipIconButtons(self, slotIndex):
		if not getattr(app, "ENABLE_OPENGL", 0) or not self.tooltipItem:
			return
		tt = self.tooltipItem
		# Hide any legacy text-based mobile action buttons if uitooltip.py created them
		for attrName in ("mobileActionBtns", "mobileButtons", "_mobileActionWidgets"):
			oldList = getattr(tt, attrName, None)
			if oldList:
				for w in oldList:
					try:
						w.Hide()
					except:
						pass
		for ch in list(getattr(tt, "childrenList", [])):
			if ch.__class__.__name__ == "MobileTooltipButton":
				try:
					ch.Hide()
				except:
					pass

		itemVnum = player.GetItemIndex(slotIndex)
		if itemVnum <= 0:
			return
		itemCount = player.GetItemCount(slotIndex)
		isEquip = (player.IsEquipmentSlot(slotIndex) or player.IsCostumeSlot(slotIndex))
		item.SelectItem(itemVnum)

		actions = []
		# 1. Use / Equip / Unequip Icon
		actions.append(("mark/m_tt_use_norm.tga", "mark/m_tt_use_down.tga", lambda s=slotIndex: self.__OnMobileTooltipUse(s)))
		# 2. Split Stack Icon (ÊÞÓíã)
		if not isEquip and itemCount > 1 and item.IsFlag(item.ITEM_FLAG_STACKABLE):
			actions.append(("mark/m_tt_split_norm.tga", "mark/m_tt_split_down.tga", lambda s=slotIndex: self.__OnMobileTooltipSplit(s)))
		# 3. Chat Link Icon (ÑÈØ ÈÇáÏÑÏÔÉ)
		actions.append(("mark/m_tt_link_norm.tga", "mark/m_tt_link_down.tga", lambda s=slotIndex: self.__OnMobileTooltipLink(s)))
		# 4. Bulk Chest / Box Open or Drop Info Icon
		if not isEquip and item.GetItemType() == item.ITEM_TYPE_GIFTBOX:
			actions.append(("mark/m_tt_chest_norm.tga", "mark/m_tt_chest_down.tga", lambda s=slotIndex, v=itemVnum: self.__OnMobileTooltipChest(s, v)))
		# 5. 3D Preview Icon (ãÚÇíäÉ)
		if getattr(app, "ENABLE_RENDER_TARGET", False):
			try:
				import uiRenderTarget
				if uiRenderTarget.IsCanShowItems(itemVnum):
					actions.append(("mark/m_tt_preview_norm.tga", "mark/m_tt_preview_down.tga", lambda v=itemVnum: self.__OnMobileTooltipPreview(v)))
			except:
				pass

		btnSize = 36
		btnGap = 8
		totalW = len(actions) * btnSize + (len(actions) - 1) * btnGap
		curW = max(tt.GetWidth(), totalW + 24)
		barY = tt.GetHeight() - 42 if getattr(tt, "mobileActionBtns", None) else tt.GetHeight() + 6
		if not getattr(tt, "mobileActionBtns", None):
			tt.SetSize(curW, barY + btnSize + 12)
		startX = (tt.GetWidth() - totalW) / 2

		iconBtns = []
		for idx, (upTex, dnTex, cb) in enumerate(actions):
			b = ui.Button()
			b.SetParent(tt)
			b.SetUpVisual(upTex)
			b.SetOverVisual(upTex)
			b.SetDownVisual(dnTex)
			b.SetPosition(startX + idx * (btnSize + btnGap), barY)
			b.SetEvent(cb)
			b.Show()
			iconBtns.append(b)
		tt._mobileIconBtns = iconBtns
		tt.childrenList = getattr(tt, "childrenList", []) + iconBtns

	def __OnMobileTooltipUse(self, slotIndex):
		mouseModule.mouseController.DeattachObject()
		self.wndItem.SetUseMode(False)
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()
		self.MobileDirectUseGlobalSlot(slotIndex)

	def __OnMobileTooltipSplit(self, slotIndex):
		mouseModule.mouseController.DeattachObject()
		self.wndItem.SetUseMode(False)
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()
		self.MobileOpenSplitGlobalSlot(slotIndex)

	def __OnMobileTooltipLink(self, slotIndex):
		mouseModule.mouseController.DeattachObject()
		self.wndItem.SetUseMode(False)
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()
		link = player.GetItemLink(slotIndex)
		if link:
			if self.interface and getattr(self.interface, "wndChat", None) and not self.interface.wndChat.IsEditMode():
				self.interface.wndChat.OpenChat()
			ime.PasteString(link)

	def __OnMobileTooltipChest(self, slotIndex, itemVnum):
		mouseModule.mouseController.DeattachObject()
		self.wndItem.SetUseMode(False)
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()
		cnt = player.GetItemCount(player.INVENTORY, slotIndex)
		if app.ENABLE_CHEST_OPEN_RENEWAL and cnt >= 10:
			net.SendOpenChestPacket(player.INVENTORY, slotIndex, min(200, cnt))
		elif app.__BL_CHEST_DROP_INFO__ and item.HasDropInfo(itemVnum, True) and self.interface:
			self.interface.OpenChestDropWindow(itemVnum, True)
		else:
			self.MobileDirectUseGlobalSlot(slotIndex)

	def __OnMobileTooltipPreview(self, itemVnum):
		mouseModule.mouseController.DeattachObject()
		self.wndItem.SetUseMode(False)
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()
		if self.interface and hasattr(self.interface, "OpenRenderTargetWindow"):
			self.interface.OpenRenderTargetWindow(0, itemVnum)

	def __OnMobileTooltipCancel(self):
		mouseModule.mouseController.DeattachObject()
		self.wndItem.SetUseMode(False)
		if self.tooltipItem:
			self.tooltipItem.HideToolTip()

	def ShowToolTip(self, slotIndex):
		if None != self.tooltipItem:
			self.tooltipItem.SetInventoryItem(slotIndex)
			if app.ENABLE_IKASHOP_RENEWAL and not getattr(app, "ENABLE_OPENGL", 0):
				board = ikashop.GetBusinessBoard()
				if board and (board.IsShow() or board.IsCreatingAuction()):
					item.SelectItem(player.GetItemIndex(player.INVENTORY, slotIndex))
					if not item.IsAntiFlag(item.ANTIFLAG_GIVE) and not item.IsAntiFlag(item.ANTIFLAG_MYSHOP):
						self.tooltipItem.AppendTextLine(localeInfo.IKASHOP_BUSINESS_SELL_ITEM_TOOLTIP)
			if self.interface.dlgExchange.IsShow():
				self.tooltipItem.AppendTradeableInformation()

	if app.BL_MOVE_COSTUME_ATTR:
		def __CanChangeCostumeAttrList(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum == 0:
				return False
			
			item.SelectItem(dstItemVNum)
			
			if item.GetItemType() !=item.ITEM_TYPE_COSTUME:	 
				return False
			
			# if item.GetItemSubType() == item.COSTUME_TYPE_ACCE:
			# 	return False
			
			# if item.GetItemSubType() == item.COSTUME_TYPE_MOUNT:
			# 	return False	  
			
			for i in xrange(player.METIN_SOCKET_MAX_NUM):
				type, value = player.GetItemAttribute(dstSlotPos, i)
				if type != 0:
					return True
			
			return False
		
		def __CanResetCostumeAttr(self, dstSlotPos):
			dstItemVNum = player.GetItemIndex(dstSlotPos)
			if dstItemVNum == 0:
				return False
			
			item.SelectItem(dstItemVNum)
			
			if item.GetItemType() !=item.ITEM_TYPE_COSTUME:	 	  
				return False
			
			# if item.GetItemSubType() == item.COSTUME_TYPE_ACCE:
			# 	return False
			
			# if item.GetItemSubType() == item.COSTUME_TYPE_MOUNT:
			# 	return False
			
			for i in xrange(player.METIN_SOCKET_MAX_NUM):
				type, value = player.GetItemAttribute(dstSlotPos, i)
				if type != 0:
					return True
			
			return False

	def OnTop(self):
		if None != self.tooltipItem:
			self.tooltipItem.SetTop()

		if app.WJ_ENABLE_TRADABLE_ICON:
			map(lambda wnd:wnd.RefreshLockedSlot(), self.bindWnds)
			self.RefreshMarkSlots()

	def OnPressEscapeKey(self):
		self.Close()
		return True

	def UseItemSlot(self, slotIndex):
		if self.DirectPetFeedRouter(slotIndex):
			return

		# Intercept right-clicks when safebox is open
		if hasattr(self, "interface") and self.interface:
			if hasattr(self.interface, "wndSafebox") and self.interface.wndSafebox and self.interface.wndSafebox.IsShow():
				
				# Safety Check: If local slotIndex >= 45, it is an equipment slot click.
				# This perfectly filters out equipment clicks without blocking inventory pages 4 and 5.
				if slotIndex >= 45:
					return

				# Convert to global slot index BEFORE moving the item
				globalSlotIndex = self.__InventoryLocalSlotPosToGlobalSlotPos(slotIndex)
				self.__MoveItemToSafebox(globalSlotIndex)
				return

		curCursorNum = app.GetCursor()
		if app.SELL == curCursorNum:
			return

		if constInfo.GET_ITEM_QUESTION_DIALOG_STATUS():
			return

		#if constInfo.IS_BONUS_CHANGER:
		#	return

		slotIndex = self.__InventoryLocalSlotPosToGlobalSlotPos(slotIndex)

# --- ADDITION: Right-Click Skillbook Shortcut ---
		if hasattr(self, "interface") and self.interface and hasattr(self.interface, "wndSkillBookCombination"):
			if self.interface.wndSkillBookCombination.IsShow():
				itemVnum = player.GetItemIndex(player.INVENTORY, slotIndex)
				item.SelectItem(itemVnum)
				if item.GetItemType() == item.ITEM_TYPE_SKILLBOOK:
					self.interface.wndSkillBookCombination.AddSkillBookByRightClick(player.INVENTORY, slotIndex)
					return
		# ------------------------------------------------

		# ANTI-EXPLOIT FIX: Prevent right-clicking items locked by other UIs 
		# (e.g., Skillbook UI, Refine window) into the Ikarus Shop.
		try:
			if player.IsLockedCell(player.INVENTORY, slotIndex):
				return
		except:
			pass

		if app.ENABLE_IKASHOP_RENEWAL:
			board = ikashop.GetBusinessBoard()
			if board:
				item.SelectItem(player.GetItemIndex(player.INVENTORY, slotIndex))
				if not item.IsAntiFlag(item.ANTIFLAG_GIVE) and not item.IsAntiFlag(item.ANTIFLAG_MYSHOP):
					if board.IsCreatingAuction():
						ikashop.AddItemOnAuction(player.INVENTORY, slotIndex)
						return
					elif board.IsShow():
						ikashop.AddItemOnShop(player.INVENTORY, slotIndex)
						return
						
			if app.EXTEND_IKASHOP_ULTIMATE:
				itemVnum = player.GetItemIndex(player.INVENTORY, slotIndex)
				if itemVnum == 52000:
					shopSkinBoard = ikashop.GetShopSkinBoard()
					if shopSkinBoard:
						shopSkinBoard.Open()
					return
				elif itemVnum == 51998:
					if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
						for i in xrange(min(player.GetItemCount(player.INVENTORY, slotIndex), 10)):
							self.__UseItem(slotIndex)
						self.OverOutItem()
						return

		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			if self.wndDragonSoulRefine.IsShow():
				self.wndDragonSoulRefine.AutoSetItem((player.INVENTORY, slotIndex), 1)
				return
		if app.ENABLE_ACCE_COSTUME_SYSTEM:
			if self.isShowAcceWindow():
				acce.Add(player.INVENTORY, slotIndex, 255)
				return

##########################################
		if self.interface.dlgExchange.IsShow() and (app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL)):
			if not player.IsEquipmentSlot(slotIndex):
				item.SelectItem(player.GetItemIndex(slotIndex))
				emptyExchangeSlots = self.GetExchangeEmptyItemPos(item.GetItemSize()[1])
				if emptyExchangeSlots == -1:
					return

				if item.IsAntiFlag(item.ANTIFLAG_GIVE):
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.EXCHANGE_CANNOT_GIVE)
					return

				net.SendExchangeItemAddPacket(player.INVENTORY, slotIndex, emptyExchangeSlots[0])

				if app.WJ_ENABLE_TRADABLE_ICON:
					self.interface.dlgExchange.lockedItems[emptyExchangeSlots[0]] = (player.INVENTORY, slotIndex / player.INVENTORY_PAGE_SIZE, slotIndex % player.INVENTORY_PAGE_SIZE)
					self.interface.dlgExchange.RefreshLockedSlot()
		else:
		##########################################
			self.__UseItem(slotIndex)
			mouseModule.mouseController.DeattachObject()
			self.OverOutItem()

	def __MoveItemToSafebox(self, slotIndex):
		# Safety Check: Block items locked by active trade/refine/shop windows
		try:
			if player.IsLockedCell(player.INVENTORY, slotIndex):
				return
		except:
			try:
				if player.IsLockedCell(slotIndex):
					return
			except:
				pass

		itemVnum = player.GetItemIndex(player.INVENTORY, slotIndex)
		if itemVnum == 0:
			return
			
		import item
		item.SelectItem(itemVnum)
		(width, height) = item.GetItemSize()
		
		safeboxSlotPos = self.__FindEmptySafeboxSlot(width, height)
		if safeboxSlotPos == -1:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.SAFEBOX_NOT_ENOUGH_SPACE)
			return
			
		# CORRECTED: Removed player.INVENTORY to match the 2-argument binary structure
		net.SendSafeboxCheckinPacket(slotIndex, safeboxSlotPos)

	def __FindEmptySafeboxSlot(self, width, height):
		import safebox
		import item
		
		pageSize = safebox.SAFEBOX_PAGE_SIZE
		totalSlots = pageSize * 3 # 3 Safebox Pages Capacity
		LINE_COUNT = safebox.SAFEBOX_SLOT_X_COUNT 
		
		# Step 1: Initialize a blank virtual grid layout (False = Empty)
		virtualGrid = [False] * totalSlots
		
		# Step 2: Scan and map out full multi-slot dimensions of all items
		for i in xrange(totalSlots):
			itemVnum = safebox.GetItemID(i)
			if itemVnum != 0:
				item.SelectItem(itemVnum)
				(itemWidth, itemHeight) = item.GetItemSize()
				
				# Block every single slot occupied by this item's height/width
				for y in xrange(itemHeight):
					for x in xrange(itemWidth):
						slotToMark = i + x + (y * LINE_COUNT)
						if slotToMark < totalSlots:
							virtualGrid[slotToMark] = True

		# Step 3: Run placement search against the accurately mapped matrix
		for i in xrange(totalSlots):
			if self.__IsEmptySafeboxGrid(i, width, height, virtualGrid):
				return i
		return -1

	def __IsEmptySafeboxGrid(self, slotIndex, width, height, virtualGrid):
		import safebox
		LINE_COUNT = safebox.SAFEBOX_SLOT_X_COUNT 
		pageSize = safebox.SAFEBOX_PAGE_SIZE
		
		localSlot = slotIndex % pageSize
		slotX = localSlot % LINE_COUNT
		
		# Prevent horizontal line wrapping boundary overflow
		if slotX + width > LINE_COUNT:
			return False
			
		for y in xrange(height):
			for x in xrange(width):
				targetSlot = slotIndex + x + (y * LINE_COUNT)
				
				# Prevent vertical page bleeding between safebox tabs
				if (slotIndex / pageSize) != (targetSlot / pageSize):
					return False
					
				# Absolute safety limits check
				if targetSlot >= len(virtualGrid): 
					return False
					
				# Check against the pre-computed item footprint matrix
				if virtualGrid[targetSlot]:
					return False
		return True

	def GetExchangeEmptyItemPos(self, itemHeight):
		inventorySize = exchange.EXCHANGE_ITEM_MAX_NUM
		inventoryWidth = 4 # Change it to your Trade-Window with ( Metin2 default is 4, Trade Renewal is 6 )
		GetBlockedSlots = lambda slot, size: [slot+(round*inventoryWidth) for round in xrange(size)] 
		blockedSlots = [element for sublist in [GetBlockedSlots(slot, item.GetItemSize(item.SelectItem(exchange.GetItemVnumFromSelf(slot)))[1]) for slot in xrange(inventorySize) if exchange.GetItemVnumFromSelf(slot) != 0] for element in sublist] 
		freeSlots = [slot for slot in xrange(inventorySize) if not slot in blockedSlots and not True in [e in blockedSlots for e in [slot+(round*inventoryWidth) for round in xrange(itemHeight)]]] 
		return [freeSlots, -1][len(freeSlots) == 0]

	def __UseItem(self, slotIndex):
		ItemVNum = player.GetItemIndex(slotIndex)
		item.SelectItem(ItemVNum)
		if app.ENABLE_AURA_SYSTEM:
			if player.IsAuraRefineWindowOpen():
				self.__UseItemAura(slotIndex)
				return
# --- ADDITION: Chest Open Renewal (Shift + Right Click) ---
		if app.ENABLE_CHEST_OPEN_RENEWAL and (item.GetItemType() == item.ITEM_TYPE_GIFTBOX) and app.IsPressed(app.DIK_LSHIFT):
			itemUseCount = player.GetItemCount(player.INVENTORY, slotIndex)
			
			# Block bulk open if less than 10 boxes
			if itemUseCount >= 10:
				itemUseCount = 200 if itemUseCount > 200 else itemUseCount
				net.SendOpenChestPacket(player.INVENTORY, slotIndex, itemUseCount)
				return
		# --------------------------------------------------------
		if app.__BL_CHEST_DROP_INFO__:
			if app.IsPressed(app.DIK_LCONTROL):
				isMain = not app.IsPressed(app.DIK_LSHIFT)
				if item.HasDropInfo(ItemVNum, isMain) and self.interface:
					self.interface.OpenChestDropWindow(ItemVNum, isMain)
				return
		if app.BL_MOVE_COSTUME_ATTR:
			if self.interface.AttachInvenItemToOtherWindowSlot(slotIndex):
				return
		if app.BL_TRANSMUTATION_SYSTEM:
			if player.GetChangeLookWindowOpen() == 1:
				return
		if item.IsFlag(item.ITEM_FLAG_CONFIRM_WHEN_USE):
			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText(localeInfo.INVENTORY_REALLY_USE_ITEM)
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.__UseItemQuestionDialog_OnAccept))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.__UseItemQuestionDialog_OnCancel))
			self.questionDialog.Open()
			self.questionDialog.slotIndex = slotIndex

			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)
		elif ItemVNum == 72327 or ItemVNum == 72329 or ItemVNum == 72328 and app.ENABLE_12ZI:
			self.questionDialog = uiCommon.QuestionDialog()
			self.questionDialog.SetText(self.GetConfirmQuestion(ItemVNum))
			(width, height) = self.questionDialog.GetTextSize()
			self.questionDialog.SetWidth(width+16)
			self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.__UseItemQuestionDialog_OnAccept))
			self.questionDialog.SetCancelEvent(ui.__mem_func__(self.__UseItemQuestionDialog_OnCancel))
			self.questionDialog.Open()
			self.questionDialog.slotIndex = slotIndex

			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)
		else:
			self.__SendUseItemPacket(slotIndex)
			#net.SendItemUsePacket(slotIndex)

	if app.ENABLE_12ZI:
		def GetConfirmQuestion(self, vnum):
			item.SelectItem(vnum)
			if vnum == 72327 or vnum == 72329:
				return localeInfo.CHARGE_BEAD_QUESTION % (item.GetValue(0))
			elif vnum == 72328:
				return localeInfo.UNLIMIT_ENTER_CZ_QUESTION % (item.GetValue(0))
			else:
				return localeInfo.INVENTORY_REALLY_USE_ITEM2

	def __UseItemQuestionDialog_OnCancel(self):
		self.OnCloseQuestionDialog()

	def __UseItemQuestionDialog_OnAccept(self):
		self.__SendUseItemPacket(self.questionDialog.slotIndex)
		self.OnCloseQuestionDialog()

	def __SendUseItemToItemPacket(self, srcSlotPos, dstSlotPos):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.USE_ITEM_FAILURE_PRIVATE_SHOP)
			return

		dstItemVNum = player.GetItemIndex(dstSlotPos)
		srcItemVNum = player.GetItemIndex(srcSlotPos)
		if constInfo.ENABLE_SELF_STACK_SCROLLS and dstItemVNum == srcItemVNum:
			self.__SendMoveItemPacket(srcSlotPos, dstSlotPos, 0)
		else:
			net.SendItemUseToItemPacket(srcSlotPos, dstSlotPos)

	def __SendUseItemPacket(self, slotPos):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.USE_ITEM_FAILURE_PRIVATE_SHOP)
			return

		net.SendItemUsePacket(slotPos)

	def __SendMoveItemPacket(self, srcSlotPos, dstSlotPos, srcItemCount):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.MOVE_ITEM_FAILURE_PRIVATE_SHOP)
			return

		net.SendItemMovePacket(srcSlotPos, dstSlotPos, srcItemCount)

	def SetDragonSoulRefineWindow(self, wndDragonSoulRefine):
		if app.ENABLE_DRAGON_SOUL_SYSTEM:
			self.wndDragonSoulRefine = wndDragonSoulRefine

	if app.BL_TRANSMUTATION_SYSTEM:
		def __AddHighlightSlotChangeLook(self, slotIndex):
			if not slotIndex in self.listHighlightedChangeLookSlot:
				self.listHighlightedChangeLookSlot.append(slotIndex)

		def __DelHighlightSlotChangeLook(self, slotIndex):
			if slotIndex in self.listHighlightedChangeLookSlot:
				if slotIndex >= player.INVENTORY_PAGE_SIZE:
					self.wndItem.DeactivateSlot(slotIndex - (self.inventoryPageIndex * player.INVENTORY_PAGE_SIZE) )
				else:
					self.wndItem.DeactivateSlot(slotIndex)
				self.listHighlightedChangeLookSlot.remove(slotIndex)

	def OnMoveWindow(self, x, y):
		if getattr(app, "ENABLE_OPENGL", 0):
			if getattr(self, "wndMobileEquip", None) and not getattr(self, "_syncingMobileEquipPos", False):
				self._syncingMobileEquipPos = True
				self.wndMobileEquip.SetPosition(max(4, x - self.__GetMobileEquipGap()), y)
				self._syncingMobileEquipPos = False
			board = self.GetChild2("board") or self
			self.__AlignMobileChildren(board)
		if self.wndBelt:
			self.wndBelt.AdjustPositionAndSize()

		if self.interface and self.interface.wndSpecialStorage and self.interface.wndSpecialStorage.IsShow():
			self.interface.wndSpecialStorage.AdjustPosition()

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def SetAcceWindow(self, wndAcceCombine, wndAcceAbsorption):
			self.wndAcceCombine = wndAcceCombine
			self.wndAcceAbsorption = wndAcceAbsorption

		def isShowAcceWindow(self):
			if self.wndAcceCombine:
				if self.wndAcceCombine.IsShow():
					return 1
			if self.wndAcceAbsorption:
				if self.wndAcceAbsorption.IsShow():
					return 1
			return 0

	if app.ENABLE_HIDE_COSTUME_SYSTEM:
		def RefreshVisibleCostume(self):
			if self.wndCostume:
				self.wndCostume.RefreshVisibleCostume()
			else:
				self.wndCostume = CostumeWindow(self)
				self.wndCostume.RefreshVisibleCostume()



	if app.ENABLE_AURA_SYSTEM:
		def __UseItemAuraQuestionDialog_OnAccept(self):
			self.questionDialog.Close()
			net.SendAuraRefineCheckIn(*(self.questionDialog.srcItem + self.questionDialog.dstItem + (player.GetAuraRefineWindowType(),)))
			self.questionDialog.srcItem = (0, 0)
			self.questionDialog.dstItem = (0, 0)

		def __UseItemAuraQuestionDialog_Close(self):
			self.questionDialog.Close()

			self.questionDialog.srcItem = (0, 0)
			self.questionDialog.dstItem = (0, 0)

		def __UseItemAura(self, slotIndex):
			AuraSlot = player.FineMoveAuraItemSlot()
			UsingAuraSlot = player.FindActivatedAuraSlot(player.INVENTORY, slotIndex)
			AuraVnum = player.GetItemIndex(slotIndex)
			item.SelectItem(AuraVnum)
			if player.GetAuraCurrentItemSlotCount() >= player.AURA_SLOT_MAX <= UsingAuraSlot:
				return

			if player.IsEquipmentSlot(slotIndex):
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_EQUIPITEM)
				return

			if app.ENABLE_SOULBIND_SYSTEM and player.GetItemSealDate(player.INVENTORY, slotIndex) in (-1, 2147483647, item.E_SEAL_DATE_UNLIMITED_TIMESTAMP):
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_SEALITEM)
				return
			if player.GetAuraRefineWindowType() == player.AURA_WINDOW_TYPE_ABSORB:
				isAbsorbItem = False
				if item.GetItemType() == item.ITEM_TYPE_COSTUME:
					if item.GetItemSubType() == item.COSTUME_TYPE_AURA:
						if player.GetItemMetinSocket(slotIndex, player.ITEM_SOCKET_AURA_DRAIN_ITEM_VNUM) == 0:
							if UsingAuraSlot == player.AURA_SLOT_MAX:
								if AuraSlot != player.AURA_SLOT_MAIN:
									return

								net.SendAuraRefineCheckIn(player.INVENTORY, slotIndex, player.AURA_REFINE, AuraSlot, player.GetAuraRefineWindowType())

						else:
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_ABSORBITEM)
							return

					else:
						chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_ABSORBITEM)
						return

				elif item.GetItemType() == item.ITEM_TYPE_ARMOR:
					if item.GetItemSubType() in [item.ARMOR_SHIELD, item.ARMOR_WRIST, item.ARMOR_NECK, item.ARMOR_EAR]:
						if player.FindUsingAuraSlot(player.AURA_SLOT_MAIN) == player.NPOS():
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_REGISTER_AURAITEM)
							return

						isAbsorbItem = True
					else:
						chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_ABSORBITEM)
						return

				else:
					chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_ABSORBITEM)
					return

				if isAbsorbItem:
					if UsingAuraSlot == player.AURA_SLOT_MAX:
						if AuraSlot != player.AURA_SLOT_SUB:
							if player.FindUsingAuraSlot(player.AURA_SLOT_SUB) == player.NPOS():
								AuraSlot = player.AURA_SLOT_SUB
							else:
								return

						self.questionDialog = uiCommon.QuestionDialog()
						self.questionDialog.SetText(localeInfo.AURA_NOTICE_DEL_ABSORDITEM)
						self.questionDialog.SetAcceptEvent(ui.__mem_func__(self.__UseItemAuraQuestionDialog_OnAccept))
						self.questionDialog.SetCancelEvent(ui.__mem_func__(self.__UseItemAuraQuestionDialog_Close))
						self.questionDialog.srcItem = (player.INVENTORY, slotIndex)
						self.questionDialog.dstItem = (player.AURA_REFINE, AuraSlot)
						self.questionDialog.Open()

			elif player.GetAuraRefineWindowType() == player.AURA_WINDOW_TYPE_GROWTH:
				if UsingAuraSlot == player.AURA_SLOT_MAX:
					if AuraSlot == player.AURA_SLOT_MAIN:
						if item.GetItemType() == item.ITEM_TYPE_COSTUME:
							if item.GetItemSubType() == item.COSTUME_TYPE_AURA:
								socketLevelValue = player.GetItemMetinSocket(slotIndex, player.ITEM_SOCKET_AURA_CURRENT_LEVEL)
								curLevel = (socketLevelValue / 100000) - 1000
								curExp = socketLevelValue % 100000;
								if curLevel >= player.AURA_MAX_LEVEL:
									chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_MAX_LEVEL)
									return

								if curExp >= player.GetAuraRefineInfo(curLevel, player.AURA_REFINE_INFO_NEED_EXP):
									chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_GROWTHITEM)
									return

								net.SendAuraRefineCheckIn(player.INVENTORY, slotIndex, player.AURA_REFINE, AuraSlot, player.GetAuraRefineWindowType())

							else:
								chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_AURAITEM)
								return

						else:
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_AURAITEM)
							return

					elif AuraSlot == player.AURA_SLOT_SUB:
						if player.FindUsingAuraSlot(player.AURA_SLOT_MAIN) != player.NPOS():
							if item.GetItemType() == item.ITEM_TYPE_RESOURCE:
								if item.GetItemSubType() == item.RESOURCE_AURA:
									if UsingAuraSlot == player.AURA_SLOT_MAX:
										if AuraSlot != player.AURA_SLOT_SUB:
											return

										net.SendAuraRefineCheckIn(player.INVENTORY, slotIndex, player.AURA_REFINE, AuraSlot, player.GetAuraRefineWindowType())
								else:
									chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_AURARESOURCE)
									return

							else:
								chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_AURARESOURCE)
								return

						else:
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_REGISTER_AURAITEM)
							return

			elif player.GetAuraRefineWindowType() == player.AURA_WINDOW_TYPE_EVOLVE:
				if UsingAuraSlot == player.AURA_SLOT_MAX:
					if AuraSlot == player.AURA_SLOT_MAIN:
						if item.GetItemType() == item.ITEM_TYPE_COSTUME:
							if item.GetItemSubType() == item.COSTUME_TYPE_AURA:
								socketLevelValue = player.GetItemMetinSocket(slotIndex, player.ITEM_SOCKET_AURA_CURRENT_LEVEL)
								curLevel = (socketLevelValue / 100000) - 1000
								curExp = socketLevelValue % 100000;
								if curLevel >= player.AURA_MAX_LEVEL:
									chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_MAX_LEVEL)
									return

								if curLevel != player.GetAuraRefineInfo(curLevel, player.AURA_REFINE_INFO_LEVEL_MAX) or curExp < player.GetAuraRefineInfo(curLevel, player.AURA_REFINE_INFO_NEED_EXP):
									chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_EVOLUTION_ITEM)
									return

								if player.FindUsingAuraSlot(AuraSlot) != player.NPOS():
									return

								net.SendAuraRefineCheckIn(player.INVENTORY, slotIndex, player.AURA_REFINE, AuraSlot, player.GetAuraRefineWindowType())

							else:
								chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_AURAITEM)
								return

						else:
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_AURAITEM)
							return

					elif AuraSlot == player.AURA_SLOT_SUB:
						Cell = player.FindUsingAuraSlot(player.AURA_SLOT_MAIN)
						if Cell == player.NPOS():
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_POSSIBLE_REGISTER_AURAITEM)
							return

						socketLevelValue = player.GetItemMetinSocket(*(Cell + (player.ITEM_SOCKET_AURA_CURRENT_LEVEL,)))
						curLevel = (socketLevelValue / 100000) - 1000
						curExp = socketLevelValue % 100000;
						if curLevel >= player.AURA_MAX_LEVEL:
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_MAX_LEVEL)
							return

						if curExp < player.GetAuraRefineInfo(curLevel, player.AURA_REFINE_INFO_NEED_EXP):
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_EVOLUTION_ITEM)
							return

						if AuraVnum != player.GetAuraRefineInfo(curLevel, player.AURA_REFINE_INFO_MATERIAL_VNUM):
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_EVOLUTION_ITEM)
							return

						if player.GetItemCount(slotIndex) < player.GetAuraRefineInfo(curLevel, player.AURA_REFINE_INFO_MATERIAL_COUNT):
							chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.AURA_IMPOSSIBLE_EVOLUTION_ITEMCOUNT)
							return

						if UsingAuraSlot == player.AURA_SLOT_MAX:
							if AuraSlot != player.AURA_SLOT_MAX:
								if player.FindUsingAuraSlot(AuraSlot) != player.NPOS():
									return

							net.SendAuraRefineCheckIn(player.INVENTORY, slotIndex, player.AURA_REFINE, AuraSlot, player.GetAuraRefineWindowType())
