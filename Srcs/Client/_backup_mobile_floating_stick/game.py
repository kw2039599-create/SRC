import os
import app
import dbg
import grp
import item
import background
import chr
import chrmgr
import player
import snd
import chat
import textTail
import snd
import net
import effect
import wndMgr
import fly
import systemSetting
import quest
import guild
import skill
import messenger
import localeInfo
import constInfo
import exchange
import ime

import ui
if app.ENABLE_OFFLINESHOP_SYSTEM:
	import uiOfflineShopBuilder
	import shop
import uiCommon
import uiPhaseCurtain
import uiMapNameShower
import uiAffectShower
import uiPlayerGauge
import uiCharacter
import uiTarget
if app.ENABLE_ITEMSHOP:
	import uiItemShopNew
# PRIVATE_SHOP_PRICE_LIST
import uiPrivateShopBuilder
# END_OF_PRIVATE_SHOP_PRICE_LIST

import mouseModule
import consoleModule
import localeInfo

import playerSettingModule
import interfaceModule

import musicInfo
import debugInfo
import uipetsystem
import stringCommander
if app.ENABLE_CAPTCHA:
	import uicaptcha
	captcha_window = None
from _weakref import proxy
if hasattr(app, "BOT_KILLER") and app.BOT_KILLER:
	import uibotkiller
if app.ENABLE_NPC_LOCATION_HELPER:
	import npcLocationHelper
	import uinpclocationhelper
# SCREENSHOT_CWDSAVE
SCREENSHOT_CWDSAVE = True
SCREENSHOT_DIR = None

cameraDistance = 1550.0
cameraPitch = 27.0
cameraRotation = 0.0
cameraHeight = 100.0

testAlignment = 0

