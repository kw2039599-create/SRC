import ui
import uiScriptLocale
import wndMgr
import player
import miniMap
import localeInfo
import net
import app
import colorInfo
import constInfo
import background
import chr
from constInfo import TextColor
if app.BL_MAILBOX:
	import mail
	import uiToolTip
if app.BL_KILL_BAR:
	import playersettingmodule
	import item
import time
if app.ENABLE_NPC_LOCATION_HELPER:
	import uinpclocationhelper
	import npcLocationHelper

	_LAST_ATLAS_TYPE = miniMap.ATLAS_TYPE_SMALL

	def _GetLastAtlasType():
		return _LAST_ATLAS_TYPE

	def _SetLastAtlasType(v):
		global _LAST_ATLAS_TYPE
		_LAST_ATLAS_TYPE = int(v)

class MapTextToolTip(ui.Window):
	def __init__(self):
		ui.Window.__init__(self)

		textLine = ui.TextLine()
		textLine.SetParent(self)
		textLine.SetHorizontalAlignCenter()
		textLine.SetOutline()
		textLine.SetHorizontalAlignRight()
		textLine.Show()
		self.textLine = textLine

	def __del__(self):
		ui.Window.__del__(self)

	def SetText(self, text):
		self.textLine.SetText(text)

	def SetTooltipPosition(self, PosX, PosY):
		if localeInfo.IsARABIC():
			w, h = self.textLine.GetTextSize()
			self.textLine.SetPosition(PosX - w - 5, PosY)
		else:
			self.textLine.SetPosition(PosX - 5, PosY)

	def SetTextColor(self, TextColor):
		self.textLine.SetPackedFontColor(TextColor)

	def GetTextSize(self):
		return self.textLine.GetTextSize()