class GameWindow(ui.ScriptWindow):
	def __init__(self, stream):
		ui.ScriptWindow.__init__(self, "GAME")
		self.SetWindowName("game")
		net.SetPhaseWindow(net.PHASE_WINDOW_GAME, self)
		player.SetGameWindow(self)

		if app.__BACK_DUNGEON__:
			self.questionReJoinDialogDict = {}
		self.quickSlotPageIndex = 0
		self.lastPKModeSendedTime = 0
		self.pressNumber = None
		if (app.WJ_COMBAT_ZONE):
			import uicombatzone
			self.wndCombatZone = uicombatzone.CombatZoneWindow()
		self.guildWarQuestionDialog = None
		self.interface = None
		self.targetBoard = None
		if app.ENABLE_SHIP_DEFENSE:
			self.allyTargetBoard = None
		self.console = None
		self.mapNameShower = None
		self.affectShower = None
		self.playerGauge = None
		if app.ENABLE_IKASHOP_RENEWAL_TITEL:
			self.titleBoardUpdateCounter = 0 
		self.stream=stream
		self.interface = interfaceModule.Interface()
		if app.ENABLE_EVENT_MANAGER:
			constInfo.SetInterfaceInstance(self.interface)
		constInfo.SetGameInstance(self)
		constInfo.SetInterfaceInstance(self.interface)
		self.interface.MakeInterface()
		self.interface.ShowDefaultWindows()

		self.curtain = uiPhaseCurtain.PhaseCurtain()
		self.curtain.speed = 0.03
		self.curtain.Hide()

		self.targetBoard = uiTarget.TargetBoard()
		self.targetBoard.SetWhisperEvent(ui.__mem_func__(self.interface.OpenWhisperDialog))
		self.targetBoard.Hide()
		if app.ENABLE_SHIP_DEFENSE:
			self.allyTargetBoard = uiTarget.AllianceTargetBoard()
			self.allyTargetBoard.Hide()
			self.interface.SetAllianceTargetBoard(self.allyTargetBoard)
		self.petmain = uipetsystem.PetSystemMain()
		self.petmini = uipetsystem.PetSystemMini()
		if (app.ENABLE_PET_ATTR_DETERMINE):
			self.petmain.SetItemToolTip(self.interface.tooltipItem)

		self.console = consoleModule.ConsoleWindow()
		self.console.BindGameClass(self)
		self.console.SetConsoleSize(wndMgr.GetScreenWidth(), 200)
		self.console.Hide()

		self.mapNameShower = uiMapNameShower.MapNameShower()
		self.affectShower = uiAffectShower.AffectShower()

		self.playerGauge = uiPlayerGauge.PlayerGauge(self)
		self.playerGauge.Hide()

		self.itemDropQuestionDialog = None

		self.__SetQuickSlotMode()

		self.__ServerCommand_Build()
		self.__ProcessPreservedServerCommand()
		if app.ENABLE_CAPTCHA:
			global captcha_window
			if captcha_window == None:
				captcha_window = uicaptcha.CaptchaDialog()
			captcha_window.Board.Hide()

		self.partyRequestQuestionDialog = None
		self.partyInviteQuestionDialog = None
		if hasattr(app, "BOT_KILLER") and app.BOT_KILLER:
			self.wndBotKiller = None

	def __del__(self):
		player.SetGameWindow(0)
		net.ClearPhaseWindow(net.PHASE_WINDOW_GAME, self)
		ui.ScriptWindow.__del__(self)

	def Open(self):
		app.SetFrameSkip(1)
		if len(constInfo.lastSentenceStack) > 0:
			constInfo.lastSentencePos = 0

		systemSetting.GetWidth = wndMgr.GetScreenWidth
		systemSetting.GetHeight = wndMgr.GetScreenHeight
		self.lastScreenWidth = wndMgr.GetScreenWidth()
		self.lastScreenHeight = wndMgr.GetScreenHeight()

		self.SetSize(wndMgr.GetScreenWidth(), wndMgr.GetScreenHeight())

		self.quickSlotPageIndex = 0
		self.PickingCharacterIndex = -1
		self.PickingItemIndex = -1
		self.consoleEnable = False
		self.isShowDebugInfo = False
		self.ShowNameFlag = False

		self.enableXMasBoom = False
		self.startTimeXMasBoom = 0.0
		self.indexXMasBoom = 0

		global cameraDistance, cameraPitch, cameraRotation, cameraHeight

		app.SetCamera(cameraDistance, cameraPitch, cameraRotation, cameraHeight)

		if str(background.GetCurrentMapName()) == "metin2_12zi_stage" and app.ENABLE_12ZI:
			constInfo.SET_CAMERA_MAX_DISTANCE_12ZI()
		else:
			constInfo.SET_DEFAULT_CAMERA_MAX_DISTANCE()
		constInfo.SET_DEFAULT_CHRNAME_COLOR()
		constInfo.SET_DEFAULT_FOG_LEVEL()
		constInfo.SET_DEFAULT_CONVERT_EMPIRE_LANGUAGE_ENABLE()
		constInfo.SET_DEFAULT_USE_ITEM_WEAPON_TABLE_ATTACK_BONUS()
		constInfo.SET_DEFAULT_USE_SKILL_EFFECT_ENABLE()

		# TWO_HANDED_WEAPON_ATTACK_SPEED_UP
		constInfo.SET_TWO_HANDED_WEAPON_ATT_SPEED_DECREASE_VALUE()
		# END_OF_TWO_HANDED_WEAPON_ATTACK_SPEED_UP

		import event
		event.SetLeftTimeString(localeInfo.UI_LEFT_TIME)

		textTail.EnablePKTitle(constInfo.PVPMODE_ENABLE)

		if constInfo.PVPMODE_TEST_ENABLE:
			self.testPKMode = ui.TextLine()
			self.testPKMode.SetFontName(localeInfo.UI_DEF_FONT)
			self.testPKMode.SetPosition(0, 15)
			self.testPKMode.SetWindowHorizontalAlignCenter()
			self.testPKMode.SetHorizontalAlignCenter()
			self.testPKMode.SetFeather()
			self.testPKMode.SetOutline()
			self.testPKMode.Show()

			self.testAlignment = ui.TextLine()
			self.testAlignment.SetFontName(localeInfo.UI_DEF_FONT)
			self.testAlignment.SetPosition(0, 35)
			self.testAlignment.SetWindowHorizontalAlignCenter()
			self.testAlignment.SetHorizontalAlignCenter()
			self.testAlignment.SetFeather()
			self.testAlignment.SetOutline()
			self.testAlignment.Show()

		self.__BuildKeyDict()
		self.__BuildDebugInfo()

		# PRIVATE_SHOP_PRICE_LIST
		uiPrivateShopBuilder.Clear()
		# END_OF_PRIVATE_SHOP_PRICE_LIST

		# UNKNOWN_UPDATE
		exchange.InitTrading()
		# END_OF_UNKNOWN_UPDATE


		## Sound
		snd.SetMusicVolume(systemSetting.GetMusicVolume()*net.GetFieldMusicVolume())
		snd.SetSoundVolume(systemSetting.GetSoundVolume())

		netFieldMusicFileName = net.GetFieldMusicFileName()
		if netFieldMusicFileName:
			snd.FadeInMusic("BGM/" + netFieldMusicFileName)
		elif musicInfo.fieldMusic != "":
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

		self.__SetQuickSlotMode()
		self.__SelectQuickPage(self.quickSlotPageIndex)

		self.SetFocus()
		self.Show()
		app.ShowCursor()
		if app.ENABLE_MINI_GAME_YUTNORI:
			app.YutnoriCreate()
		net.SendEnterGamePacket()
		if app.ENABLE_NPC_LOCATION_HELPER:
			npcLocationHelper.RequestStatus()
		# START_GAME_ERROR_EXIT
		try:
			self.StartGame()
		except:
			import exception
			exception.Abort("GameWindow.Open")
		# END_OF_START_GAME_ERROR_EXIT

		# ex) cubeInformation[20383] = [ {"rewordVNUM": 72723, "rewordCount": 1, "materialInfo": "101,1&102,2", "price": 999 }, ... ]
		self.cubeInformation = {}
		self.currentCubeNPC = 0
		if app.ENABLE_IKASHOP_RENEWAL:
			if app.EXTEND_IKASHOP_ULTIMATE:
				self.affectShower.SetSearchShopBoard(self.interface.wndIkashopSearchShop)
	def Close(self):
		self.Hide()
		# mobile day / weather cycle (uiWeatherCycle.py)
		mobileWeatherCycle = getattr(self, "mobileWeatherCycle", None)
		if mobileWeatherCycle:
			self.mobileWeatherCycle = None
			try:
				mobileWeatherCycle.Close()
			except Exception, e:
				dbg.TraceError("uiWeatherCycle.Close: %s" % str(e))
		if getattr(self, "czQuestionDialog", None):
			self.czQuestionDialog.Close()
			self.czQuestionDialog = None
		self.isPickUpPressed = False

		if app.ENABLE_VOICE_CHAT:
			constInfo.SaveVoiceChatConfig()

		if app.__BACK_DUNGEON__:
			self.__CancelReJoinDungeon()

		global cameraDistance, cameraPitch, cameraRotation, cameraHeight
		(cameraDistance, cameraPitch, cameraRotation, cameraHeight) = app.GetCamera()

		if musicInfo.fieldMusic != "":
			snd.FadeOutMusic("BGM/"+ musicInfo.fieldMusic)

		self.onPressKeyDict = None
		self.onClickKeyDict = None

		chat.Close()
		snd.StopAllSound()
		grp.InitScreenEffect()
		chr.Destroy()
		textTail.Clear()
		quest.Clear()
		background.Destroy()
		guild.Destroy()
		messenger.Destroy()
		skill.ClearSkillData()
		wndMgr.Unlock()
		if app.ENABLE_OFFLINESHOP_SYSTEM:
			uiOfflineShopBuilder.Clear()
			shop.Clear()
		mouseModule.mouseController.DeattachObject()

		if self.guildWarQuestionDialog:
			self.guildWarQuestionDialog.Close()

		self.guildNameBoard = None
		self.partyRequestQuestionDialog = None
		self.partyInviteQuestionDialog = None
		self.guildInviteQuestionDialog = None
		self.guildWarQuestionDialog = None
		self.messengerAddFriendQuestion = None

		# UNKNOWN_UPDATE
		self.itemDropQuestionDialog = None
		# END_OF_UNKNOWN_UPDATE

		# QUEST_CONFIRM
		self.confirmDialog = None
		# END_OF_QUEST_CONFIRM

		self.PrintCoord = None
		self.FrameRate = None
		self.Pitch = None
		self.Splat = None
		self.TextureNum = None
		self.ObjectNum = None
		self.ViewDistance = None
		self.PrintMousePos = None

		self.ClearDictionary()
		self.petmain.Close()
		self.petmini.Close()
		self.playerGauge = None
		self.mapNameShower = None
		self.affectShower = None

		if self.console:
			self.console.BindGameClass(0)
			self.console.Close()
			self.console=None

		if hasattr(app, "BOT_KILLER") and app.BOT_KILLER:
			if self.wndBotKiller:
				self.wndBotKiller.Hide()
				self.wndBotKiller = None

		if self.targetBoard:
			self.targetBoard.Destroy()
			self.targetBoard = None

		if (app.WJ_COMBAT_ZONE):
			if self.wndCombatZone:
				self.wndCombatZone.Close()

		if app.ENABLE_SHIP_DEFENSE:
			if self.allyTargetBoard:
				self.allyTargetBoard.Destroy()
				self.allyTargetBoard = None

		if self.interface:
			self.interface.HideAllWindows()
			self.interface.Close()
			self.interface=None

		player.ClearSkillDict()
		player.ResetCameraRotation()

		self.KillFocus()
		if app.ENABLE_EVENT_MANAGER:
			constInfo.SetInterfaceInstance(None)
		constInfo.SetInterfaceInstance(None)
		constInfo.SetGameInstance(None)
		app.HideCursor()

		constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

		print("---------------------------------------------------------------------------- CLOSE GAME WINDOW")

	def __BuildKeyDict(self):
		onPressKeyDict = {}


		onPressKeyDict[app.DIK_1]	= lambda : self.__PressNumKey(1)
		onPressKeyDict[app.DIK_2]	= lambda : self.__PressNumKey(2)
		onPressKeyDict[app.DIK_3]	= lambda : self.__PressNumKey(3)
		onPressKeyDict[app.DIK_4]	= lambda : self.__PressNumKey(4)
		onPressKeyDict[app.DIK_5]	= lambda : self.__PressNumKey(5)
		onPressKeyDict[app.DIK_6]	= lambda : self.__PressNumKey(6)
		onPressKeyDict[app.DIK_7]	= lambda : self.__PressNumKey(7)
		onPressKeyDict[app.DIK_8]	= lambda : self.__PressNumKey(8)
		onPressKeyDict[app.DIK_9]	= lambda : self.__PressNumKey(9)
		onPressKeyDict[app.DIK_F1]	= lambda : self.__PressQuickSlot(4)
		onPressKeyDict[app.DIK_F2]	= lambda : self.__PressQuickSlot(5)
		onPressKeyDict[app.DIK_F3]	= lambda : self.__PressQuickSlot(6)
		onPressKeyDict[app.DIK_F4]	= lambda : self.__PressQuickSlot(7)
		onPressKeyDict[app.DIK_F6]	= lambda : self.interface.ToggleSwitchbotWindow()
		onPressKeyDict[app.DIK_F9]	= lambda : self.ToggleFirstPersonMode()
		onPressKeyDict[app.DIK_F10]	= lambda : self.ToggleStaticCamera()


		if app.__BL_PICK_FILTER__:
			onPressKeyDict[app.DIK_F7] = lambda: self.TogglePickUpWindow()


		if app.ENABLE_EVENT_MANAGER:
			onPressKeyDict[app.DIK_F11]	= lambda : self.interface.OpenEventCalendar()
		if getattr(app, "ENABLE_RENDER_TARGET", False):
			onPressKeyDict[app.DIK_F12]	= lambda : self.interface.OpenRenderTargetWindow(0, 0)
		onPressKeyDict[app.DIK_LALT]		= lambda : self.ShowName()
		onPressKeyDict[app.DIK_LCONTROL]	= lambda : self.ShowMouseImage()
		onPressKeyDict[app.DIK_SYSRQ]		= lambda : self.SaveScreen()
		onPressKeyDict[app.DIK_SPACE]		= lambda : self.StartAttack()

		onPressKeyDict[app.DIK_UP]			= lambda : self.MoveUp()
		onPressKeyDict[app.DIK_DOWN]		= lambda : self.MoveDown()
		onPressKeyDict[app.DIK_LEFT]		= lambda : self.MoveLeft()
		onPressKeyDict[app.DIK_RIGHT]		= lambda : self.MoveRight()
		onPressKeyDict[app.DIK_W]			= lambda : self.MoveUp()
		onPressKeyDict[app.DIK_S]			= lambda : self.MoveDown()
		onPressKeyDict[app.DIK_A]			= self.__PressAKey
		onPressKeyDict[app.DIK_D]			= lambda : self.MoveRight()

		onPressKeyDict[app.DIK_E]			= self.__PressEKey
		onPressKeyDict[app.DIK_R]			= lambda: app.ZoomCamera(app.CAMERA_TO_NEGATIVE)
		#onPressKeyDict[app.DIK_F]			= lambda: app.ZoomCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_T]			= lambda: app.PitchCamera(app.CAMERA_TO_NEGATIVE)
		if app.ENABLE_VOICE_CHAT:
			onPressKeyDict[app.DIK_U]			= self.OnStartTalking

		onPressKeyDict[app.DIK_G]			= self.__PressGKey
		onPressKeyDict[app.DIK_Q]			= self.__PressQKey

		onPressKeyDict[app.DIK_NUMPAD9]		= lambda: app.MovieResetCamera()
		onPressKeyDict[app.DIK_NUMPAD4]		= lambda: app.MovieRotateCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_NUMPAD6]		= lambda: app.MovieRotateCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_PGUP]		= lambda: app.MovieZoomCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_PGDN]		= lambda: app.MovieZoomCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_NUMPAD8]		= lambda: app.MoviePitchCamera(app.CAMERA_TO_NEGATIVE)
		onPressKeyDict[app.DIK_NUMPAD2]		= lambda: app.MoviePitchCamera(app.CAMERA_TO_POSITIVE)
		onPressKeyDict[app.DIK_GRAVE]		= lambda : self.StartPickUp()
		onPressKeyDict[app.DIK_Z]			= lambda : self.StartPickUp()
		onPressKeyDict[app.DIK_K]			= self.__PressKKey
		onPressKeyDict[app.DIK_C]			= lambda state = "STATUS": self.interface.ToggleCharacterWindow(state)
		onPressKeyDict[app.DIK_V]			= lambda : self.__PressVKey()
		if app.ENABLE_MOVE_CHANNEL:
			onPressKeyDict[app.DIK_X]			= lambda : self.interface.ToggleMoveChannelWindow()
		#onPressKeyDict[app.DIK_B]			= lambda state = "EMOTICON": self.interface.ToggleCharacterWindow(state)
		onPressKeyDict[app.DIK_N]			= lambda state = "QUEST": self.interface.ToggleCharacterWindow(state)
		onPressKeyDict[app.DIK_I]			= lambda : self.interface.ToggleInventoryWindow()
		onPressKeyDict[app.DIK_O]			= lambda : self.interface.ToggleDragonSoulWindowWithNoInfo()
		onPressKeyDict[app.DIK_M]			= lambda : self.interface.PressMKey()
		#onPressKeyDict[app.DIK_H]			= lambda : self.interface.OpenHelpWindow()
		onPressKeyDict[app.DIK_ADD]			= lambda : self.interface.MiniMapScaleUp()
		onPressKeyDict[app.DIK_SUBTRACT]	= lambda : self.interface.MiniMapScaleDown()
		onPressKeyDict[app.DIK_L]			= lambda : self.interface.ToggleChatLogWindow()
		onPressKeyDict[app.DIK_COMMA]		= lambda : self.ShowConsole()		# "`" key
		onPressKeyDict[app.DIK_LSHIFT]		= lambda : self.__SetQuickPageMode()

		onPressKeyDict[app.DIK_J]			= lambda : self.__PressJKey()
		onPressKeyDict[app.DIK_H]			= lambda : self.__PressHKey()
		onPressKeyDict[app.DIK_B]			= lambda : self.__PressBKey()
		onPressKeyDict[app.DIK_F]			= lambda : self.__PressFKey()
		if app.ENABLE_IKASHOP_RENEWAL:
			onPressKeyDict[app.DIK_Y]		= lambda : self.__PressYKey()
			onPressKeyDict[app.DIK_F8]		= lambda : self.__PressF8Key()





		# CUBE_TEST
		#onPressKeyDict[app.DIK_K]			= lambda : self.interface.OpenCubeWindow()
		# CUBE_TEST_END

		self.onPressKeyDict = onPressKeyDict

		onClickKeyDict = {}
		onClickKeyDict[app.DIK_UP] = lambda : self.StopUp()
		onClickKeyDict[app.DIK_DOWN] = lambda : self.StopDown()
		onClickKeyDict[app.DIK_LEFT] = lambda : self.StopLeft()
		onClickKeyDict[app.DIK_RIGHT] = lambda : self.StopRight()
		onClickKeyDict[app.DIK_SPACE] = lambda : self.EndAttack()

		onClickKeyDict[app.DIK_W] = lambda : self.StopUp()
		onClickKeyDict[app.DIK_S] = lambda : self.StopDown()
		onClickKeyDict[app.DIK_A] = lambda : self.StopLeft()
		onClickKeyDict[app.DIK_D] = lambda : self.StopRight()
		onClickKeyDict[app.DIK_Q] = lambda: app.RotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_E] = lambda: app.RotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_R] = lambda: app.ZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_F] = lambda: app.ZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_T] = lambda: app.PitchCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_G] = lambda: self.__ReleaseGKey()
		onClickKeyDict[app.DIK_NUMPAD4] = lambda: app.MovieRotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_NUMPAD6] = lambda: app.MovieRotateCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_PGUP] = lambda: app.MovieZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_PGDN] = lambda: app.MovieZoomCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_NUMPAD8] = lambda: app.MoviePitchCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_NUMPAD2] = lambda: app.MoviePitchCamera(app.CAMERA_STOP)
		onClickKeyDict[app.DIK_LALT] = lambda: self.HideName()
		onClickKeyDict[app.DIK_LCONTROL] = lambda: self.HideMouseImage()
		onClickKeyDict[app.DIK_LSHIFT] = lambda: self.__SetQuickSlotMode()
		onClickKeyDict[app.DIK_P] = lambda: self.OpenPetMainGui()

		onClickKeyDict[app.DIK_GRAVE] = lambda: self.StopPickUp()
		onClickKeyDict[app.DIK_Z] = lambda: self.StopPickUp()

		if app.__BL_PICK_FILTER__:
			onClickKeyDict[app.DIK_F7] = lambda: None

		if getattr(app, "ENABLE_RENDER_TARGET", False):
			onClickKeyDict[app.DIK_F12] = lambda: None

		if app.ENABLE_VOICE_CHAT:
			onClickKeyDict[app.DIK_U] = lambda: self.OnStopTalking()

		#if constInfo.PVPMODE_ACCELKEY_ENABLE:
		#	onClickKeyDict[app.DIK_B] = lambda: self.ChangePKMode()

		self.onClickKeyDict=onClickKeyDict
		import uiGameOption
		if hasattr(uiGameOption, "LoadAndApplyCustomKeyBinds"):
			uiGameOption.LoadAndApplyCustomKeyBinds(self)
	def __LoadAndApplySavedKeyBinds(self):
		try:
			import os, cPickle
			charName = player.GetName()
			charFile = "UserData/KeySetting/%s_keys.dat" % charName if charName else ""
			defFile = "UserData/KeySetting/default_keys.dat"
			targetFile = charFile if (charFile and os.path.exists(charFile)) else defFile
			if targetFile and os.path.exists(targetFile):
				with open(targetFile, "rb") as f:
					data = cPickle.load(f)
				binds = data.get("binds", None)
				if binds:
					self.ApplyCustomKeyBinds(binds)
		except:
			pass

	def ApplyCustomKeyBinds(self, keyBinds):
		if not keyBinds or not self.onPressKeyDict:
			return

		# 1. Clear all previously bound customizable keys so unbound/moved keys (like F10) don't stay active
		import uiGameOption
		defaultBinds = uiGameOption.GetDefaultKeyBindsDict() if hasattr(uiGameOption, "GetDefaultKeyBindsDict") else {}
		protectedKeys = (
			app.DIK_LALT, app.DIK_LCONTROL, app.DIK_LSHIFT, app.DIK_COMMA,
			app.DIK_NUMPAD9, app.DIK_NUMPAD4, app.DIK_NUMPAD6, app.DIK_NUMPAD8, app.DIK_NUMPAD2,
			app.DIK_PGUP, app.DIK_PGDN,
		)
		keysToClear = set()
		for _, k in defaultBinds.values():
			if k not in protectedKeys:
				keysToClear.add(k)
		for k in getattr(self, "_customBoundKeys", set()):
			if k not in protectedKeys:
				keysToClear.add(k)

		for k in keysToClear:
			self.onPressKeyDict.pop(k, None)
			if self.onClickKeyDict:
				self.onClickKeyDict.pop(k, None)

		actionPressHandlers = {
			"MOVE_UP_1": (self.MoveUp, self.StopUp),
			"MOVE_DOWN_1": (self.MoveDown, self.StopDown),
			"MOVE_LEFT_1": (self.MoveLeft, self.StopLeft),
			"MOVE_RIGHT_1": (self.MoveRight, self.StopRight),
			"MOVE_UP_2": (self.MoveUp, self.StopUp),
			"MOVE_DOWN_2": (self.MoveDown, self.StopDown),
			"MOVE_LEFT_2": (self.MoveLeft, self.StopLeft),
			"MOVE_RIGHT_2": (self.MoveRight, self.StopRight),
			"ATTACK": (self.StartAttack, self.EndAttack),
			"PICKUP_1": (self.StartPickUp, self.StopPickUp),
			"PICKUP_2": (self.StartPickUp, self.StopPickUp),
			"SCREENSHOT": (self.SaveScreen, None),
			"MOUNT_RIDE": (lambda: net.SendChatPacket("/ride"), None),
			"MOUNT_SEAL": (self.__PressJKey, None),
			"HORSE_RIDE": (lambda: net.SendChatPacket("/user_horse_ride"), None),
			"HORSE_DISMISS": (lambda: net.SendChatPacket("/user_horse_back"), None),
			"HORSE_FEED": (lambda: net.SendChatPacket("/user_horse_feed"), None),
			"WND_STATUS": (lambda: self.interface.ToggleCharacterWindow("STATUS"), None),
			"WND_SKILL": (lambda: self.interface.ToggleCharacterWindow("SKILL"), None),
			"WND_QUEST": (lambda: self.interface.ToggleCharacterWindow("QUEST"), None),
			"WND_INVENTORY": (self.interface.ToggleInventoryWindow, None),
			"WND_SPECIAL_STORAGE": (self.interface.ToggleSpecialStorageWindow, None),
			"WND_DRAGON_SOUL": (self.interface.ToggleDragonSoulWindowWithNoInfo, None),
			"ACTIVATE_DRAGON_SOUL": (lambda: self.interface.wndDragonSoul.ActivateButtonClick() if (self.interface and self.interface.wndDragonSoul) else None, None),
			"WND_PET": (None, self.OpenPetMainGui),
			"WND_AUTOHUNT": (self.interface.OpenAutohuntWindow, None),
			"WND_MINIMAP": (self.interface.ToggleMiniMap, None),
			"WND_MESSENGER": (self.interface.ToggleMessenger, None),
			"WND_GUILD": (self.interface.ToggleGuildWindow, None),
			"WND_CHAT_LOG": (self.interface.ToggleChatLogWindow, None),
			"WND_HELP": (self.interface.OpenHelpWindow, None),
			"WND_EMOTICON": (lambda: self.interface.ToggleCharacterWindow("EMOTICON"), None),
			"QUEST_SCROLL_TOGGLE": (self.__PressQKey, None),
			"MINIMAP_PLUS": (self.interface.MiniMapScaleUp, None),
			"MINIMAP_MINUS": (self.interface.MiniMapScaleDown, None),
			"WND_MOVE_CHANNEL": (self.interface.ToggleMoveChannelWindow, None),
			"WND_SWITCHBOT": (self.interface.ToggleSwitchbotWindow, None),
			"WND_LOOTING": (self.TogglePickUpWindow, None),
			"WND_IKASHOP_SEARCH": (self.__PressF8Key, None),
			"WND_IKASHOP_MYSHOP": (self.__PressYKey, None),
			"WND_EVENT_CALENDAR": (self.interface.OpenEventCalendar, None),
			"WND_RENDER_TARGET": (lambda: self.interface.OpenRenderTargetWindow(0, 0), None),
			"WND_WORLD_BOSS": (self.interface.ToggleWorldBossWindow, None),
			"WND_REAPER_BOSS": (self.interface.ToggleReaperBossWindow, None),
			"CAM_RIGHT_1": (lambda: app.RotateCamera(app.CAMERA_TO_POSITIVE), lambda: app.RotateCamera(app.CAMERA_STOP)),
			"CAM_LEFT_1": (lambda: app.RotateCamera(app.CAMERA_TO_NEGATIVE), lambda: app.RotateCamera(app.CAMERA_STOP)),
			"CAM_ZOOM_IN_1": (lambda: app.ZoomCamera(app.CAMERA_TO_NEGATIVE), lambda: app.ZoomCamera(app.CAMERA_STOP)),
			"CAM_ZOOM_OUT_1": (lambda: app.ZoomCamera(app.CAMERA_TO_POSITIVE), lambda: app.ZoomCamera(app.CAMERA_STOP)),
			"CAM_DOWN_1": (lambda: app.PitchCamera(app.CAMERA_TO_NEGATIVE), lambda: app.PitchCamera(app.CAMERA_STOP)),
			"CAM_UP_1": (lambda: app.PitchCamera(app.CAMERA_TO_POSITIVE), lambda: app.PitchCamera(app.CAMERA_STOP)),
			"CAM_FIRST_PERSON": (self.ToggleFirstPersonMode, None),
			"CAM_STATIC": (self.ToggleStaticCamera, None),
			"SLOT_1": (lambda: self.__PressNumKey(1), None),
			"SLOT_2": (lambda: self.__PressNumKey(2), None),
			"SLOT_3": (lambda: self.__PressNumKey(3), None),
			"SLOT_4": (lambda: self.__PressNumKey(4), None),
			"SLOT_5": (lambda: self.__PressQuickSlot(4), None),
			"SLOT_6": (lambda: self.__PressQuickSlot(5), None),
			"SLOT_7": (lambda: self.__PressQuickSlot(6), None),
			"SLOT_8": (lambda: self.__PressQuickSlot(7), None),
		}

		byKey = {}
		for actId, bindTuple in keyBinds.items():
			if not bindTuple or actId not in actionPressHandlers:
				continue
			mod, key = bindTuple
			key = int(key)
			if key not in byKey:
				byKey[key] = {}
			byKey[key][mod] = actionPressHandlers[actId]

		self._customBoundKeys = set(byKey.keys())

		for key, modMap in byKey.items():
			def _MakePressDispatcher(mMap):
				def _Dispatch():
					if (app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(getattr(app, "DIK_RCONTROL", 157))) and "CTRL" in mMap:
						fn = mMap["CTRL"][0]
						if fn: fn()
						return
					if (app.IsPressed(app.DIK_LALT) or app.IsPressed(getattr(app, "DIK_RALT", 184))) and "ALT" in mMap:
						fn = mMap["ALT"][0]
						if fn: fn()
						return
					if (app.IsPressed(app.DIK_LSHIFT) or app.IsPressed(getattr(app, "DIK_RSHIFT", 54))) and "SHIFT" in mMap:
						fn = mMap["SHIFT"][0]
						if fn: fn()
						return
					if None in mMap:
						fn = mMap[None][0]
						if fn: fn()
				return _Dispatch

			self.onPressKeyDict[key] = _MakePressDispatcher(modMap)

			if self.onClickKeyDict is not None and None in modMap and modMap[None][1]:
				self.onClickKeyDict[key] = modMap[None][1]
	if app.ENABLE_IKASHOP_RENEWAL:
		def __PressYKey(self):
			self.interface.ToggleIkashopBusinessBoard()

		def __PressF8Key(self):
			self.interface.ToggleIkashopSearchShopBoard()



	def __PressNumKey(self,num):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):

			if num >= 1 and num <= 9:
				if(chrmgr.IsPossibleEmoticon(-1)):
					chrmgr.SetEmoticon(-1,int(num)-1)
					net.SendEmoticon(int(num)-1)
		else:
			if num >= 1 and num <= 4:
				self.pressNumber(num-1)

	def __ClickBKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			return
		else:
			if constInfo.PVPMODE_ACCELKEY_ENABLE:
				self.ChangePKMode()


	def __PressKKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			self.interface.OpenAutohuntWindow()
		else:
			if app.ENABLE_SPECIAL_STORAGE:
				self.interface.ToggleSpecialStorageWindow()


	def	__PressJKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if player.IsMountingHorse():
				net.SendChatPacket("/unmount")
			else:
				#net.SendChatPacket("/user_horse_ride")
				if not uiPrivateShopBuilder.IsBuildingPrivateShop():
					for i in xrange(player.INVENTORY_PAGE_SIZE*player.INVENTORY_PAGE_COUNT):
						if player.GetItemIndex(i) in (71114, 71116, 71118, 71120):
							net.SendItemUsePacket(i)
							break
	def	__PressHKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/user_horse_ride")
		else:
			self.interface.OpenHelpWindow()

	def	__PressBKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/user_horse_back")
		else:
			state = "EMOTICON"
			self.interface.ToggleCharacterWindow(state)

	def	__PressFKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/user_horse_feed")
		else:
			app.ZoomCamera(app.CAMERA_TO_POSITIVE)

	def __PressGKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			net.SendChatPacket("/ride")
		else:
			if self.ShowNameFlag:
				self.interface.ToggleGuildWindow()
			else:
				app.PitchCamera(app.CAMERA_TO_POSITIVE)

	def	__ReleaseGKey(self):
		app.PitchCamera(app.CAMERA_STOP)

	def __PressQKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if 0==interfaceModule.IsQBHide:
				interfaceModule.IsQBHide = 1
				self.interface.HideAllQuestButton()
			else:
				interfaceModule.IsQBHide = 0
				self.interface.ShowAllQuestButton()
		else:
			app.RotateCamera(app.CAMERA_TO_NEGATIVE)

	def __PressEKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if self.interface:
				self.interface.ToggleWorldBossWindow()
		else:
			app.RotateCamera(app.CAMERA_TO_POSITIVE)

	def __PressAKey(self):
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if self.interface:
				self.interface.ToggleReaperBossWindow()
		else:
			self.MoveLeft()

	def __SetQuickSlotMode(self):
		self.pressNumber=ui.__mem_func__(self.__PressQuickSlot)

	def __SetQuickPageMode(self):
		self.pressNumber=ui.__mem_func__(self.__SelectQuickPage)

	def __PressQuickSlot(self, localSlotIndex):
		if localeInfo.IsARABIC():
			if 0 <= localSlotIndex and localSlotIndex < 4:
				player.RequestUseLocalQuickSlot(3-localSlotIndex)
			else:
				player.RequestUseLocalQuickSlot(11-localSlotIndex)
		else:
			player.RequestUseLocalQuickSlot(localSlotIndex)

	def __SelectQuickPage(self, pageIndex):
		self.quickSlotPageIndex = pageIndex
		player.SetQuickPage(pageIndex)

	def ToggleDebugInfo(self):
		self.isShowDebugInfo = not self.isShowDebugInfo

		if self.isShowDebugInfo:
			self.PrintCoord.Show()
			self.FrameRate.Show()
			self.Pitch.Show()
			self.Splat.Show()
			self.TextureNum.Show()
			self.ObjectNum.Show()
			self.ViewDistance.Show()
			self.PrintMousePos.Show()
		else:
			self.PrintCoord.Hide()
			self.FrameRate.Hide()
			self.Pitch.Hide()
			self.Splat.Hide()
			self.TextureNum.Hide()
			self.ObjectNum.Hide()
			self.ViewDistance.Hide()
			self.PrintMousePos.Hide()

	def __BuildDebugInfo(self):
		## Character Position Coordinate
		self.PrintCoord = ui.TextLine()
		self.PrintCoord.SetFontName(localeInfo.UI_DEF_FONT)
		self.PrintCoord.SetPosition(wndMgr.GetScreenWidth() - 270, 0)

		## Frame Rate
		self.FrameRate = ui.TextLine()
		self.FrameRate.SetFontName(localeInfo.UI_DEF_FONT)
		self.FrameRate.SetPosition(wndMgr.GetScreenWidth() - 270, 20)

		## Camera Pitch
		self.Pitch = ui.TextLine()
		self.Pitch.SetFontName(localeInfo.UI_DEF_FONT)
		self.Pitch.SetPosition(wndMgr.GetScreenWidth() - 270, 40)

		## Splat
		self.Splat = ui.TextLine()
		self.Splat.SetFontName(localeInfo.UI_DEF_FONT)
		self.Splat.SetPosition(wndMgr.GetScreenWidth() - 270, 60)

		##
		self.PrintMousePos = ui.TextLine()
		self.PrintMousePos.SetFontName(localeInfo.UI_DEF_FONT)
		self.PrintMousePos.SetPosition(wndMgr.GetScreenWidth() - 270, 80)

		# TextureNum
		self.TextureNum = ui.TextLine()
		self.TextureNum.SetFontName(localeInfo.UI_DEF_FONT)
		self.TextureNum.SetPosition(wndMgr.GetScreenWidth() - 270, 100)

		self.ObjectNum = ui.TextLine()
		self.ObjectNum.SetFontName(localeInfo.UI_DEF_FONT)
		self.ObjectNum.SetPosition(wndMgr.GetScreenWidth() - 270, 120)

		self.ViewDistance = ui.TextLine()
		self.ViewDistance.SetFontName(localeInfo.UI_DEF_FONT)
		self.ViewDistance.SetPosition(0, 0)

	def __NotifyError(self, msg):
		chat.AppendChat(chat.CHAT_TYPE_INFO, msg)

	def ChangePKMode(self):

		if not app.IsPressed(app.DIK_LCONTROL):
			return

		if player.GetStatus(player.LEVEL)<constInfo.PVPMODE_PROTECTED_LEVEL:
			self.__NotifyError(localeInfo.OPTION_PVPMODE_PROTECT % (constInfo.PVPMODE_PROTECTED_LEVEL))
			return

		curTime = app.GetTime()
		if curTime - self.lastPKModeSendedTime < constInfo.PVPMODE_ACCELKEY_DELAY:
			return

		self.lastPKModeSendedTime = curTime

		curPKMode = player.GetPKMode()
		nextPKMode = curPKMode + 1
		if nextPKMode == player.PK_MODE_PROTECT:
			if 0 == player.GetGuildID():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.OPTION_PVPMODE_CANNOT_SET_GUILD_MODE)
				nextPKMode = 0
			else:
				nextPKMode = player.PK_MODE_GUILD

		elif nextPKMode == player.PK_MODE_MAX_NUM:
			nextPKMode = 0

		net.SendChatPacket("/PKMode " + str(nextPKMode))
		print "/PKMode " + str(nextPKMode)

	def OnChangePKMode(self):

		self.interface.OnChangePKMode()

		try:
			self.__NotifyError(localeInfo.OPTION_PVPMODE_MESSAGE_DICT[player.GetPKMode()])
		except KeyError:
			print "UNKNOWN PVPMode[%d]" % (player.GetPKMode())

		if constInfo.PVPMODE_TEST_ENABLE:
			curPKMode = player.GetPKMode()
			alignment, grade = chr.testGetPKData()
			self.pkModeNameDict = { 0 : "PEACE", 1 : "REVENGE", 2 : "FREE", 3 : "PROTECT", }
			self.testPKMode.SetText("Current PK Mode : " + self.pkModeNameDict.get(curPKMode, "UNKNOWN"))
			self.testAlignment.SetText("Current Alignment : " + str(alignment) + " (" + localeInfo.TITLE_NAME_LIST[grade] + ")")

	###############################################################################################
	###############################################################################################
	## Game Callback Functions

	# Start
	def StartGame(self):
		self.RefreshInventory()
		self.RefreshEquipment()
		self.RefreshCharacter()
		self.RefreshSkill()
		import uiGameOption
		if hasattr(uiGameOption, "LoadAndApplyCustomKeyBinds"):
			uiGameOption.LoadAndApplyCustomKeyBinds(self)
		if app.ENABLE_MESSENGER_RENEWAL:
			import community
			savedState = getattr(constInfo, "_COMMUNITY_MY_CONNECTION_STATE", None)
			if savedState is not None and savedState != community.CONNECT:
				if hasattr(community, "ForceSendChangeConnectionState"):
					community.ForceSendChangeConnectionState(savedState)
				elif hasattr(community, "SendChangeConnectionState"):
					community.SendChangeConnectionState(savedState)
			community.RequestMessengerInfo()
# --- RESTORE SAVED WEATHER AFTER TELEPORT ---
		# (mobile: the weather is automatic, see uiWeatherCycle below)
		if app.__BL_ENVIRONMENT_EFFECT_OPTION__ and not getattr(app, "ENABLE_OPENGL", 0):
			if systemSetting.GetRainModeOption():
				background.RegisterEnvironmentData(2, constInfo.ALCHEMY_SKYBOX_16)
				background.SetEnvironmentData(2)
				background.SetRainLevel(3)
				background.EnableSnowMode(1)
			elif systemSetting.GetNightModeOption():
				background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
				background.SetEnvironmentData(1)
			else:
				background.SetEnvironmentData(0)
		# --------------------------------------------
		# mobile day / weather cycle (uiWeatherCycle.py) - mobile only, after the saved weather above
		if getattr(app, "ENABLE_OPENGL", 0):
			try:
				import uiWeatherCycle
				uiWeatherCycle.Start(self)
				self.mobileWeatherCycle = uiWeatherCycle
			except Exception, e:
				self.mobileWeatherCycle = None
				dbg.TraceError("uiWeatherCycle.Start: %s" % str(e))

	# Refresh
	def CheckGameButton(self):
		if self.interface:
			self.interface.CheckGameButton()

	def RefreshAlignment(self):
		self.interface.RefreshAlignment()

	def RefreshStatus(self):
		self.CheckGameButton()

		if self.interface:
			self.interface.RefreshStatus()

		if self.playerGauge:
			self.playerGauge.RefreshGauge()

	def RefreshStamina(self):
		self.interface.RefreshStamina()

	def RefreshSkill(self):
		self.CheckGameButton()
		if self.interface:
			self.interface.RefreshSkill()

	if app.ENABLE_QUEST_RENEWAL:
		def RefreshQuest(self, quest_type, quest_index):
			self.interface.RefreshQuest(quest_type, quest_index)

		def DeleteQuest(self, quest_type, quest_index):
			self.interface.DeleteQuest(quest_type, quest_index)
	else:
		def RefreshQuest(self):
			self.interface.RefreshQuest()

	def RefreshMessenger(self):
		self.interface.RefreshMessenger()

	def RefreshGuildInfoPage(self):
		self.interface.RefreshGuildInfoPage()

	def RefreshGuildBoardPage(self):
		self.interface.RefreshGuildBoardPage()

	def RefreshGuildMemberPage(self):
		self.interface.RefreshGuildMemberPage()

	def RefreshGuildMemberPageGradeComboBox(self):
		self.interface.RefreshGuildMemberPageGradeComboBox()

	def RefreshGuildSkillPage(self):
		self.interface.RefreshGuildSkillPage()

	def RefreshGuildGradePage(self):
		self.interface.RefreshGuildGradePage()

	def OnBlockMode(self, mode):
		self.interface.OnBlockMode(mode)

	def OpenQuestWindow(self, skin, idx):
		self.interface.OpenQuestWindow(skin, idx)

	def AskGuildName(self):

		guildNameBoard = uiCommon.InputDialog()
		guildNameBoard.SetTitle(localeInfo.GUILD_NAME)
		guildNameBoard.SetAcceptEvent(ui.__mem_func__(self.ConfirmGuildName))
		guildNameBoard.SetCancelEvent(ui.__mem_func__(self.CancelGuildName))
		guildNameBoard.Open()

		self.guildNameBoard = guildNameBoard

	def ConfirmGuildName(self):
		guildName = self.guildNameBoard.GetText()
		if not guildName:
			return

		if net.IsInsultIn(guildName):
			self.PopupMessage(localeInfo.GUILD_CREATE_ERROR_INSULT_NAME)
			return

		net.SendAnswerMakeGuildPacket(guildName)
		self.guildNameBoard.Close()
		self.guildNameBoard = None
		return True

	def CancelGuildName(self):
		self.guildNameBoard.Close()
		self.guildNameBoard = None
		return True

	## Refine
	def PopupMessage(self, msg):
		self.stream.popupWindow.Close()
		self.stream.popupWindow.Open(msg, 0, localeInfo.UI_OK)

	def OpenRefineDialog(self, targetItemPos, nextGradeItemVnum, cost, prob, type=0):
		self.interface.OpenRefineDialog(targetItemPos, nextGradeItemVnum, cost, prob, type)

	def AppendMaterialToRefineDialog(self, vnum, count):
		self.interface.AppendMaterialToRefineDialog(vnum, count)

	def RunUseSkillEvent(self, slotIndex, coolTime):
		self.interface.OnUseSkill(slotIndex, coolTime)

	def ClearAffects(self):
		self.affectShower.ClearAffects()

	def SetAffect(self, affect):
		self.affectShower.SetAffect(affect)

	def ResetAffect(self, affect):
		self.affectShower.ResetAffect(affect)

	# UNKNOWN_UPDATE
	def BINARY_NEW_AddAffect(self, type, pointIdx, value, duration):
		self.affectShower.BINARY_NEW_AddAffect(type, pointIdx, value, duration)
		if chr.NEW_AFFECT_DRAGON_SOUL_DECK1 == type or chr.NEW_AFFECT_DRAGON_SOUL_DECK2 == type:
			self.interface.DragonSoulActivate(type - chr.NEW_AFFECT_DRAGON_SOUL_DECK1)
		elif chr.NEW_AFFECT_DRAGON_SOUL_QUALIFIED == type:
			self.BINARY_DragonSoulGiveQuilification()
		elif app.ENABLE_DS_SET and chr.NEW_AFFECT_DS_SET == type:
			self.interface.DragonSoulSetGrade(value)
		if app.ENABLE_ANTI_EXP and type == chr.NEW_AFFECT_EXP_CURSE:
			if self.interface.wndTaskBar:
				self.interface.wndTaskBar.UpdateAntiExpButtonState()

	def BINARY_NEW_RemoveAffect(self, type, pointIdx):
		self.affectShower.BINARY_NEW_RemoveAffect(type, pointIdx)
		if chr.NEW_AFFECT_DRAGON_SOUL_DECK1 == type or chr.NEW_AFFECT_DRAGON_SOUL_DECK2 == type:
			self.interface.DragonSoulDeactivate()
		elif app.ENABLE_DS_SET and chr.NEW_AFFECT_DS_SET == type:
			self.interface.DragonSoulSetGrade(0)
		if app.ENABLE_ANTI_EXP and type == chr.NEW_AFFECT_EXP_CURSE:
			if self.interface.wndTaskBar:
				self.interface.wndTaskBar.UpdateAntiExpButtonState()
	# END_OF_UNKNOWN_UPDATE

	def BINARY_NEW_CurrentChannel(self, channelID):
		if self.interface and self.interface.wndMiniMap:
			self.interface.wndMiniMap.UpdateCurrentChannel(channelID)
		if self.interface.wndMoveChannel:
			self.interface.wndMoveChannel.ingameChannel = int(channelID)

	def ActivateSkillSlot(self, slotIndex):
		if self.interface:
			self.interface.OnActivateSkill(slotIndex)

	def DeactivateSkillSlot(self, slotIndex):
		if self.interface:
			self.interface.OnDeactivateSkill(slotIndex)

	def RefreshEquipment(self):
		if self.interface:
			self.interface.RefreshInventory()

	def RefreshInventory(self):
		if self.interface:
			self.interface.RefreshInventory()

	def RefreshCharacter(self):
		if self.interface:
			self.interface.RefreshCharacter()
		curName = player.GetName()
		if curName and getattr(self, "_loadedKeyCharName", None) != curName:
			self._loadedKeyCharName = curName
			import uiGameOption
			if hasattr(uiGameOption, "LoadAndApplyCustomKeyBinds"):
				uiGameOption.LoadAndApplyCustomKeyBinds(self)

	def OnGameOver(self):
		self.CloseTargetBoard()
		self.OpenRestartDialog()

	def OpenRestartDialog(self):
		self.interface.OpenRestartDialog()

	if app.ENABLE_12ZI:
		def OpenUI12zi(self, yellowmark, greenmark, yellowreward, greenreward, goldreward):
			self.interface.OpenUI12zi(int(yellowmark,16), int(greenmark,16), int(yellowreward), int(greenreward), int(goldreward))

		def Refresh12ziTimer(self, currentFloor, jumpCount, limitTime, elapseTime):
			self.interface.Refresh12ziTimer(currentFloor, jumpCount, limitTime, elapseTime)

		def Show12ziJumpButton(self):
			self.interface.Show12ziJumpButton()

		def Hide12ziTimer(self):
			self.interface.Hide12ziTimer()

		def OpenReviveDialog(self, vid, itemcount):
			self.targetBoard.OpenReviveDialog(vid, itemcount);

		def RefreshShopItemToolTip(self):
			self.interface.RefreshShopItemToolTip()

		def NotEnoughPrism(self, itemcount):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.NOT_ENOUGH_PRISM % (itemcount))

	def ChangeCurrentSkill(self, skillSlotNumber):
		self.interface.OnChangeCurrentSkill(skillSlotNumber)

	## TargetBoard
	def SetPCTargetBoard(self, vid, name):
		self.targetBoard.Open(vid, name)

		if app.IsPressed(app.DIK_LCONTROL):

			if not player.IsSameEmpire(vid):
				return

			if player.IsMainCharacterIndex(vid):
				return
			elif chr.INSTANCE_TYPE_BUILDING == chr.GetInstanceType(vid):
				return

			self.interface.OpenWhisperDialog(name)


	def RefreshTargetBoardByVID(self, vid):
		self.targetBoard.RefreshByVID(vid)

	def RefreshTargetBoardByName(self, name):
		self.targetBoard.RefreshByName(name)

	def __RefreshTargetBoard(self):
		self.targetBoard.Refresh()

	def SetHPTargetBoard(self, vid, hpPercentage):
		if vid != self.targetBoard.GetTargetVID():
			self.targetBoard.ResetTargetBoard()
			self.targetBoard.SetEnemyVID(vid)

		self.targetBoard.SetHP(hpPercentage)
		self.targetBoard.Show()

	if app.ENABLE_SHIP_DEFENSE:
		def SetHPAllianceTargetBoard(self, vid, hp, hpMax):
			#if self.interface.IsHideUiMode == True:
				#return

			if not vid:
				self.allyTargetBoard.Close()
				return

			if vid != self.allyTargetBoard.GetTargetVID():
				self.allyTargetBoard.ResetTargetBoard()
				self.allyTargetBoard.SetTarget(vid)

			self.allyTargetBoard.SetHP(hp, hpMax)
			self.allyTargetBoard.Show()

	def CloseTargetBoardIfDifferent(self, vid):
		if vid != self.targetBoard.GetTargetVID():
			self.targetBoard.Close()

	def CloseTargetBoard(self):
		self.targetBoard.Close()

	## View Equipment
	def OpenEquipmentDialog(self, vid):
		self.interface.OpenEquipmentDialog(vid)

	if app.BL_TRANSMUTATION_SYSTEM:
		def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count, dwChangeLookVnum):
			self.interface.SetEquipmentDialogItem(vid, slotIndex, vnum, count, dwChangeLookVnum)
	else:
		def SetEquipmentDialogItem(self, vid, slotIndex, vnum, count):
			self.interface.SetEquipmentDialogItem(vid, slotIndex, vnum, count)

	def SetEquipmentDialogSocket(self, vid, slotIndex, socketIndex, value):
		self.interface.SetEquipmentDialogSocket(vid, slotIndex, socketIndex, value)

	def SetEquipmentDialogAttr(self, vid, slotIndex, attrIndex, type, value):
		self.interface.SetEquipmentDialogAttr(vid, slotIndex, attrIndex, type, value)

	# SHOW_LOCAL_MAP_NAME
	def ShowMapName(self, mapName, x, y):

		if self.mapNameShower:
			self.mapNameShower.ShowMapName(mapName, x, y)

		if self.interface:
			self.interface.SetMapName(mapName)
	# END_OF_SHOW_LOCAL_MAP_NAME

	def BINARY_OpenAtlasWindow(self):
		self.interface.BINARY_OpenAtlasWindow()

	## Chat
	def OnRecvWhisper(self, mode, name, line):
		if mode != chat.WHISPER_TYPE_GM and app.ENABLE_MESSENGER_RENEWAL and self.interface and self.interface.wndCommunity:
			if self.interface.wndCommunity.ShouldBlockInteraction("WHISPER", name):
				net.SendWhisperPacket(name, localeInfo.COMMUNITY_TARGET_BLOCKED_YOU % player.GetName() if hasattr(localeInfo, "COMMUNITY_TARGET_BLOCKED_YOU") else "")
				return
		if mode == chat.WHISPER_TYPE_GM:
			self.interface.RegisterGameMasterName(name)
		chat.AppendWhisper(mode, name, line)
		self.interface.RecvWhisper(name)

	def OnRecvWhisperSystemMessage(self, mode, name, line):
		chat.AppendWhisper(chat.WHISPER_TYPE_SYSTEM, name, line)
		self.interface.RecvWhisper(name)

	def OnRecvWhisperError(self, mode, name, line):
		if localeInfo.WHISPER_ERROR.has_key(mode):
			chat.AppendWhisper(chat.WHISPER_TYPE_SYSTEM, name, localeInfo.WHISPER_ERROR[mode](name))
		else:
			chat.AppendWhisper(chat.WHISPER_TYPE_SYSTEM, name, "Whisper Unknown Error(mode=%d, name=%s)" % (mode, name))
		self.interface.RecvWhisper(name)

	def RecvWhisper(self, name):
		self.interface.RecvWhisper(name)

	def OnPickMoney(self, money):
		if app.ENABLE_CHATTING_WINDOW_RENEWAL:
			chat.AppendChat(chat.CHAT_TYPE_MONEY_INFO, localeInfo.GAME_PICK_MONEY % localeInfo.MoneyFormat(money)) # @fixme020
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_PICK_MONEY % localeInfo.MoneyFormat(money)) # @fixme020

	if app.ENABLE_CHEQUE_SYSTEM:
		def OnPickCheque(self, cheque):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_PICK_CHEQUE % (cheque))

	if app.ENABLE_12ZI:
		def SetBeadCount(self, value):
			self.interface.SetBeadCount(value)

		def NextBeadUpdateTime(self, value):
			self.interface.NextBeadUpdateTime(value)

	def OnShopError(self, type):
		try:
			self.PopupMessage(localeInfo.SHOP_ERROR_DICT[type])
		except KeyError:
			self.PopupMessage(localeInfo.SHOP_ERROR_UNKNOWN % (type))

	def OnSafeBoxError(self):
		self.PopupMessage(localeInfo.SAFEBOX_ERROR)

	def OnFishingSuccess(self, isFish, fishName):
		chat.AppendChatWithDelay(chat.CHAT_TYPE_INFO, localeInfo.FISHING_SUCCESS(isFish, fishName), 2000)

	# ADD_FISHING_MESSAGE
	def OnFishingNotifyUnknown(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.FISHING_UNKNOWN)

	def OnFishingWrongPlace(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.FISHING_WRONG_PLACE)
	# END_OF_ADD_FISHING_MESSAGE

	def OnFishingNotify(self, isFish, fishName):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.FISHING_NOTIFY(isFish, fishName))

	def OnFishingFailure(self):
		chat.AppendChatWithDelay(chat.CHAT_TYPE_INFO, localeInfo.FISHING_FAILURE, 2000)

	def OnCannotPickItem(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_CANNOT_PICK_ITEM)

	# MINING
	def OnCannotMining(self):
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.GAME_CANNOT_MINING)
	# END_OF_MINING

	def OnCannotUseSkill(self, vid, type):
		if localeInfo.USE_SKILL_ERROR_TAIL_DICT.has_key(type):
			textTail.RegisterInfoTail(vid, localeInfo.USE_SKILL_ERROR_TAIL_DICT[type])

		if localeInfo.USE_SKILL_ERROR_CHAT_DICT.has_key(type):
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.USE_SKILL_ERROR_CHAT_DICT[type])

	def	OnCannotShotError(self, vid, type):
		textTail.RegisterInfoTail(vid, localeInfo.SHOT_ERROR_TAIL_DICT.get(type, localeInfo.SHOT_ERROR_UNKNOWN % (type)))

	## PointReset
	def StartPointReset(self):
		self.interface.OpenPointResetDialog()

	## Shop
	if (app.WJ_COMBAT_ZONE):
		def StartShop(self, vid, points, curLimit, maxLimit):
			self.interface.OpenShopDialog(vid, points, curLimit, maxLimit)
	else:
		def StartShop(self, vid):
			self.interface.OpenShopDialog(vid)

	def EndShop(self):
		self.interface.CloseShopDialog()

	def RefreshShop(self):
		self.interface.RefreshShopDialog()

	def SetShopSellingPrice(self, Price):
		pass

	## Exchange
	def StartExchange(self):
		self.interface.StartExchange()

	def EndExchange(self):
		self.interface.EndExchange()

	def RefreshExchange(self):
		self.interface.RefreshExchange()

	## Party
	def RecvPartyInviteQuestion(self, leaderVID, leaderName):
		if app.ENABLE_MESSENGER_RENEWAL and self.interface and self.interface.wndCommunity:
			if self.interface.wndCommunity.ShouldBlockInteraction("PARTY_INVITE", leaderName):
				net.SendPartyInviteAnswerPacket(leaderVID, False)
				return
		partyInviteQuestionDialog = uiCommon.QuestionDialog()
		partyInviteQuestionDialog.SetText(leaderName + localeInfo.PARTY_DO_YOU_JOIN)
		partyInviteQuestionDialog.SetAcceptEvent(lambda arg=True: self.AnswerPartyInvite(arg))
		partyInviteQuestionDialog.SetCancelEvent(lambda arg=False: self.AnswerPartyInvite(arg))
		partyInviteQuestionDialog.Open()
		partyInviteQuestionDialog.partyLeaderVID = leaderVID
		self.partyInviteQuestionDialog = partyInviteQuestionDialog

	def AnswerPartyInvite(self, answer):

		if not self.partyInviteQuestionDialog:
			return

		partyLeaderVID = self.partyInviteQuestionDialog.partyLeaderVID

		distance = player.GetCharacterDistance(partyLeaderVID)
		if distance < 0.0 or distance > 5000:
			answer = False

		net.SendPartyInviteAnswerPacket(partyLeaderVID, answer)

		self.partyInviteQuestionDialog.Close()
		self.partyInviteQuestionDialog = None

	def AddPartyMember(self, pid, name):
		self.interface.AddPartyMember(pid, name)
		if app.ENABLE_PARTY_MATCH:
			net.SendPartyMatch(1, 0, 0, "")

	def UpdatePartyMemberInfo(self, pid):
		self.interface.UpdatePartyMemberInfo(pid)

	def RemovePartyMember(self, pid):
		self.interface.RemovePartyMember(pid)
		self.__RefreshTargetBoard()
		if app.ENABLE_PARTY_MATCH:
			net.SendPartyMatch(1, 0, 0, "")

	def LinkPartyMember(self, pid, vid):
		self.interface.LinkPartyMember(pid, vid)

	def UnlinkPartyMember(self, pid):
		self.interface.UnlinkPartyMember(pid)

	def UnlinkAllPartyMember(self):
		self.interface.UnlinkAllPartyMember()

	def ExitParty(self):
		self.interface.ExitParty()
		self.RefreshTargetBoardByVID(self.targetBoard.GetTargetVID())
		if app.ENABLE_PARTY_MATCH:
			net.SendPartyMatch(5, 0, 0, "")

	def ChangePartyParameter(self, distributionMode):
		self.interface.ChangePartyParameter(distributionMode)

	## Messenger
	def OnMessengerAddFriendQuestion(self, name, level=0, channel=0, mapIndex=0):
		if app.ENABLE_MESSENGER_RENEWAL:
			if self.interface:
				wndCommunity = self.interface.GetCommunityWindow()
				if wndCommunity:
					wndCommunity.AddFriendRequest(name, level, channel, mapIndex)
			return

		messengerAddFriendQuestion = uiCommon.QuestionDialog2()
		messengerAddFriendQuestion.SetText1(localeInfo.MESSENGER_DO_YOU_ACCEPT_ADD_FRIEND_1 % (name))
		messengerAddFriendQuestion.SetText2(localeInfo.MESSENGER_DO_YOU_ACCEPT_ADD_FRIEND_2)
		messengerAddFriendQuestion.SetAcceptEvent(ui.__mem_func__(self.OnAcceptAddFriend))
		messengerAddFriendQuestion.SetCancelEvent(ui.__mem_func__(self.OnDenyAddFriend))
		messengerAddFriendQuestion.Open()
		messengerAddFriendQuestion.name = name
		self.messengerAddFriendQuestion = messengerAddFriendQuestion

	def OnAcceptAddFriend(self):
		name = self.messengerAddFriendQuestion.name
		net.SendChatPacket("/messenger_auth y " + name)
		self.OnCloseAddFriendQuestionDialog()
		return True

	def OnDenyAddFriend(self):
		name = self.messengerAddFriendQuestion.name
		net.SendChatPacket("/messenger_auth n " + name)
		self.OnCloseAddFriendQuestionDialog()
		return True

	def OnCloseAddFriendQuestionDialog(self):
		self.messengerAddFriendQuestion.Close()
		self.messengerAddFriendQuestion = None
		return True

	## SafeBox
	def OpenSafeboxWindow(self, size):
		self.interface.OpenSafeboxWindow(size)

	def RefreshSafebox(self):
		self.interface.RefreshSafebox()

	def RefreshSafeboxMoney(self):
		self.interface.RefreshSafeboxMoney()

	# ITEM_MALL
	def OpenMallWindow(self, size):
		self.interface.OpenMallWindow(size)

	def RefreshMall(self):
		self.interface.RefreshMall()
	# END_OF_ITEM_MALL

	## Guild
	def RecvGuildInviteQuestion(self, guildID, guildName):
		if app.ENABLE_MESSENGER_RENEWAL and self.interface and self.interface.wndCommunity:
			if self.interface.wndCommunity.ShouldBlockInteraction("GUILD_INVITE", ""):
				net.SendGuildInviteAnswerPacket(guildID, False)
				return
		guildInviteQuestionDialog = uiCommon.QuestionDialog()
		guildInviteQuestionDialog.SetText(guildName + localeInfo.GUILD_DO_YOU_JOIN)
		guildInviteQuestionDialog.SetAcceptEvent(lambda arg=True: self.AnswerGuildInvite(arg))
		guildInviteQuestionDialog.SetCancelEvent(lambda arg=False: self.AnswerGuildInvite(arg))
		guildInviteQuestionDialog.Open()
		guildInviteQuestionDialog.guildID = guildID
		self.guildInviteQuestionDialog = guildInviteQuestionDialog

	def AnswerGuildInvite(self, answer):

		if not self.guildInviteQuestionDialog:
			return

		guildLeaderVID = self.guildInviteQuestionDialog.guildID
		net.SendGuildInviteAnswerPacket(guildLeaderVID, answer)

		self.guildInviteQuestionDialog.Close()
		self.guildInviteQuestionDialog = None


	def DeleteGuild(self):
		self.interface.DeleteGuild()

	## Clock
	def ShowClock(self, second):
		self.interface.ShowClock(second)

	def HideClock(self):
		self.interface.HideClock()

	## Emotion
	def BINARY_ActEmotion(self, emotionIndex):
		if self.interface.wndCharacter:
			self.interface.wndCharacter.ActEmotion(emotionIndex)

	###############################################################################################
	###############################################################################################
	## Keyboard Functions

	def CheckFocus(self):
		if False == self.IsFocus():
			if True == self.interface.IsOpenChat():
				self.interface.ToggleChat()

			self.SetFocus()

	def SaveScreen(self):
		print "save screen"

		# SCREENSHOT_CWDSAVE
		if SCREENSHOT_CWDSAVE:
			if not os.path.exists(os.getcwd()+os.sep+"screenshot"):
				os.mkdir(os.getcwd()+os.sep+"screenshot")

			(succeeded, name) = grp.SaveScreenShotToPath(os.getcwd()+os.sep+"screenshot"+os.sep)
		elif SCREENSHOT_DIR:
			(succeeded, name) = grp.SaveScreenShot(SCREENSHOT_DIR)
		else:
			(succeeded, name) = grp.SaveScreenShot()
		# END_OF_SCREENSHOT_CWDSAVE

		if succeeded:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "%s %s %s" % (name, localeInfo.SCREENSHOT_SAVE1, localeInfo.SCREENSHOT_SAVE2))
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.SCREENSHOT_SAVE_FAILURE)

	def ShowConsole(self):
		if debugInfo.IsDebugMode() or True == self.consoleEnable:
			player.EndKeyWalkingImmediately()
			self.console.OpenWindow()

	def ShowName(self):
		self.ShowNameFlag = True
		self.playerGauge.EnableShowAlways()
		player.SetQuickPage(self.quickSlotPageIndex+1)

	# ADD_ALWAYS_SHOW_NAME
	def __IsShowName(self):

		if systemSetting.IsAlwaysShowName():
			return True

		if self.ShowNameFlag:
			return True

		return False
	# END_OF_ADD_ALWAYS_SHOW_NAME

	def HideName(self):
		self.ShowNameFlag = False
		self.playerGauge.DisableShowAlways()
		player.SetQuickPage(self.quickSlotPageIndex)

	def ShowMouseImage(self):
		self.interface.ShowMouseImage()

	def HideMouseImage(self):
		self.interface.HideMouseImage()

	def StartAttack(self):
		player.SetAttackKeyState(True)

	def EndAttack(self):
		player.SetAttackKeyState(False)

	def MoveUp(self):
		player.SetSingleDIKKeyState(app.DIK_UP, True)

	def MoveDown(self):
		player.SetSingleDIKKeyState(app.DIK_DOWN, True)

	def MoveLeft(self):
		player.SetSingleDIKKeyState(app.DIK_LEFT, True)

	def MoveRight(self):
		player.SetSingleDIKKeyState(app.DIK_RIGHT, True)

	def StopUp(self):
		player.SetSingleDIKKeyState(app.DIK_UP, False)

	def StopDown(self):
		player.SetSingleDIKKeyState(app.DIK_DOWN, False)

	def StopLeft(self):
		player.SetSingleDIKKeyState(app.DIK_LEFT, False)

	def StopRight(self):
		player.SetSingleDIKKeyState(app.DIK_RIGHT, False)

	def StartPickUp(self):
		self.isPickUpPressed = True

	def StopPickUp(self):
		self.isPickUpPressed = False

	def PickUpItem(self):
		player.PickCloseItem()

	def IsAutoLootPetActive(self):
		# Prevent execution during map loading screens
		if not chr.HasInstance(player.GetMainCharacterIndex()):
			return False

		AUTO_LOOT_PETS = (53233, 53234, 53235, 53315, 53314, 53313)
		
		# 1. FAST PATH: Check the cached slot first
		cached_slot = getattr(self, "cached_autoloot_pet_slot", -1)
		if cached_slot != -1:
			try:
				if player.GetItemIndex(cached_slot) in AUTO_LOOT_PETS:
					if player.GetItemMetinSocket(cached_slot, 2) == 1:
						return True
				# If the pet was moved or unsummoned, invalidate the cache
				self.cached_autoloot_pet_slot = -1 
			except:
				self.cached_autoloot_pet_slot = -1

		# 2. FULL SCAN: Only runs once when the pet is first activated
		for i in xrange(500):
			try:
				if player.GetItemIndex(i) in AUTO_LOOT_PETS:
					if player.GetItemMetinSocket(i, 2) == 1: 
						self.cached_autoloot_pet_slot = i
						return True
			except:
				continue
				
		return False

	###############################################################################################
	###############################################################################################
	## Event Handler

	def OnKeyDown(self, key):
		if self.interface and self.interface.wndWeb and self.interface.wndWeb.IsShow():
			return

		if key == app.DIK_ESC:
			self.RequestDropItem(False)
			constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

		if self.onPressKeyDict:
			try:
				self.onPressKeyDict[key]()
			except KeyError:
				pass
			except:
				raise

		return True

	def OnKeyUp(self, key):
		if self.onClickKeyDict:
			try:
				self.onClickKeyDict[key]()
			except KeyError:
				pass
			except:
				raise

		return True

	def OnMouseLeftButtonDown(self):
		if self.interface.BUILD_OnMouseLeftButtonDown():
			return

		if mouseModule.mouseController.isAttached():
			self.CheckFocus()
		else:
			hyperlink = ui.GetHyperlink()
			if hyperlink:
				return
			else:
				self.CheckFocus()
				player.SetMouseState(player.MBT_LEFT, player.MBS_PRESS);

		return True

	def OnMouseLeftButtonUp(self):
		if self.interface.BUILD_OnMouseLeftButtonUp():
			return

		if mouseModule.mouseController.isAttached():

			attachedType = mouseModule.mouseController.GetAttachedType()
			attachedItemIndex = mouseModule.mouseController.GetAttachedItemIndex()
			attachedItemSlotPos = mouseModule.mouseController.GetAttachedSlotNumber()
			attachedItemCount = mouseModule.mouseController.GetAttachedItemCount()
			attachedChequeCount = mouseModule.mouseController.GetAttachedChequeCount() if app.ENABLE_CHEQUE_SYSTEM else 0

			## QuickSlot
			if player.SLOT_TYPE_QUICK_SLOT == attachedType:
				player.RequestDeleteGlobalQuickSlot(attachedItemSlotPos)

			if player.SLOT_TYPE_AUTOHUNT_ITEM == attachedType:
				self.interface.AutohuntRemoveItemSlot(attachedItemSlotPos)

			if player.SLOT_TYPE_AUTOHUNT_SKILL == attachedType:
				self.interface.AutohuntRemoveSkillSlot(attachedItemSlotPos)

			## Inventory
			elif player.SLOT_TYPE_INVENTORY == attachedType:
				if player.ITEM_MONEY == attachedItemIndex:
					self.__PutMoney(attachedType, attachedItemCount, self.PickingCharacterIndex, attachedChequeCount)
				else:
					self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)

			## DragonSoul
			elif player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType:
				self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)
			## Aura System
			elif app.ENABLE_AURA_SYSTEM and player.SLOT_TYPE_AURA == attachedType:
				self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)

			if app.ENABLE_SPECIAL_STORAGE:
				if player.SLOT_TYPE_UPGRADE_INVENTORY == attachedType or\
					player.SLOT_TYPE_BOOK_INVENTORY == attachedType or\
					player.SLOT_TYPE_STONE_INVENTORY == attachedType or\
					player.SLOT_TYPE_CHEST_INVENTORY == attachedType:
					self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)
			if app.BL_TRANSMUTATION_SYSTEM:
				if player.SLOT_TYPE_CHANGE_LOOK == attachedType:
					self.__PutItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, self.PickingCharacterIndex)

			mouseModule.mouseController.DeattachObject()

		else:
			hyperlink = ui.GetHyperlink()
			if hyperlink:
				if app.IsPressed(app.DIK_LALT):
					link = chat.GetLinkFromHyperlink(hyperlink)
					ime.PasteString(link)
				else:
					self.interface.MakeHyperlinkTooltip(hyperlink)
				return
			else:
				player.SetMouseState(player.MBT_LEFT, player.MBS_CLICK)

		#player.EndMouseWalking()
		return True

	def __PutItem(self, attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount, dstChrID):
		if app.ENABLE_SPECIAL_STORAGE:
			if player.SLOT_TYPE_INVENTORY == attachedType or\
				player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType or\
				player.SLOT_TYPE_UPGRADE_INVENTORY == attachedType or\
				player.SLOT_TYPE_BOOK_INVENTORY == attachedType or\
				player.SLOT_TYPE_STONE_INVENTORY == attachedType or\
				player.SLOT_TYPE_CHEST_INVENTORY == attachedType:
				attachedInvenType = player.SlotTypeToInvenType(attachedType)
				if True == chr.HasInstance(self.PickingCharacterIndex) and player.GetMainCharacterIndex() != dstChrID:
					if player.IsEquipmentSlot(attachedItemSlotPos) and\
						player.SLOT_TYPE_DRAGON_SOUL_INVENTORY != attachedType and\
						player.SLOT_TYPE_UPGRADE_INVENTORY != attachedType and\
						player.SLOT_TYPE_BOOK_INVENTORY != attachedType and\
						player.SLOT_TYPE_STONE_INVENTORY != attachedType:
						self.stream.popupWindow.Close()
						self.stream.popupWindow.Open(localeInfo.EXCHANGE_FAILURE_EQUIP_ITEM, 0, localeInfo.UI_OK)
					else:
						if chr.IsNPC(dstChrID):
							net.SendGiveItemPacket(dstChrID, attachedInvenType, attachedItemSlotPos, attachedItemCount)
						else:
							if app.ENABLE_MELEY_LAIR_DUNGEON:
								if chr.IsStone(dstChrID):
									net.SendGiveItemPacket(dstChrID, attachedInvenType, attachedItemSlotPos, attachedItemCount)
								else:
									net.SendExchangeStartPacket(dstChrID)
									net.SendExchangeItemAddPacket(attachedInvenType, attachedItemSlotPos, 0)
							else:
								net.SendExchangeStartPacket(dstChrID)
								net.SendExchangeItemAddPacket(attachedInvenType, attachedItemSlotPos, 0)
				else:
					self.__DropItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount)
		else:
			if player.SLOT_TYPE_INVENTORY == attachedType or player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType:
				attachedInvenType = player.SlotTypeToInvenType(attachedType)
				if True == chr.HasInstance(self.PickingCharacterIndex) and player.GetMainCharacterIndex() != dstChrID:
					if player.IsEquipmentSlot(attachedItemSlotPos) and player.SLOT_TYPE_DRAGON_SOUL_INVENTORY != attachedType:
						self.stream.popupWindow.Close()
						self.stream.popupWindow.Open(localeInfo.EXCHANGE_FAILURE_EQUIP_ITEM, 0, localeInfo.UI_OK)
					else:
						if chr.IsNPC(dstChrID):
							net.SendGiveItemPacket(dstChrID, attachedInvenType, attachedItemSlotPos, attachedItemCount)
						else:
							if app.ENABLE_MELEY_LAIR_DUNGEON:
								if chr.IsStone(dstChrID):
									net.SendGiveItemPacket(dstChrID, attachedInvenType, attachedItemSlotPos, attachedItemCount)
								else:
									net.SendExchangeStartPacket(dstChrID)
									net.SendExchangeItemAddPacket(attachedInvenType, attachedItemSlotPos, 0)
							else:
								net.SendExchangeStartPacket(dstChrID)
								net.SendExchangeItemAddPacket(attachedInvenType, attachedItemSlotPos, 0)
				else:
					self.__DropItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount)
		
		if app.BL_TRANSMUTATION_SYSTEM:
			if player.SLOT_TYPE_CHANGE_LOOK == attachedType:
				self.__DropItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount)

		if app.ENABLE_AURA_SYSTEM and player.SLOT_TYPE_AURA == attachedType:
			self.__DropItem(attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount)


	def __PutMoney(self, attachedType, attachedMoney, dstChrID, attachedChequeCount=0):
		if True == chr.HasInstance(dstChrID) and player.GetMainCharacterIndex() != dstChrID:
			net.SendExchangeStartPacket(dstChrID)
			net.SendExchangeElkAddPacket(attachedMoney)
			if app.ENABLE_CHEQUE_SYSTEM and attachedChequeCount:
				net.SendExchangeChequeAddPacket(attachedChequeCount)
		else:
			if app.ENABLE_CHEQUE_SYSTEM and attachedChequeCount > 0 and not attachedMoney:
				self.__DropCheque(attachedType, attachedChequeCount)
				return
			self.__DropMoney(attachedType, attachedMoney)

	def __DropMoney(self, attachedType, attachedMoney):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
			return
		# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

		if attachedMoney>=1000:
			self.stream.popupWindow.Close()
			self.stream.popupWindow.Open(localeInfo.DROP_MONEY_FAILURE_1000_OVER, 0, localeInfo.UI_OK)
			return

		itemDropQuestionDialog = uiCommon.QuestionDialog()
		itemDropQuestionDialog.SetText(localeInfo.DO_YOU_DROP_MONEY % (attachedMoney))
		itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
		itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
		itemDropQuestionDialog.Open()
		itemDropQuestionDialog.dropType = attachedType
		itemDropQuestionDialog.dropCount = attachedMoney
		itemDropQuestionDialog.dropNumber = player.ITEM_MONEY
		self.itemDropQuestionDialog = itemDropQuestionDialog

	if app.ENABLE_CHEQUE_SYSTEM:
		def __DropCheque(self, attachedType, attachedMoney):
			# PRIVATESHOP_DISABLE_ITEM_DROP
			if uiPrivateShopBuilder.IsBuildingPrivateShop():
				chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
				return
			# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

			if attachedMoney>=1000:
				self.stream.popupWindow.Close()
				self.stream.popupWindow.Open(localeInfo.DROP_CHEQUE_FAILURE_1000_OVER, 0, localeInfo.UI_OK)
				return

			itemDropQuestionDialog = uiCommon.QuestionDialog()
			itemDropQuestionDialog.SetText(localeInfo.DO_YOU_DROP_CHEQUE % (attachedMoney))
			itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
			itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
			itemDropQuestionDialog.Open()
			itemDropQuestionDialog.dropType = attachedType
			itemDropQuestionDialog.dropCount = attachedMoney
			itemDropQuestionDialog.dropNumber = player.ITEM_CHEQUE
			self.itemDropQuestionDialog = itemDropQuestionDialog


	def __DropItem(self, attachedType, attachedItemIndex, attachedItemSlotPos, attachedItemCount):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
			return
		# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

		if player.SLOT_TYPE_INVENTORY == attachedType and player.IsEquipmentSlot(attachedItemSlotPos):
			self.stream.popupWindow.Close()
			self.stream.popupWindow.Open(localeInfo.DROP_ITEM_FAILURE_EQUIP_ITEM, 0, localeInfo.UI_OK)

		else:
			if player.SLOT_TYPE_INVENTORY == attachedType:
				dropItemIndex = player.GetItemIndex(attachedItemSlotPos)

				item.SelectItem(dropItemIndex)
				dropItemName = item.GetItemName()

				## Question Text
				questionText = localeInfo.HOW_MANY_ITEM_DO_YOU_DROP(dropItemName, attachedItemCount)

				## Dialog
				itemDropQuestionDialog = uiCommon.QuestionDialog()
				itemDropQuestionDialog.SetText(questionText)
				itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
				itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
				itemDropQuestionDialog.Open()
				itemDropQuestionDialog.dropType = attachedType
				itemDropQuestionDialog.dropNumber = attachedItemSlotPos
				itemDropQuestionDialog.dropCount = attachedItemCount
				self.itemDropQuestionDialog = itemDropQuestionDialog

				constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)
			elif player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == attachedType:
				dropItemIndex = player.GetItemIndex(player.DRAGON_SOUL_INVENTORY, attachedItemSlotPos)

				item.SelectItem(dropItemIndex)
				dropItemName = item.GetItemName()

				## Question Text
				questionText = localeInfo.HOW_MANY_ITEM_DO_YOU_DROP(dropItemName, attachedItemCount)

				## Dialog
				itemDropQuestionDialog = uiCommon.QuestionDialog()
				itemDropQuestionDialog.SetText(questionText)
				itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
				itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
				itemDropQuestionDialog.Open()
				itemDropQuestionDialog.dropType = attachedType
				itemDropQuestionDialog.dropNumber = attachedItemSlotPos
				itemDropQuestionDialog.dropCount = attachedItemCount
				self.itemDropQuestionDialog = itemDropQuestionDialog

				constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)
			if app.ENABLE_SPECIAL_STORAGE:
				if player.SLOT_TYPE_UPGRADE_INVENTORY == attachedType or\
					player.SLOT_TYPE_BOOK_INVENTORY == attachedType or\
					player.SLOT_TYPE_STONE_INVENTORY == attachedType or\
					player.SLOT_TYPE_CHEST_INVENTORY == attachedType:
					dropItemIndex = player.GetItemIndex(player.SlotTypeToInvenType(attachedType), attachedItemSlotPos)
	
					item.SelectItem(dropItemIndex)
					dropItemName = item.GetItemName()
	
					## Question Text
					questionText = localeInfo.HOW_MANY_ITEM_DO_YOU_DROP(dropItemName, attachedItemCount)
	
					## Dialog
					itemDropQuestionDialog = uiCommon.QuestionDialog()
					itemDropQuestionDialog.SetText(questionText)
					itemDropQuestionDialog.SetAcceptEvent(lambda arg=True: self.RequestDropItem(arg))
					itemDropQuestionDialog.SetCancelEvent(lambda arg=False: self.RequestDropItem(arg))
					itemDropQuestionDialog.Open()
					itemDropQuestionDialog.dropType = attachedType
					itemDropQuestionDialog.dropNumber = attachedItemSlotPos
					itemDropQuestionDialog.dropCount = attachedItemCount
					self.itemDropQuestionDialog = itemDropQuestionDialog
	
					constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(1)
			if app.BL_TRANSMUTATION_SYSTEM:
				if player.SLOT_TYPE_CHANGE_LOOK == attachedType:
					net.SendChangeLookCheckOut(attachedItemSlotPos)
			if app.ENABLE_AURA_SYSTEM:
				if player.SLOT_TYPE_AURA == attachedType:
					net.SendAuraRefineCheckOut(attachedItemSlotPos, player.GetAuraRefineWindowType())
	def RequestDropItem(self, answer):
		if not self.itemDropQuestionDialog:
			return

		if answer:
			dropType = self.itemDropQuestionDialog.dropType
			dropCount = self.itemDropQuestionDialog.dropCount
			dropNumber = self.itemDropQuestionDialog.dropNumber

			if player.SLOT_TYPE_INVENTORY == dropType:
				if app.ENABLE_CHEQUE_SYSTEM:
					if dropNumber == player.ITEM_MONEY:
						net.SendGoldDropPacketNew(dropCount)
						snd.PlaySound("sound/ui/money.wav")
					elif not app.DISABLE_CHEQUE_DROP and dropNumber == player.ITEM_CHEQUE:
						net.SendGoldChequePacketNew(dropCount)
						snd.PlaySound("sound/ui/money.wav")
					else:
						# PRIVATESHOP_DISABLE_ITEM_DROP
						self.__SendDropItemPacket(dropNumber, dropCount)
						# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP
				else:
					if dropNumber == player.ITEM_MONEY:
						net.SendGoldDropPacketNew(dropCount)
						snd.PlaySound("sound/ui/money.wav")
					else:
						# PRIVATESHOP_DISABLE_ITEM_DROP
						self.__SendDropItemPacket(dropNumber, dropCount)
						# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP
			elif player.SLOT_TYPE_DRAGON_SOUL_INVENTORY == dropType:
					# PRIVATESHOP_DISABLE_ITEM_DROP
					self.__SendDropItemPacket(dropNumber, dropCount, player.DRAGON_SOUL_INVENTORY)
					# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP
			if app.ENABLE_SPECIAL_STORAGE:
				if player.SLOT_TYPE_UPGRADE_INVENTORY == dropType or\
					player.SLOT_TYPE_BOOK_INVENTORY == dropType or\
					player.SLOT_TYPE_STONE_INVENTORY == dropType or\
					player.SLOT_TYPE_CHEST_INVENTORY == dropType:
					self.__SendDropItemPacket(dropNumber, dropCount, player.SlotTypeToInvenType(dropType))
		self.itemDropQuestionDialog.Close()
		self.itemDropQuestionDialog = None

		constInfo.SET_ITEM_QUESTION_DIALOG_STATUS(0)

	# PRIVATESHOP_DISABLE_ITEM_DROP
	def __SendDropItemPacket(self, itemVNum, itemCount, itemInvenType = player.INVENTORY):
		if uiPrivateShopBuilder.IsBuildingPrivateShop():
			chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.DROP_ITEM_FAILURE_PRIVATE_SHOP)
			return

		net.SendItemDropPacketNew(itemInvenType, itemVNum, itemCount)
	# END_OF_PRIVATESHOP_DISABLE_ITEM_DROP

	def OnMouseRightButtonDown(self):
		import ui
		hyperlink = ui.GetHyperlink()
		if hyperlink and getattr(app, "ENABLE_RENDER_TARGET", False):
			tokens = hyperlink.split(":")
			if tokens and len(tokens) >= 2 and tokens[0] == "item":
				itemVnum = int(tokens[1], 16)
				import uiRenderTarget
				if uiRenderTarget.IsCanShowItems(itemVnum):
					if self.interface:
						self.interface.OpenRenderTargetWindow(0, itemVnum)
					return True # This stops the click from closing the chat!

		self.CheckFocus()

		if True == mouseModule.mouseController.isAttached():
			mouseModule.mouseController.DeattachObject()

		else:
			player.SetMouseState(player.MBT_RIGHT, player.MBS_PRESS)

		return True

	def OnMouseRightButtonUp(self):
		if True == mouseModule.mouseController.isAttached():
			return True

		player.SetMouseState(player.MBT_RIGHT, player.MBS_CLICK)
		return True

	def OnMouseMiddleButtonDown(self):
		player.SetMouseMiddleButtonState(player.MBS_PRESS)

	def OnMouseMiddleButtonUp(self):
		player.SetMouseMiddleButtonState(player.MBS_CLICK)

	def OnUpdate(self):
		if getattr(self, "lastScreenWidth", 0) != wndMgr.GetScreenWidth() or getattr(self, "lastScreenHeight", 0) != wndMgr.GetScreenHeight():
			self.lastScreenWidth = wndMgr.GetScreenWidth()
			self.lastScreenHeight = wndMgr.GetScreenHeight()
			self.SetSize(self.lastScreenWidth, self.lastScreenHeight)
			if self.console:
				self.console.SetConsoleSize(self.lastScreenWidth, 200)
			if self.interface:
				self.interface.OnResizeScreen()

		app.UpdateGame()

		mobileWeatherCycle = getattr(self, "mobileWeatherCycle", None)
		if mobileWeatherCycle:
			try:
				mobileWeatherCycle.Update()
			except Exception, e:
				self.mobileWeatherCycle = None
				dbg.TraceError("uiWeatherCycle.Update: %s" % str(e))
				try:
					mobileWeatherCycle.Abort()
				except:
					pass

		if getattr(self, "isPickUpPressed", False):
			self.PickUpItem() 
			