class AtlasWindow(ui.ScriptWindow):

	class AtlasRenderer(ui.Window):
		def __init__(self):
			ui.Window.__init__(self)
			self.AddFlag("not_pick")

		def OnUpdate(self):
			miniMap.UpdateAtlas()

		def OnRender(self):
			(x, y) = self.GetGlobalPosition()
			fx = float(x)
			fy = float(y)

			miniMap.RenderAtlas(fx, fy)

			# Mobile: the way of a tap-to-walk and its destination, drawn over the picture
			if getattr(app, "ENABLE_OPENGL", 0):
				try:
					import uiMobileMap
					uiMobileMap.RenderWalkOnAtlas()
				except Exception:
					pass

		def HideAtlas(self):
			miniMap.HideAtlas()

		def ShowAtlas(self):
			miniMap.ShowAtlas()

	def __init__(self):
		self.tooltipInfo = MapTextToolTip()
		self.tooltipInfo.Hide()
		self.infoGuildMark = ui.MarkBox()
		self.infoGuildMark.Hide()
		self.AtlasMainWindow = None
		self.mapName = ""
		self.board = 0
		if app.ENABLE_NPC_LOCATION_HELPER:
			self.miniMapOwner = None
			self.btnNPCHelperAtlas = None

		ui.ScriptWindow.__init__(self)

	def __del__(self):
		ui.ScriptWindow.__del__(self)

	def SetMapName(self, mapName):
		if 949==app.GetDefaultCodePage():
			try:
				self.board.SetTitleName(localeInfo.MINIMAP_ZONE_NAME_DICT[mapName])
			except:
				pass

	def LoadWindow(self):
		try:
			pyScrLoader = ui.PythonScriptLoader()
			pyScrLoader.LoadScriptFile(self, "UIScript/AtlasWindow.py")
		except:
			import exception
			exception.Abort("AtlasWindow.LoadWindow.LoadScript")

		try:
			self.board = self.GetChild("board")

		except:
			import exception
			exception.Abort("AtlasWindow.LoadWindow.BindObject")

		self.AtlasMainWindow = self.AtlasRenderer()
		self.board.SetCloseEvent(self.Hide)
		self.AtlasMainWindow.SetParent(self.board)
		self.AtlasMainWindow.SetPosition(7, 30)
		self.tooltipInfo.SetParent(self.board)
		self.infoGuildMark.SetParent(self.board)
		self.SetPosition(wndMgr.GetScreenWidth() - 136 - 256 - 10, 0)
		if getattr(app, "ENABLE_OPENGL", 0) and hasattr(self.board, "SetOnMouseLeftButtonUpEvent"):
			# Mobile: a tap on the map walks the character there (uimobilemap.py)
			self.board.SetOnMouseLeftButtonUpEvent(ui.__mem_func__(self.OnMobileAtlasTap))
		elif app.ENABLE_MINIMAP_TELEPORT_CLICK:
			self.board.SetOnMouseLeftButtonUpEvent(ui.__mem_func__(self.OnMouseLeftButtonUpEvent))
		self.Hide()

		miniMap.RegisterAtlasWindow(self)

	if app.ENABLE_MINIMAP_TELEPORT_CLICK:
		def OnMouseLeftButtonUpEvent(self):
			(mouseX, mouseY) = wndMgr.GetMousePosition()
			(bFind, sName, iPosX, iPosY, dwTextColor, dwGuildID) = miniMap.GetAtlasInfo(mouseX, mouseY)
			if chr.IsGameMaster(player.GetMainCharacterIndex()):
				net.SendChatPacket("/goto {} {}".format(iPosX, iPosY))

	def OnMobileAtlasTap(self):
		try:
			import uiMobileMap
			if uiMobileMap.OnAtlasTap(self):
				return
		except Exception, e:
			import dbg
			dbg.TraceError("AtlasWindow.OnMobileAtlasTap: %s" % str(e))
			return
		# A client built before tap-to-walk: do what a tap did before.
		if app.ENABLE_MINIMAP_TELEPORT_CLICK:
			self.OnMouseLeftButtonUpEvent()

	@ui.WindowDestroy
	def Destroy(self):
		self.Hide()
		miniMap.UnregisterAtlasWindow()
		self.ClearDictionary()
		self.AtlasMainWindow = None
		self.tooltipAtlasClose = 0
		self.tooltipInfo = None
		self.infoGuildMark = None
		self.board = None
		if app.ENABLE_NPC_LOCATION_HELPER:
			self.btnNPCHelperAtlas = None

	def OnUpdate(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			mobilePos = self.GetGlobalPosition()
			if mobilePos != getattr(self, "_mobileLastPos", None):
				self._mobileLastPos = mobilePos
				self._mobileMovedTime = app.GetTime()

		if not self.tooltipInfo or not self.infoGuildMark or not self.board:
			return

		if app.ENABLE_NPC_LOCATION_HELPER:
			try:
				self.RefreshNPCHelperAtlasButton()
			except Exception:
				pass

		self.infoGuildMark.Hide()
		self.tooltipInfo.Hide()

		if False == self.board.IsIn():
			return

		(mouseX, mouseY) = wndMgr.GetMousePosition()
		(bFind, sName, iPosX, iPosY, dwTextColor, dwGuildID) = miniMap.GetAtlasInfo(mouseX, mouseY)

		if False == bFind:
			return

		if "empty_guild_area" == sName:
			sName = localeInfo.GUILD_EMPTY_AREA

		if localeInfo.IsARABIC() and sName[-1].isalnum():
			self.tooltipInfo.SetText("(%s)%d, %d" % (sName, iPosX, iPosY))
		else:
			self.tooltipInfo.SetText("%s(%d, %d)" % (sName, iPosX, iPosY))

		(x, y) = self.GetGlobalPosition()
		self.tooltipInfo.SetTooltipPosition(mouseX - x, mouseY - y)
		self.tooltipInfo.SetTextColor(dwTextColor)
		self.tooltipInfo.Show()
		self.tooltipInfo.SetTop()

		if 0 != dwGuildID:
			textWidth, textHeight = self.tooltipInfo.GetTextSize()
			self.infoGuildMark.SetIndex(dwGuildID)
			self.infoGuildMark.SetPosition(mouseX - x - textWidth - 18 - 5, mouseY - y)
			self.infoGuildMark.Show()

	def Hide(self):
		if self.AtlasMainWindow:
			self.AtlasMainWindow.HideAtlas()
			self.AtlasMainWindow.Hide()
		ui.ScriptWindow.Hide(self)
		self.IsShowWindowValue = False

	def IsShowWindow(self):
		return getattr(self, "IsShowWindowValue", False)

	def Show(self):
		if app.ENABLE_NPC_LOCATION_HELPER:
			owner = getattr(self, "miniMapOwner", None)
			useHelperType = (owner and getattr(owner, "_activeAtlasType", miniMap.ATLAS_TYPE_SMALL) == miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER)
			if not useHelperType:
				miniMap.SetAtlasNpcHelperView(0)
				miniMap.SetAtlasScale(1.0)
				miniMap.ChangeAtlasRenderPos(0.0, 0.0)

		if self.AtlasMainWindow:
			(bGet, iSizeX, iSizeY) = miniMap.GetAtlasSize()
			if bGet:
				self.SetSize(iSizeX + 15, iSizeY + 38)

				if localeInfo.IsARABIC():
					self.board.SetPosition(iSizeX+15, 0)

				self.board.SetSize(iSizeX + 15, iSizeY + 38)
				self.AtlasMainWindow.ShowAtlas()
				self.AtlasMainWindow.Show()

		ui.ScriptWindow.Show(self)
		self.IsShowWindowValue = True

		if app.ENABLE_NPC_LOCATION_HELPER:
			try:
				self.__EnsureNPCHelperAtlasSwitchButton()
				self.__LayoutNPCHelperAtlasSwitchButton()
				self.RefreshNPCHelperAtlasButton()
			except Exception:
				pass

	def SetCenterPositionAdjust(self, x, y):
		self.SetPosition((wndMgr.GetScreenWidth() - self.GetWidth()) / 2 + x, (wndMgr.GetScreenHeight() - self.GetHeight()) / 2 + y)

	def OnPressEscapeKey(self):
		self.Hide()
		return True

	if app.ENABLE_NPC_LOCATION_HELPER:
		def SetMiniMapOwner(self, owner):
			self.miniMapOwner = owner

		def __AssignButtonImages(self, button, prefixes):
			for prefix in prefixes:
				defaultPath = prefix + "default.sub"
				if not app.IsExistFile(defaultPath):
					continue
				try:
					button.SetUpVisual(defaultPath)
					button.SetOverVisual(prefix + "over.sub")
					button.SetDownVisual(prefix + "down.sub")
					return True
				except Exception:
					pass
			return False

		def __EnsureNPCHelperAtlasSwitchButton(self):
			if self.btnNPCHelperAtlas:
				return
			if not self.board or not getattr(self.board, "titleBar", None):
				return
			btnChangeUp = "d:/ymir work/ui/pattern/btn_change_01.tga"
			if not app.IsExistFile(btnChangeUp):
				return
			btn = ui.Button()
			btn.SetParent(self.board.titleBar)
			try:
				btn.SetUpVisual(btnChangeUp)
				btn.SetOverVisual("d:/ymir work/ui/pattern/btn_change_02.tga")
				btn.SetDownVisual("d:/ymir work/ui/pattern/btn_change_03.tga")
			except Exception:
				return
			
			tip = ""
			if hasattr(uiScriptLocale, "NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP"):
				tip = uiScriptLocale.NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP
			elif hasattr(localeInfo, "NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP"):
				tip = localeInfo.NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP
				
			if tip:
				btn.SetToolTipText(tip)
			btn.SetEvent(ui.__mem_func__(self.OnClickNPCHelperAtlasButton))
			btn.Hide()
			self.btnNPCHelperAtlas = btn

		def __LayoutNPCHelperAtlasSwitchButton(self):
			if not self.btnNPCHelperAtlas:
				return
			try:
				titleBar = self.board.titleBar
				bw = self.btnNPCHelperAtlas.GetWidth()
				cw = titleBar.btnClose.GetWidth()
				tw = titleBar.GetWidth()
				self.btnNPCHelperAtlas.SetPosition(tw - cw - bw - 8, 0)
			except Exception:
				pass

		def RefreshNPCHelperAtlasButton(self):
			if not self.btnNPCHelperAtlas:
				return
			if getattr(app, "ENABLE_OPENGL", 0):
				# Mobile: the atlas has no button for the greater map (holding the minimap shows a large one)
				try:
					self.btnNPCHelperAtlas.Hide()
				except Exception:
					pass
				return
			if not getattr(self, "IsShowWindowValue", False):
				try:
					self.btnNPCHelperAtlas.Hide()
				except Exception:
					pass
				return
			try:
				import npcLocationHelper
			except ImportError:
				npcLocationHelper = None
			if npcLocationHelper and npcLocationHelper.IsActive():
				tip = ""
				if hasattr(uiScriptLocale, "NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP"):
					tip = uiScriptLocale.NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP
				elif hasattr(localeInfo, "NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP"):
					tip = localeInfo.NPC_HELPER_ATLAS_SWITCH_TO_NPC_LOCATION_HELPER_BUTTON_TOOLTIP
				if tip:
					try:
						self.btnNPCHelperAtlas.SetToolTipText(tip)
					except Exception:
						pass
				self.btnNPCHelperAtlas.Show()
			else:
				self.btnNPCHelperAtlas.Hide()

		def OnClickNPCHelperAtlasButton(self):
			if not self.miniMapOwner:
				return
			self.miniMapOwner.SwitchToNPCHelperAtlas()

def __RegisterMiniMapColor(type, rgb):
	miniMap.RegisterColor(type, rgb[0], rgb[1], rgb[2])

class MiniMap(ui.ScriptWindow):

	CANNOT_SEE_INFO_MAP_DICT = {
		"metin2_map_monkeydungeon" : False,
		"metin2_map_monkeydungeon_02" : False,
		"metin2_map_monkeydungeon_03" : False,
		"metin2_map_devilsCatacomb" : False,
	}
	if app.BL_KILL_BAR:
		KILL_BAR_COOLTIME = 4.0
		KILL_BAR_MOVE_SPEED = 3.0
		KILL_BAR_MOVE_DISTANCE = 33.0
		KILL_BAR_MAX_ITEM = 5

		KILL_BAR_RACE = {
			playersettingmodule.RACE_WARRIOR_M: "|Ekill_bar/warrior_m|e",
			playersettingmodule.RACE_ASSASSIN_W	: "|Ekill_bar/assassin_w|e",
			playersettingmodule.RACE_SURA_M		: "|Ekill_bar/sura_m|e",
			playersettingmodule.RACE_SHAMAN_W	: "|Ekill_bar/shaman_w|e",
			playersettingmodule.RACE_WARRIOR_W	: "|Ekill_bar/warrior_w|e",
			playersettingmodule.RACE_ASSASSIN_M	: "|Ekill_bar/assassin_m|e",
			playersettingmodule.RACE_SURA_W		: "|Ekill_bar/sura_w|e",
			playersettingmodule.RACE_SHAMAN_M	: "|Ekill_bar/shaman_m|e",
		}

		KILL_BAR_WEAPON_TYPE = {
			"FIST": "|Ekill_bar/fist|e",
			item.WEAPON_SWORD: "|Ekill_bar/sword|e",
			item.WEAPON_DAGGER: "|Ekill_bar/dagger|e",
			item.WEAPON_BOW: "|Ekill_bar/bow|e",
			item.WEAPON_TWO_HANDED: "|Ekill_bar/twohand|e",
			item.WEAPON_BELL: "|Ekill_bar/bell|e",
			item.WEAPON_FAN: "|Ekill_bar/fan|e",
		}
	#if app.ENABLE_WOLFMAN_CHARACTER:
	#	KILL_BAR_RACE.update({ playersettingmodule.RACE_WOLFMAN_M : "|Ekill_bar/wolfman|e", })
	#	KILL_BAR_WEAPON_TYPE.update({ item.WEAPON_CLAW : "|Ekill_bar/claw|e", })
	if app.ENABLE_12ZI:
		CANNOT_SEE_INFO_MAP_DICT.update({
			"metin2_12zi_stage" : False,
		})

	def __init__(self):
		ui.ScriptWindow.__init__(self)

		self.__Initialize()

		miniMap.Create()
		miniMap.SetScale(2.0)

		self._mobileUserClickedMiniMap = False
		self.AtlasWindow = AtlasWindow()
		self.AtlasWindow.LoadWindow()
		self.AtlasWindow.Hide()

		if app.ENABLE_NPC_LOCATION_HELPER:
			self.AtlasNPCHelperWindow = None
			self._npchAtlasLoaded = False
			self._tooltipItem = None
			lastType = _GetLastAtlasType()
			if lastType not in (miniMap.ATLAS_TYPE_SMALL, miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER):
				lastType = miniMap.ATLAS_TYPE_SMALL
			self._activeAtlasType = lastType
			self.AtlasWindow.SetMiniMapOwner(self)

		self.tooltipMiniMapOpen = MapTextToolTip()
		self.tooltipMiniMapOpen.SetText(localeInfo.MINIMAP)
		self.tooltipMiniMapOpen.Show()
		self.tooltipMiniMapClose = MapTextToolTip()
		self.tooltipMiniMapClose.SetText(localeInfo.UI_CLOSE)
		self.tooltipMiniMapClose.Show()
		self.tooltipScaleUp = MapTextToolTip()
		self.tooltipScaleUp.SetText(localeInfo.MINIMAP_INC_SCALE)
		self.tooltipScaleUp.Show()
		self.tooltipScaleDown = MapTextToolTip()
		self.tooltipScaleDown.SetText(localeInfo.MINIMAP_DEC_SCALE)
		self.tooltipScaleDown.Show()
		self.tooltipAtlasOpen = MapTextToolTip()
		self.tooltipAtlasOpen.SetText(localeInfo.MINIMAP_SHOW_AREAMAP)
		self.tooltipAtlasOpen.Show()
		self.tooltipInfo = MapTextToolTip()
		self.tooltipInfo.Show()

		if miniMap.IsAtlas() or app.ENABLE_NPC_LOCATION_HELPER:
			self.tooltipAtlasOpen.SetText(localeInfo.MINIMAP_SHOW_AREAMAP)
		else:
			self.tooltipAtlasOpen.SetText(localeInfo.MINIMAP_CAN_NOT_SHOW_AREAMAP)

		self.tooltipInfo = MapTextToolTip()
		self.tooltipInfo.Show()

		self.mapName = ""
		if app.BL_MAILBOX:
			self.MailBoxGMButton = None
			self.MailBoxButton = None
			self.MailBoxEffect = None
			self.tooltipMailBoxGM = uiToolTip.ToolTip()
			self.tooltipMailBoxGM.Hide()
			self.tooptipMailBox = uiToolTip.ToolTip()
			self.tooptipMailBox.Hide()

		self.isLoaded = 0
		if app.ENABLE_PARTY_MATCH:
			self.party_match_event	= None
			self.tooltipPartyMatch = MapTextToolTip()
			self.tooltipPartyMatch.SetText(localeInfo.PARTY_MATCH_SEARCHING)
			self.tooltipPartyMatch.Show()
		self.canSeeInfo = True

		# AUTOBAN
		self.imprisonmentDuration = 0
		self.imprisonmentEndTime = 0
		self.imprisonmentEndTimeText = ""
		# END_OF_AUTOBAN
		self.sungmaheeIcon = None
		self.sungmaheeTooltip = None
		self.lastSungmaheeUpdate = 0

	def __del__(self):
		if app.ENABLE_NPC_LOCATION_HELPER and getattr(self, "AtlasNPCHelperWindow", None):
			self.AtlasNPCHelperWindow.Destroy()
			self.AtlasNPCHelperWindow = None

		if app.BL_MAILBOX:
			if self.MailBoxGMButton:
				del self.MailBoxGMButton
				self.MailBoxGMButton = None

			if self.tooltipMailBoxGM:
				del self.tooltipMailBoxGM
				self.tooltipMailBoxGM = None

			if self.tooptipMailBox:
				del self.tooptipMailBox
				self.tooptipMailBox = None
		miniMap.Destroy()
		ui.ScriptWindow.__del__(self)

	def __Initialize(self):
		self.positionInfo = 0
		#self.dataTime = 0
		self.observerCount = 0

		self.OpenWindow = 0
		self.CloseWindow = 0
		self.ScaleUpButton = 0
		self.ScaleDownButton = 0
		self.MiniMapHideButton = 0
		self.MiniMapShowButton = 0
		self.AtlasShowButton = 0
		if (app.WJ_COMBAT_ZONE):
			self.btnCombatZone = 0
		self.interface = constInfo.GetInterfaceInstance()
		self.tooltipMiniMapOpen = 0
		self.tooltipMiniMapClose = 0
		self.tooltipScaleUp = 0
		self.tooltipScaleDown = 0
		self.tooltipAtlasOpen = 0
		self.tooltipInfo = None
		self.serverInfo = None
		if app.ENABLE_PARTY_MATCH:
			self.party_match_event	= None
			self.tooltipPartyMatch	= 0
			self.PartyMatchButton	= 0
			self.PartyMatchEffect	= 0
		if app.BL_KILL_BAR:
			self.KillList = list()
		#if app.ENABLE_SHOP_SEARCH_SYSTEM:
			#self.ShopSearch=0
		if app.BL_MAILBOX:
			self.MailBoxGMButton = None
			self.MailBoxButton = None
			self.MailBoxEffect = None
			self.tooltipMailBoxGM = None
			self.tooptipMailBox = None
		self.eventInfo = None
# Snake Timer
		self.snakeTimerEndTime = 0
		self.snakeTimerText = None

	def SetMapName(self, mapName):
		self.mapName=mapName
		self.AtlasWindow.SetMapName(mapName)
		if app.ENABLE_NPC_LOCATION_HELPER and getattr(self, "AtlasNPCHelperWindow", None):
			self.AtlasNPCHelperWindow.SetMapName(mapName)
		if app.ENABLE_NPC_LOCATION_HELPER:
			self._SyncActiveAtlasEngineState()

		if self.CANNOT_SEE_INFO_MAP_DICT.has_key(mapName):
			self.canSeeInfo = False
			self.HideMiniMap()
			self.tooltipMiniMapOpen.SetText(localeInfo.MINIMAP_CANNOT_SEE)
		else:
			self.canSeeInfo = True
			self.ShowMiniMap()
			self.tooltipMiniMapOpen.SetText(localeInfo.MINIMAP)

		import background
		if str(background.GetCurrentMapName()) == "metin2_map_privateshop":
			if getattr(self, "exitShopBtn", None):
				self.exitShopBtn.Show()
		else:
			if getattr(self, "exitShopBtn", None):
				self.exitShopBtn.Hide()

	# AUTOBAN
	def SetImprisonmentDuration(self, duration):
		self.imprisonmentDuration = duration
		self.imprisonmentEndTime = app.GetGlobalTimeStamp() + duration

		self.__UpdateImprisonmentDurationText()

	def __UpdateImprisonmentDurationText(self):
		restTime = max(self.imprisonmentEndTime - app.GetGlobalTimeStamp(), 0)

		imprisonmentEndTimeText = localeInfo.SecondToDHM(restTime)
		if imprisonmentEndTimeText != self.imprisonmentEndTimeText:
			self.imprisonmentEndTimeText = imprisonmentEndTimeText
			self.serverInfo.SetText("%s: %s" % (uiScriptLocale.AUTOBAN_QUIZ_REST_TIME, self.imprisonmentEndTimeText))
	# END_OF_AUTOBAN

	def Show(self):
		self.__LoadWindow()

		ui.ScriptWindow.Show(self)

	def __LoadWindow(self):
		if self.isLoaded == 1:
			return

		self.isLoaded = 1

		try:
			pyScrLoader = ui.PythonScriptLoader()
			if localeInfo.IsARABIC():
				pyScrLoader.LoadScriptFile(self, uiScriptLocale.LOCALE_UISCRIPT_PATH + "Minimap.py")
			else:
				pyScrLoader.LoadScriptFile(self, "UIScript/MiniMap.py")
		except:
			import exception
			exception.Abort("MiniMap.LoadWindow.LoadScript")

		try:
			self.OpenWindow = self.GetChild("OpenWindow")
			self.MiniMapWindow = self.GetChild("MiniMapWindow")
			self.ScaleUpButton = self.GetChild("ScaleUpButton")
			self.ScaleDownButton = self.GetChild("ScaleDownButton")
			self.MiniMapHideButton = self.GetChild("MiniMapHideButton")
			self.AtlasShowButton = self.GetChild("AtlasShowButton")
			self.CloseWindow = self.GetChild("CloseWindow")
			self.MiniMapShowButton = self.GetChild("MiniMapShowButton")
			self.positionInfo = self.GetChild("PositionInfo")
			self.observerCount = self.GetChild("ObserverCount")
			self.snakeTimerText = self.GetChild("SnakeTimer")
			self.snakeTimerText.SetPackedFontColor(0xffffffff) # Forces pure white
			self.snakeTimerText.SetOutline() # Enables the sharp official black border
			self.snakeTimerText.Hide()
			self.serverInfo = self.GetChild("ServerInfo")
			if (app.WJ_COMBAT_ZONE):
				self.btnCombatZone = self.GetChild("BattleButton")
			if app.ENABLE_PARTY_MATCH:
				self.PartyMatchButton = self.GetChild("PartyMatchButton")
				if self.party_match_event:
					self.PartyMatchButton.SetEvent( self.party_match_event )
				self.PartyMatchButton.Show()
				self.PartyMatchEffect = self.GetChild2("PartyMatchEffect")
				if self.PartyMatchEffect:
					self.PartyMatchEffect.Hide() # Now permanently shown
			#if app.ENABLE_SHOP_SEARCH_SYSTEM:
				#self.ShopSearch = self.GetChild("SearchShop")
				#self.ShopSearch.SetEvent(ui.__mem_func__(self.ShowShopSearch))
			if app.BL_MAILBOX:
				self.MakeGmMailButton()
				self.MailBoxButton = self.GetChild("MailBoxButton")
				self.MailBoxButton.Show()
				self.MailBoxEffect = self.GetChild("MailBoxEffect")
				self.MailBoxEffect.Hide()

				if localeInfo.IsARABIC():
					(mailbox_effect_x, mailbox_effect_y) = self.MailBoxEffect.GetLocalPosition()
					self.MailBoxEffect.SetPosition(mailbox_effect_x+26, mailbox_effect_y)
					
				# FORMATTED TOOLTIP ON STARTUP:
				if self.tooptipMailBox:
					text1 = localeInfo.MAILBOX_POST_NOT_CONFIRM_INFO_1 % (0)
					text2 = localeInfo.MAILBOX_POST_NOT_CONFIRM_INFO_2 % (0, 0)
					self.tooptipMailBox.ClearToolTip()
					self.tooptipMailBox.SetThinBoardSize(11 * len(text1))
					self.tooptipMailBox.AppendTextLine(text1)
					self.tooptipMailBox.AppendTextLine(text2)
			#self.dataTime = self.GetChild("Datetime")

			self.eventInfo = self.GetChild("eventInfo")
			if self.eventInfo:
				self.eventInfo.SetEvent(ui.__mem_func__(self.Openevent))

			self.exitShopBtn = ui.Button()
			self.exitShopBtn.SetParent(self) 
			self.exitShopBtn.SetUpVisual("d:/ymir work/ui/public/xlarge_button_01.sub")
			self.exitShopBtn.SetOverVisual("d:/ymir work/ui/public/xlarge_button_02.sub")
			self.exitShopBtn.SetDownVisual("d:/ymir work/ui/public/xlarge_button_03.sub")
			self.exitShopBtn.SetText("Œ—ÊÃ")
			self.exitShopBtn.SetPosition(3, 165) 
			self.exitShopBtn.SetEvent(ui.__mem_func__(self.OnClickExitShop))
			self.exitShopBtn.Hide()

			# --> EXTEND INVISIBLE CLICK BOUNDARY <--
			self.SetSize(136, 220)

		except:
			import exception
			exception.Abort("MiniMap.LoadWindow.Bind")

		if constInfo.MINIMAP_POSITIONINFO_ENABLE==0:
			self.positionInfo.Hide()

		self.serverInfo.SetText(net.GetServerInfo())
		self.ScaleUpButton.SetEvent(ui.__mem_func__(self.ScaleUp))
		self.ScaleDownButton.SetEvent(ui.__mem_func__(self.ScaleDown))
		self.MiniMapHideButton.SetEvent(ui.__mem_func__(self.HideMiniMap))
		self.MiniMapShowButton.SetEvent(ui.__mem_func__(self.ShowMiniMap))
		if (app.WJ_COMBAT_ZONE):
			self.btnCombatZone.SetEvent(ui.__mem_func__(self.OpenCombatZoneWindow))
			self.btnCombatZone.Down()
		if miniMap.IsAtlas():
			self.AtlasShowButton.SetEvent(ui.__mem_func__(self.ToggleAtlasWindow)) # @fixme014 ShowAtlas

		self.RefreshTooltipPosition()
		self.MakeSungmaheeNotice()
		if getattr(app, "ENABLE_OPENGL", 0):
			self.__SaveOriginalMiniMapLayout()
			self.ApplyMobileClassicMode(hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode())
		self.ShowMiniMap()

	def RefreshTooltipPosition(self):
		if self.MiniMapShowButton and self.tooltipMiniMapOpen:
			(ButtonPosX, ButtonPosY) = self.MiniMapShowButton.GetGlobalPosition()
			self.tooltipMiniMapOpen.SetTooltipPosition(ButtonPosX, ButtonPosY)

		if self.MiniMapHideButton and self.tooltipMiniMapClose:
			(ButtonPosX, ButtonPosY) = self.MiniMapHideButton.GetGlobalPosition()
			self.tooltipMiniMapClose.SetTooltipPosition(ButtonPosX, ButtonPosY)

		if self.ScaleUpButton and self.tooltipScaleUp:
			(ButtonPosX, ButtonPosY) = self.ScaleUpButton.GetGlobalPosition()
			self.tooltipScaleUp.SetTooltipPosition(ButtonPosX, ButtonPosY)

		if self.ScaleDownButton and self.tooltipScaleDown:
			(ButtonPosX, ButtonPosY) = self.ScaleDownButton.GetGlobalPosition()
			self.tooltipScaleDown.SetTooltipPosition(ButtonPosX, ButtonPosY)

		if self.AtlasShowButton and self.tooltipAtlasOpen:
			(ButtonPosX, ButtonPosY) = self.AtlasShowButton.GetGlobalPosition()
			self.tooltipAtlasOpen.SetTooltipPosition(ButtonPosX, ButtonPosY)
		if app.ENABLE_PARTY_MATCH:
			(ButtonPosX, ButtonPosY) = self.PartyMatchButton.GetGlobalPosition()
			self.tooltipPartyMatch.SetTooltipPosition(ButtonPosX, ButtonPosY)
		if app.BL_MAILBOX:
			if self.MailBoxButton and self.tooptipMailBox:
				(ButtonPosX, ButtonPosY) = self.MailBoxButton.GetGlobalPosition()
				self.tooptipMailBox.SetToolTipPosition(ButtonPosX, ButtonPosY)

	@ui.WindowDestroy
	def Destroy(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			try:
				import uiMobileMap
				uiMobileMap.Destroy()
			except Exception:
				pass
		self.HideMiniMap()
		if getattr(self, "sungmaheeIcon", None):
			del self.sungmaheeIcon
			self.sungmaheeIcon = None
		if getattr(self, "sungmaheeTooltip", None):
			del self.sungmaheeTooltip
			self.sungmaheeTooltip = None
		if self.AtlasWindow:
			self.AtlasWindow.Destroy()
			self.AtlasWindow = None

		# --- FIX: TRIGGER THE NPC HELPER CLEANUP ---
		if getattr(app, "ENABLE_NPC_LOCATION_HELPER", False):
			if getattr(self, "AtlasNPCHelperWindow", None):
				self.AtlasNPCHelperWindow.Destroy()
				self.AtlasNPCHelperWindow = None
		# -------------------------------------------

		if app.BL_KILL_BAR:
			self.KillList = None
		self.ClearDictionary()

		self.__Initialize()

#	if app.ENABLE_SHOP_SEARCH_SYSTEM:
#		def ShowShopSearch(self):
#			try:
				#interface = constInfo.GetInterfaceInstance()
#				if interface:
#					interface.OpenPrivateShopSearch(0)
#			except:
#				pass

	def UpdateCurrentChannel(self, channelID):
		info = net.GetServerInfo()
		if "," in info:
			(serverName, channelName) = info.split(",", 1)
		else:
			serverName = info if info else "WorldMetin2"

		if int(channelID) == 99:
			channelName = TextColor("«·ﬁ‰«… «·⁄«„…", "d6cfce")
		else:
			channelName = TextColor("CH{}".format(channelID), "d6cfce")

		net.SetServerInfo("{}, {}".format(serverName, channelName))
		if self.serverInfo:
			self.serverInfo.SetText(net.GetServerInfo())
		if getattr(self, "mobileServerInfo", None):
			self.mobileServerInfo.SetText(net.GetServerInfo())
			self.mobileServerInfo.Show()

	def UpdateObserverCount(self, observerCount):
		if observerCount>0:
			self.observerCount.Show()
		elif observerCount<=0:
			self.observerCount.Hide()

		self.observerCount.SetText(localeInfo.MINIMAP_OBSERVER_COUNT % observerCount)

	def SetSnakeTimer(self, seconds):
		if int(seconds) > 0:
			self.snakeTimerEndTime = app.GetGlobalTimeStamp() + int(seconds)
			if self.snakeTimerText:
				self.snakeTimerText.Show()
		else:
			self.snakeTimerEndTime = 0
			if self.snakeTimerText:
				self.snakeTimerText.Hide()

	def OnUpdate(self):
		if getattr(app, "ENABLE_OPENGL", 0):
			self.__UpdateMobileMap()

		(x, y, z) = player.GetMainCharacterPosition()
		miniMap.Update(x, y)

		if localeInfo.IsARABIC():
			self.positionInfo.SetText("%.0f, %.0f" % (x/100, y/100))
		else:
			self.positionInfo.SetText("(%.0f, %.0f)" % (x/100, y/100))

		if getattr(self, "mobilePositionInfo", None):
			self.mobilePositionInfo.SetText("%.0f, %.0f" % (x/100, y/100))
		if getattr(self, "mobileServerInfo", None) and net.GetServerInfo():
			self.mobileServerInfo.SetText(net.GetServerInfo())

		#self.dataTime.SetText(localeInfo.GetCurrentServerTime24H())

		if self.tooltipInfo:
			if True == self.MiniMapWindow.IsIn():
				(mouseX, mouseY) = wndMgr.GetMousePosition()
				(bFind, sName, iPosX, iPosY, dwTextColor) = miniMap.GetInfo(mouseX, mouseY)
				if bFind == 0:
					self.tooltipInfo.Hide()
				elif not self.canSeeInfo:
					self.tooltipInfo.SetText("%s(%s)" % (sName, localeInfo.UI_POS_UNKNOWN))
					self.tooltipInfo.SetTooltipPosition(mouseX - 5, mouseY)
					self.tooltipInfo.SetTextColor(dwTextColor)
					self.tooltipInfo.Show()
				else:
					if localeInfo.IsARABIC() and sName[-1].isalnum():
						self.tooltipInfo.SetText("(%s)%d, %d" % (sName, iPosX, iPosY))
					else:
						self.tooltipInfo.SetText("%s(%d, %d)" % (sName, iPosX, iPosY))
					self.tooltipInfo.SetTooltipPosition(mouseX - 5, mouseY)
					self.tooltipInfo.SetTextColor(dwTextColor)
					self.tooltipInfo.Show()
			else:
				self.tooltipInfo.Hide()

			# AUTOBAN
			if self.imprisonmentDuration:
				self.__UpdateImprisonmentDurationText()
			# END_OF_AUTOBAN

		if True == self.MiniMapShowButton.IsIn():
			self.tooltipMiniMapOpen.Show()
		else:
			self.tooltipMiniMapOpen.Hide()

		if True == self.MiniMapHideButton.IsIn():
			self.tooltipMiniMapClose.Show()
		else:
			self.tooltipMiniMapClose.Hide()

		if True == self.ScaleUpButton.IsIn():
			self.tooltipScaleUp.Show()
		else:
			self.tooltipScaleUp.Hide()

		if True == self.ScaleDownButton.IsIn():
			self.tooltipScaleDown.Show()
		else:
			self.tooltipScaleDown.Hide()

		if True == self.AtlasShowButton.IsIn():
			self.tooltipAtlasOpen.Show()
		else:
			self.tooltipAtlasOpen.Hide()
		if app.ENABLE_PARTY_MATCH:
			if True == self.PartyMatchButton.IsIn():
				self.tooltipPartyMatch.Show()
			else:
				self.tooltipPartyMatch.Hide()

		if app.BL_KILL_BAR:
			if self.KillList:
				self.KillList = filter(
					lambda obj: obj["CoolTime"] > app.GetTime(), self.KillList)
				for obj in self.KillList:
					(xLocal, yLocal) = obj["ThinBoard"].GetLocalPosition()
					if obj["MOVE_X"] > 0.0:
						obj["ThinBoard"].SetPosition(xLocal - MiniMap.KILL_BAR_MOVE_SPEED, yLocal)
						obj["MOVE_X"] -= MiniMap.KILL_BAR_MOVE_SPEED
					if obj["MOVE_Y"] > 0.0:
						obj["ThinBoard"].SetPosition(xLocal, yLocal + MiniMap.KILL_BAR_MOVE_SPEED)
						obj["MOVE_Y"] -= MiniMap.KILL_BAR_MOVE_SPEED

		if app.BL_MAILBOX:
			if self.MailBoxGMButton:
				if True == self.MailBoxGMButton.IsIn():
					self.tooltipMailBoxGM.Show()
				else:
					self.tooltipMailBoxGM.Hide()

			if self.MailBoxButton:
				if True == self.MailBoxButton.IsIn():
					if self.MailBoxEffect:
						self.MailBoxEffect.Hide()
					self.tooptipMailBox.Show()
				else:
					self.tooptipMailBox.Hide()

# --- NEW SNAKE TIMER LOGIC ---
		if self.snakeTimerEndTime > 0 and self.snakeTimerText:
			restTime = max(self.snakeTimerEndTime - app.GetGlobalTimeStamp(), 0)
			if restTime > 0:
				m, s = divmod(restTime, 60)
				self.snakeTimerText.SetText("%02d:%02d" % (m, s))
			else:
				self.snakeTimerText.SetText("00:00")
				self.snakeTimerEndTime = 0

		if getattr(self, "sungmaheeTooltip", None) and self.sungmaheeTooltip.IsShow():
			if app.GetTime() > self.lastSungmaheeUpdate + 60.0:
				self.__UpdateSungmaheeTimer()
				self.lastSungmaheeUpdate = app.GetTime()

	def OnRender(self):
		(x, y) = self.GetGlobalPosition()
		fx = float(x)
		fy = float(y)
		isClassic = bool(getattr(app, "ENABLE_OPENGL", 0) and hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode())
		if getattr(app, "ENABLE_OPENGL", 0) and not isClassic:
			miniMap.Render(fx + 4.0, fy + 4.0)
		elif app.ENABLE_12ZI and not localeInfo.IsARABIC():
			miniMap.Render(fx + 19.0, fy + 5.0)
		else:
			miniMap.Render(fx + 4.0, fy + 5.0)

	def Close(self):
		self.HideMiniMap()

	if app.BL_KILL_BAR:
		def RepositionKillBar(self, obj):
			obj["MOVE_Y"] += MiniMap.KILL_BAR_MOVE_DISTANCE
			return obj

		def AddKillInfo(self, killer, victim, killer_race, victim_race, weapon_type):
			if len(self.KillList) >= MiniMap.KILL_BAR_MAX_ITEM:
				self.KillList.sort(
					key=lambda obj: obj["CoolTime"], reverse=True)
				del self.KillList[-1]
			
			if self.KillList:
				self.KillList = map(self.RepositionKillBar, self.KillList)

			width = 30
			height = 10
			base_x = 15
			base_y = 185

			TBoard = ui.ThinBoard()
			TBoard.SetParent(self)
			TBoard.SetSize(width, height)
			TBoard.SetPosition(base_x, base_y)
			TBoard.Show()

			KillText = ui.TextLine()
			KillText.SetText("{} {} {} {} {}".format(MiniMap.KILL_BAR_RACE.get(int(killer_race), ""), killer, MiniMap.KILL_BAR_WEAPON_TYPE.get(
				int(weapon_type), MiniMap.KILL_BAR_WEAPON_TYPE.get("FIST")), victim, MiniMap.KILL_BAR_RACE.get(int(victim_race), "")))
			KillText.SetParent(TBoard)
			KillText.SetWindowHorizontalAlignCenter()
			KillText.SetWindowVerticalAlignCenter()
			KillText.SetHorizontalAlignCenter()
			KillText.SetVerticalAlignCenter()
			KillText.Show()

			size_x, size_y = KillText.GetTextSize()
			TBoard.SetSize(size_x + width, height)
			TBoard.SetPosition((base_x + 120) - size_x, base_y)

			KillDict = dict()
			KillDict["ThinBoard"] = TBoard
			KillDict["TextLine"] = KillText
			KillDict["CoolTime"] = app.GetTime() + MiniMap.KILL_BAR_COOLTIME
			KillDict["MOVE_X"] = MiniMap.KILL_BAR_MOVE_DISTANCE
			KillDict["MOVE_Y"] = 0.0

			self.KillList.append(KillDict)

	def OnClickExitShop(self):
		import net
		net.SendChatPacket("/exit_shop")

	def HideMiniMap(self):
		miniMap.Hide()
		if self.OpenWindow:
			self.OpenWindow.Hide()
		if localeInfo.IsARABIC():
			self.SetPosition(wndMgr.GetScreenWidth() - 36, 0)
			self.RefreshTooltipPosition()

		if self.CloseWindow:
			self.CloseWindow.Show()

		if getattr(self, "sungmaheeIcon", None):
			self.sungmaheeIcon.Hide()

	def __SetMobileChildPosRTL(self, widget, parent, targetX, targetY):
		if not widget or not parent:
			return
		widget.SetPosition(targetX, targetY)
		actualX = widget.GetGlobalPosition()[0] - parent.GetGlobalPosition()[0]
		if abs(actualX - targetX) > 2:
			widget.SetPosition(targetX + (actualX - targetX), targetY)

	def __OnTapMobileMiniMap(self):
		# The finger was lifted. After a hold the large map is closed; a short tap opens the atlas as before.
		self._mobileMapPressTime = 0.0
		try:
			import uiMobileMap
			if uiMobileMap.IsHoldOpen():
				uiMobileMap.CloseHold()
				return True
		except Exception:
			pass
		self._mobileUserClickedMiniMap = True
		self.ToggleAtlasWindow()
		return True

	def __OnPressMobileMiniMap(self):
		self._mobileMapPressTime = app.GetTime()
		return True

	def __UpdateMobileMap(self):
		try:
			import uiMobileMap
			uiMobileMap.UpdateWalk()

			pressTime = getattr(self, "_mobileMapPressTime", 0.0)
			if pressTime and app.GetTime() - pressTime >= uiMobileMap.HOLD_SECONDS:
				self._mobileMapPressTime = 0.0
				if not uiMobileMap.IsHoldOpen():
					self.__OpenMobileMapHold()
		except Exception, e:
			self._mobileMapPressTime = 0.0
			import dbg
			dbg.TraceError("MiniMap.__UpdateMobileMap: %s" % str(e))

	def __OpenMobileMapHold(self):
		import uiMobileMap
		if str(background.GetCurrentMapName()) == "metin2_map_privateshop":
			return
		# Only the picture is shown: close the atlas windows and use the normal atlas picture.
		if app.ENABLE_NPC_LOCATION_HELPER:
			self.HideAllAtlasWindows()
			try:
				miniMap.SetAtlasNpcHelperView(0)
				miniMap.SetAtlasScale(1.0)
				miniMap.ChangeAtlasRenderPos(0.0, 0.0)
			except Exception:
				pass
		elif self.AtlasWindow and self.AtlasWindow.IsShow():
			self.AtlasWindow.Hide()
		uiMobileMap.OpenHold()

	def __SaveOriginalMiniMapLayout(self):
		if getattr(self, "_origMiniMapSaved", False):
			return
		self._origMiniMapSaved = True
		self._origMiniMapSize = (self.GetWidth(), self.GetHeight())
		self._origOpenWndSize = (self.OpenWindow.GetWidth(), self.OpenWindow.GetHeight()) if self.OpenWindow else (136, 220)
		self._origOpenWndPos = self.OpenWindow.GetLocalPosition() if self.OpenWindow else (0, 0)
		self._origMiniMapWndPos = self.MiniMapWindow.GetLocalPosition() if self.MiniMapWindow else (4, 5)
		self._origMiniMapWndSize = (self.MiniMapWindow.GetWidth(), self.MiniMapWindow.GetHeight()) if self.MiniMapWindow else (128, 128)
		self._origWidgetPos = {}
		for name in ("ScaleUpButton", "ScaleDownButton", "MiniMapHideButton", "AtlasShowButton", "serverInfo", "positionInfo",
		             "MailBoxButton", "PartyMatchButton", "eventInfo", "btnCombatZone", "MailBoxEffect", "PartyMatchEffect"):
			w = getattr(self, name, None)
			if w:
				self._origWidgetPos[name] = w.GetLocalPosition()

	def __WriteMobileMiniMapMaskTGA(self, isClassicCircle):
		try:
			import os, struct
			openFunc = getattr(__builtins__, "old_open", open) if isinstance(__builtins__, dict) else getattr(__builtins__, "old_open", open)
			flagPath = "mark/minimap_classic.flag"
			if isClassicCircle:
				fFlag = openFunc(flagPath, "wb")
				fFlag.close()
			else:
				if os.path.exists(flagPath):
					try:
						os.remove(flagPath)
					except:
						pass

			hdr = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, 128, 128, 32, 0x28)
			rows = []
			for y in xrange(128):
				dy = (y + 0.5) - 64.0
				rowBytes = bytearray(128 * 4)
				for x in xrange(128):
					if isClassicCircle:
						dx = (x + 0.5) - 64.0
						d = math.hypot(dx, dy)
						if d <= 57.0:
							a = 255
						elif d >= 60.0:
							a = 0
						else:
							t = (d - 57.0) / 3.0
							a = int((1.0 - t * t * (3.0 - 2.0 * t)) * 255.0 + 0.5)
					else:
						edgeDist = min(x, 127 - x, y, 127 - y)
						a = 0 if edgeDist <= 1 else (180 if edgeDist == 2 else 255)
					i = x * 4
					rowBytes[i] = a
					rowBytes[i + 1] = a
					rowBytes[i + 2] = a
					rowBytes[i + 3] = a
				rows.append(str(rowBytes))
			f = openFunc("mark/m_minimap_mask.tga", "wb")
			f.write(hdr)
			f.write("".join(rows))
			f.close()
		except:
			pass

	def __RestoreClassicMiniMapLayout(self):
		self.__SaveOriginalMiniMapLayout()
		sw = wndMgr.GetScreenWidth()
		ow, oh = getattr(self, "_origMiniMapSize", (136, 220))
		self.SetSize(ow, oh)
		self.SetPosition(sw - 136, 0)

		if self.OpenWindow:
			self.OpenWindow.SetSize(*getattr(self, "_origOpenWndSize", (136, 220)))
			self.OpenWindow.SetPosition(*getattr(self, "_origOpenWndPos", (0, 0)))

		if getattr(self, "mobileSquareFrame", None):
			self.mobileSquareFrame.Hide()
		if getattr(self, "mobileInfoBg", None):
			self.mobileInfoBg.Hide()
		if getattr(self, "mobileServerInfo", None):
			self.mobileServerInfo.Hide()
		if getattr(self, "mobilePositionInfo", None):
			self.mobilePositionInfo.Hide()

		for showName in ("OpenWindowBGI", "eventslot"):
			w = self.GetChild2(showName)
			if w:
				w.Show()
		if self.MiniMapHideButton:
			self.MiniMapHideButton.Show()
		if self.AtlasShowButton:
			self.AtlasShowButton.Show()
		if getattr(self, "sungmaheeIcon", None):
			self.sungmaheeIcon.Show()

		if self.MiniMapWindow:
			self.MiniMapWindow.SetSize(*getattr(self, "_origMiniMapWndSize", (128, 128)))
			self.MiniMapWindow.SetPosition(*getattr(self, "_origMiniMapWndPos", (4, 5)))
			self.MiniMapWindow.OnMouseLeftButtonUp = None

		if self.ScaleUpButton:
			self.ScaleUpButton.SetUpVisual("d:/ymir work/ui/minimap/minimap_scaleup_default.sub")
			self.ScaleUpButton.SetOverVisual("d:/ymir work/ui/minimap/minimap_scaleup_over.sub")
			self.ScaleUpButton.SetDownVisual("d:/ymir work/ui/minimap/minimap_scaleup_down.sub")
		if self.ScaleDownButton:
			self.ScaleDownButton.SetUpVisual("d:/ymir work/ui/minimap/minimap_scaledown_default.sub")
			self.ScaleDownButton.SetOverVisual("d:/ymir work/ui/minimap/minimap_scaledown_over.sub")
			self.ScaleDownButton.SetDownVisual("d:/ymir work/ui/minimap/minimap_scaledown_down.sub")

		if self.serverInfo:
			self.serverInfo.Show()
		if self.positionInfo and constInfo.MINIMAP_POSITIONINFO_ENABLE != 0:
			self.positionInfo.Show()

		for name, origPos in getattr(self, "_origWidgetPos", {}).items():
			w = getattr(self, name, None)
			if w:
				w.SetPosition(*origPos)

		# the small buttons the new look hides
		if getattr(self, "_mobileRowHidden", False):
			self._mobileRowHidden = False
			for name in ("eventInfo", "btnCombatZone"):
				w = getattr(self, name, None)
				if w:
					try:
						w.Show()
					except Exception:
						pass
			if getattr(self, "_mobilePartyMatchWanted", True):
				for name in ("PartyMatchButton", "PartyMatchEffect"):
					w = getattr(self, name, None)
					if w:
						try:
							w.Show()
						except Exception:
							pass
		if self.MiniMapWindow:
			self.MiniMapWindow.OnMouseLeftButtonDown = None

	def ApplyMobileClassicMode(self, isClassic):
		if not getattr(app, "ENABLE_OPENGL", 0):
			return
		self.__WriteMobileMiniMapMaskTGA(bool(isClassic))
		if isClassic:
			self.__RestoreClassicMiniMapLayout()
		else:
			self.__SetupMobileSquaredMiniMap()
		self.RefreshTooltipPosition()

	def __MobileRowButtons(self):
		# Mobile (new look): only the mail button stays under the minimap. Events, party match and the
		# combat zone have their own buttons in the top bar (uitaskbar.py); the small ones are hidden here
		# and come back with the classic look (__RestoreClassicMiniMapLayout).
		for name in ("PartyMatchButton", "PartyMatchEffect", "eventInfo", "btnCombatZone"):
			w = getattr(self, name, None)
			if w:
				try:
					w.Hide()
				except Exception:
					pass
		self._mobileRowHidden = True
		row = []
		mail = getattr(self, "MailBoxButton", None)
		if mail:
			row.append(mail)
		return row

	def __SetupMobileSquaredMiniMap(self):
		self.__SaveOriginalMiniMapLayout()
		sw = wndMgr.GetScreenWidth()
		self.SetSize(136, 212)
		# Positioned at y = 52 (cleanly below the sleek top-right menu bar, matching 199Untitled.png)
		self.SetPosition(sw - 146, 52)
		self.OpenWindow.SetSize(136, 212)
		self.__SetMobileChildPosRTL(self.OpenWindow, self, 0, 0)

		for hideName in ("OpenWindowBGI", "eventslot"):
			w = self.GetChild2(hideName)
			if w:
				w.Hide()
		if self.MiniMapHideButton:
			self.MiniMapHideButton.Hide()
		if self.AtlasShowButton:
			self.AtlasShowButton.Hide()
		if getattr(self, "sungmaheeIcon", None):
			self.sungmaheeIcon.Hide()

		if self.MiniMapWindow:
			self.__SetMobileChildPosRTL(self.MiniMapWindow, self.OpenWindow, 4, 4)
			self.MiniMapWindow.SetSize(128, 128)
			self.MiniMapWindow.OnMouseLeftButtonUp = ui.__mem_func__(self.__OnTapMobileMiniMap)
			# Mobile: a finger held on the minimap shows the large map (see __UpdateMobileMap)
			self.MiniMapWindow.OnMouseLeftButtonDown = ui.__mem_func__(self.__OnPressMobileMiniMap)

		if not getattr(self, "mobileSquareFrame", None):
			self.mobileSquareFrame = ui.ExpandedImageBox()
			self.mobileSquareFrame.SetParent(self.OpenWindow)
			self.mobileSquareFrame.AddFlag("not_pick")
			try:
				self.mobileSquareFrame.LoadImage("mark/m_minimap_frame.tga")
			except:
				pass
		self.__SetMobileChildPosRTL(self.mobileSquareFrame, self.OpenWindow, 0, 0)
		self.mobileSquareFrame.Show()

		# '-' Zoom Out at bottom-left of radar frame, '+' Zoom In at bottom-right of radar frame
		if self.ScaleDownButton:
			self.ScaleDownButton.SetParent(self.OpenWindow)
			self.ScaleDownButton.SetUpVisual("mark/m_mm_minus_norm.tga")
			self.ScaleDownButton.SetOverVisual("mark/m_mm_minus_norm.tga")
			self.ScaleDownButton.SetDownVisual("mark/m_mm_minus_down.tga")
			self.__SetMobileChildPosRTL(self.ScaleDownButton, self.OpenWindow, 6, 102)
			self.ScaleDownButton.SetTop()
			self.ScaleDownButton.Show()

		if self.ScaleUpButton:
			self.ScaleUpButton.SetParent(self.OpenWindow)
			self.ScaleUpButton.SetUpVisual("mark/m_mm_plus_norm.tga")
			self.ScaleUpButton.SetOverVisual("mark/m_mm_plus_norm.tga")
			self.ScaleUpButton.SetDownVisual("mark/m_mm_plus_down.tga")
			self.__SetMobileChildPosRTL(self.ScaleUpButton, self.OpenWindow, 102, 102)
			self.ScaleUpButton.SetTop()
			self.ScaleUpButton.Show()

		# Dark info plate directly under the 136x136 radar frame
		if not getattr(self, "mobileInfoBg", None):
			self.mobileInfoBg = ui.Bar()
			self.mobileInfoBg.SetParent(self.OpenWindow)
			self.mobileInfoBg.AddFlag("not_pick")
			self.mobileInfoBg.SetSize(132, 36)
			self.mobileInfoBg.SetColor(0x99121214)
		self.__SetMobileChildPosRTL(self.mobileInfoBg, self.OpenWindow, 2, 137)
		self.mobileInfoBg.Show()

		if self.serverInfo:
			self.serverInfo.Hide()
		if self.positionInfo:
			self.positionInfo.Hide()

		if not getattr(self, "mobileServerInfo", None):
			self.mobileServerInfo = ui.TextLine()
			self.mobileServerInfo.SetParent(self.mobileInfoBg)
			self.mobileServerInfo.AddFlag("not_pick")
			self.mobileServerInfo.SetPosition(66, 2)
			self.mobileServerInfo.SetHorizontalAlignCenter()
			self.mobileServerInfo.SetOutline()
			self.mobileServerInfo.SetPackedFontColor(0xFFE8E2D8)
		self.mobileServerInfo.SetText(net.GetServerInfo() or "World2 Online, CH1")
		self.mobileServerInfo.Show()

		if not getattr(self, "mobilePositionInfo", None):
			self.mobilePositionInfo = ui.TextLine()
			self.mobilePositionInfo.SetParent(self.mobileInfoBg)
			self.mobilePositionInfo.AddFlag("not_pick")
			self.mobilePositionInfo.SetPosition(66, 18)
			self.mobilePositionInfo.SetHorizontalAlignCenter()
			self.mobilePositionInfo.SetOutline()
			self.mobilePositionInfo.SetPackedFontColor(0xFFFFFFFF)
		self.mobilePositionInfo.Show()

		# Align MailBox, PartyMatch, Event, and CombatZone (BattleButton) in a row below mobileInfoBg
		subBtns = self.__MobileRowButtons()
		xs = [2, 36, 70, 104]
		for idx, b in enumerate(subBtns):
			b.SetParent(self.OpenWindow)
			bx = xs[idx] if idx < len(xs) else (2 + idx * 34)
			self.__SetMobileChildPosRTL(b, self.OpenWindow, bx, 178)
			b.SetTop()

		if getattr(self, "MailBoxButton", None) and getattr(self, "MailBoxEffect", None):
			self.MailBoxEffect.SetParent(self.OpenWindow)
			self.__SetMobileChildPosRTL(self.MailBoxEffect, self.OpenWindow, 2, 178)

	def ShowMiniMap(self):
		if not self.canSeeInfo:
			return
		self.CloseWindow.Hide()
		isClassic = bool(getattr(app, "ENABLE_OPENGL", 0) and hasattr(constInfo, "IsMobileClassicMode") and constInfo.IsMobileClassicMode())
		if getattr(app, "ENABLE_OPENGL", 0) and not isClassic:
			self.SetPosition(wndMgr.GetScreenWidth() - 146, 52)
			self.__SetupMobileSquaredMiniMap()
			self.RefreshTooltipPosition()
		elif getattr(app, "ENABLE_OPENGL", 0) and isClassic:
			self.__RestoreClassicMiniMapLayout()
			self.RefreshTooltipPosition()
		elif localeInfo.IsARABIC():
			self.SetPosition(wndMgr.GetScreenWidth() - 136, 0)
			self.RefreshTooltipPosition()
		miniMap.Show()
		self.OpenWindow.Show()

		if getattr(self, "sungmaheeIcon", None):
			if getattr(app, "ENABLE_OPENGL", 0) and not isClassic:
				self.sungmaheeIcon.Hide()
			else:
				self.sungmaheeIcon.Show()
		# Positioned at y = 52 (cleanly below the sleek top-right menu bar, matching 199Untitled.png)
		self.SetPosition(sw - 146, 52)
		self.OpenWindow.SetSize(136, 212)
		self.__SetMobileChildPosRTL(self.OpenWindow, self, 0, 0)

		for hideName in ("OpenWindowBGI", "eventslot"):
			w = self.GetChild2(hideName)
			if w:
				w.Hide()
		if self.MiniMapHideButton:
			self.MiniMapHideButton.Hide()
		if self.AtlasShowButton:
			self.AtlasShowButton.Hide()
		if getattr(self, "sungmaheeIcon", None):
			self.sungmaheeIcon.Hide()

		if self.MiniMapWindow:
			self.__SetMobileChildPosRTL(self.MiniMapWindow, self.OpenWindow, 4, 4)
			self.MiniMapWindow.SetSize(128, 128)
			self.MiniMapWindow.OnMouseLeftButtonUp = ui.__mem_func__(self.__OnTapMobileMiniMap)
			# Mobile: a finger held on the minimap shows the large map (see __UpdateMobileMap)
			self.MiniMapWindow.OnMouseLeftButtonDown = ui.__mem_func__(self.__OnPressMobileMiniMap)

		if not getattr(self, "mobileSquareFrame", None):
			self.mobileSquareFrame = ui.ExpandedImageBox()
			self.mobileSquareFrame.SetParent(self.OpenWindow)
			self.mobileSquareFrame.AddFlag("not_pick")
			try:
				self.mobileSquareFrame.LoadImage("mark/m_minimap_frame.tga")
			except:
				pass
		self.__SetMobileChildPosRTL(self.mobileSquareFrame, self.OpenWindow, 0, 0)
		self.mobileSquareFrame.Show()

		# '-' Zoom Out at bottom-left of radar frame, '+' Zoom In at bottom-right of radar frame
		if self.ScaleDownButton:
			self.ScaleDownButton.SetParent(self.OpenWindow)
			self.ScaleDownButton.SetUpVisual("mark/m_mm_minus_norm.tga")
			self.ScaleDownButton.SetOverVisual("mark/m_mm_minus_norm.tga")
			self.ScaleDownButton.SetDownVisual("mark/m_mm_minus_down.tga")
			self.__SetMobileChildPosRTL(self.ScaleDownButton, self.OpenWindow, 6, 102)
			self.ScaleDownButton.SetTop()
			self.ScaleDownButton.Show()

		if self.ScaleUpButton:
			self.ScaleUpButton.SetParent(self.OpenWindow)
			self.ScaleUpButton.SetUpVisual("mark/m_mm_plus_norm.tga")
			self.ScaleUpButton.SetOverVisual("mark/m_mm_plus_norm.tga")
			self.ScaleUpButton.SetDownVisual("mark/m_mm_plus_down.tga")
			self.__SetMobileChildPosRTL(self.ScaleUpButton, self.OpenWindow, 102, 102)
			self.ScaleUpButton.SetTop()
			self.ScaleUpButton.Show()

		# Dark info plate directly under the 136x136 radar frame
		if not getattr(self, "mobileInfoBg", None):
			self.mobileInfoBg = ui.Bar()
			self.mobileInfoBg.SetParent(self.OpenWindow)
			self.mobileInfoBg.AddFlag("not_pick")
			self.mobileInfoBg.SetSize(132, 36)
			self.mobileInfoBg.SetColor(0x99121214)
		self.__SetMobileChildPosRTL(self.mobileInfoBg, self.OpenWindow, 2, 137)
		self.mobileInfoBg.Show()

		if self.serverInfo:
			self.serverInfo.Hide()
		if self.positionInfo:
			self.positionInfo.Hide()

		if not getattr(self, "mobileServerInfo", None):
			self.mobileServerInfo = ui.TextLine()
			self.mobileServerInfo.SetParent(self.mobileInfoBg)
			self.mobileServerInfo.AddFlag("not_pick")
			self.mobileServerInfo.SetPosition(66, 2)
			self.mobileServerInfo.SetHorizontalAlignCenter()
			self.mobileServerInfo.SetOutline()
			self.mobileServerInfo.SetPackedFontColor(0xFFE8E2D8)
		self.mobileServerInfo.SetText(net.GetServerInfo() or "World2 Online, CH1")
		self.mobileServerInfo.Show()

		if not getattr(self, "mobilePositionInfo", None):
			self.mobilePositionInfo = ui.TextLine()
			self.mobilePositionInfo.SetParent(self.mobileInfoBg)
			self.mobilePositionInfo.AddFlag("not_pick")
			self.mobilePositionInfo.SetPosition(66, 18)
			self.mobilePositionInfo.SetHorizontalAlignCenter()
			self.mobilePositionInfo.SetOutline()
			self.mobilePositionInfo.SetPackedFontColor(0xFFFFFFFF)
		self.mobilePositionInfo.Show()

		# Align MailBox, PartyMatch, Event, and CombatZone (BattleButton) in a row below mobileInfoBg
		subBtns = self.__MobileRowButtons()
		xs = [2, 36, 70, 104]
		for idx, b in enumerate(subBtns):
			b.SetParent(self.OpenWindow)
			bx = xs[idx] if idx < len(xs) else (2 + idx * 34)
			self.__SetMobileChildPosRTL(b, self.OpenWindow, bx, 178)
			b.SetTop()

		if getattr(self, "MailBoxButton", None) and getattr(self, "MailBoxEffect", None):
			self.MailBoxEffect.SetParent(self.OpenWindow)
			self.__SetMobileChildPosRTL(self.MailBoxEffect, self.OpenWindow, 2, 178)

	def ShowMiniMap(self):
		if not self.canSeeInfo:
			return
		self.CloseWindow.Hide()
		if getattr(app, "ENABLE_OPENGL", 0):
			self.SetPosition(wndMgr.GetScreenWidth() - 146, 52)
			self.__SetupMobileSquaredMiniMap()
			self.RefreshTooltipPosition()
		elif localeInfo.IsARABIC():
			self.SetPosition(wndMgr.GetScreenWidth() - 136, 0)
			self.RefreshTooltipPosition()
		miniMap.Show()
		self.OpenWindow.Show()

		if getattr(self, "sungmaheeIcon", None):
			if getattr(app, "ENABLE_OPENGL", 0):
				self.sungmaheeIcon.Hide()
			else:
				self.sungmaheeIcon.Show()

	def isShowMiniMap(self):
		return miniMap.isShow()

	if (app.WJ_COMBAT_ZONE):
		def OpenCombatZoneWindow(self):
			# Always open the UI window, regardless of whether the player is inside or outside the map!
			net.SendCombatZoneRequestActionPacket(net.COMBAT_ZONE_ACTION_OPEN_RANKING, net.COMBAT_ZONE_EMPTY_DATA)
	def ScaleUp(self):
		miniMap.ScaleUp()

	def ScaleDown(self):
		miniMap.ScaleDown()

	if app.ENABLE_PARTY_MATCH:
		def ShowPartyMatchButton(self):
			self._mobilePartyMatchWanted = True
			if getattr(self, "_mobileRowHidden", False):
				return		# mobile new look: the top bar has the party match button
			if self.PartyMatchButton:
				self.PartyMatchButton.Show()
			if self.PartyMatchEffect:
				self.PartyMatchEffect.Show()
				self.PartyMatchEffect.ResetFrame()
		def HidePartyMatchButton(self):
			self._mobilePartyMatchWanted = False
			if self.PartyMatchButton:
				self.PartyMatchButton.Hide()
			if self.PartyMatchEffect:
				self.PartyMatchEffect.Hide()
		def BindPartyMatchEvent(self, event):
			if self.PartyMatchButton:
				self.PartyMatchButton.SetEvent( ui.__mem_func__(event) )
			else:
				self.party_match_event = ui.__mem_func__(event)

	def ShowAtlas(self):
		if getattr(app, "ENABLE_OPENGL", 0) and not getattr(self, "_mobileUserClickedMiniMap", False):
			return
		if str(background.GetCurrentMapName()) == "metin2_map_privateshop":
			return
		if app.ENABLE_NPC_LOCATION_HELPER:
			if not miniMap.IsAtlas() and self._activeAtlasType == miniMap.ATLAS_TYPE_SMALL:
				self.SetAtlasWindow(miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER)
				return

			target = self._PrepareActiveAtlasForToggle()
			if target == self.AtlasWindow and not miniMap.IsAtlas():
				return
			if not target.IsShowWindow():
				target.Show()
		else:
			if not miniMap.IsAtlas():
				return
			if not self.AtlasWindow.IsShow():
				self.AtlasWindow.Show()

	def ToggleAtlasWindow(self):
		self._mobileUserClickedMiniMap = True
		if str(background.GetCurrentMapName()) == "metin2_map_privateshop":
			return
		if app.ENABLE_NPC_LOCATION_HELPER:
			if not miniMap.IsAtlas() and self._activeAtlasType == miniMap.ATLAS_TYPE_SMALL:
				self.SetAtlasWindow(miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER)
				return

			target = self._PrepareActiveAtlasForToggle()
			if target == self.AtlasWindow and not miniMap.IsAtlas():
				return
			if target.IsShowWindow():
				self.HideAllAtlasWindows()
			else:
				target.Show()
		else:
			if not miniMap.IsAtlas():
				return
			if self.AtlasWindow.IsShow():
				self.AtlasWindow.Hide()
			else:
				self.AtlasWindow.Show()

	def Openevent(self):		
		try:
			import constInfo
			interface = constInfo.GetInterfaceInstance()
			if not interface:
				return
				
			# Initialize the MiniGame System if the server hasn't triggered it yet
			if not getattr(interface, "wndMiniGame", None):
				import uiminigame
				interface.wndMiniGame = uiminigame.MiniGameWindow()
				import app
				if app.ENABLE_FISH_EVENT:
					if interface.tooltipItem:
						interface.wndMiniGame.SetItemToolTip(interface.tooltipItem)
					if getattr(app, 'WJ_ENABLE_TRADABLE_ICON', False):
						interface.wndMiniGame.BindInterface(interface)
					if interface.wndInventory:
						interface.wndMiniGame.BindInventory(interface.wndInventory)
			
			wnd = interface.wndMiniGame
			if wnd and wnd.miniGameDialog:
				if wnd.miniGameDialog.IsShow():
					wnd.miniGameDialog.Close()
				else:
					# Build the Okey/Fish buttons ONLY. This ignores the banner entirely!
					if hasattr(wnd, "BuildMiniGameDialog"):
						wnd.BuildMiniGameDialog()
						
					wnd.miniGameDialog.Show()
					wnd.miniGameDialog.SetTop()
		except:
			pass

	if app.BL_MAILBOX:
		def MiniMapMailProcess(self, type, data):
			if mail.MAILBOX_GC_UNREAD_DATA == type:
				self.MiniMapMailRefresh(data)

			elif mail.MAILBOX_GC_SYSTEM_CLOSE == type:
				self.MiniMapMailSystemClose()

		def MiniMapMailRefresh(self, data):

			(is_flash, total_count, item_count,
				common_count, is_gm_post_visible) = data
			if 0 == total_count:
				if self.MailBoxButton:
					self.MailBoxButton.Show()
				if self.MailBoxEffect:
					self.MailBoxEffect.Hide()
			else:
				if self.MailBoxButton:
					self.MailBoxButton.Show()
				if True == is_flash and self.MailBoxEffect:
					self.MailBoxEffect.ResetFrame()
					self.MailBoxEffect.Show()
				else:
					self.MailBoxEffect.Hide()

			# THIS IS NOW UN-INDENTED SO IT ALWAYS UPDATES THE TEXT:
			if self.tooptipMailBox:
				text1 = localeInfo.MAILBOX_POST_NOT_CONFIRM_INFO_1 % (
					total_count)
				text2 = localeInfo.MAILBOX_POST_NOT_CONFIRM_INFO_2 % (
					common_count, item_count)
				self.tooptipMailBox.ClearToolTip()
				self.tooptipMailBox.SetThinBoardSize(11 * len(text1))
				self.tooptipMailBox.AppendTextLine(text1)
				self.tooptipMailBox.AppendTextLine(text2)
				
			# gm
			self.MailBoxGMButtonVisible(is_gm_post_visible)

		def MiniMapMailSystemClose(self):
			if self.MailBoxButton:
				self.MailBoxButton.Show()
			if self.MailBoxEffect:
				self.MailBoxEffect.Hide()
			if self.tooptipMailBox:
				self.tooptipMailBox.Hide()
			if self.MailBoxGMButton:
				self.MailBoxGMButton.Hide()
			if self.tooltipMailBoxGM:
				self.tooltipMailBoxGM.Hide()

		def MakeGmMailButton(self):
			SCREEN_WIDTH = wndMgr.GetScreenWidth()
			# create button
			self.MailBoxGMButton = ui.ExpandedImageBox()
			self.MailBoxGMButton.LoadImage(
				"d:/ymir work/ui/game/mailbox/mailbox_icon_gm.sub")
			self.MailBoxGMButton.SetScale(0.8, 0.8)
			self.MailBoxGMButton.SetPosition(SCREEN_WIDTH-136-30, 0)
			self.MailBoxGMButton.Hide()
			self.MailBoxGMButton.SetEvent(ui.__mem_func__(
				self.MailBoxGMButtonOverInEvent), "mouse_over_in", 0)
			self.MailBoxGMButton.SetEvent(ui.__mem_func__(
				self.MailBoxGMButtonOverOutEvent), "mouse_over_out", 0)

			if localeInfo.IsARABIC():
				self.MailBoxGMButton.SetPosition(SCREEN_WIDTH-136-30-10, 0)

			# tooltip setting
			text = localeInfo.MAILBOX_POST_GM_ARRIVE
			self.tooltipMailBoxGM.ClearToolTip()
			self.tooltipMailBoxGM.SetThinBoardSize(11 * len(text))
			self.tooltipMailBoxGM.AppendTextLine(text)

		def MailBoxGMButtonOverInEvent(self):
			if self.tooltipMailBoxGM:
				self.tooltipMailBoxGM.Show()

		def MailBoxGMButtonOverOutEvent(self):
			if self.tooltipMailBoxGM:
				self.tooltipMailBoxGM.Hide()

		def MailBoxGMButtonVisible(self, visible):

			if not self.MailBoxGMButton:
				return
			if not self.tooltipMailBoxGM:
				return

			if True == visible:
				self.MailBoxGMButton.Show()
				self.MailBoxGMButton.SetTop()
			else:
				self.MailBoxGMButton.Hide()
				self.tooltipMailBoxGM.Hide()

	if app.ENABLE_NPC_LOCATION_HELPER:
		def HideAllAtlasWindows(self):
			if getattr(self, "AtlasWindow", None) and self.AtlasWindow.IsShow():
				self.AtlasWindow.Hide()
			if getattr(self, "AtlasNPCHelperWindow", None) and getattr(self.AtlasNPCHelperWindow, "IsShowWindow", lambda: False)():
				self.AtlasNPCHelperWindow.Hide()

		def IsAnyAtlasWindowVisible(self):
			if getattr(self, "AtlasWindow", None) and self.AtlasWindow.IsShow():
				return True
			if getattr(self, "AtlasNPCHelperWindow", None) and self.AtlasNPCHelperWindow.IsShowWindow():
				return True
			return False

		def _SyncActiveAtlasEngineState(self):
			if self._activeAtlasType == miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER:
				target = self.__EnsureNPCHelperAtlasWindow()
				if not target:
					target = self.AtlasWindow
			else:
				target = self.AtlasWindow
			
			# --- FIX: Removed miniMap.UnregisterAtlasWindow() ---
			# It is strictly forbidden here because it deletes the green dots from C++ memory!
			
			try:
				miniMap.RegisterAtlasWindow(target)
			except Exception:
				pass
			try:
				if target == self.AtlasNPCHelperWindow:
					miniMap.SetAtlasNpcHelperView(1)
				else:
					miniMap.SetAtlasNpcHelperView(0)
					miniMap.SetAtlasScale(1.0)
					miniMap.ChangeAtlasRenderPos(0.0, 0.0)
					miniMap.SetAtlasHelperViewportSize(float(miniMap.SQUARED_ATLAS_SIZE), float(miniMap.SQUARED_ATLAS_SIZE))
			except Exception:
				pass
			return target

		def _ResolveToggleAtlasWindow(self):
			if self._activeAtlasType == miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER:
				target = self.__EnsureNPCHelperAtlasWindow()
				if target:
					return target
			return self.AtlasWindow

		def _PrepareActiveAtlasForToggle(self):
			return self._SyncActiveAtlasEngineState()

		def SwitchToNPCHelperAtlas(self):
			import npcLocationHelper
			if not npcLocationHelper.IsActive():
				import chat
				msg = ""
				if hasattr(localeInfo, "NPC_LOCATION_HELPER_MESSAGE_CANNOT_TOGGLE_ATLAS_DISABLED"):
					msg = localeInfo.NPC_LOCATION_HELPER_MESSAGE_CANNOT_TOGGLE_ATLAS_DISABLED
				if msg:
					chat.AppendChat(chat.CHAT_TYPE_INFO, msg)
				return
			
			# --- FIX: Only call SetAtlasWindow ---
			# Removed redundant SetMapName and Show() calls that cause double-loading.
			self.SetAtlasWindow(miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER)

		def __EnsureNPCHelperAtlasWindow(self):
			if self._npchAtlasLoaded and self.AtlasNPCHelperWindow:
				return self.AtlasNPCHelperWindow
			
			import uinpclocationhelper
			wnd = uinpclocationhelper.NPCLocationHelper_Atlas()
			if not wnd.LoadWindow():
				import dbg
				dbg.TraceError("MiniMap.__EnsureNPCHelperAtlasWindow LoadWindow failed")
				return None
			try:
				wnd.Hide()
			except Exception, e:
				import dbg
				dbg.TraceError("MiniMap.__EnsureNPCHelperAtlasWindow Hide failed: %s" % str(e))
			wnd.SetMiniMapOwner(self)
			self.AtlasNPCHelperWindow = wnd
			self._npchAtlasLoaded = True
			try:
				if self.interface:
					self.AtlasNPCHelperWindow.BindInterface(self.interface)
				if getattr(self, "_tooltipItem", None):
					self.AtlasNPCHelperWindow.SetItemToolTip(self._tooltipItem)
			except Exception, e:
				import dbg
				dbg.TraceError("MiniMap.__EnsureNPCHelperAtlasWindow bind failed: %s" % str(e))
			return self.AtlasNPCHelperWindow

		def SetNPCHelperItemToolTip(self, tooltip):
			self._tooltipItem = tooltip
			if getattr(self, "AtlasNPCHelperWindow", None):
				self.AtlasNPCHelperWindow.SetItemToolTip(tooltip)

	def SetAtlasWindow(self, atlas_type):
		if atlas_type not in (miniMap.ATLAS_TYPE_SMALL, miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER):
			return
		if atlas_type == miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER:
			if not self.__EnsureNPCHelperAtlasWindow():
				return
			import npcLocationHelper
			if not npcLocationHelper.IsActive():
				return
		
		was_show = self.IsAnyAtlasWindowVisible()
		self.HideAllAtlasWindows()
		
		self._activeAtlasType = atlas_type
		_SetLastAtlasType(atlas_type)
		
		target = self._SyncActiveAtlasEngineState()
		
		if atlas_type != miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER:
			pos = list(self.AtlasWindow.lastBoardPos) if hasattr(self.AtlasWindow, "lastBoardPos") else [0,0]
			if self.AtlasNPCHelperWindow and self.AtlasNPCHelperWindow.IsShowWindow():
				pos = list(self.AtlasNPCHelperWindow.lastBoardPos)
			target.lastBoardPos = pos

		if self.mapName:
			try:
				target.SetMapName(self.mapName)
			except Exception:
				pass
		
# --- REVERT: Prevent standard atlas from opening if it has no image ---
		if was_show or atlas_type == miniMap.ATLAS_TYPE_NPC_LOCATION_HELPER:
			if atlas_type == miniMap.ATLAS_TYPE_SMALL and not miniMap.IsAtlas():
				pass # Skip showing the broken standard window!
			else:
				target.Show()

	def MakeSungmaheeNotice(self):
		import uiToolTip
		SCREEN_WIDTH = wndMgr.GetScreenWidth()
		self.sungmaheeIcon = ui.ExpandedImageBox()
		self.sungmaheeIcon.LoadImage("d:/ymir work/ui/game/sungmahee_gate/minimap_notice.sub")
		
		# FIXED 1: Moved to 110 pixels left. 
		# This physically pulls the icon out from underneath the invisible EVENT box!
		base_x = SCREEN_WIDTH - 136 - 110
		if localeInfo.IsARABIC():
			base_x -= 10
			
		self.sungmaheeIcon.SetPosition(base_x, 0)
		self.sungmaheeIcon.SetEvent(ui.__mem_func__(self.SungmaheeOverInEvent), "mouse_over_in", 0)
		self.sungmaheeIcon.SetEvent(ui.__mem_func__(self.SungmaheeOverOutEvent), "mouse_over_out", 0)
		self.sungmaheeIcon.Show()
		self.sungmaheeIcon.SetTop() # Forces the icon to the absolute front layer

		self.sungmaheeTooltip = uiToolTip.ToolTip()
		self.sungmaheeTooltip.Hide()

	def SungmaheeOverInEvent(self):
		if self.sungmaheeTooltip:
			self.__UpdateSungmaheeTimer()
			
			# FIXED 2: Grab the exact Mouse Coordinates
			(mx, my) = wndMgr.GetMousePosition()
			
			# By subtracting exactly half the tooltip's width (180) from the mouse X,
			# it perfectly centers the box BELOW the cursor without hitting the monitor's edge!
			self.sungmaheeTooltip.SetToolTipPosition(mx - 180, my + 25)
			self.sungmaheeTooltip.Show()

	def SungmaheeOverOutEvent(self):
		if self.sungmaheeTooltip:
			self.sungmaheeTooltip.Hide()

	def __UpdateSungmaheeTimer(self):
		if not self.sungmaheeTooltip:
			return

		# Secure Global Server Time
		t = app.GetGlobalTimeStamp()
		
		# Offset for Server Time (Currently set to GMT+3. Change the '3' if your server is different)
		server_time = t + (3 * 3600)
		import time
		lt = time.gmtime(server_time)
		
		current_hour = lt.tm_hour
		current_min = lt.tm_min
		current_sec = lt.tm_sec
		
		current_seconds_today = current_hour * 3600 + current_min * 60 + current_sec
		target_seconds = 20 * 3600 + 30 * 60 # 20:30 (8:30 PM)
		end_seconds = 20 * 3600 + 33 * 60    # 20:33 (8:33 PM)
		
		if current_seconds_today >= target_seconds and current_seconds_today < end_seconds:
			time_text = " «·»Ê«»… „› ÊÕ… «·¬‰! "
		else:
			if current_seconds_today >= end_seconds:
				diff = (24 * 3600 - current_seconds_today) + target_seconds
			else:
				diff = target_seconds - current_seconds_today
				
			h = diff / 3600
			m = (diff % 3600) / 60
			time_text = "›Ì €÷Ê‰ %d” %dœ œﬁÌﬁ…." % (h, m)

		self.sungmaheeTooltip.ClearToolTip()
		self.sungmaheeTooltip.SetThinBoardSize(360)
		
		self.sungmaheeTooltip.AppendTextLine("[»Ê«»… €“Ê ”Ê‰€ „«ÂÌ] ”Ì „ › Õ »Ê«»… €“Ê ”Ê‰€ „«ÂÌ")
		self.sungmaheeTooltip.AppendTextLine(time_text)
		self.sungmaheeTooltip.AppendTextLine("«·œŒÊ· «·√”»Ê⁄Ì: 4/4")