# Use app.GetTime() (seconds) instead of GetGlobalTime() to prevent core-desync deadlock
		curTime = app.GetTime()
		if curTime - getattr(self, "lastPetLootTime", 0.0) > 0.5:
			self.lastPetLootTime = curTime
			
			if self.IsAutoLootPetActive():
				player.AutoLootPet()
# -------------------------------------------------------

		if self.mapNameShower.IsShow():
			self.mapNameShower.Update()
# --- AUTOHUNT BACKGROUND LOOP ---
		if self.interface:
			if getattr(self.interface, "dlgAutohunt", None):
				self.interface.dlgAutohunt.OnUpdateBot()
		# --------------------------------
		if self.isShowDebugInfo:
			self.UpdateDebugInfo()

		if self.enableXMasBoom:
			self.__XMasBoom_Update()

		self.interface.BUILD_OnUpdate()
		if app.ENABLE_IKASHOP_RENEWAL_TITEL:
			self.titleBoardUpdateCounter += 1
			if self.titleBoardUpdateCounter >= 10:
				self.titleBoardUpdateCounter = 0
				import uiikashop
				uiikashop.UpdateIkaShopTitleBoards()

	def UpdateDebugInfo(self):
		#
		(x, y, z) = player.GetMainCharacterPosition()
		nUpdateTime = app.GetUpdateTime()
		nUpdateFPS = app.GetUpdateFPS()
		nRenderFPS = app.GetRenderFPS()
		nFaceCount = app.GetFaceCount()
		fFaceSpeed = app.GetFaceSpeed()
		nST=background.GetRenderShadowTime()
		(fAveRT, nCurRT) =  app.GetRenderTime()
		(iNum, fFogStart, fFogEnd, fFarCilp) = background.GetDistanceSetInfo()
		(iPatch, iSplat, fSplatRatio, sTextureNum) = background.GetRenderedSplatNum()
		if iPatch == 0:
			iPatch = 1

		#(dwRenderedThing, dwRenderedCRC) = background.GetRenderedGraphicThingInstanceNum()

		self.PrintCoord.SetText("Coordinate: %.2f %.2f %.2f ATM: %d" % (x, y, z, app.GetAvailableTextureMemory()/(1024*1024)))
		xMouse, yMouse = wndMgr.GetMousePosition()
		self.PrintMousePos.SetText("MousePosition: %d %d" % (xMouse, yMouse))

		self.FrameRate.SetText("UFPS: %3d UT: %3d FS %.2f" % (nUpdateFPS, nUpdateTime, fFaceSpeed))

		if fAveRT>1.0:
			self.Pitch.SetText("RFPS: %3d RT:%.2f(%3d) FC: %d(%.2f) " % (nRenderFPS, fAveRT, nCurRT, nFaceCount, nFaceCount/fAveRT))

		self.Splat.SetText("PATCH: %d SPLAT: %d BAD(%.2f)" % (iPatch, iSplat, fSplatRatio))
		#self.Pitch.SetText("Pitch: %.2f" % (app.GetCameraPitch())
		#self.TextureNum.SetText("TN : %s" % (sTextureNum))
		#self.ObjectNum.SetText("GTI : %d, CRC : %d" % (dwRenderedThing, dwRenderedCRC))
		self.ViewDistance.SetText("Num : %d, FS : %f, FE : %f, FC : %f" % (iNum, fFogStart, fFogEnd, fFarCilp))

	def OnRender(self):
		app.RenderGame()

		if self.console.Console.collision:
			background.RenderCollision()
			chr.RenderCollision()

		(x, y) = app.GetCursorPosition()

		########################
		# Picking
		########################
		textTail.UpdateAllTextTail()

		if True == wndMgr.IsPickedWindow(self.hWnd):

			self.PickingCharacterIndex = chr.Pick()

			if -1 != self.PickingCharacterIndex:
				textTail.ShowCharacterTextTail(self.PickingCharacterIndex)
			if 0 != self.targetBoard.GetTargetVID():
				textTail.ShowCharacterTextTail(self.targetBoard.GetTargetVID())

			# ADD_ALWAYS_SHOW_NAME
			if not self.__IsShowName():
				self.PickingItemIndex = item.Pick()
				if -1 != self.PickingItemIndex:
					textTail.ShowItemTextTail(self.PickingItemIndex)
			# END_OF_ADD_ALWAYS_SHOW_NAME

		## Show all name in the range

		# ADD_ALWAYS_SHOW_NAME
		if self.__IsShowName():
			textTail.ShowAllTextTail()
			self.PickingItemIndex = textTail.Pick(x, y)
		# END_OF_ADD_ALWAYS_SHOW_NAME

		textTail.UpdateShowingTextTail()
		textTail.ArrangeTextTail()
		if -1 != self.PickingItemIndex:
			textTail.SelectItemName(self.PickingItemIndex)

		grp.PopState()
		grp.SetInterfaceRenderState()

		textTail.Render()
		textTail.HideAllTextTail()

	def OnPressEscapeKey(self):
		if app.TARGET == app.GetCursor():
			app.SetCursor(app.NORMAL)

		elif True == mouseModule.mouseController.isAttached():
			mouseModule.mouseController.DeattachObject()

		else:
			self.interface.OpenSystemDialog()

		return True

	def OnIMEReturn(self):
		if app.IsPressed(app.DIK_LSHIFT):
			self.interface.OpenWhisperDialogWithoutTarget()
		else:
			self.interface.ToggleChat()
		return True

	def OnPressExitKey(self):
		self.interface.ToggleSystemDialog()
		return True

	## BINARY CALLBACK
	######################################################################################
	if app.WJ_ENABLE_TRADABLE_ICON:
		def BINARY_AddItemToExchange(self, inven_type, inven_pos, display_pos):
			if inven_type == player.INVENTORY:
				self.interface.CantTradableItemExchange(display_pos, inven_pos)
			elif app.ENABLE_SPECIAL_STORAGE and inven_type in (player.UPGRADE_INVENTORY, player.BOOK_INVENTORY, player.STONE_INVENTORY, player.CHEST_INVENTORY):
				self.interface.CantTradableItemExchange(display_pos, inven_pos)

	# WEDDING
	if app.ENABLE_CONQUEROR_LEVEL:
		# Sungma
		def BINARY_SungMaAttr(self, str, hp, move, inmune):
			if self.affectShower:
				self.affectShower.SetSungMaAffectImage(str, hp, move, inmune)

	def BINARY_LoverInfo(self, name, lovePoint):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnAddLover(name, lovePoint)
		if app.ENABLE_MESSENGER_RENEWAL and self.interface.wndCommunity:
			self.interface.wndCommunity.OnAddLover(name, lovePoint)
		if self.affectShower:
			self.affectShower.SetLoverInfo(name, lovePoint)

	def BINARY_UpdateLovePoint(self, lovePoint):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnUpdateLovePoint(lovePoint)
		if app.ENABLE_MESSENGER_RENEWAL and self.interface.wndCommunity:
			self.interface.wndCommunity.OnUpdateLovePoint(lovePoint)
		if self.affectShower:
			self.affectShower.OnUpdateLovePoint(lovePoint)
	# END_OF_WEDDING
# We now only expect the raw image data, the timeout, and the security key!
	if app.BOT_KILLER:
		# We now only expect the raw image data, the timeout, and the security key!
		def BINARY_BotKiller_Show(self, imgData, timeout, sessionKey):
			if not self.wndBotKiller:
				import uibotkiller
				self.wndBotKiller = uibotkiller.BotKillerWindow()
			
			self.wndBotKiller.Open(imgData, timeout, sessionKey)
	# QUEST_CONFIRM
	def BINARY_OnQuestConfirm(self, msg, timeout, pid):
		confirmDialog = uiCommon.QuestionDialogWithTimeLimit()
		confirmDialog.Open(msg, timeout)
		confirmDialog.SetAcceptEvent(lambda answer=True, pid=pid: net.SendQuestConfirmPacket(answer, pid) or self.confirmDialog.Hide())
		confirmDialog.SetCancelEvent(lambda answer=False, pid=pid: net.SendQuestConfirmPacket(answer, pid) or self.confirmDialog.Hide())
		self.confirmDialog = confirmDialog
	# END_OF_QUEST_CONFIRM

	# GIFT command
	def Gift_Show(self):
		self.interface.ShowGift()

	# CUBE
	def BINARY_Cube_Open(self, npcVNUM):
		self.currentCubeNPC = npcVNUM

		self.interface.OpenCubeWindow()


		if npcVNUM not in self.cubeInformation:
			net.SendChatPacket("/cube r_info")
		else:
			cubeInfoList = self.cubeInformation[npcVNUM]

			i = 0
			for cubeInfo in cubeInfoList:
				self.interface.wndCube.AddCubeResultItem(cubeInfo["vnum"], cubeInfo["count"])

				j = 0
				for materialList in cubeInfo["materialList"]:
					for materialInfo in materialList:
						itemVnum, itemCount = materialInfo
						self.interface.wndCube.AddMaterialInfo(i, j, itemVnum, itemCount)
					j = j + 1

				i = i + 1

			self.interface.wndCube.Refresh()

	def BINARY_Cube_Close(self):
		self.interface.CloseCubeWindow()

	def BINARY_Cube_UpdateInfo(self, gold, itemVnum, count):
		self.interface.UpdateCubeInfo(gold, itemVnum, count)

	def BINARY_Cube_Succeed(self, itemVnum, count):
		self.interface.SucceedCubeWork(itemVnum, count)
		pass

	def BINARY_Cube_Failed(self):
		self.interface.FailedCubeWork()
		pass

	def BINARY_Cube_ResultList(self, npcVNUM, listText):
		#print listText

		if npcVNUM == 0:
			npcVNUM = self.currentCubeNPC

		self.cubeInformation[npcVNUM] = []

		try:
			for eachInfoText in listText.split("/"):
				eachInfo = eachInfoText.split(",")
				itemVnum	= int(eachInfo[0])
				itemCount	= int(eachInfo[1])

				self.cubeInformation[npcVNUM].append({"vnum": itemVnum, "count": itemCount})
				self.interface.wndCube.AddCubeResultItem(itemVnum, itemCount)

			resultCount = len(self.cubeInformation[npcVNUM])
			requestCount = 7
			modCount = resultCount % requestCount
			splitCount = resultCount / requestCount
			for i in xrange(splitCount):
				#print("/cube r_info %d %d" % (i * requestCount, requestCount))
				net.SendChatPacket("/cube r_info %d %d" % (i * requestCount, requestCount))

			if 0 < modCount:
				#print("/cube r_info %d %d" % (splitCount * requestCount, modCount))
				net.SendChatPacket("/cube r_info %d %d" % (splitCount * requestCount, modCount))

		except RuntimeError, msg:
			dbg.TraceError(msg)
			return 0

		pass

	def BINARY_Cube_MaterialInfo(self, startIndex, listCount, listText):
		# Material Text Format : 125,1|126,2|127,2|123,5&555,5&555,4/120000
		try:
			#print listText

			if 3 > len(listText):
				dbg.TraceError("Wrong Cube Material Infomation")
				return 0



			eachResultList = listText.split("@")

			cubeInfo = self.cubeInformation[self.currentCubeNPC]

			itemIndex = 0
			for eachResultText in eachResultList:
				cubeInfo[startIndex + itemIndex]["materialList"] = [[], [], [], [], []]
				materialList = cubeInfo[startIndex + itemIndex]["materialList"]

				gold = 0
				splitResult = eachResultText.split("/")
				if 1 < len(splitResult):
					gold = int(splitResult[1])

				#print "splitResult : ", splitResult
				eachMaterialList = splitResult[0].split("&")

				i = 0
				for eachMaterialText in eachMaterialList:
					complicatedList = eachMaterialText.split("|")

					if 0 < len(complicatedList):
						for complicatedText in complicatedList:
							(itemVnum, itemCount) = complicatedText.split(",")
							itemVnum = int(itemVnum)
							itemCount = int(itemCount)
							self.interface.wndCube.AddMaterialInfo(itemIndex + startIndex, i, itemVnum, itemCount)

							materialList[i].append((itemVnum, itemCount))

					else:
						itemVnum, itemCount = eachMaterialText.split(",")
						itemVnum = int(itemVnum)
						itemCount = int(itemCount)
						self.interface.wndCube.AddMaterialInfo(itemIndex + startIndex, i, itemVnum, itemCount)

						materialList[i].append((itemVnum, itemCount))

					i = i + 1



				itemIndex = itemIndex + 1

			self.interface.wndCube.Refresh()


		except RuntimeError, msg:
			dbg.TraceError(msg)
			return 0

		pass

	# END_OF_CUBE
	if app.ENABLE_OKEY_EVENT_SYSTEM:
		def BINARY_Cards_UpdateInfo(self, hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, hand_4, hand_4_v, hand_5, hand_5_v, cards_left, points):
			self.interface.UpdateCardsInfo(hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, hand_4, hand_4_v, hand_5, hand_5_v, cards_left, points)
			
		def BINARY_Cards_FieldUpdateInfo(self, hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points):
			self.interface.UpdateCardsFieldInfo(hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points)
			
		def BINARY_Cards_PutReward(self, hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points):
			self.interface.CardsPutReward(hand_1, hand_1_v, hand_2, hand_2_v, hand_3, hand_3_v, points)
			
		def BINARY_Cards_ShowIcon(self):
			self.interface.CardsShowIcon()
			
		def BINARY_Cards_Open(self, safemode):
			self.interface.OpenCardsWindow(safemode)

	def BINARY_Highlight_Item(self, inven_type, inven_pos):
		# @fixme003 (+if self.interface:)
		if self.interface:
			self.interface.Highligt_Item(inven_type, inven_pos)

	def BINARY_DragonSoulGiveQuilification(self):
		self.interface.DragonSoulGiveQuilification()

	if app.ENABLE_DS_CHANGE_ATTR:
		def BINARY_DragonSoulRefineWindow_Open(self, type):
			self.interface.OpenDragonSoulRefineWindow(type)
	else:
		def BINARY_DragonSoulRefineWindow_Open(self):
			self.interface.OpenDragonSoulRefineWindow()

	def BINARY_DragonSoulRefineWindow_RefineFail(self, reason, inven_type, inven_pos):
		self.interface.FailDragonSoulRefine(reason, inven_type, inven_pos)

	def BINARY_DragonSoulRefineWindow_RefineSucceed(self, inven_type, inven_pos):
		self.interface.SucceedDragonSoulRefine(inven_type, inven_pos)

	# END of DRAGON SOUL REFINE WINDOW

	def BINARY_SetBigMessage(self, message):
		self.interface.bigBoard.SetTip(message)

	def BINARY_SetTipMessage(self, message):
		self.interface.tipBoard.SetTip(message)

	if app.ENABLE_12ZI:
		def BINARY_SetMissionMessage(self, message):
			if app.ENABLE_CHAT_MISSION_ALTERNATIVE:
				self.interface.missionBoard.SetMission(message.replace("_", " "))
			else:
				self.interface.missionBoard.SetMission(message)

		def BINARY_SetSubMissionMessage(self, message):
			self.interface.missionBoard.SetSubMission(message)

		def BINARY_CleanMissionMessage(self):
			self.interface.missionBoard.CleanMission()

	def BINARY_AppendNotifyMessage(self, type):
		if not type in localeInfo.NOTIFY_MESSAGE:
			return
		chat.AppendChat(chat.CHAT_TYPE_INFO, localeInfo.NOTIFY_MESSAGE[type])

	if app.ENABLE_HIDE_COSTUME_SYSTEM:
		def SetBodyCostumeHidden(self, hidden):
			constInfo.HIDDEN_BODY_COSTUME = int(hidden)
			self.interface.RefreshVisibleCostume()

		def SetHairCostumeHidden(self, hidden):
			constInfo.HIDDEN_HAIR_COSTUME = int(hidden)
			self.interface.RefreshVisibleCostume()

		def SetAcceCostumeHidden(self, hidden):
			if app.ENABLE_ACCE_COSTUME_SYSTEM:
				constInfo.HIDDEN_ACCE_COSTUME = int(hidden)
				self.interface.RefreshVisibleCostume()
			else:
				pass

		def SetWeaponCostumeHidden(self, hidden):
			if app.ENABLE_WEAPON_COSTUME_SYSTEM:
				constInfo.HIDDEN_WEAPON_COSTUME = int(hidden)
				self.interface.RefreshVisibleCostume()
			else:
				pass

	def BINARY_Guild_EnterGuildArea(self, areaID):
		self.interface.BULID_EnterGuildArea(areaID)

	def BINARY_Guild_ExitGuildArea(self, areaID):
		self.interface.BULID_ExitGuildArea(areaID)

	def BINARY_GuildWar_OnSendDeclare(self, guildID):
		pass

	def BINARY_GuildWar_OnRecvDeclare(self, guildID, warType):
		mainCharacterName = player.GetMainCharacterName()
		masterName = guild.GetGuildMasterName()
		if mainCharacterName == masterName:
			self.__GuildWar_OpenAskDialog(guildID, warType)

	def BINARY_GuildWar_OnRecvPoint(self, gainGuildID, opponentGuildID, point):
		self.interface.OnRecvGuildWarPoint(gainGuildID, opponentGuildID, point)

	def BINARY_GuildWar_OnStart(self, guildSelf, guildOpp):
		self.interface.OnStartGuildWar(guildSelf, guildOpp)

	def BINARY_GuildWar_OnEnd(self, guildSelf, guildOpp):
		self.interface.OnEndGuildWar(guildSelf, guildOpp)

	def BINARY_BettingGuildWar_SetObserverMode(self, isEnable):
		self.interface.BINARY_SetObserverMode(isEnable)

	def BINARY_BettingGuildWar_UpdateObserverCount(self, observerCount):
		self.interface.wndMiniMap.UpdateObserverCount(observerCount)

	def __GuildWar_UpdateMemberCount(self, guildID1, memberCount1, guildID2, memberCount2, observerCount):
		guildID1 = int(guildID1)
		guildID2 = int(guildID2)
		memberCount1 = int(memberCount1)
		memberCount2 = int(memberCount2)
		observerCount = int(observerCount)

		self.interface.UpdateMemberCount(guildID1, memberCount1, guildID2, memberCount2)
		self.interface.wndMiniMap.UpdateObserverCount(observerCount)

	def __GuildWar_OpenAskDialog(self, guildID, warType):

		guildName = guild.GetGuildName(guildID)

		# REMOVED_GUILD_BUG_FIX
		if "Noname" == guildName:
			return
		# END_OF_REMOVED_GUILD_BUG_FIX

		import uiGuild
		questionDialog = uiGuild.AcceptGuildWarDialog()
		questionDialog.SAFE_SetAcceptEvent(self.__GuildWar_OnAccept)
		questionDialog.SAFE_SetCancelEvent(self.__GuildWar_OnDecline)
		questionDialog.Open(guildName, warType)

		self.guildWarQuestionDialog = questionDialog

	def __GuildWar_CloseAskDialog(self):
		self.guildWarQuestionDialog.Close()
		self.guildWarQuestionDialog = None

	def __GuildWar_OnAccept(self):

		guildName = self.guildWarQuestionDialog.GetGuildName()

		net.SendChatPacket("/war " + guildName)
		self.__GuildWar_CloseAskDialog()

		return 1

	def __GuildWar_OnDecline(self):

		guildName = self.guildWarQuestionDialog.GetGuildName()

		net.SendChatPacket("/nowar " + guildName)
		self.__GuildWar_CloseAskDialog()

		return 1
	## BINARY CALLBACK
	######################################################################################

	def __ServerCommand_Build(self):
		serverCommandList={
			"ConsoleEnable"			: self.__Console_Enable,
			"DayMode"				: self.__DayMode_Update,
			"PRESERVE_DayMode"		: self.__PRESERVE_DayMode_Update,
			"CloseRestartWindow"	: self.__RestartDialog_Close,
			"OpenPrivateShop"		: self.__PrivateShop_Open,
			"PartyHealReady"		: self.PartyHealReady,
			"ShowMeSafeboxPassword"	: self.AskSafeboxPassword,
			"CloseSafebox"			: self.CommandCloseSafebox,

			# ITEM_MALL
			"CloseMall"				: self.CommandCloseMall,
			"ShowMeMallPassword"	: self.AskMallPassword,
			"item_mall"				: self.__ItemMall_Open,
			# END_OF_ITEM_MALL

			"RefineSuceeded"		: self.RefineSuceededMessage,
			"RefineFailed"			: self.RefineFailedMessage,
			"xmas_snow"				: self.__XMasSnow_Enable,
			"xmas_boom"				: self.__XMasBoom_Enable,
			"xmas_song"				: self.__XMasSong_Enable,
			"xmas_tree"				: self.__XMasTree_Enable,
			"newyear_boom"			: self.__XMasBoom_Enable,
			"PartyRequest"			: self.__PartyRequestQuestion,
			"PartyRequestDenied"	: self.__PartyRequestDenied,
			"horse_state"			: self.__Horse_UpdateState,
			"hide_horse_state"		: self.__Horse_HideState,
			"WarUC"					: self.__GuildWar_UpdateMemberCount,
			"test_server"			: self.__EnableTestServerFlag,
			"mall"			: self.__InGameShop_Show,
			"PetEvolution"			: self.SetPetEvolution,
			"PetName"				: self.SetPetName,
			"PetLevel"				: self.SetPetLevel,
			"PetDuration"			: self.SetPetDuration,
			"PetDurationYas"		: self.SetPetDurationYas,
			"PetType"				: self.SetPetType,
			"PetBonus"				: self.SetPetBonus,
			"PetSkill"				: self.SetPetskill,
			"PetIcon"				: self.SetPetIcon,
			"PetExp"				: self.SetPetExp,
			"PetUnsummon"			: self.PetUnsummon,
			"OpenPetIncubator"		: self.OpenPetIncubator,

			# WEDDING
			"lover_login"			: self.__LoginLover,
			"lover_logout"			: self.__LogoutLover,
			"lover_near"			: self.__LoverNear,
			"lover_far"				: self.__LoverFar,
			"lover_divorce"			: self.__LoverDivorce,
			"PlayMusic"				: self.__PlayMusic,
			# END_OF_WEDDING

			# PRIVATE_SHOP_PRICE_LIST
			"MyShopPriceList"		: self.__PrivateShop_PriceList,
			# END_OF_PRIVATE_SHOP_PRICE_LIST
			"SnakeTimer"			: self.SetSnakeTimer,
			"TargetElements"			: self.OnTargetElements,
			"AutoHuntBonus"			: self.SetAutoHuntBonus,
			"SyncHonorMedal"		: self.SyncHonorMedal,
			"SyncTigerCoin" : self.BINARY_SyncTigerCoin,
			"open_catch_king"			: self.__OpenCatchKingUI,
			"catch_king_icon"			: self.__CatchKingIcon,
			"open_yutnori"			: self.OpenYutNori,
			"yut_nori_icon"			: self.YutNoriIcon,
			"WorldBossState"		: self.__WorldBossState,
			"WorldBossDamage"		: self.__WorldBossDamage,
			"WorldBossRankClear"	: self.__WorldBossRankClear,
			"WorldBossRankAdd"		: self.__WorldBossRankAdd,
			"WorldBossRankMy"		: self.__WorldBossRankMy,
			"WorldBossRankRefresh"	: self.__WorldBossRankRefresh,
			"BnwRankClear"				: self.__BnwRankClear,
			"BnwRankAdd"				: self.__BnwRankAdd,
			"BnwRankMy"					: self.__BnwRankMy,
			"BnwRankRefresh"			: self.__BnwRankRefresh,
			"BnwDonateError"			: self.__BnwDonateError,
			"BnwEnemyColor"				: self.__BnwEnemyColor,
			"open_bnw"					: self.__OpenBnwUI,
			"bnw_icon"					: self.__BnwIcon,
			"SetMiniGameEvent" : self.SetMiniGameEvent,
			"ReaperBossState"		: self.__ReaperBossState,
			"ReaperBossHits"		: self.__ReaperBossHits,
			"ReaperBossRankClear"	: self.__ReaperBossRankClear,
			"ReaperBossRankAdd"		: self.__ReaperBossRankAdd,
			"ReaperBossRankMy"		: self.__ReaperBossRankMy,
			"ReaperBossRankRefresh"	: self.__ReaperBossRankRefresh,
			"BuybackAdd"            : self.BuybackAdd,
			"BuybackClear"          : self.BuybackClear,
			"PartyMatchMemClear"			: self.PartyMatchMemClear,
			"PartyMatchMemAdd"				: self.PartyMatchMemAdd,
			"PartyMatchMemOpen"				: self.PartyMatchMemOpen,
			"AskCombatZoneEnter"			: self.AskCombatZoneEnter,
			"OnResultPetReviveInfo"		: self.OnResultPetReviveInfo,
			"OnResultPetRevive"			: self.OnResultPetRevive,
			"SafeboxBuff"			: self.__SetSafeboxBuff,
			"CommunityPrivacy"		: self.__CommunityPrivacy,
		}

		if app.ENABLE_VOICE_CHAT:
			serverCommandList["voice_chat_disabled"] = self.__DisableVoiceChat
			serverCommandList["voice_chat_config"] = self.__ConfigVoiceChat

		if app.ENABLE_HIDE_COSTUME_SYSTEM:
			serverCommandList.update({
				"SetBodyCostumeHidden" : self.SetBodyCostumeHidden,
				"SetHairCostumeHidden" : self.SetHairCostumeHidden,
				"SetAcceCostumeHidden" : self.SetAcceCostumeHidden,
				"SetWeaponCostumeHidden" : self.SetWeaponCostumeHidden,
			})

		if (app.ENABLE_PET_ATTR_DETERMINE):
			serverCommandList["OnResultPetAttrDetermine"] = self.__OnResultPetAttrDetermine
			serverCommandList["OnResultPetAttrChange"] = self.__OnResultPetAttrChange

		if app.ENABLE_OFFLINESHOP_SYSTEM:
			serverCommandList.update({"OpenBackAllItem" : self.OpenBackAllItem })
			serverCommandList.update({"OpenOfflineShop" : self.OpenOfflineShop })
			serverCommandList.update({"RefreshOfflineShop" : self.RefreshOfflineShop })
			serverCommandList.update({"OpenOfflineShopPanel" : self.OpenOfflineShopPanel })
			serverCommandList.update({"ClearOfflineShopLog" : self.ClearOfflineShopLog })
			serverCommandList.update({"AppendShopLog" : self.AppendShopLog })

		if app.ENABLE_ITEMSHOP:
			serverCommandList.update({"SetWheelItemData" : self.interface.SetWheelItemData})
			serverCommandList.update({"OnSetWhell" : self.interface.OnSetWhell})
			serverCommandList.update({"GetWheelGiftData" : self.interface.GetWheelGiftData})
			serverCommandList.update({"SetDragonCoin" : self.ItemShopSetDragonCoin})
			serverCommandList.update({"ItemShopAppendLog" : self.ItemShopAppendLogEx})

		if app.BL_TRANSMUTATION_SYSTEM:
			serverCommandList["ShowChangeDialog"] = self.__ChangeWindowOpen

		if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
			serverCommandList["OpenSkillbookCombinationDialog"] = self.OpenSkillbookCombinationDialog

		if app.__AUTO_CHAT__:
			serverCommandList.update({"UpdateAutoChat" : self.interface.UpdateAutoChat})

		if app.BL_MOVE_COSTUME_ATTR:
			serverCommandList["ShowItemCombinationDialog"] = self.__ItemCombinationDialog

		if app.ENABLE_12ZI:
			serverCommandList["NextFloorButton"]			= self.Show12ziJumpButton
			serverCommandList["OpenUI12zi"]					= self.OpenUI12zi

		if app.__BACK_DUNGEON__:
			serverCommandList.update({"ReJoinDungeonDialog" : self.ReJoinDungeonDialog})

		if app.ELEMENT_SPELL_WORLDARD:
			serverCommandList["ElementsSpellSuceeded"] 	= self.ElementsSpellSuceededMessage
			serverCommandList["ElementsSpellFailed"] 	= self.ElementsSpellFailedMessage
			serverCommandList["ElementsSpellDownGradeSuceeded"] = self.ElementsSpellDownGradeSuceededMessage

		self.serverCommander=stringCommander.Analyzer()
		for serverCommandItem in serverCommandList.items():
			self.serverCommander.SAFE_RegisterCallBack(serverCommandItem[0], serverCommandItem[1])
		if app.ENABLE_MELEY_LAIR_DUNGEON:
			self.serverCommander.SAFE_RegisterCallBack("meley_open", self.OpenMeleyRanking)
			self.serverCommander.SAFE_RegisterCallBack("meley_rank", self.AddRankMeleyRanking)

	if app.ENABLE_CUBE_RENEWAL_WORLDARD:
		def BINARY_CUBE_RENEWAL_OPEN(self):
			if self.interface:
				self.interface.BINARY_CUBE_RENEWAL_OPEN()

	if app.ENABLE_OFFLINESHOP_SYSTEM:
		def StartOfflineShop(self, vid, isOwner):
			if self.interface:
				self.interface.OpenOfflineShopDialog(vid, isOwner)
		def StartOfflineShopPanel(self):
			if self.interface:
				self.interface.OpenOfflineShopPanel()

		def ClearOfflineShopLog(self):
			if self.interface:
				if self.interface.dlgOfflineShopPanel:
					if self.interface.dlgOfflineShopPanel.GetChild("ListBox"):
						self.interface.dlgOfflineShopPanel.GetChild("ListBox").RemoveAllItems()

		def AppendShopLog(self, name, date, itemvnum, itemcount, price):
			self.interface.AppendLogOfflineShopPanel(name, date, itemvnum, itemcount, price)

		def AppendShopLogFirst(self, name, date, itemvnum, itemcount, price):
			self.interface.AppendLogOfflineShopPanelFirst(name, date, itemvnum, itemcount, price)

		def EndOfflineShop(self):
			if self.interface:
				if self.interface.dlgOfflineShop:
					if self.interface.dlgOfflineShop.IsShow():
						self.interface.dlgOfflineShop.Close()
				if self.interface.dlgOfflineShopPanel:
					if self.interface.dlgOfflineShopPanel.IsShow():
						self.interface.dlgOfflineShopPanel.Close()
				if self.interface.offlineShopBuilder:
					if self.interface.offlineShopBuilder.IsShow():
						self.interface.offlineShopBuilder.Close()
		def RefreshOfflineShop(self):
			if self.interface:
				if self.interface.dlgOfflineShop:
					self.interface.dlgOfflineShop.Refresh()
				if self.interface.dlgOfflineShopPanel:
					if self.interface.dlgOfflineShopPanel.IsShow():
						self.interface.dlgOfflineShopPanel.Refresh()
				if self.interface.offlineShopBuilder:
					if self.interface.offlineShopBuilder.IsShow():
						self.interface.offlineShopBuilder.Refresh()
		def OpenOfflineShop(self):
			if self.interface:
				self.interface.OpenOfflineShopBuilder()
		def OpenBackAllItem(self):
			backItem = uiCommon.QuestionDialog()
			backItem.SetText(localeInfo.OFFLINESHOP_GET_BACK_ITEMS) # HELLO WORLD
			backItem.SetAcceptText(localeInfo.UI_ACCEPT)
			backItem.SetCancelText(localeInfo.UI_DENY)
			backItem.SetAcceptEvent(lambda arg=TRUE: self.__AnswerGetBackItems(arg))
			backItem.SetCancelEvent(lambda arg=FALSE: self.__AnswerGetBackItems(arg))
			backItem.Open()
			self.partyRequestQuestionDialog=backItem

		def __AnswerGetBackItems(self, answer):
			if not self.partyRequestQuestionDialog:
				return
			if answer:
				net.SendGetBackItems()
			self.partyRequestQuestionDialog.Close()
			self.partyRequestQuestionDialog = None

		def OpenOfflineShopPanel(self):
			if self.interface:
				self.interface.OpenOfflineShopPanel()
		def BINARY_OfflineShop_Appear(self, vid, text):	
			if (chr.GetInstanceType(vid) == chr.INSTANCE_TYPE_NPC):
				if self.interface:
					self.interface.AppearOfflineShop(vid, text)
			
		def BINARY_OfflineShop_Disappear(self, vid):
			if (chr.GetInstanceType(vid) == chr.INSTANCE_TYPE_NPC):
				if self.interface:
					self.interface.DisappearOfflineShop(vid)

	if app.ELEMENT_SPELL_WORLDARD:
		def BINARY_ELEMENTS_SPELL_OPEN(self, itemPos , func, cost, grade_add):
			self.interface.ElementsSpellOpen(itemPos, func, cost, grade_add)

		def BINARY_ELEMENTS_SPELL_OPEN_CHANGE(self, itemPos, cost):
			self.interface.ElementsSpellChangeOpen(itemPos, cost)

		def ElementsSpellSuceededMessage(self):
			self.PopupMessage(localeInfo.REFINE_ELEMENT_UPGRADE_SUCCESS_TEXT)

		def ElementsSpellFailedMessage(self):
			self.PopupMessage(localeInfo.REFINE_ELEMENT_UPGRADE_FAIL_TEXT)

		def ElementsSpellDownGradeSuceededMessage(self):
			self.PopupMessage(localeInfo.REFINE_ELEMENT_DOWNGRADE_TEXT)

	def BINARY_ServerCommand_Run(self, line):
		try:
			#print " BINARY_ServerCommand_Run", line
			return self.serverCommander.Run(line)
		except RuntimeError, msg:
			dbg.TraceError(msg)
			return 0

	def __ProcessPreservedServerCommand(self):
		try:
			command = net.GetPreservedServerCommand()
			while command:
				print " __ProcessPreservedServerCommand", command
				self.serverCommander.Run(command)
				command = net.GetPreservedServerCommand()
		except RuntimeError, msg:
			dbg.TraceError(msg)
			return 0

	def PartyHealReady(self):
		self.interface.PartyHealReady()

	def AskSafeboxPassword(self):
		self.interface.AskSafeboxPassword()


	if app.ENABLE_PARTY_MATCH:
		def PartyMatchClear(self):
			if self.interface:
				self.interface.PartyMatchClear()

		def PartyMatchAdd(self, targetPID, mapIndex, name, curCount, maxCount, job, empire, level, conquerorLevel, isMyParty, isOnline, channel, desc):
			if self.interface:
				self.interface.PartyMatchAdd(targetPID, mapIndex, name, curCount, maxCount, job, empire, level, conquerorLevel, isMyParty, isOnline, channel, desc)
		def PartyMatchAskJoin(self, requesterPID, name, curCount):
			if self.interface:
				self.interface.PartyMatchAskJoin(requesterPID, name, curCount)

		def PartyMatchMessage(self, msg):
			if self.interface:
				self.interface.PartyMatchMessage(msg)
				
		def TogglePartyMatchWindow(self):
			if self.interface:
				self.interface.TogglePartyMatchWindow()

	if app.ENABLE_SKILLBOOK_COMB_SYSTEM:
		def OpenSkillbookCombinationDialog(self):
			self.interface.OpenSkillbookCombinationDialog()

	# ITEM_MALL
	def AskMallPassword(self):
		self.interface.AskMallPassword()

	def __ItemMall_Open(self):
		self.interface.OpenItemMall();

	def CommandCloseMall(self):
		self.interface.CommandCloseMall()
	# END_OF_ITEM_MALL

	def RefineSuceededMessage(self):
		snd.PlaySound("sound/ui/make_soket.wav")
		self.PopupMessage(localeInfo.REFINE_SUCCESS)

	def RefineFailedMessage(self):
		snd.PlaySound("sound/ui/jaeryun_fail.wav")
		self.PopupMessage(localeInfo.REFINE_FAILURE)

	def CommandCloseSafebox(self):
		self.interface.CommandCloseSafebox()

	# PRIVATE_SHOP_PRICE_LIST
	def __PrivateShop_PriceList(self, itemVNum, itemPrice):
		uiPrivateShopBuilder.SetPrivateShopItemPrice(itemVNum, itemPrice)
	# END_OF_PRIVATE_SHOP_PRICE_LIST
	def SetPetEvolution(self, evo):
		petname = [localeInfo.PET_SYSTEM_EVO1, localeInfo.PET_SYSTEM_EVO2, localeInfo.PET_SYSTEM_EVO3, localeInfo.PET_SYSTEM_EVO4]
		self.petmain.SetEvolveName(petname[int(evo)])
	
	def SetPetName(self, name):
		if len(name) > 1 and name != "":
			self.petmini.Show()
		self.petmain.SetName(name)
	
	def SetPetLevel(self, level):
		self.petmain.SetLevel(level)
	
	def SetPetDuration(self, dur, durt):
		if int(durt) > 0:
			self.petmini.SetDuration(dur, durt)
		self.petmain.SetDuration(dur, durt)
	
	def SetPetDurationYas(self, dur_yas):
		if int(dur_yas) > 0:
			self.petmain.SetDurationYas(dur_yas)

	def SetPetType(self, type):
		if self.petmain:
			self.petmain.petType = int(type)

	def SetPetBonus(self, hp, dif, sp):
		self.petmain.SetHp(hp)
		self.petmain.SetDef(dif)
		self.petmain.SetSp(sp)
		
	def SetPetskill(self, slot, idx, lv):
		if int(lv) > 0:
			self.petmini.SetSkill(slot, idx, lv)
		self.petmain.SetSkill(slot, idx, lv)
		self.affectShower.BINARY_NEW_AddAffect(5400+int(idx),int(constInfo.LASTAFFECT_POINT)+1,int(constInfo.LASTAFFECT_VALUE)+1, 0)
		if int(slot)==0:
			constInfo.SKILL_PET1=5400+int(idx)
		if int(slot)==1:
			constInfo.SKILL_PET2=5400+int(idx)
		if int(slot)==2:
			constInfo.SKILL_PET3=5400+int(idx)

	def SetPetIcon(self, vnum):
		if int(vnum) > 0:
			self.petmini.SetImageSlot(vnum)
		self.petmain.SetImageSlot(vnum)
		
	def SetPetExp(self, exp, expi, exptot):
		if int(exptot) > 0:
			self.petmini.SetExperience(exp, expi, exptot)
		self.petmain.SetExperience(exp, expi, exptot)
		
	def PetUnsummon(self):
		self.petmini.SetDefaultInfo()
		self.petmini.Close()
		self.petmain.SetDefaultInfo()
		self.affectShower.BINARY_NEW_RemoveAffect(int(constInfo.SKILL_PET1),0)
		self.affectShower.BINARY_NEW_RemoveAffect(int(constInfo.SKILL_PET2),0)
		self.affectShower.BINARY_NEW_RemoveAffect(int(constInfo.SKILL_PET3),0)
		constInfo.SKILL_PET1 = 0
		constInfo.SKILL_PET2 = 0
		constInfo.SKILL_PET3 = 0
	
	def OpenPetMainGui(self):

		if self.petmain.IsShow():
			self.petmain.Hide()
		else:
			self.petmain.Show()
			self.petmain.SetTop()

	
	def OpenPetIncubator(self, pet_new = 0):
		import uipetincubatrice
		self.petinc = uipetincubatrice.PetSystemIncubator(pet_new)
		self.petinc.Show()
		self.petinc.SetTop()
		
	def OpenPetMini(self):
		self.petmini.Show()
		self.petmini.SetTop()
		
	def OpenPetFeed(self):
		
		self.feedwind = uipetfeed.PetFeedWindow()
		self.feedwind.Show()
		self.feedwind.SetTop()

	def Gift_Show(self):
		if constInfo.PET_MAIN == 0:
			self.petmain.Show()
			constInfo.PET_MAIN =1
			self.petmain.SetTop()
		else:
			self.petmain.Hide()
			constInfo.PET_MAIN =0

	def __Horse_HideState(self):
		self.affectShower.SetHorseState(0, 0, 0)

	def __Horse_UpdateState(self, level, health, battery):
		self.affectShower.SetHorseState(int(level), int(health), int(battery))

	def __IsXMasMap(self):
		if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
			mapDict = ( "metin2_map_n_flame_01",
					"metin2_map_n_desert_01",
					"metin2_map_spiderdungeon_01",
					"metin2_map_spiderdungeon_02",
					"metin2_map_spiderdungeon_03",
					"metin2_map_deviltower1",
					"season1/metin2_map_sungzi_flame_hill_01",
					"season1/metin2_map_sungzi_flame_hill_02",
					"season1/metin2_map_sungzi_flame_hill_03",
					"season1/metin2_map_sungzi_desert_01",
					"season1/metin2_map_sungzi_desert_hill_01",
					"season1/metin2_map_sungzi_desert_hill_02",
					"season1/metin2_map_sungzi_desert_hill_03",
					"season2/metin2_map_empirewar03",
					"metin2_map_devilsCatacomb",
					"metin2_map_Mt_Thunder",
					"metin2_map_n_flame_dungeon_01",
					"metin2_map_dawnmist_dungeon_01",
					"metin2_map_Mt_Th_dungeon_01",)
		else:
			mapDict = ( "metin2_map_n_flame_01",
						"metin2_map_n_desert_01",
						"metin2_map_spiderdungeon",
						"metin2_map_deviltower1", )

		if background.GetCurrentMapName() in mapDict:
			return False

		return True

	def __XMasSnow_Enable(self, mode):
		self.__XMasSong_Enable(mode)

		if "1"==mode:
			if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
				background.SetXMasShowEvent(1)
				
				# If the player is currently using Rain, do NOT force Snow Mode ON!
				if not systemSetting.GetRainModeOption():
					background.SetSnowModeOption(1)
					systemSetting.SetSnowModeOption(1)
					background.SetSnowTextureModeOption(1)
					systemSetting.SetSnowTextureModeOption(1)
					systemSetting.SaveConfig()
					
					# Visually update the UI buttons if the option window is open
					if self.interface and hasattr(self.interface, "wndSystem") and self.interface.wndSystem:
						self.interface.wndSystem.__InitSnowModeOption()
						self.interface.wndSystem.__InitSnowTextureModeOption()
				
			if not self.__IsXMasMap():
				return

			print "XMAS_SNOW ON"
			background.EnableSnow(1)
			
			if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
				if not systemSetting.GetRainModeOption():
					background.EnableSnowTextureMode()

		else:
			if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
				background.SetXMasShowEvent(0)
				
				# CRITICAL FIX: If the player has Rain or Snow turned ON via the UI, 
				# ignore the GM shutdown command so the engine stays alive!
				if systemSetting.GetRainModeOption() or systemSetting.GetSnowModeOption():
					return
					
			print "XMAS_SNOW OFF"
			background.EnableSnow(0)

	def __XMasBoom_Enable(self, mode):
		if "1"==mode:
			if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
				if not background.IsBoomMap():
					return
			else:
				if not self.__IsXMasMap():
					return
			if not self.__IsXMasMap():
				return

			print "XMAS_BOOM ON"
			self.__DayMode_Update("dark")
			self.enableXMasBoom = True
			self.startTimeXMasBoom = app.GetTime()
		else:
			print "XMAS_BOOM OFF"
			self.__DayMode_Update("light")
			self.enableXMasBoom = False

	def __XMasTree_Enable(self, grade):

		print "XMAS_TREE ", grade
		background.SetXMasTree(int(grade))

	def __XMasSong_Enable(self, mode):
		if "1"==mode:
			print "XMAS_SONG ON"

			XMAS_BGM = "xmas.mp3"

			if app.IsExistFile("BGM/" + XMAS_BGM)==1:
				if musicInfo.fieldMusic != "":
					snd.FadeOutMusic("BGM/" + musicInfo.fieldMusic)

				musicInfo.fieldMusic=XMAS_BGM
				snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

		else:
			print "XMAS_SONG OFF"

			if musicInfo.fieldMusic != "":
				snd.FadeOutMusic("BGM/" + musicInfo.fieldMusic)

			musicInfo.fieldMusic=musicInfo.METIN2THEMA
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)

	def __RestartDialog_Close(self):
		self.interface.CloseRestartDialog()

	def __Console_Enable(self):
		constInfo.CONSOLE_ENABLE = True
		self.consoleEnable = True
		app.EnableSpecialCameraMode()
		ui.EnablePaste(True)

	## PrivateShop
	def __PrivateShop_Open(self):
		self.interface.OpenPrivateShopInputNameDialog()

	def BINARY_PrivateShop_Appear(self, vid, text):
		self.interface.AppearPrivateShop(vid, text)

	def BINARY_PrivateShop_Disappear(self, vid):
		self.interface.DisappearPrivateShop(vid)

	def BINARY_MinigameBnwStart(self):
		self.interface.MinigameBnwStart()

	def BINARY_MinigameBnwDrawResult(self, result, playerPoints, enemyPoints):
		self.interface.MinigameBnwSetResult(result, playerPoints, enemyPoints)

	def __BnwRankClear(self):
		if self.interface:
			self.interface.MinigameBnwRankClear()

	def __BnwRankAdd(self, rank, name, donations):
		if self.interface:
			self.interface.MinigameBnwRankAdd(rank, name, donations)

	def __BnwRankMy(self, myRank, myDonations):
		if self.interface:
			self.interface.MinigameBnwRankMy(myRank, myDonations)

	def __BnwRankRefresh(self):
		if self.interface:
			self.interface.MinigameBnwRankRefresh()

	def __BnwDonateError(self):
		if self.interface:
			self.interface.MinigameBnwDonateError()

	if app.BL_67_ATTR:
		def OpenAttr67AddDlg(self):
			if self.interface:
				self.interface.OpenAttr67AddDlg()

	if app.ENABLE_MINI_GAME_CATCH_KING:
		def SetCatchKingEventStatus(self, isEnable):
			if self.interface:
				self.interface.SetCatchKingEventStatus(isEnable)

		def MiniGameCatchKingEventStart(self, bigScore):
			if self.interface:
				self.interface.MiniGameCatchKingEventStart(bigScore)

		def MiniGameCatchKingSetHandCard(self, cardNumber):
			if self.interface:
				self.interface.MiniGameCatchKingSetHandCard(cardNumber)

		def MiniGameCatchKingResultField(self, score, rowType, cardPos, cardValue, keepFieldCard, destroyHandCard, getReward, isFiveNear):
			if self.interface:
				self.interface.MiniGameCatchKingResultField(score, rowType, cardPos, cardValue, keepFieldCard, destroyHandCard, getReward, isFiveNear)

		def MiniGameCatchKingSetEndCard(self, cardPos, cardNumber):
			if self.interface:
				self.interface.MiniGameCatchKingSetEndCard(cardPos, cardNumber)

		def MiniGameCatchKingReward(self, rewardCode):
			if self.interface:
				self.interface.MiniGameCatchKingReward(rewardCode)

	## DayMode
	def __PRESERVE_DayMode_Update(self, mode):
		if "light"==mode:
			background.SetEnvironmentData(0)
		elif "dark"==mode:

			if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
				if not background.IsBoomMap():
					return
			else:
				if not self.__IsXMasMap():
					return

			background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
			background.SetEnvironmentData(1)

	def __DayMode_Update(self, mode):
		# the mobile weather cycle steps aside while the server keeps the night
		constInfo.MOBILE_WEATHER_SERVER_DARK = ("dark" == mode)
		if "light"==mode:
			self.curtain.SAFE_FadeOut(self.__DayMode_OnCompleteChangeToLight)
		elif "dark"==mode:

			if app.__BL_ENVIRONMENT_EFFECT_OPTION__:
				if not background.IsBoomMap():
					return
			else:
				if not self.__IsXMasMap():
					return

			self.curtain.SAFE_FadeOut(self.__DayMode_OnCompleteChangeToDark)

	def __DayMode_OnCompleteChangeToLight(self):
		background.SetEnvironmentData(0)
		self.curtain.FadeIn()

	def __DayMode_OnCompleteChangeToDark(self):
		background.RegisterEnvironmentData(1, constInfo.ENVIRONMENT_NIGHT)
		background.SetEnvironmentData(1)
		self.curtain.FadeIn()

	## XMasBoom
	def __XMasBoom_Update(self):

		self.BOOM_DATA_LIST = ( (2, 5), (5, 2), (7, 3), (10, 3), (20, 5) )
		if self.indexXMasBoom >= len(self.BOOM_DATA_LIST):
			return

		boomTime = self.BOOM_DATA_LIST[self.indexXMasBoom][0]
		boomCount = self.BOOM_DATA_LIST[self.indexXMasBoom][1]

		if app.GetTime() - self.startTimeXMasBoom > boomTime:

			self.indexXMasBoom += 1

			for i in xrange(boomCount):
				self.__XMasBoom_Boom()

	def __XMasBoom_Boom(self):
		x, y, z = player.GetMainCharacterPosition()
		randX = app.GetRandom(-150, 150)
		randY = app.GetRandom(-150, 150)

		snd.PlaySound3D(x+randX, -y+randY, z, "sound/common/etc/salute.mp3")

	def __PartyRequestQuestion(self, vid):
		vid = int(vid)
		requesterName = chr.GetNameByVID(vid)
		if app.ENABLE_MESSENGER_RENEWAL and self.interface and self.interface.wndCommunity:
			if self.interface.wndCommunity.ShouldBlockInteraction("PARTY_REQUEST", requesterName):
				net.SendChatPacket("/party_request_deny " + str(vid))
				return
		partyRequestQuestionDialog = uiCommon.QuestionDialog()
		partyRequestQuestionDialog.SetText(requesterName + localeInfo.PARTY_DO_YOU_ACCEPT)
		partyRequestQuestionDialog.SetAcceptText(localeInfo.UI_ACCEPT)
		partyRequestQuestionDialog.SetCancelText(localeInfo.UI_DENY)
		partyRequestQuestionDialog.SetAcceptEvent(lambda arg=True: self.__AnswerPartyRequest(arg))
		partyRequestQuestionDialog.SetCancelEvent(lambda arg=False: self.__AnswerPartyRequest(arg))
		partyRequestQuestionDialog.Open()
		partyRequestQuestionDialog.vid = vid
		self.partyRequestQuestionDialog = partyRequestQuestionDialog

	def __AnswerPartyRequest(self, answer):
		if not self.partyRequestQuestionDialog:
			return

		vid = self.partyRequestQuestionDialog.vid

		if answer:
			net.SendChatPacket("/party_request_accept " + str(vid))
		else:
			net.SendChatPacket("/party_request_deny " + str(vid))

		self.partyRequestQuestionDialog.Close()
		self.partyRequestQuestionDialog = None

	def __PartyRequestDenied(self):
		self.PopupMessage(localeInfo.PARTY_REQUEST_DENIED)

	if (app.WJ_COMBAT_ZONE):
		def BINARY_CombatZone_Manager(self, tokens, arg1 = 0, arg2 = 0, arg3 = 0, arg4 = 0):
			if tokens == "OpenWindow":
				self.wndCombatZone.Open(arg1, arg2, arg3, arg4)

			elif tokens == "RegisterRank":
				self.wndCombatZone.RegisterRanking()

			elif tokens == "StartFlashing":
				if self.interface:
					self.interface.wndMiniMap.btnCombatZone.FlashEx()
					
			elif tokens == "RefreshShop":
				if self.interface:
					self.interface.dlgShop.SetCombatZonePoints(arg1)
					self.interface.dlgShop.SetLimitCombatZonePoints(arg2, arg3)

			elif tokens == "CloseWindow":
				if self.wndCombatZone and self.wndCombatZone.IsShow():
					self.wndCombatZone.Close()

			elif tokens == "LeaveTimer":
				if self.wndCombatZone:
					self.wndCombatZone.StartLeaveTimer(int(arg1))

	def __EnableTestServerFlag(self):
		app.EnableTestServerFlag()

	if app.BL_KILL_BAR:
		def AddKillInfo(self, killer, victim, killer_race, victim_race, weapon_type):
			if self.interface:
				self.interface.AddKillInfo(killer, victim, killer_race, victim_race, weapon_type)

	def __InGameShop_Show(self, url):
		if constInfo.IN_GAME_SHOP_ENABLE:
			self.interface.OpenWebWindow(url)

	# WEDDING
	def __LoginLover(self):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnLoginLover()
		if app.ENABLE_MESSENGER_RENEWAL and self.interface.wndCommunity:
			self.interface.wndCommunity.OnLoginLover()

	def __LogoutLover(self):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.OnLogoutLover()
		if app.ENABLE_MESSENGER_RENEWAL and self.interface.wndCommunity:
			self.interface.wndCommunity.OnLogoutLover()
		if self.affectShower:
			self.affectShower.HideLoverState()

	def __LoverNear(self):
		if self.affectShower:
			self.affectShower.ShowLoverState()

	def __LoverFar(self):
		if self.affectShower:
			self.affectShower.HideLoverState()

	def __LoverDivorce(self):
		if self.interface.wndMessenger:
			self.interface.wndMessenger.ClearLoverInfo()
		if app.ENABLE_MESSENGER_RENEWAL and self.interface.wndCommunity:
			self.interface.wndCommunity.ClearLoverInfo()
		if self.affectShower:
			self.affectShower.ClearLoverState()

	def __PlayMusic(self, flag, filename):
		flag = int(flag)
		if flag:
			snd.FadeOutAllMusic()
			musicInfo.SaveLastPlayFieldMusic()
			snd.FadeInMusic("BGM/" + filename)
		else:
			snd.FadeOutAllMusic()
			musicInfo.LoadLastPlayFieldMusic()
			snd.FadeInMusic("BGM/" + musicInfo.fieldMusic)
	# END_OF_WEDDING

	if app.ENABLE_MELEY_LAIR_DUNGEON:
		def OpenMeleyRanking(self):
			if self.interface:
				self.interface.OpenMeleyRanking()

		def AddRankMeleyRanking(self, data):
			if self.interface:
				line = int(data.split("#")[1])
				name = str(data.split("#")[2])
				members = int(data.split("#")[3])
				seconds = int(data.split("#")[4])
				minutes = seconds // 60
				seconds %= 60
				if seconds > 0:
					time = localeInfo.TIME_MIN_SEC % (minutes, seconds)
				else:
					time = localeInfo.TIME_MIN % (minutes)
				
				self.interface.RankMeleyRanking(line, name, members, time)

	if app.ENABLE_ACCE_COSTUME_SYSTEM:
		def ActAcce(self, iAct, bWindow):
			if self.interface:
				self.interface.ActAcce(iAct, bWindow)

		def AlertAcce(self, bWindow):
			snd.PlaySound("sound/ui/make_soket.wav")
			if bWindow:
				self.PopupMessage(localeInfo.ACCE_DEL_SERVEITEM)
			else:
				self.PopupMessage(localeInfo.ACCE_DEL_ABSORDITEM)

	if app.ENABLE_VOICE_CHAT:
		def BINARY_OnVoice(self, name, vcType = 0):
			if self.interface:
				if self.interface.wndVoiceChatConfig:
					self.interface.wndVoiceChatConfig.OnMessage(name, vcType)
				if self.interface.wndVoiceChatOverlay:
					self.interface.wndVoiceChatOverlay.OnMessage(name, vcType)

		def BINARY_ReloadVoiceChatVolumes(self):
			constInfo.SendVoiceChatVolumes()

		def OnStartTalking(self):
			if constInfo.GetVoiceChatConfig("VOICE_CHAT_MICROPHONE_STATE") != 1:
				if self.interface and self.interface.wndVoiceChatConfig and not self.interface.wndVoiceChatConfig.IsShow():
					self.interface.wndVoiceChatConfig.Show()
					if not self.interface.IsOpenChat():
						self.interface.ToggleChat()
					# self.interface.wndChat.voiceChatButton.Blink(1, True)
					return

			app.VoiceChatStartTalking()

		def OnStopTalking(self):
			app.VoiceChatStopTalking()

		def __DisableVoiceChat(self, disabled):
			disabled = int(disabled)
			app.VoiceChatSetDisabled(disabled)

		def __ConfigVoiceChat(self, arg):
			arg = int(arg)
			if self.interface and self.interface.wndVoiceChatConfig:
				self.interface.wndVoiceChatConfig.OnReceiveConfig(arg)

	if app.ENABLE_CAPTCHA:
		def BINARY_ShowCaptchaChallenge(self, captcha):
			global captcha_window
			if captcha_window == None:
				captcha_window = uicaptcha.CaptchaDialog()
				captcha_window.nmset_func(captcha)
			else:
				if (captcha == '1000'):
					captcha_window.Board.Hide()
				else:
					captcha_window.nmset_func(captcha)

	if app.__BL_PICK_FILTER__:
		def OpenPickUpWindow(self):
			if self.interface:
				self.interface.OpenPickUpWindow()

		def TogglePickUpWindow(self):
			if self.interface and hasattr(self.interface, "TogglePickUpWindow"):
				self.interface.TogglePickUpWindow()

		def TogglePickUpWindow(self):
			if self.interface:
				# Safely check if the window exists and is already open
				if hasattr(self.interface, "wndPickUpFilter") and getattr(self.interface, "wndPickUpFilter", None):
					if self.interface.wndPickUpFilter.IsShow():
						self.interface.wndPickUpFilter.Close()
					else:
						self.interface.wndPickUpFilter.Open()
				elif hasattr(self.interface, "TogglePickUpWindow"):
					self.interface.TogglePickUpWindow()
				else:
					self.interface.OpenPickUpWindow()

	if app.ENABLE_ITEMSHOP:
		def ItemShopClear(self, updateTime):
			uiItemShopNew.ItemShopClear(int(updateTime))
		def ItemShopUpdateItem(self, itemID, itemVnum, itemPrice, itemDiscount, itemOffertime, itemTopSelling, itemAddedTime, itemSellingCount, itemMaxSellingCount):
			uiItemShopNew.ItemShopUpdateItem(int(itemID), int(itemVnum), long(itemPrice), int(itemDiscount), int(itemOffertime), int(itemTopSelling), int(itemAddedTime), long(itemSellingCount), int(itemMaxSellingCount))
			self.interface.ItemShopUpdateItem(int(itemID), int(itemMaxSellingCount))
		def ItemShopAppendItem(self, categoryIndex, categorySubIndex, itemID, itemVnum, itemPrice, itemDiscount, itemOffertime, itemTopSelling, itemAddedTime, itemSellingCount, itemMaxSellingCount):
			uiItemShopNew.ItemShopAppendItem(int(categoryIndex), int(categorySubIndex), int(itemID), int(itemVnum), long(itemPrice), int(itemDiscount), int(itemOffertime), int(itemTopSelling), int(itemAddedTime), long(itemSellingCount), int(itemMaxSellingCount))
		def ItemShopHideLoading(self):
			self.interface.ItemShopHideLoading()
		def ItemShopOpenMainPage(self):
			self.interface.OpenItemShopMainWindow()
		def ItemShopLogClear(self):
			uiItemShopNew.ItemShopLogClear()
		def ItemShopAppendLog(self, dateText, dateTime, playerName, ipAdress, itemVnum, itemCount, itemPrice):
			uiItemShopNew.ItemShopAppendLog(str(dateText), int(dateTime), str(playerName), str(ipAdress), int(itemVnum), int(itemCount), long(itemPrice))
		def ItemShopPurchasesWindow(self):
			self.interface.ItemShopPurchasesWindow()
		def ItemShopSetDragonCoin(self, dragonCoin):
			self.interface.ItemShopSetDragonCoin(long(dragonCoin))
		def ItemShopAppendLogEx(self, dateText, dateText2,dateTime, playerName, ipAdress, itemVnum, itemCount, itemPrice):
			uiItemShopNew.ItemShopAppendLog(str(dateText)+" "+str(dateText2), int(dateTime), str(playerName), str(ipAdress), int(itemVnum), int(itemCount), long(itemPrice))

	if app.ENABLE_EVENT_MANAGER:
		def ClearEventManager(self):
			self.interface.ClearEventManager()
		def RefreshEventManager(self):
			self.interface.RefreshEventManager()
		def RefreshEventStatus(self, eventID, eventStatus, eventendTime, eventEndTimeText):
			self.interface.RefreshEventStatus(int(eventID), int(eventStatus), int(eventendTime), str(eventEndTimeText))
		def AppendEvent(self, dayIndex, eventID, eventIndex, startTime, endTime, empireFlag, channelFlag, value0, value1, value2, value3, startRealTime, endRealTime, isAlreadyStart):
			self.interface.AppendEvent(int(dayIndex),int(eventID), int(eventIndex), str(startTime), str(endTime), int(empireFlag), int(channelFlag), int(value0), int(value1), int(value2), int(value3), int(startRealTime), int(endRealTime), int(isAlreadyStart))

	if app.BL_MAILBOX:
		def MailBoxProcess(self, type, data):
			if self.interface:
				self.interface.MailBoxProcess( type, data )
	if app.BL_TRANSMUTATION_SYSTEM:
		def __ChangeWindowOpen(self, type):
			self.interface.ChangeWindowOpen(type)
	if app.ENABLE_NPC_LOCATION_HELPER:
		def __NPCLocationHelper_ServerCommandPreProcess(self, line):
			parts = line.split(None, 1)
			if len(parts) != 2:
				return
			try:
				flagValue = int(parts[1])
			except ValueError:
				return
			uinpclocationhelper.NPCLocationHelperUtil.TrySetEventFlagFromCommand(parts[0], flagValue)

		def RefreshNPCLocationHelperStatus(self):
			if not self.interface:
				return
			wndMiniMap = self.interface.wndMiniMap
			if not wndMiniMap:
				return
			if wndMiniMap.AtlasWindow:
				wndMiniMap.AtlasWindow.RefreshNPCHelperAtlasButton()
			if wndMiniMap.AtlasNPCHelperWindow:
				wndMiniMap.AtlasNPCHelperWindow.RefreshHelperStatus()

		def OnNPCLocationHelperWarpResult(self, result):
			if not self.interface:
				return
			wndMiniMap = self.interface.wndMiniMap
			if not wndMiniMap:
				return
			if wndMiniMap.AtlasNPCHelperWindow:
				wndMiniMap.AtlasNPCHelperWindow.OnHelperWarpResult(result)

		def RefreshNPCLocationHelperGuildLand(self, mapIndex, result):
			if not self.interface:
				return
			wndMiniMap = self.interface.wndMiniMap
			if not wndMiniMap:
				return
			if wndMiniMap.AtlasNPCHelperWindow:
				wndMiniMap.AtlasNPCHelperWindow.RefreshHelperGuildLand(mapIndex, result)

		def RefreshNPCLocationHelperEventNpcList(self):
			uinpclocationhelper.NPCLocationHelperUtil.RefreshOpenNpcLists()
	if (app.ENABLE_PET_ATTR_DETERMINE):
		def __OnResultPetAttrDetermine(self, pet_type):
			self.petmain.OnResultPetAttrDetermine(int(pet_type))
			
		def __OnResultPetAttrChange(self, pet_type):
			self.petmain.OnResultPetAttrChange(int(pet_type))

	if app.BL_MOVE_COSTUME_ATTR:
		def __ItemCombinationDialog(self):
			self.interface.ItemCombinationDialogOpen()

	if app.ENABLE_SHOP_SEARCH_SYSTEM:
		def OpenPrivateShopSearch(self, type):
			if self.interface:
				self.interface.OpenPrivateShopSearch(type)

		def RefreshShopSearch(self):
			if self.interface:
				self.interface.RefreshShopSearch()

		def BuyShopSearch(self):
			self.interface.RefreshShopSearch()

		def BuyShopSearch2(self):
			if self.interface:
				if self.interface.wndPrivateShopSearch.IsShow():
					self.interface.wndPrivateShopSearch.StartSearch()

	if app.ENABLE_FISH_EVENT:
		def MiniGameFishEvent(self, isEnable, lasUseCount):
			if self.interface:
				self.interface.SetFishEventStatus(isEnable)
				self.interface.MiniGameFishCount(lasUseCount)
				self.interface.IntegrationEventBanner()

		def MiniGameFishUse(self, shape, useCount):
			self.interface.MiniGameFishUse(shape, useCount)
			
		def MiniGameFishAdd(self, pos, shape):
			self.interface.MiniGameFishAdd(pos, shape)
			
		def MiniGameFishReward(self, vnum):
			self.interface.MiniGameFishReward(vnum)

	if app.ENABLE_FISHING_TIMER:
		def BINARY_GetFishingTimer(self, vid, timeType, timeFish):
			if self.interface:
				self.interface.GetFishingTimer(vid, timeType, timeFish)


	if app.__BACK_DUNGEON__:
		def ReJoinDungeonDialog(self, mapIdx):
			__mapNames = {
				66 : "»—Ã «·‘Ìÿ«‰",
				210 : "»—Ã Ã« Ê‰  Ì—„",
				216 : "”—œ«» «·„Ê Ï",
				351 : "»—Ã «·‰«—",
				352 : "»—Ã «·Ã·Ìœ",
				404 : "«·’œ⁄ «·“„‰Ì («·€«»… „”ÕÊ—…)",
				406 : "«·’œ⁄ «·“„‰Ì (ﬂÂ› «··⁄‰…)",
			}
			mapName = __mapNames[int(mapIdx) / 10000] if __mapNames.has_key(int(mapIdx) / 10000) else "Noname"
			listIdx = len(self.questionReJoinDialogDict)
			questionReJoinDialog = uiCommon.QuestionDialog()
			questionReJoinDialog.SetText("Â·  —€» »≈” ﬂ„«· —Õ· ﬂ ›Ì %sø"%mapName)
			questionReJoinDialog.SetAcceptEvent(lambda idx = int(mapIdx), lIdx = listIdx  : self.__AcceptReJoinDungeon(idx, lIdx))
			questionReJoinDialog.SetCancelEvent(lambda lIdx = listIdx : self.__CancelReJoinDungeon(lIdx))
			questionReJoinDialog.Open()
			self.questionReJoinDialogDict[listIdx] = questionReJoinDialog

		def __AcceptReJoinDungeon(self, mapIdx, listIdx):
			net.SendChatPacket("/back_dungeon {}".format(mapIdx))
			self.__CancelReJoinDungeon(listIdx)

		def __CancelReJoinDungeon(self, idx = -1):
			if idx == -1:
				for key, data in self.questionReJoinDialogDict.items():
					data.SetAcceptEvent(None)
					data.SetCancelEvent(None)
					data.Close()
				self.questionReJoinDialogDict={}
			else:
				if self.questionReJoinDialogDict.has_key(idx):
					self.questionReJoinDialogDict[idx].SetAcceptEvent(None)
					self.questionReJoinDialogDict[idx].SetCancelEvent(None)
					self.questionReJoinDialogDict[idx].Close()
					del self.questionReJoinDialogDict[idx]


	if app.ENABLE_GEM_SYSTEM:
		def OpenGemShop(self):
			if self.interface:
				self.interface.OpenGemShop()
				
		def CloseGemShop(self):
			if self.interface:
				self.interface.CloseGemShop()
				
		def RefreshGemShop(self):
			if self.interface:
				self.interface.RefreshGemShop()

		def OnPickGem(self, amount):
			if self.interface:
				self.interface.RefreshStatus()

	def SetSnakeTimer(self, time):
		if self.interface and self.interface.wndMiniMap:
			self.interface.wndMiniMap.SetSnakeTimer(time)


	def OnTargetElements(self, fire, ice, elec, wind, earth, dark):
		# Network commands always arrive as strings, so we must convert them to integers
		if self.targetBoard:
			if self.targetBoard.IsShow():
				self.targetBoard.SetPlayerElementBonuses(
					int(fire), 
					int(ice), 
					int(elec), 
					int(wind), 
					int(earth), 
					int(dark)
				)

	def SetAutoHuntBonus(self, flag):
		import constInfo
		constInfo.autohunt_bonus = int(flag)

	def ToggleStaticCamera(self):
		if getattr(self, "isFirstPersonMode", False):
			self.isFirstPersonMode = False
			app.SetFirstPersonMode(False)

		if not hasattr(self, "isStaticCamera"):
			self.isStaticCamera = False
			
		self.isStaticCamera = not self.isStaticCamera
		app.SetStaticCamera(self.isStaticCamera)
		
		if self.isStaticCamera:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Ê÷⁄ «·ﬂ«„Ì—« «·Õ—:  ‘€Ì· F10")
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "Ê÷⁄ «·ﬂ«„Ì—« «·Õ—: ≈€·«ﬁ F10")

	def ToggleFirstPersonMode(self):
		if getattr(self, "isStaticCamera", False):
			self.isStaticCamera = False
			app.SetStaticCamera(False)

		if not hasattr(self, "isFirstPersonMode"):
			self.isFirstPersonMode = False

		self.isFirstPersonMode = not self.isFirstPersonMode
		app.SetFirstPersonMode(self.isFirstPersonMode)

		if self.isFirstPersonMode:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "„‰ŸÊ— «·‘Œ’ «·√Ê·:  ‘€Ì· F9")
		else:
			chat.AppendChat(chat.CHAT_TYPE_INFO, "„‰ŸÊ— «·‘Œ’ «·√Ê·: ≈€·«ﬁ F9")

	def __ToggleDragonSoulByHotkey(self):
		# Check if either the Left or Right Control key is being held down
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			# Ensure the UI interface and the Dragon Soul window are loaded
			if self.interface and self.interface.wndDragonSoul:
				# Trigger the exact same function the on-screen button uses
				self.interface.wndDragonSoul.ActivateButtonClick()


	def __PressVKey(self):
		# 1. If holding CTRL (Left or Right), toggle Dragon Soul
		if app.IsPressed(app.DIK_LCONTROL) or app.IsPressed(app.DIK_RCONTROL):
			if self.interface and self.interface.wndDragonSoul:
				self.interface.wndDragonSoul.ActivateButtonClick()
		# 2. If NOT holding CTRL, just open the Skills window normally
		else:
			if self.interface:
				self.interface.ToggleCharacterWindow("SKILL")


	def SyncHonorMedal(self, medal_amount, donate_count, daily_earned=0):
		import constInfo
		constInfo.HONOR_MEDAL_COUNT = int(medal_amount)
		constInfo.GUILD_DONATE_COUNT = int(donate_count)
		constInfo.HONOR_MEDAL_DAILY_EARNED = int(daily_earned)
		
		# Refresh the Shop Tracker
		if self.interface and self.interface.dlgShop and self.interface.dlgShop.IsShow():
			self.interface.dlgShop.RefreshHonorMedal()
			
		# Refresh the Donation Window
		if hasattr(self.interface, "wndGuild") and self.interface.wndGuild and hasattr(self.interface.wndGuild, "donateDialog") and self.interface.wndGuild.donateDialog:
			if self.interface.wndGuild.donateDialog.IsShow():
				self.interface.wndGuild.donateDialog.RefreshLimits()


	def BINARY_SyncTigerCoin(self, count, isShop=None):
		import constInfo
		constInfo.TIGER_COIN_COUNT = int(count)
		if isShop is not None:
			constInfo.IS_TIGER_COIN_SHOP = (int(isShop) == 1)
		if self.interface and hasattr(self.interface, "dlgShop") and self.interface.dlgShop:
			self.interface.dlgShop.RefreshHonorMedal()

	if app.__BL_OFFICIAL_LOOT_FILTER__:
		def LootingSystemProcess(self):
			if self.interface:
				self.interface.LootingSystemProcess()


	if app.ENABLE_SWITCHBOT:
		def RefreshSwitchbotWindow(self):
			if self.interface:
				self.interface.RefreshSwitchbotWindow()
			
		def RefreshSwitchbotItem(self, slot):
			self.interface.RefreshSwitchbotItem(slot)


	def __OpenCatchKingUI(self):
		if self.interface and self.interface.wndMiniGame:
			self.interface.wndMiniGame.OpenCatchKingUI()

	def __CatchKingIcon(self):
		if self.interface:
			if hasattr(self.interface, "SetCatchKingEventStatus"):
				self.interface.SetCatchKingEventStatus(True)

	if app.ENABLE_MINI_GAME_YUTNORI:
		def OpenYutNori(self):
			if self.interface:
				self.interface.ClickYutNoriButton()

		def YutNoriIcon(self):
			if self.interface:
				if hasattr(self.interface, "SetYutNoriEventStatus"):
					self.interface.SetYutNoriEventStatus(True)

		def MiniGameYutNoriProcess(self, type, data):
			if self.interface:
				self.interface.MiniGameYutNoriProcess(type, data)

	def __WorldBossState(self, state, endTime, channel, mapIndex, bossVnum, myDamage, minDamage, rewardAvailable=0):
		if self.interface:
			self.interface.UpdateWorldBossState(state, endTime, channel, mapIndex, bossVnum, myDamage, minDamage, rewardAvailable)

	def __WorldBossDamage(self, myDamage, minDamage):
		if self.interface:
			self.interface.UpdateWorldBossDamage(myDamage, minDamage)

	def __WorldBossRankClear(self):
		if self.interface and self.interface.wndWorldBoss:
			self.interface.wndWorldBoss.RankingClear()

	def __WorldBossRankAdd(self, rank, name, level, damage):
		if self.interface and self.interface.wndWorldBoss:
			self.interface.wndWorldBoss.RankingAdd(rank, name, level, damage)

	def __WorldBossRankMy(self, myRank, myDamage):
		if self.interface and self.interface.wndWorldBoss:
			self.interface.wndWorldBoss.RankingSetMy(myRank, myDamage)

	def __WorldBossRankRefresh(self):
		if self.interface and self.interface.wndWorldBoss:
			self.interface.wndWorldBoss.RankingRefresh()

	def __ReaperBossState(self, state, endTime, channel, mapIndex, bossVnum, myHits, rewardAvailable, currentDay, bossX, bossY):
		if self.interface:
			self.interface.UpdateReaperBossState(state, endTime, channel, mapIndex, bossVnum, myHits, rewardAvailable, currentDay, bossX, bossY)
	def __ReaperBossHits(self, myHits):
		if self.interface:
			self.interface.UpdateReaperBossHits(myHits)

	def __ReaperBossRankClear(self):
		if self.interface and hasattr(self.interface, "wndReaperBoss") and self.interface.wndReaperBoss:
			self.interface.wndReaperBoss.RankingClear()

	def __ReaperBossRankAdd(self, rank, name, level, hits):
		if self.interface and hasattr(self.interface, "wndReaperBoss") and self.interface.wndReaperBoss:
			self.interface.wndReaperBoss.RankingAdd(rank, name, level, hits)

	def __ReaperBossRankMy(self, myRank, myHits):
		if self.interface and hasattr(self.interface, "wndReaperBoss") and self.interface.wndReaperBoss:
			self.interface.wndReaperBoss.RankingSetMy(myRank, myHits)

	def __ReaperBossRankRefresh(self):
		if self.interface and hasattr(self.interface, "wndReaperBoss") and self.interface.wndReaperBoss:
			self.interface.wndReaperBoss.RankingRefresh()

	def __BnwEnemyColor(self, color):
		if self.interface:
			self.interface.MinigameBnwSetEnemyColor(color)

	def __BnwIcon(self):
		if self.interface:
			if hasattr(self.interface, "SetBnwEventStatus"):
				self.interface.SetBnwEventStatus(True)

	def __OpenBnwUI(self):
		if self.interface:
			self.interface.MinigameBnwOpen()

	def SetMiniGameEvent(self, event_key):
		if self.interface and self.interface.wndMiniGame:
			if event_key == "NONE":
				self.interface.wndMiniGame.SetActiveEvent(None)
			else:
				self.interface.wndMiniGame.SetActiveEvent(event_key)


	def BuybackAdd(self, *args):
		dlg = getattr(self.interface, "dlgShop", getattr(self.interface, "wndShop", None))
		if not dlg: return
		
		if len(args) < 4: return
		
		# Automatically pad missing arguments
		safe_args = list(args) + [0] * (32 - len(args))
		
		pos = int(safe_args[0])
		vnum = int(safe_args[1])
		count = int(safe_args[2])
		price = int(safe_args[3])
		
		transmute_vnum = int(safe_args[4])
		element_data = (int(safe_args[5]), int(safe_args[6]), int(safe_args[7]), int(safe_args[8]))
		minmax_data = tuple(int(safe_args[i]) for i in xrange(9, 15))
		
		# FIX 1: Pad sockets to 15 to prevent uiToolTip indexing crashes
		sockets = [int(safe_args[i]) for i in xrange(15, 18)]
		sockets += [0] * 12 
		
		# FIX 2: Pad attributes to 20 to prevent uiToolTip indexing crashes
		attrs = []
		for i in xrange(7):
			attrs.append((int(safe_args[18 + i*2]), int(safe_args[19 + i*2])))
		for i in xrange(20 - len(attrs)):
			attrs.append((0, 0))
		
		dlg.AddBuybackItem(pos, vnum, count, price, tuple(sockets), tuple(attrs), transmute_vnum, element_data, minmax_data)

	def BuybackClear(self):
		dlg = getattr(self.interface, "dlgShop", getattr(self.interface, "wndShop", None))
		if dlg:
			dlg.ClearBuyback()


	def PartyMatchMemClear(self):
		if self.interface:
			self.interface.PartyMatchMemClear()

	def PartyMatchMemAdd(self, name, job, level, conqLevel):
		if self.interface:
			self.interface.PartyMatchMemAdd(name, int(job), int(level), int(conqLevel))

	def PartyMatchMemOpen(self):
		if self.interface:
			self.interface.PartyMatchMemOpen()


	if app.ENABLE_AURA_SYSTEM:
		def AuraWindowOpen(self, type):
			self.interface.AuraWindowOpen(type)

		def AuraWindowClose(self):
			self.interface.AuraWindowClose()

	def AskCombatZoneEnter(self):
		import uiCommon # Capitalized C to prevent Linux/FreeBSD crashes
		
		# Prevent overlapping UI memory leaks if the packet is sent twice
		if getattr(self, "czQuestionDialog", None):
			self.czQuestionDialog.Close()
			
		self.czQuestionDialog = uiCommon.QuestionDialogWithTimeLimit()
		self.czQuestionDialog.Open("»œ√  «·„⁄—ﬂ… Ê«·„‘«—ﬂÌ‰ Ì‰⁄ Ê‰ﬂ »«·Ã»«‰° Â·  —€» »«·≈‰÷„«„ø", 30)
		self.czQuestionDialog.SetAcceptEvent(self.AcceptCombatZone)
		self.czQuestionDialog.SetCancelEvent(self.CancelCombatZone)
		
		self.czQuestionDialog.endTime = app.GetTime() + 30
		self.czQuestionDialog.OnUpdate = ui.__mem_func__(self.OnUpdateCombatZoneDialog)

	def OnUpdateCombatZoneDialog(self):
		if not self.czQuestionDialog:
			return
			
		leftTime = max(0, self.czQuestionDialog.endTime - app.GetTime())
		self.czQuestionDialog.SetText2(localeInfo.UI_LEFT_TIME % (leftTime))
		
		if leftTime <= 0:
			self.CancelCombatZone()

	def AcceptCombatZone(self):
		import net
		net.SendCombatZoneRequestActionPacket(6, 0)
		
		if self.czQuestionDialog:
			self.czQuestionDialog.Close()
			self.czQuestionDialog = None

	def CancelCombatZone(self):
		if self.czQuestionDialog:
			self.czQuestionDialog.Close()
			self.czQuestionDialog = None


	def OnResultPetReviveInfo(self, oldAgeDays, newAgeDays, reqProteins):
		self.petmain.OnResultPetReviveInfo(oldAgeDays, newAgeDays, reqProteins)

	def OnResultPetRevive(self, newAgeDays):
		self.petmain.OnResultPetRevive(newAgeDays)


	def __SetSafeboxBuff(self, state):
		constInfo.SAFEBOX_BUFF_ACTIVE = int(state)
		if self.interface and hasattr(self.interface, "wndSafebox") and self.interface.wndSafebox:
			self.interface.wndSafebox.RefreshBuffButton()


	def __CommunityPrivacy(self, name, showLv, showLoc, channel=0, mapIndex=0, level=0, isConq=0, state=0):
		import constInfo
		if not hasattr(constInfo, "_COMMUNITY_MEMBER_PRIVACY"):
			constInfo._COMMUNITY_MEMBER_PRIVACY = {}
		ch = int(channel)
		mIdx = int(mapIndex)
		lv = int(level)
		conq = int(isConq) != 0
		st = int(state)
		sLv = int(showLv) != 0
		sLoc = int(showLoc) != 0
		oldPriv = constInfo._COMMUNITY_MEMBER_PRIVACY.get(name)
		if oldPriv is not None and sLoc and st != 4:
			if ch <= 0 and oldPriv[2] > 0:
				ch = oldPriv[2]
			if mIdx <= 0 and oldPriv[3] > 0:
				mIdx = oldPriv[3]
		if oldPriv is not None and len(oldPriv) >= 7 and lv <= 0 and oldPriv[4] > 0:
			lv = oldPriv[4]
			conq = oldPriv[5]
		constInfo._COMMUNITY_MEMBER_PRIVACY[name] = (sLv, sLoc, ch, mIdx, lv, conq, st)
		if app.ENABLE_MESSENGER_RENEWAL and self.interface and getattr(self.interface, "wndCommunity", None):
			self.interface.wndCommunity.OnRecvMemberPrivacy(name, int(sLv), int(sLoc), ch, mIdx, lv, int(conq), st)